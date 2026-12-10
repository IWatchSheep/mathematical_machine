"""Structured errors for machine_exchange.

Every error carries:
  category  InputError / UnsupportedInput / InternalError (error documents, exit codes)
  kind      what went wrong, for problem reports (see KINDS)
  message   human-readable text
  location  a JSON path such as "$.payload.cuts[2]"
  line, column  1-based position in the decoded input, or None when unknown

Text taken from the input (keys, tokens) is made safe here, once: lone
surrogates are replaced by their escaped spelling (U+D800 -> "\\ud800"), so an
error can always be written as UTF-8 JSON or CSV. All errors are ValueError.
"""

import json
import re

INPUT_ERROR = "InputError"
UNSUPPORTED_INPUT = "UnsupportedInput"
INTERNAL_ERROR = "InternalError"
CATEGORIES = (INPUT_ERROR, UNSUPPORTED_INPUT, INTERNAL_ERROR)

# Problem kinds, shared with the problem report (locate.py).
KIND_ENCODING = "encoding"
KIND_SYNTAX = "syntax"
KIND_LONE_SURROGATE = "lone-surrogate"
KIND_FLOAT = "float"
KIND_CONSTANT = "nan-or-infinity"
KIND_MINUS_ZERO = "minus-zero"
KIND_NUMBER_TOO_LARGE = "number-too-large"
KIND_DUPLICATE_KEY = "duplicate-key"
KIND_RATIONAL = "rational"
KIND_SCHEMA = "schema"
KIND_VERSION = "version"
KIND_PROVENANCE = "provenance"
KIND_NONCANONICAL_DOCUMENT = "non-canonical-document"
KIND_INTERNAL = "internal"
KINDS = (KIND_ENCODING, KIND_SYNTAX, KIND_LONE_SURROGATE, KIND_FLOAT, KIND_CONSTANT,
         KIND_MINUS_ZERO, KIND_NUMBER_TOO_LARGE, KIND_DUPLICATE_KEY, KIND_RATIONAL,
         KIND_SCHEMA, KIND_VERSION, KIND_PROVENANCE, KIND_NONCANONICAL_DOCUMENT,
         KIND_INTERNAL)

_IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")

__all__ = [
    "INPUT_ERROR", "UNSUPPORTED_INPUT", "INTERNAL_ERROR", "CATEGORIES", "KINDS",
    "KIND_ENCODING", "KIND_SYNTAX", "KIND_LONE_SURROGATE", "KIND_FLOAT", "KIND_CONSTANT",
    "KIND_MINUS_ZERO", "KIND_NUMBER_TOO_LARGE", "KIND_DUPLICATE_KEY", "KIND_RATIONAL",
    "KIND_SCHEMA", "KIND_VERSION", "KIND_PROVENANCE", "KIND_NONCANONICAL_DOCUMENT",
    "KIND_INTERNAL", "safe_text", "child_path",
    "ExchangeError", "MalformedJSON", "DuplicateKey", "UnsupportedNumber", "NonCanonicalNumber",
    "InvalidFraction", "NonCanonicalFraction", "SchemaError", "SchemaVersionError",
    "ProvenanceError", "NonCanonicalDocument",
]


def safe_text(value):
    """str(value) with every lone surrogate replaced by its escape, e.g. '\\ud800'."""
    text = str(value)
    if not any(0xD800 <= ord(ch) <= 0xDFFF for ch in text):
        return text
    return "".join(f"\\u{ord(ch):04x}" if 0xD800 <= ord(ch) <= 0xDFFF else ch for ch in text)


def child_path(base, key):
    """JSON path of an object member: $.a for identifier keys, else $["a b"]."""
    if _IDENT.fullmatch(key):
        return f"{base}.{key}"
    # Quote as JSON first, then escape only lone surrogates: "\ud800" (one backslash).
    return f"{base}[{safe_text(json.dumps(key, ensure_ascii=False))}]"


class ExchangeError(ValueError):
    """Base class. category is INPUT_ERROR unless a subclass says otherwise."""

    category = INPUT_ERROR
    kind = KIND_SCHEMA

    def __init__(self, message, location="$", *, kind=None, line=None, column=None):
        self.message = safe_text(message)
        self.location = safe_text(location)
        if kind is not None:
            self.kind = kind
        self.line = line
        self.column = column
        super().__init__(f"{self.location}: {self.message}")


class MalformedJSON(ExchangeError):
    """Not valid strict JSON: bad UTF-8, BOM, syntax, lone surrogate, too deep."""

    kind = KIND_SYNTAX


class DuplicateKey(ExchangeError):
    """The same key appears twice in one JSON object."""

    kind = KIND_DUPLICATE_KEY


class UnsupportedNumber(ExchangeError):
    """A float, NaN or Infinity: it may stand for an inexact value."""

    category = UNSUPPORTED_INPUT
    kind = KIND_FLOAT


class NonCanonicalNumber(ExchangeError):
    """An exact number not written in its single canonical form (e.g. -0)."""

    kind = KIND_MINUS_ZERO


class InvalidFraction(ExchangeError):
    """A rational string that is not a fraction at all (or has denominator 0)."""

    kind = KIND_RATIONAL


class NonCanonicalFraction(InvalidFraction):
    """A valid fraction not in lowest terms / canonical form (e.g. 6/4, 3/1)."""


class SchemaError(ExchangeError):
    """Unknown type, unknown or missing field, or wrong field type."""

    kind = KIND_SCHEMA


class SchemaVersionError(SchemaError):
    """Format or schema name/version does not match exactly."""

    kind = KIND_VERSION


class ProvenanceError(SchemaError):
    """Provenance missing where required, or malformed."""

    kind = KIND_PROVENANCE


class NonCanonicalDocument(ExchangeError):
    """Valid document whose bytes are not its canonical serialization."""

    kind = KIND_NONCANONICAL_DOCUMENT
