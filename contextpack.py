"""Lossless whitespace packing for supported native JSON read results."""
from __future__ import annotations

import json
import re

MAX_CHARS = 100_000
MAX_DEPTH = 64
WEB_READS = frozenset({"web_search", "web_extract"})
# Preserve strings (including escapes), scalar spelling, duplicate keys and
# original ordering; do not reserialize through Python's numeric types.
_TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|[ \t\r\n]+|[{}\[\]]')


def _nonfinite(value):
    raise ValueError("Nonstandard JSON constant")


class ContextPack:
    def __init__(self, enabled=False, *, schedule_enabled=False):
        self.enabled = enabled is True
        self.schedule_enabled = schedule_enabled is True

    def transform(self, tool_name="", result=None, status=None, args=None, **_):
        schedule = (self.schedule_enabled and tool_name == "cronjob_manage"
                    and isinstance(args, dict) and args.get("action") == "list")
        if (not (schedule or (self.enabled and tool_name in WEB_READS)) or status != "ok"
                or not isinstance(result, str) or len(result) > MAX_CHARS
                or not result.lstrip().startswith("{")):
            return None
        try:
            depth = 0

            def compact(match):
                nonlocal depth
                token = match.group(0)
                if token[0] in "[{":
                    depth += 1
                    if depth > MAX_DEPTH:
                        raise ValueError("JSON depth exceeds limit")
                elif token[0] in "]}":
                    depth -= 1
                return "" if token[0] in " \t\r\n" else token

            packed = _TOKEN.sub(compact, result)
            if len(packed) == len(result):
                return None
            obj = json.loads(result, parse_int=str, parse_float=str,
                             parse_constant=_nonfinite)
            if not isinstance(obj, dict) or obj.get("error"):
                return None
            if schedule:
                jobs = obj.get("jobs")
                if (obj.get("success") is not True or not isinstance(jobs, list)
                        or obj.get("count") != str(len(jobs))
                        or any(not isinstance(job, dict) for job in jobs)):
                    return None
            elif tool_name == "web_search":
                data = obj.get("data")
                if (obj.get("success") is not True or not isinstance(data, dict)
                        or not isinstance(data.get("web"), list)):
                    return None
            elif (obj.get("success") is False
                  or not isinstance(obj.get("results"), list)):
                return None
            return packed
        except (ValueError, RecursionError, MemoryError):
            return None
