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
    def __init__(self, enabled=False):
        self.enabled = enabled is True

    def transform(self, tool_name="", result=None, status=None, **_):
        if (not self.enabled or tool_name not in WEB_READS or status != "ok"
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
            if tool_name == "web_search":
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
