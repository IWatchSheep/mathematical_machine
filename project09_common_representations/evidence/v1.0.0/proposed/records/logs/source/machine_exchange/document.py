"""The document envelope: format and schema versions, payload, provenance.

Wire form (canonical bytes are what is written to files):

    {"type": "Document",
     "format": "machine-exchange", "format_version": "1.0.0",
     "schema": "<registry name>", "schema_version": "<X.Y.Z>",
     "payload": {<tagged object of that schema>},
     "provenance": {...}}                      # optional unless required

Because files hold the canonical bytes, the SHA-256 of an output file equals
its document fingerprint.
"""

from dataclasses import dataclass

from .codec import dumps_canonical, is_sha256_hex, loads_strict, sha256_hex
from .errors import (
    CATEGORIES,
    INPUT_ERROR,
    INTERNAL_ERROR,
    KIND_INTERNAL,
    KINDS,
    safe_text,
    ExchangeError,
    NonCanonicalDocument,
    ProvenanceError,
    SchemaError,
    SchemaVersionError,
)
from .schema import INTEGER, STRING, Field, ListOf, Obj, ObjectSchema, Registry, is_semver

FORMAT = "machine-exchange"
FORMAT_VERSION = "1.0.0"
SOURCE_ARTIFACT = "source"  # artifact_version when run from the package, not a frozen exe

# Exit codes shared by every component CLI (README §F.2.6 E-C).
EXIT_OK = 0
EXIT_INTERNAL = 1
EXIT_INPUT = 2

_DOC_KEYS = {"type", "format", "format_version", "schema", "schema_version", "payload"}

_PROVENANCE = Registry(
    "machine-exchange.provenance", FORMAT_VERSION,
    [
        ObjectSchema("Provenance", {"producer": Obj("Producer"),
                                    "inputs": ListOf(Obj("InputFile"))}),
        ObjectSchema("Producer", {"component": STRING, "interface_version": STRING,
                                  "artifact_version": STRING}),
        ObjectSchema("InputFile", {"name": STRING, "sha256": STRING}),
    ],
    _allow_reserved=True,
)

ERROR_REGISTRY = Registry(
    "machine-exchange.error", FORMAT_VERSION,
    [ObjectSchema("Error", {"category": STRING, "kind": STRING, "message": STRING,
                            "location": STRING, "line": Field(INTEGER, required=False),
                            "column": Field(INTEGER, required=False)})],
    _allow_reserved=True,
)


@dataclass(frozen=True)
class Document:
    schema: str
    schema_version: str
    payload: dict
    provenance: dict  # or None
    fingerprint: str  # SHA-256 of the canonical bytes


def make_provenance(component, interface_version, artifact_version, inputs=()):
    """Build a Provenance object. inputs: iterable of (name, sha256_hex)."""
    prov = {
        "type": "Provenance",
        "producer": {"type": "Producer", "component": component,
                     "interface_version": interface_version,
                     "artifact_version": artifact_version},
        "inputs": [{"type": "InputFile", "name": n, "sha256": h} for n, h in inputs],
    }
    _check_provenance(prov, "$")
    return prov


def _check_provenance(prov, location):
    wire = _PROVENANCE.to_wire(prov, {"Provenance"}, location)  # structure and kinds
    producer = wire["producer"]
    if not producer["component"]:
        raise ProvenanceError("producer component must not be empty", f"{location}.producer")
    if not is_semver(producer["interface_version"]):
        raise ProvenanceError("interface_version must be X.Y.Z", f"{location}.producer")
    av = producer["artifact_version"]
    if av != SOURCE_ARTIFACT and not is_semver(av):
        raise ProvenanceError("artifact_version must be X.Y.Z or 'source'", f"{location}.producer")
    names = set()
    for i, item in enumerate(wire["inputs"]):
        if not is_sha256_hex(item["sha256"]):
            raise ProvenanceError("sha256 must be 64 lowercase hex characters",
                                  f"{location}.inputs[{i}]")
        if not item["name"] or item["name"] in names:
            raise ProvenanceError("input names must be non-empty and unique",
                                  f"{location}.inputs[{i}]")
        names.add(item["name"])
    return wire


def encode_document(payload, registry, provenance=None, *, allowed=None):
    """Validate payload (and provenance) and return canonical document bytes."""
    if not isinstance(registry, Registry):
        raise TypeError("registry must be a Registry")
    doc = {
        "type": "Document",
        "format": FORMAT,
        "format_version": FORMAT_VERSION,
        "schema": registry.name,
        "schema_version": registry.version,
        "payload": registry.to_wire(payload, allowed, "$.payload"),
    }
    if provenance is not None:
        doc["provenance"] = _check_provenance(provenance, "$.provenance")
    return dumps_canonical(doc)


def decode_document(data, registry, *, allowed=None, require_provenance=False,
                    require_canonical=False):
    """Strictly parse and validate document bytes against registry.

    Raises an ExchangeError subclass on any problem. Format and schema
    name/version must match exactly. With require_canonical, the bytes must
    be exactly the canonical serialization.
    """
    if not isinstance(registry, Registry):
        raise TypeError("registry must be a Registry")
    obj = loads_strict(data)
    if not isinstance(obj, dict):
        raise SchemaError("document must be a JSON object")
    keys = set(obj)
    missing = sorted(_DOC_KEYS - keys)
    extra = sorted(keys - _DOC_KEYS - {"provenance"})
    if missing:
        raise SchemaError(f"document is missing {missing}")
    if extra:
        raise SchemaError(f"unknown document field(s) {extra}")
    if obj["type"] != "Document":
        raise SchemaError("top-level type must be 'Document'", "$.type")
    if obj["format"] != FORMAT:
        raise SchemaVersionError(f"format must be {FORMAT!r}", "$.format")
    if obj["format_version"] != FORMAT_VERSION:
        raise SchemaVersionError(
            f"format_version {obj['format_version']!r} is not supported (need {FORMAT_VERSION})",
            "$.format_version")
    if obj["schema"] != registry.name:
        raise SchemaVersionError(f"schema {obj['schema']!r} is not {registry.name!r}", "$.schema")
    if obj["schema_version"] != registry.version:
        raise SchemaVersionError(
            f"schema_version {obj['schema_version']!r} is not {registry.version!r}",
            "$.schema_version")
    payload = registry.from_wire(obj["payload"], allowed, "$.payload")
    provenance = None
    if "provenance" in obj:
        prov_wire = _PROVENANCE.from_wire(obj["provenance"], {"Provenance"}, "$.provenance")
        _check_provenance(prov_wire, "$.provenance")
        provenance = prov_wire
    elif require_provenance:
        raise ProvenanceError("provenance is required", "$")
    canonical = dumps_canonical(obj)
    if require_canonical and bytes(data) != canonical:
        raise NonCanonicalDocument("document bytes are not in canonical form")
    return Document(obj["schema"], obj["schema_version"], payload, provenance,
                    sha256_hex(canonical))


def encode_error(category, message, location="$", provenance=None, *, kind=KIND_INTERNAL,
                 line=None, column=None):
    """Canonical bytes of an error document (schema machine-exchange.error).

    Text is made safe (lone surrogates escaped), so any message can be written.
    line and column are included only when known.
    """
    if category not in CATEGORIES:
        raise ValueError(f"category must be one of {CATEGORIES}")
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {KINDS}")
    payload = {"type": "Error", "category": category, "kind": kind,
               "message": safe_text(message), "location": safe_text(location)}
    if line is not None:
        payload["line"] = line
    if column is not None:
        payload["column"] = column
    return encode_document(payload, ERROR_REGISTRY, provenance)


_FALLBACK_ERROR = (
    b'{"format":"machine-exchange","format_version":"1.0.0","payload":{"category":"InternalError",'
    b'"kind":"internal","location":"$","message":"the error could not be described","type":"Error"},'
    b'"schema":"machine-exchange.error","schema_version":"1.0.0","type":"Document"}'
)


def error_from_exception(exc, provenance=None):
    """Error document for an exception. ExchangeError keeps its category, kind,
    location and position; any other exception is reported as internal.
    Designed not to raise on ordinary failures: if describing the error
    fails, a fixed internal-error document is returned, so a rejection can
    still be reported. This cannot hold under hardware failure, resource
    exhaustion or operating-system termination."""
    try:
        if isinstance(exc, ExchangeError):
            return encode_error(exc.category, exc.message, exc.location, provenance,
                                kind=exc.kind, line=exc.line, column=exc.column)
        return encode_error(INTERNAL_ERROR, f"{type(exc).__name__}: {exc}", "$", provenance)
    except Exception:
        try:
            return encode_error(INTERNAL_ERROR, "the error could not be described", "$")
        except Exception:
            return _FALLBACK_ERROR


def exit_code_for(exc):
    """EXIT_INPUT for ExchangeError (input problems), EXIT_INTERNAL otherwise."""
    return EXIT_INPUT if isinstance(exc, ExchangeError) and exc.category != INTERNAL_ERROR else EXIT_INTERNAL


__all__ = [
    "FORMAT", "FORMAT_VERSION", "SOURCE_ARTIFACT", "EXIT_OK", "EXIT_INTERNAL", "EXIT_INPUT",
    "ERROR_REGISTRY", "Document", "make_provenance", "encode_document", "decode_document",
    "encode_error", "error_from_exception", "exit_code_for", "INPUT_ERROR",
]
