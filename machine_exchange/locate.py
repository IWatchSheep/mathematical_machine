"""Problem locator and CSV problem report for rejected input.

The locator only EXPLAINS rejections; it never decides acceptance (that is
loads_strict / decode_document). Its scope is stated honestly:

* diagnose_json(data) finds raw-JSON problems: invalid UTF-8, a byte order
  mark, lone surrogates, floats, NaN/Infinity, -0, over-long integers and
  duplicate keys, in file order. It stops at the first syntax error, which
  it reports; nothing after that point is checked.
* explain_rejection(data, registry=None, ...) re-runs the real check. If the
  input is rejected, the FIRST row is always the original rejection (any
  kind, including schema and rational-value errors), followed by the other
  raw-JSON problems found. Accepted input gives an empty list.
* parser_first(data) identifies the occurrence at which Python's json parser
  stops, by replaying its order of events: a number is rejected when it is
  read; a duplicate key when its object closes.

Coordinates: line and column are 1-based and count characters of the
decoded input INCLUDING a leading byte order mark (the BOM is line 1,
column 1). offset is the 0-based character offset in the same text; for
invalid UTF-8 the offset is the byte offset and line/column are unknown.
Unknown positions are None (written "unknown" in CSV), never invented.
"""

import csv
import io
import json
import re
import sys
from dataclasses import dataclass

from .errors import (
    KIND_CONSTANT,
    KIND_DUPLICATE_KEY,
    KIND_ENCODING,
    KIND_FLOAT,
    KIND_INTERNAL,
    KIND_LONE_SURROGATE,
    KIND_MINUS_ZERO,
    KIND_NUMBER_TOO_LARGE,
    KIND_SYNTAX,
    ExchangeError,
    child_path,
    safe_text,
)

# Backward-compatible names for the raw-JSON kinds.
FLOAT, CONSTANT, MINUS_ZERO = KIND_FLOAT, KIND_CONSTANT, KIND_MINUS_ZERO
DUPLICATE_KEY, SYNTAX, ENCODING = KIND_DUPLICATE_KEY, KIND_SYNTAX, KIND_ENCODING
LONE_SURROGATE, NUMBER_TOO_LARGE = KIND_LONE_SURROGATE, KIND_NUMBER_TOO_LARGE

ROLE_REJECTION = "rejection"
ROLE_ADDITIONAL = "additional"

_NUMBER = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
_LITERALS = ("true", "false", "null", "NaN", "Infinity", "-Infinity")
_WS = " \t\n\r"

CSV_HEADER = ["role", "kind", "line", "column", "path", "text", "message"]


@dataclass(frozen=True)
class Problem:
    kind: str
    line: object      # int, 1-based, or None when unknown
    column: object    # int, 1-based, or None when unknown
    offset: object    # int, or None when unknown
    path: str
    text: str
    message: str
    role: str = ROLE_ADDITIONAL
    token: object = None  # raw identity (key or number text); not written to CSV

    def __post_init__(self):
        for name in ("path", "text", "message"):
            object.__setattr__(self, name, safe_text(getattr(self, name)))


def _has_surrogate(text):
    return any(0xD800 <= ord(ch) <= 0xDFFF for ch in text)


class _Stop(Exception):
    def __init__(self, offset, message):
        super().__init__(message)
        self.offset = offset
        self.message = message


class _Scanner:
    def __init__(self, text, start=0):
        self.text = text
        self.i = start
        self.events = []      # (event_offset, Problem): the order the json parser would meet them
        self.positions = {}   # JSON path -> offset of the value's first character
        digits = sys.get_int_max_str_digits() if hasattr(sys, "get_int_max_str_digits") else 0
        self.max_digits = digits

    def where(self, offset):
        line = self.text.count("\n", 0, offset) + 1
        column = offset - (self.text.rfind("\n", 0, offset) + 1) + 1
        return line, column

    def add(self, kind, offset, path, text, message, event_offset=None, token=None):
        line, column = self.where(offset)
        problem = Problem(kind, line, column, offset, path, text, message, token=token)
        self.events.append((offset if event_offset is None else event_offset, problem))

    def skip_ws(self):
        while self.i < len(self.text) and self.text[self.i] in _WS:
            self.i += 1

    def string(self):
        start = self.i
        j = start + 1
        while j < len(self.text):
            ch = self.text[j]
            if ch == "\\":
                j += 2
                continue
            if ch == '"':
                raw = self.text[start:j + 1]
                self.i = j + 1
                try:
                    return json.loads(raw), raw, start
                except ValueError:
                    raise _Stop(start, "invalid string")
            j += 1
        raise _Stop(start, "unterminated string")

    def value(self, path):
        self.skip_ws()
        if self.i >= len(self.text):
            raise _Stop(self.i, "unexpected end of input")
        self.positions.setdefault(path, self.i)
        ch = self.text[self.i]
        if ch == "{":
            self.object(path)
        elif ch == "[":
            self.array(path)
        elif ch == '"':
            decoded, raw, start = self.string()
            if _has_surrogate(decoded):
                self.add(LONE_SURROGATE, start, path, raw, "string contains a lone surrogate",
                         token=("value", decoded))
        else:
            for lit in _LITERALS:
                if self.text.startswith(lit, self.i):
                    if lit in ("NaN", "Infinity", "-Infinity"):
                        self.add(CONSTANT, self.i, path, lit, f"{lit} is not allowed", token=lit)
                    self.i += len(lit)
                    return
            m = _NUMBER.match(self.text, self.i)
            if not m:
                raise _Stop(self.i, "unexpected character")
            token = m.group(0)
            if "." in token or "e" in token or "E" in token:
                self.add(FLOAT, self.i, path, token,
                         f"floating-point number {token!r} is not allowed", token=token)
            elif token == "-0":
                self.add(MINUS_ZERO, self.i, path, token, "'-0' is not canonical; write 0", token=token)
            elif self.max_digits and len(token.lstrip("-")) > self.max_digits:
                self.add(NUMBER_TOO_LARGE, self.i, path, token[:20] + "...",
                         "integer has too many digits", token=token)
            self.i = m.end()

    def object(self, path):
        self.i += 1
        seen = set()
        duplicates = []
        self.skip_ws()
        if self.text.startswith("}", self.i):
            self.i += 1
            return
        while True:
            self.skip_ws()
            if not self.text.startswith('"', self.i):
                raise _Stop(self.i, "expected a string key")
            key, raw, key_offset = self.string()
            member = child_path(path, key)
            if _has_surrogate(key):
                self.add(LONE_SURROGATE, key_offset, member, raw, "key contains a lone surrogate",
                         token=("key", key))
            if key in seen:
                duplicates.append((key_offset, member, raw, key))
            seen.add(key)
            self.skip_ws()
            if not self.text.startswith(":", self.i):
                raise _Stop(self.i, "expected ':'")
            self.i += 1
            self.value(member)
            self.skip_ws()
            if self.text.startswith(",", self.i):
                self.i += 1
                continue
            if self.text.startswith("}", self.i):
                close = self.i
                self.i += 1
                # The json parser checks keys only when the object closes.
                for key_offset, member, raw, key in duplicates:
                    self.add(DUPLICATE_KEY, key_offset, member, raw,
                             f"duplicate key {safe_text(repr(key))}", event_offset=close, token=key)
                return
            raise _Stop(self.i, "expected ',' or '}'")

    def array(self, path):
        self.i += 1
        index = 0
        self.skip_ws()
        if self.text.startswith("]", self.i):
            self.i += 1
            return
        while True:
            self.value(f"{path}[{index}]")
            index += 1
            self.skip_ws()
            if self.text.startswith(",", self.i):
                self.i += 1
                continue
            if self.text.startswith("]", self.i):
                self.i += 1
                return
            raise _Stop(self.i, "expected ',' or ']'")


def _scan(data):
    """Return (events, positions, encoding_problem_or_None)."""
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError(f"expected bytes, got {type(data).__name__}")
    try:
        text = bytes(data).decode("utf-8")
    except UnicodeDecodeError as exc:
        problem = Problem(ENCODING, None, None, exc.start, "$",
                          repr(bytes(data)[exc.start:exc.start + 4]),
                          f"invalid UTF-8 at byte {exc.start}")
        return [(0, problem)], {}, problem
    scanner = _Scanner(text)
    if text.startswith("﻿"):
        scanner.add(ENCODING, 0, "$", "BOM", "byte order mark is not allowed")
        scanner.i = 1
    try:
        scanner.value("$")
        scanner.skip_ws()
        if scanner.i < len(text):
            raise _Stop(scanner.i, "extra data after the JSON value")
    except _Stop as stop:
        scanner.add(SYNTAX, stop.offset, "$", text[stop.offset:stop.offset + 10],
                    f"{stop.message}; scanning stopped here, nothing after this point was checked")
    except RecursionError:
        scanner.events.append((scanner.i, Problem(SYNTAX, None, None, None, "$", "",
                                                  "nesting is too deep; scanning stopped")))
    return scanner.events, scanner.positions, None


def diagnose_json(data):
    """Raw-JSON problems in file order (see module docstring for scope)."""
    events, _, _ = _scan(data)
    return sorted((p for _, p in events), key=lambda p: (p.offset is None, p.offset or 0))


def parser_first(data):
    """The problem at which Python's json parser stops (replayed event order), or None."""
    events, _, encoding = _scan(data)
    if encoding is not None:
        return encoding
    order = [(e, p) for e, p in events if p.kind not in (LONE_SURROGATE,)]
    return min(order, key=lambda ep: ep[0])[1] if order else None


def first_problem(data, kind):
    """The first problem of the given kind in file order, or None."""
    try:
        return next((p for p in diagnose_json(data) if p.kind == kind), None)
    except Exception:
        return None


def explain_rejection(data, registry=None, *, allowed=None, require_provenance=False,
                      require_canonical=False):
    """[] if the input is accepted; otherwise the original rejection first, then other problems.

    Uses loads_strict when registry is None, else decode_document with the
    given options. For bytes input it is designed not to raise on ordinary
    diagnostic failures: if the extra diagnostics fail, the rejection row is
    still returned. (No function can promise this under hardware failure,
    resource exhaustion or operating-system termination.)
    """
    from .codec import loads_strict
    from .document import decode_document

    if not isinstance(data, (bytes, bytearray)):
        raise TypeError(f"expected bytes, got {type(data).__name__}")
    try:
        if registry is None:
            loads_strict(data)
        else:
            decode_document(data, registry, allowed=allowed, require_provenance=require_provenance,
                            require_canonical=require_canonical)
        return []
    except Exception as exc:  # any rejection, including internal failures
        rejection = exc

    try:
        events, positions, _ = _scan(data)
        extra = sorted((p for _, p in events), key=lambda p: (p.offset is None, p.offset or 0))
    except Exception:
        positions, extra = {}, []

    if isinstance(rejection, ExchangeError):
        kind, path, message = rejection.kind, rejection.location, rejection.message
        line, column = rejection.line, rejection.column
    else:
        kind, path = KIND_INTERNAL, "$"
        message = f"{type(rejection).__name__}: {rejection}"
        line = column = None
    offset = None
    token = getattr(rejection, "token", None)

    # Match the rejection to the ONE located occurrence it is, if that is unambiguous:
    # same kind, path and token, and the same line/column when the error already has
    # them. Only that occurrence leaves the additional rows; separate occurrences
    # that share kind, path and token (e.g. a key repeated three times) all stay.
    candidates = [p for p in extra
                  if p.kind == kind and p.path == path and p.token == token
                  and (line is None or (p.line, p.column) == (line, column))]
    match = candidates[0] if len(candidates) == 1 else None
    if match is not None:
        offset, line, column = match.offset, match.line, match.column
        others = [p for p in extra if p is not match]
    else:
        others = list(extra)  # ambiguous or not located: keep every row, guess nothing
        # Place schema/value errors at their value. A root-level ("$") error concerns
        # the whole document, so its position stays unknown rather than "line 1".
        if line is None and not candidates and path != "$" and path in positions:
            offset = positions[path]
            try:
                text = bytes(data).decode("utf-8")
                line = text.count("\n", 0, offset) + 1
                column = offset - (text.rfind("\n", 0, offset) + 1) + 1
            except Exception:
                line = column = offset = None

    if match is not None:
        shown = match.text
    elif isinstance(token, tuple):
        shown = str(token[1])[:40]
    else:
        shown = "" if token is None else str(token)[:40]
    try:
        first = Problem(kind, line, column, offset, path, shown, message,
                        role=ROLE_REJECTION, token=token)
    except Exception:
        first = Problem(KIND_INTERNAL, None, None, None, "$", "", "rejection could not be described",
                        role=ROLE_REJECTION)
    return [first] + others


def _cell(value):
    """Reduce spreadsheet-formula risk: a cell starting with = + - @, tab or CR
    gets an apostrophe prefix. This helps in common spreadsheet programs; it
    is not a guarantee for every application."""
    if value is None:
        return "unknown"
    text = safe_text(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


def problems_to_csv(problems):
    """UTF-8 CSV: header role,kind,line,column,path,text,message; one row per problem.

    Unknown positions are written "unknown". The CSV is an explanatory report;
    the exact JSON documents remain the authoritative exchange format.
    """
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(CSV_HEADER)
    for p in problems:
        writer.writerow([_cell(p.role), _cell(p.kind), _cell(p.line), _cell(p.column),
                         _cell(p.path), _cell(p.text), _cell(p.message)])
    return buf.getvalue().encode("utf-8")
