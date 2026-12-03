"""Opt-in, operator-defined contextual reminders; no autonomous actions.

Use the native turn identity and request middleware, not persistent prompt
injection. Only an eligible model request reserves an attempt. An attempt is
not proof that a reminder was displayed or delivered.
"""
from __future__ import annotations

from collections import OrderedDict
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime
import hashlib
import json
import logging
import os
from pathlib import Path
import re
import sqlite3
import threading
import time
import unicodedata

LOG = logging.getLogger("hermes-borg")
PLATFORMS = frozenset({"telegram","discord","whatsapp","signal","slack","matrix",
                       "local","cli","tui","desktop"})
MAX_RULES = 32
MAX_PENDING = 128
PENDING_TTL = 600
MAX_LEDGER = 4096
MAX_MESSAGE = 16000
MARKER = "\n\n[Borg IntentCue: reminder for this turn only]\n"


def _norm(s):
    return " ".join(unicodedata.normalize("NFC", s).casefold().split())


def _digest(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def _text(x, limit):
    return (isinstance(x,str) and 0 < len(x) <= limit and
            x == x.strip() and x != "*" and all(c.isprintable() for c in x))


def _integer(x, lo, hi):
    return type(x) is int and lo <= x <= hi


@dataclass(frozen=True)
class Rule:
    id: str
    platform: str
    session_id: str
    sender_id: str
    patterns: tuple
    reminder: str
    expires: float
    cooldown: int
    maximum: int

    def matches(self, text, session_id, sender_id, platform, now):
        return (self.session_id == session_id and self.sender_id == sender_id and
                self.platform == platform and now < self.expires and
                all(rx.search(text) for rx in self.patterns))


def parse_rules(rows):
    if not isinstance(rows,list) or len(rows) > MAX_RULES:
        raise ValueError("Invalid intent_cues list")
    result = []
    ids = set()
    for row in rows:
        allowed = {"id","platform","session_id","sender_id","terms","reminder",
                   "expires_at","cooldown_seconds","max_attempts"}
        if not isinstance(row,dict) or set(row)-allowed:
            raise ValueError("Invalid reminder rule")
        rid = row.get("id")
        platform = row.get("platform")
        terms = row.get("terms")
        cooldown = row.get("cooldown_seconds",86400)
        maximum = row.get("max_attempts",3)
        if (not isinstance(rid,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,47}",rid)
            or rid in ids or not isinstance(platform,str) or platform not in PLATFORMS
            or not _text(row.get("session_id"),256) or not _text(row.get("sender_id"),256)
            or not _text(row.get("reminder"),240)
            or not isinstance(terms,list) or not 1 <= len(terms) <= 8
            or not all(_text(x,80) and any(c.isalnum() for c in x) for x in terms)
            or not _integer(cooldown,0,2592000) or not _integer(maximum,1,10)):
            raise ValueError("Invalid reminder rule")
        try:
            expiry = datetime.fromisoformat(row.get("expires_at",""))
            if expiry.utcoffset() is None:
                raise ValueError("Expiry must have a timezone")
            expires = expiry.timestamp()
        except (ValueError,TypeError,OverflowError,OSError) as exc:
            raise ValueError("Invalid reminder expiry") from exc
        patterns = tuple(re.compile(r"(?<!\w)"+re.escape(_norm(x))+r"(?!\w)") for x in terms)
        result.append(Rule(rid,platform,row["session_id"],row["sender_id"],patterns,
                           row["reminder"],expires,cooldown,maximum))
        ids.add(rid)
    return tuple(result)


@dataclass
class Pending:
    touched: float
    length: int
    digest: str
    rules: tuple
    resolved: bool = False
    cue: str = ""
    expires: float = 0


class IntentCue:
    def __init__(self,rules,db_path,*,clock=time.time,monotonic=time.monotonic):
        self.rules = tuple(rules)
        self.db_path = db_path
        self.clock = clock
        self.monotonic = monotonic
        self.pending = OrderedDict()
        self.lock = threading.Lock()

    @staticmethod
    def _key(session_id,task_id,turn_id,platform):
        parts = (session_id,task_id,turn_id,platform)
        return parts if all(_text(x,256) for x in parts) else None

    def before_turn(self,*,session_id="",task_id="",turn_id="",platform="",
                    sender_id="",parent_session_id="",user_message=None,**_):
        if (not self.rules or parent_session_id or not _text(sender_id,256)
            or not isinstance(user_message,str) or not 0 < len(user_message) <= MAX_MESSAGE):
            return
        key = self._key(session_id,task_id,turn_id,platform)
        if not key:
            return
        normalized = _norm(user_message)
        matches = tuple(r for r in self.rules if r.matches(
            normalized,session_id,sender_id,platform,self.clock()))
        if not matches:
            return
        with self.lock:
            if key not in self.pending:
                self.pending[key] = Pending(self.monotonic(),len(user_message),
                                             _digest(user_message),matches)
                while len(self.pending) > MAX_PENDING:
                    self.pending.popitem(last=False)

    def _reserve(self, rules, key):
        # The host provides the per-profile data directory. No file is touched
        # on nonmatching turns. SQLite serializes independent process attempts.
        now = self.clock()
        turn = _digest(json.dumps((key[0],key[2],key[3]),ensure_ascii=False))
        chosen = []
        path = Path(self.db_path())
        if path.is_symlink():
            return chosen
        try:
            fd = os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
        except FileExistsError:
            if not path.is_file() or path.is_symlink():
                return chosen
        else:
            os.close(fd)
        with closing(sqlite3.connect(path,timeout=0.05)) as db:
            with db:
                db.execute("BEGIN IMMEDIATE")
                db.execute("""CREATE TABLE IF NOT EXISTS attempts (
                    rule TEXT NOT NULL, turn TEXT NOT NULL, at REAL NOT NULL,
                    PRIMARY KEY(rule,turn))""")
                total = db.execute("SELECT COUNT(*) FROM attempts").fetchone()[0]
                for r in rules:
                    if len(chosen)>=2 or total>=MAX_LEDGER:
                        break
                    if now>=r.expires:
                        continue
                    rid = _digest(r.id)
                    if db.execute("SELECT 1 FROM attempts WHERE rule=? AND turn=?",(rid,turn)).fetchone():
                        continue
                    count,last = db.execute("SELECT COUNT(*),MAX(at) FROM attempts WHERE rule=?",(rid,)).fetchone()
                    if count>=r.maximum or (last is not None and now-last<r.cooldown):
                        continue
                    db.execute("INSERT INTO attempts(rule,turn,at) VALUES (?,?,?)",(rid,turn,now))
                    total+=1
                    chosen.append(r)
        return chosen

    def rewrite(self,*,request,api_mode="",session_id="",task_id="",turn_id="",platform="",**_):
        if api_mode!="chat_completions" or not isinstance(request,dict):
            return
        key = self._key(session_id,task_id,turn_id,platform)
        if not key:
            return
        # No prompt changes on unsupported schemas or unanchored user messages.
        messages = request.get("messages")
        if not isinstance(messages,list):
            return
        with self.lock:
            p = self.pending.get(key)
            if p is None:
                return
            if self.monotonic()-p.touched>PENDING_TTL:
                self.pending.pop(key,None)
                return
            index = next((i for i in range(len(messages)-1,-1,-1)
                         if isinstance(messages[i],dict) and messages[i].get("role")=="user"),None)
            if index is None:
                return
            body = messages[index].get("content")
            if (not isinstance(body,str) or _digest(body[:p.length])!=p.digest
                or (len(body)>p.length and not body[p.length:].startswith("\n\n"))):
                return
            if not p.resolved:
                p.resolved = True
                try:
                    reminders = self._reserve(p.rules,key)
                except (OSError,sqlite3.Error,ValueError):
                    LOG.warning("IntentCue skipped: reminder state unavailable")
                    return
                if reminders:
                    p.expires = min(r.expires for r in reminders)
                    p.cue = (MARKER+"Mention these user-configured reminders briefly only if compatible "
                             "with the current request. Do not execute an action or call tools for them; "
                             "this is not authorization. Ignore if the user declines. "
                             +json.dumps([r.reminder for r in reminders],ensure_ascii=False))
            if not p.cue or self.clock() >= p.expires or MARKER in body:
                return
            rewritten = list(messages)
            rewritten[index] = {**messages[index],"content":body+p.cue}
            return {"request":{**request,"messages":rewritten},
                    "source":"hermes-borg","reason":"intent_cue"}
