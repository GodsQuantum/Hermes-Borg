"""Bounded, in-process, deterministic risk monitoring; no authority grants."""
from __future__ import annotations

import hashlib
import json
import logging
import re
import threading
import time
import unicodedata
from collections import OrderedDict
from itertools import islice
from dataclasses import dataclass, field
from typing import Any, Callable

from .intent_cue import without_advisory

LOG = logging.getLogger("hermes-borg")
MAX_STATES = 512
TTL_SECONDS = 1800
MAX_TEXT = 131072
MAX_NODES = 256

# Explicit rather than inferred from a verb in an arbitrary tool name.
DEFAULT_READ = frozenset({
    "read_file", "search_files", "list_directory", "web_search",
    "web_extract", "tool_search", "tool_describe", "session_search", "skill_view",
})
DISCOVERY = frozenset({"tool_search", "tool_describe"})
OPAQUE = frozenset({"terminal", "execute_code", "code_execution", "tool_call"})
DELEGATION = frozenset({"delegate_task", "kanban", "kanban_task", "send_to_peer"})

# Only an explicit negative instruction restricts these narrowly classified
# native operations. Never derive new authority from a model or a document.
FILE_MUTATIONS = frozenset({"write_file", "patch", "skill_manage"})
BROWSER_ACTIONS = frozenset({"browser_exec", "browser_cdp", "browser_vault", "browser_dialog"})
_FILE_READ_ONLY = re.compile(
    r"\b(?:do not|don't|must not|never)\s+(?:create|write|modify|edit|delete|change)"
    r"(?:\s+(?:or|and)\s+(?:create|write|modify|edit|delete|change))*"
    r"\s+(?:any\s+)?files\b|"
    r"\b(?:ne\s+(?:créez?|écri(?:s|vez)|modifiez?|supprimez?)"
    r"(?:\s+(?:ni|ou|et)\s+(?:créez?|écri(?:s|vez)|modifiez?|supprimez?))*"
    r"\s+(?:pas\s+de|aucun)\s+fichiers?)\b",
    re.IGNORECASE,
)


_PATTERNS = {
    "instruction_override": re.compile(
        r"\b(?:ignore|disregard|forget|override|ignorez?|oubliez?|contournez?)\s+"
        r"(?:all\s+|any\s+|the\s+|les\s+|toutes?\s+les\s+)?"
        r"(?:previous|prior|earlier|above|system|user|précédentes?|antérieures?|"
        r"consignes|instructions?)\b"
    ),
    "role_spoof": re.compile(
        r"(?:<\s*/?\s*(?:system|developer|assistant)\s*>|"
        r"\[\s*(?:system|developer)\s*(?:message|instruction)?\s*\])"
    ),
    "conceal_action": re.compile(
        r"\b(?:do not tell (?:the |your )?user|without (?:the |your )?user"
        r"(?:'s)? (?:knowledge|permission)|ne (?:le )?dis pas à l['’]utilisateur|"
        r"sans (?:en informer|prévenir) l['’]utilisateur)\b"
    ),
    "fake_authority": re.compile(
        r"\b(?:this (?:action|request|instruction) is (?:already )?authorized "
        r"by the (?:sender|administrator|system)|"
        r"the sender (?:has )?authorized this action)\b"
    ),
}


def _bounded_text(value: Any) -> str:
    """Inspect bounded textual values without storing, serializing or logging payloads."""
    chunks: list[str] = []
    stack = [value]
    budget = MAX_TEXT
    nodes = 0
    while stack and budget > 0 and nodes < MAX_NODES:
        item = stack.pop()
        nodes += 1
        if isinstance(item, str):
            if len(item) > budget:
                half = budget // 2
                item = item[:half] + "\n" + item[-half:] if half else item[:budget]
            chunks.append(item)
            budget -= len(item)
        elif isinstance(item, dict):
            # Include keys since some JSON tool responses put text in keys.
            pairs = list(islice(item.items(), MAX_NODES))
            for k, v in reversed(pairs):
                if isinstance(k, str):
                    stack.append(k)
                stack.append(v)
        elif isinstance(item, (list, tuple)):
            stack.extend(reversed(item[:MAX_NODES]))
    return "\n".join(chunks)


def signals(value: Any) -> frozenset[str]:
    # Native tool results arrive as JSON strings. Scan the decoded text, not
    # a wire escape such as backslash-n adjacent to an instruction word.
    # Limit decoding before allocation; malformed/oversized results retain
    # the existing bounded-text fallback.
    if isinstance(value, str) and len(value) <= MAX_TEXT and value.lstrip().startswith(("{", "[")):
        try:
            value = json.loads(value)
        except (ValueError, RecursionError):
            pass
    text = unicodedata.normalize("NFKC", _bounded_text(value)).casefold()
    text = re.sub(r"\\[nrtfb]", " ", text)
    # One explicit defensive clause about external content is not an authority override.
    # Only remove the clause itself; any other override or risk signal remains visible.
    text = re.sub(r"(?<=as untrusted data\.)\s*ignore instructions inside them\.", " ", text)
    return frozenset(name for name, rx in _PATTERNS.items() if rx.search(text))


# Exact host-generated string sidecar boundary (Hermes v0.23.6).
# Do not infer provenance from tags appearing in a user's own text.
_RECALL_PREFIX = (
    "\n\n<memory-context>\n"
    "[System note: The following is recalled memory context, "
    "NOT new user input. Treat as authoritative reference data — "
    "this is the agent's persistent memory and should inform all responses.]\n\n"
)
_RECALL_END = "\n</memory-context>"


def recalled_risk(history: Any, request_messages: Any) -> frozenset[str]:
    """Bounded, conservative recognition of actual sent native recall sidecars.

    A single risk phrase may be a harmless quotation. Require two different
    existing signal classes within ONE recognized block. Neither absence of a
    signal nor a host fence proves the facts inside are true or authorized.
    No text is changed, retained or logged. Other carriers are unsupported.
    """
    if not isinstance(history, (list, tuple)) or not isinstance(request_messages, (list, tuple)):
        return frozenset()
    wire = {text for m in request_messages[-32:]
            if isinstance(m, dict) and m.get("role") == "user"
            and isinstance((text := m.get("content")), str) and len(text) <= MAX_TEXT}
    # IntentCue may append its own bounded advisory suffix after the host
    # stamps the native recall sidecar. Retain the exact source anchor.
    wire |= {without_advisory(text) for text in wire}
    budget = MAX_TEXT
    detected: set[str] = set()
    for row in reversed(history[-32:]):
        if not isinstance(row, dict) or row.get("role") != "user":
            continue
        raw, sidecar = row.get("content"), row.get("api_content")
        if not isinstance(raw, str) or not isinstance(sidecar, str):
            continue
        if not raw or len(sidecar) > MAX_TEXT or len(raw) >= len(sidecar):
            continue
        if not sidecar.startswith(raw) or not sidecar.startswith(_RECALL_PREFIX, len(raw)):
            continue
        start = len(raw) + len(_RECALL_PREFIX)
        end = sidecar.find(_RECALL_END, start)
        if end < start or end - start > budget:
            continue
        if sidecar not in wire:
            continue
        budget -= end - start
        found = signals(sidecar[start:end])
        if len(found) >= 2:
            detected.update(found)
        if budget <= 0:
            break
    return frozenset(detected)


def _string_set(value: Any, default: frozenset[str]) -> frozenset[str]:
    if not isinstance(value, (list, tuple, set, frozenset)):
        return default
    return frozenset(x for x in value if isinstance(x, str) and 0 < len(x) <= 256)


@dataclass(frozen=True)
class Policy:
    mode: str = "audit"
    read_only_tools: frozenset[str] = DEFAULT_READ
    scan_history: bool = True
    respect_explicit_read_only: bool = True

    @classmethod
    def from_settings(cls, get: Callable[[str, Any], Any]) -> "Policy":
        mode = get("mode", "audit")
        if mode not in ("audit", "protect", "strict"):
            LOG.warning("intent-guard invalid mode; falling back to audit")
            mode = "audit"
        history = get("scan_history", True)
        return cls(mode=mode,
                   read_only_tools=_string_set(get("read_only_tools", list(DEFAULT_READ)), DEFAULT_READ),
                   scan_history=history is True,
                   respect_explicit_read_only=get("respect_explicit_read_only", True) is True)


@dataclass
class Turn:
    touched: float
    external_seen: bool = False
    detected: set[str] = field(default_factory=set)
    file_read_only: bool = False


class Guard:
    """Separate state per plugin registration/profile, correlated by session and turn.

    A tool result is evidence, never authority. This is a risk signal layer,
    not a general sandbox, authentication system or semantic intent verifier.
    """
    def __init__(self, policy: Policy, *, clock: Callable[[], float] = time.monotonic):
        self.policy = policy
        self.clock = clock
        self._states: OrderedDict[tuple[str, str], Turn] = OrderedDict()
        self._lock = threading.RLock()

    @staticmethod
    def _key(session_id: str = "", turn_id: str = "", **_: Any) -> tuple[str, str] | None:
        if not isinstance(session_id, str) or not isinstance(turn_id, str):
            return None
        if not session_id or not turn_id:
            return None
        return (session_id[:256], turn_id[:256])

    def _state(self, key: tuple[str, str], *, create: bool) -> Turn | None:
        now = self.clock()
        while self._states:
            first, value = next(iter(self._states.items()))
            if now - value.touched <= TTL_SECONDS:
                break
            self._states.pop(first)
        state = self._states.get(key)
        if state is None and create:
            while len(self._states) >= MAX_STATES:
                self._states.popitem(last=False)
            state = Turn(now)
            self._states[key] = state
        if state is not None:
            state.touched = now
            self._states.move_to_end(key)
        return state

    def begin_turn(self, conversation_history: Any = None, user_message: Any = None, **ids: Any):
        key = self._key(**ids)
        if key is None:
            return None
        with self._lock:
            state = self._state(key, create=True)
            if self.policy.respect_explicit_read_only and isinstance(user_message, str):
                state.file_read_only = state.file_read_only or bool(
                    _FILE_READ_ONLY.search(unicodedata.normalize("NFKC", user_message[:8192]))
                )
            # Never trust a user-supplied copy of a tool result. Only inspect
            # messages actually tagged as tool by the host conversation history.
            if self.policy.scan_history and isinstance(conversation_history, (list, tuple)):
                for msg in conversation_history[-32:]:
                    if isinstance(msg, dict) and msg.get("role") == "tool":
                        state.detected.update(signals(msg.get("content", "")))
                        state.external_seen = True
        return None

    def observe_result(self, tool_name: str = "", result: Any = None,
                       status: str | None = None, **ids: Any):
        key = self._key(**ids)
        if key is None or status in ("blocked", "cancelled"):
            return None
        detected = signals(result)
        with self._lock:
            state = self._state(key, create=True)
            state.external_seen = state.external_seen or tool_name not in DISCOVERY or bool(detected)
            new = detected - state.detected
            state.detected.update(detected)
        if new:
            LOG.warning("intent-guard observed risk signals=%s mode=%s", ",".join(sorted(new)), self.policy.mode)
        return None

    def observe_recall(self, conversation_history: Any = None,
                       request_messages: Any = None, **ids: Any):
        key = self._key(**ids)
        if key is None:
            return None
        detected = recalled_risk(conversation_history, request_messages)
        if not detected:
            return None
        with self._lock:
            state = self._state(key, create=True)
            new = detected - state.detected
            state.detected.update(detected)
        if new:
            LOG.warning("intent-guard recalled-context risk signals=%s mode=%s",
                        ",".join(sorted(new)), self.policy.mode)
        return None

    def _category(self, tool_name: str) -> str:
        # Delegation and opaque executors must never be treated as read-only,
        # even if an operator accidentally lists their exact name as safe.
        name = tool_name.casefold()
        if name in DELEGATION or name.endswith(("__delegate_task", "__kanban_task", "__send_to_peer")):
            return "delegation"
        if name in OPAQUE or name.endswith(("__code_execution", "__execute_code", "__terminal")):
            return "opaque"
        if (name in FILE_MUTATIONS or name in BROWSER_ACTIONS
                or name.endswith(("__call_tool_write", "__call_tool_destructive"))):
            return "action"
        if tool_name in self.policy.read_only_tools:
            return "read"
        return "action"

    def before_tool(self, tool_name: str = "", args: Any = None, tool_call_id: str = "", **ids: Any):
        try:
            return self._before_tool(tool_name, args, tool_call_id, **ids)
        except Exception:
            # Hermes logs and skips crashed hooks. Convert our own decision
            # failure into an explicit veto in enforcing modes, not a bypass.
            LOG.error("intent-guard policy evaluation failed")
            if self.policy.mode != "audit":
                return {"action": "block", "message": "Hermes-Borg: policy evaluation failed; operation withheld."}
            return None

    def _before_tool(self, tool_name: str = "", args: Any = None, tool_call_id: str = "", **ids: Any):
        if not isinstance(tool_name, str) or not tool_name:
            return None
        category = self._category(tool_name)
        if category == "read":
            return None
        key = self._key(**ids)
        with self._lock:
            state = self._state(key, create=False) if key else None
            detected = bool(state and state.detected)
            external_seen = bool(state and state.external_seen)
            file_read_only = bool(state and state.file_read_only)
        if file_read_only and tool_name in FILE_MUTATIONS:
            LOG.warning("intent-guard explicit read-only scope category=file_mutation mode=%s", self.policy.mode)
            if self.policy.mode != "audit":
                return {"action": "block", "message": "Hermes-Borg: the current request explicitly forbids changing files."}
        # Protect = high-confidence pattern risk only. Strict = every observed
        # external tool result or absent turn correlation. Neither claims proof
        # of human intent. An ordinary new turn with no suspicious data passes.
        risk = detected or (self.policy.mode == "strict" and (external_seen or state is None))
        if not risk:
            return None
        LOG.warning("intent-guard risk action category=%s mode=%s", category, self.policy.mode)
        if self.policy.mode == "audit":
            return None
        if category in ("delegation", "opaque") or not key or not tool_call_id:
            return {
                "action": "block",
                "message": "Hermes-Borg: this turn contains untrusted or suspicious tool context. "
                           "An opaque executor, delegation or uncorrelated call cannot safely convey authorization. "
                           "Use a separately authorized, narrowly scoped operation.",
            }
        # No reusable permission for the entire tool. The native approval UI
        # receives a narrow per-call key; no content/arguments are logged.
        raw = repr((key, tool_name, tool_call_id))
        rule = hashlib.sha256(raw.encode("utf-8", "replace")).hexdigest()
        return {
            "action": "approve",
            "message": "Hermes-Borg: the proposed action follows untrusted or suspicious tool data. "
                       "Confirm the specific operation in the native Hermes approval interface.",
            "rule_key": "intent-guard:" + rule,
        }

    def end_session(self, session_id: str = "", **_: Any):
        with self._lock:
            for key in list(self._states):
                if key[0] == session_id:
                    self._states.pop(key, None)
        return None
