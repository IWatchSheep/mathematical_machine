"""Strict JSON reading, exact rational strings, canonical bytes and SHA-256.

No domain mathematics. Python standard library only.
"""

import hashlib
import json
import re
from fractions import Fraction
from math import gcd

from .errors import (
    KIND_CONSTANT,
    KIND_DUPLICATE_KEY,
    KIND_ENCODING,
    KIND_FLOAT,
    KIND_LONE_SURROGATE,
    KIND_MINUS_ZERO,
    KIND_NUMBER_TOO_LARGE,
    DuplicateKey,
    InvalidFraction,
    MalformedJSON,
    NonCanonicalFraction,
    NonCanonicalNumber,
    SchemaError,
    UnsupportedNumber,
    child_path,
    safe_text,
)

# Accepted rational syntax (ASCII only):  -?(0|[1-9][0-9]*)(/[1-9][0-9]*)?
# Canonical additionally means: lowest terms, denominator > 1 if written,
# no "-0", and zero written only as "0".
_FRACTION = re.compile(r"-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?")
_ZERO_DENOMINATOR = re.compile(r"-?[0-9]+/0+")
_SHA256_HEX = re.compile(r"[0-9a-f]{64}")


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def parse_rational(text, location="$"):
    """Return the Fraction written canonically in text, otherwise raise.

    "3/2" -> Fraction(3, 2); "-5/4"; "0"; "7".
    Rejected: "6/4", "3/1", "0/5", "-0" (NonCanonicalFraction);
    "3/0" (InvalidFraction, zero denominator); "+3", " 3", "1.5", "3/-2",
    "03", "", non-ASCII digits (InvalidFraction); non-strings (SchemaError).
    """
    if not isinstance(text, str):
        raise SchemaError(f"rational must be a string, got {type(text).__name__}", location)
    if _ZERO_DENOMINATOR.fullmatch(text):
        raise InvalidFraction(f"zero denominator in {text!r}", location)
    if not _FRACTION.fullmatch(text):
        raise InvalidFraction(f"not a fraction: {text!r}", location)
    num_text, _, den_text = text.partition("/")
    try:
        num = int(num_text)
        den = int(den_text) if den_text else 1
    except ValueError:  # Python's integer digit limit
        raise InvalidFraction("fraction has too many digits", location) from None
    if num_text == "-0":
        raise NonCanonicalFraction("'-0' is not canonical; write '0'", location)
    if den_text:
        if den == 1:
            raise NonCanonicalFraction(f"{text!r}: write integers without '/1'", location)
        if num == 0:
            raise NonCanonicalFraction(f"{text!r}: zero is written '0'", location)
        if gcd(num, den) != 1:
            raise NonCanonicalFraction(f"{text!r} is not in lowest terms", location)
    return Fraction(num, den)


def format_rational(value, location="$"):
    """Canonical string for an int or Fraction. Floats are refused."""
    if isinstance(value, bool):
        raise SchemaError("bool is not a rational", location)
    if isinstance(value, float):
        raise UnsupportedNumber("float is not exact; use int or Fraction", location)
    if _is_int(value):
        value = Fraction(value)
    if not isinstance(value, Fraction):
        raise SchemaError(f"rational must be int or Fraction, got {type(value).__name__}", location)
    n, d = value.numerator, value.denominator
    return str(n) if d == 1 else f"{n}/{d}"


# ------------------------------------------------------------ strict JSON


def _raise(exc_type, message, kind, token):
    exc = exc_type(message, kind=kind)
    exc.token = token  # identity of the occurrence, used to confirm the located position
    raise exc


def _reject_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            _raise(DuplicateKey, f"duplicate key {safe_text(repr(key))}", KIND_DUPLICATE_KEY, key)
        result[key] = value
    return result


def _reject_float(text):
    _raise(UnsupportedNumber, f"floating-point number {text!r} is not allowed", KIND_FLOAT, text)


def _reject_constant(text):
    _raise(UnsupportedNumber, f"{text} is not allowed", KIND_CONSTANT, text)


def _parse_int(text):
    if text == "-0":
        _raise(NonCanonicalNumber, "'-0' is not canonical; write 0", KIND_MINUS_ZERO, text)
    try:
        return int(text)
    except ValueError:  # Python's integer digit limit
        pass
    _raise(MalformedJSON, "integer has too many digits", KIND_NUMBER_TOO_LARGE, text)


def _has_surrogate(text):
    return any(0xD800 <= ord(ch) <= 0xDFFF for ch in text)


def _check_strings(value, location="$"):
    """Reject lone surrogates (they cannot be encoded as UTF-8)."""
    if isinstance(value, str):
        if _has_surrogate(value):
            exc = MalformedJSON("string contains a lone surrogate", location, kind=KIND_LONE_SURROGATE)
            exc.token = ("value", value)
            raise exc
    elif isinstance(value, dict):
        for key, item in value.items():
            member = child_path(location, key)
            if _has_surrogate(key):
                exc = MalformedJSON("key contains a lone surrogate", member, kind=KIND_LONE_SURROGATE)
                exc.token = ("key", key)
                raise exc
            _check_strings(item, member)
    elif isinstance(value, list):
        for i, item in enumerate(value):
            _check_strings(item, f"{location}[{i}]")


def _located(exc, data):
    """The same error, placed at the occurrence the parser actually stopped at.

    Python's json parser gives its hooks no position, so the locator replays
    the parser's order of events (numbers when read, duplicate keys when
    their object closes) to find that occurrence. The result is used only if
    its kind and its token or key match the original error; otherwise the
    original error is kept unchanged, so a position is never invented.
    """
    from . import locate  # local import: locate is only needed on failure

    try:
        found = locate.parser_first(data)
    except Exception:  # the locator must never hide the original error
        return exc
    token = getattr(exc, "token", None)
    if found is None or found.kind != exc.kind or found.token != token:
        return exc
    located = type(exc)(f"{exc.message} (line {found.line}, column {found.column})", found.path,
                        kind=exc.kind, line=found.line, column=found.column)
    located.token = token
    return located


def loads_strict(data):
    """Parse UTF-8 JSON bytes strictly. Returns dict/list/str/int/bool/None.

    Rejects: non-bytes input (TypeError), invalid UTF-8, a byte order mark,
    syntax errors and trailing data, duplicate keys, floats, NaN, Infinity,
    "-0", integers beyond Python's digit limit, lone surrogates, excessive
    nesting. Errors carry kind, JSON path and, where known, line and column.
    """
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError(f"expected bytes, got {type(data).__name__}")
    try:
        text = bytes(data).decode("utf-8")
    except UnicodeDecodeError as exc:
        raise MalformedJSON(f"invalid UTF-8 at byte {exc.start}", kind=KIND_ENCODING) from None
    if text.startswith("\ufeff"):
        raise MalformedJSON("byte order mark is not allowed", kind=KIND_ENCODING, line=1, column=1)
    try:
        obj = json.loads(
            text,
            object_pairs_hook=_reject_duplicates,
            parse_float=_reject_float,
            parse_constant=_reject_constant,
            parse_int=_parse_int,
        )
    except (DuplicateKey, UnsupportedNumber, NonCanonicalNumber) as exc:
        raise _located(exc, data) from None
    except MalformedJSON as exc:
        if exc.kind == KIND_NUMBER_TOO_LARGE:
            raise _located(exc, data) from None
        raise
    except RecursionError:
        raise MalformedJSON("nesting is too deep") from None
    except json.JSONDecodeError as exc:
        raise MalformedJSON(f"invalid JSON: {exc.msg} (line {exc.lineno}, column {exc.colno})",
                            line=exc.lineno, column=exc.colno) from None
    _check_strings(obj)
    return obj


# ------------------------------------------------------------ canonical form


def _check_wire(value, location="$"):
    """Only dict (str keys) / list / str / int / bool may be serialized."""
    if isinstance(value, bool) or _is_int(value):
        return
    if isinstance(value, float):
        raise UnsupportedNumber("float cannot be serialized", location)
    if isinstance(value, str):
        _check_strings(value, location)
        return
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise SchemaError(f"object key must be a string, got {type(key).__name__}", location)
            _check_strings(key, location)
            _check_wire(item, child_path(location, key))
        return
    if isinstance(value, list):
        for i, item in enumerate(value):
            _check_wire(item, f"{location}[{i}]")
        return
    raise SchemaError(f"cannot serialize {type(value).__name__}", location)


def dumps_canonical(value):
    """Canonical UTF-8 bytes: sorted keys (by code point), no insignificant
    whitespace, non-ASCII characters written directly, no trailing newline.

    String escaping is that of Python's json module: '"', '\\' and control
    characters below U+0020 are escaped (\\n \\r \\t \\b \\f, otherwise
    \\u00xx with lowercase hex); nothing else is escaped.
    """
    _check_wire(value)
    text = json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False)
    return text.encode("utf-8")


def sha256_hex(data):
    """Lowercase hexadecimal SHA-256 of bytes."""
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError(f"expected bytes, got {type(data).__name__}")
    return hashlib.sha256(bytes(data)).hexdigest()


def is_sha256_hex(text):
    return isinstance(text, str) and _SHA256_HEX.fullmatch(text) is not None
