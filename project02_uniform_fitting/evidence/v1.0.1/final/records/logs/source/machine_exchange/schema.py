"""Versioned schemas of tagged objects.

A component registers the object types it exchanges (for example PROJECT-02
would register "Lattice"). machine_exchange itself knows no domain types.

Wire form   : {"type": "<Name>", "<field>": <value>, ...}
Python form : the same dict, with rational fields as fractions.Fraction.
Every field has one kind. JSON null is never accepted. Unknown fields,
missing required fields and wrong kinds are refused.
"""

import re
from dataclasses import dataclass

from .codec import format_rational, parse_rational
from .errors import SchemaError, UnsupportedNumber

_SEMVER = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
_TYPE_NAME = re.compile(r"[A-Z][A-Za-z0-9]*")
_FIELD_NAME = re.compile(r"[a-z][a-z0-9_]*")
_SCHEMA_NAME = re.compile(r"[a-z][a-z0-9_.-]*")

# Types defined by machine_exchange itself; component schemas may not reuse them.
RESERVED_TYPES = frozenset({"Document", "Provenance", "Producer", "InputFile", "Error"})


def is_semver(text):
    return isinstance(text, str) and _SEMVER.fullmatch(text) is not None


# ------------------------------------------------------------ field kinds


class Kind:
    """Base for field kinds. Subclasses convert wire <-> Python with checks."""

    def from_wire(self, value, registry, location):  # pragma: no cover
        raise NotImplementedError

    def to_wire(self, value, registry, location):  # pragma: no cover
        raise NotImplementedError


def _kind_error(expected, value, location):
    if isinstance(value, float):
        return UnsupportedNumber(f"expected {expected}, got a float", location)
    if value is None:
        return SchemaError(f"expected {expected}, got null", location)
    return SchemaError(f"expected {expected}, got {type(value).__name__}", location)


class _Integer(Kind):
    def from_wire(self, value, registry, location):
        if isinstance(value, bool) or not isinstance(value, int):
            raise _kind_error("integer", value, location)
        return value

    to_wire = from_wire  # same rule both ways: an int, never a bool or Fraction


class _Rational(Kind):
    def from_wire(self, value, registry, location):
        return parse_rational(value, location)

    def to_wire(self, value, registry, location):
        return format_rational(value, location)


class _String(Kind):
    def from_wire(self, value, registry, location):
        if not isinstance(value, str):
            raise _kind_error("string", value, location)
        return value

    to_wire = from_wire


class _Boolean(Kind):
    def from_wire(self, value, registry, location):
        if not isinstance(value, bool):
            raise _kind_error("boolean", value, location)
        return value

    to_wire = from_wire


INTEGER = _Integer()
RATIONAL = _Rational()
STRING = _String()
BOOLEAN = _Boolean()


class ListOf(Kind):
    """A JSON array whose elements all have one kind. Python: list (tuple accepted on encode)."""

    def __init__(self, item):
        if not isinstance(item, Kind):
            raise TypeError("ListOf needs a Kind")
        self.item = item

    def from_wire(self, value, registry, location):
        if not isinstance(value, list):
            raise _kind_error("array", value, location)
        return [self.item.from_wire(v, registry, f"{location}[{i}]") for i, v in enumerate(value)]

    def to_wire(self, value, registry, location):
        if not isinstance(value, (list, tuple)):
            raise _kind_error("list or tuple", value, location)
        return [self.item.to_wire(v, registry, f"{location}[{i}]") for i, v in enumerate(value)]


class Obj(Kind):
    """A nested tagged object of one of the named types (all types if none named)."""

    def __init__(self, *type_names):
        self.type_names = frozenset(type_names) or None

    def from_wire(self, value, registry, location):
        return registry._convert(value, self.type_names, location, to_wire=False)

    def to_wire(self, value, registry, location):
        return registry._convert(value, self.type_names, location, to_wire=True)


@dataclass(frozen=True)
class Field:
    kind: Kind
    required: bool = True


@dataclass(frozen=True)
class ObjectSchema:
    type_name: str
    fields: dict

    def __post_init__(self):
        if not isinstance(self.type_name, str) or not _TYPE_NAME.fullmatch(self.type_name):
            raise ValueError(f"invalid type name {self.type_name!r}")
        normalized = {}
        for name, spec in dict(self.fields).items():
            if not isinstance(name, str) or not _FIELD_NAME.fullmatch(name) or name == "type":
                raise ValueError(f"invalid field name {name!r} in {self.type_name}")
            if isinstance(spec, Kind):
                spec = Field(spec)
            if not isinstance(spec, Field):
                raise ValueError(f"field {name!r} needs a Kind or Field")
            normalized[name] = spec
        object.__setattr__(self, "fields", normalized)  # caller's dict is not modified


class Registry:
    """A named, versioned set of object schemas."""

    def __init__(self, name, version, schemas, *, _allow_reserved=False):
        if not isinstance(name, str) or not _SCHEMA_NAME.fullmatch(name):
            raise ValueError(f"invalid schema name {name!r}")
        if not is_semver(version):
            raise ValueError(f"schema version must be X.Y.Z, got {version!r}")
        self.name = name
        self.version = version
        self._schemas = {}
        for schema in schemas:
            if not isinstance(schema, ObjectSchema):
                raise ValueError("schemas must be ObjectSchema instances")
            if schema.type_name in RESERVED_TYPES and not _allow_reserved:
                raise ValueError(f"type name {schema.type_name!r} is reserved")
            if schema.type_name in self._schemas:
                raise ValueError(f"duplicate type {schema.type_name!r}")
            self._schemas[schema.type_name] = schema

    @property
    def type_names(self):
        return frozenset(self._schemas)

    def from_wire(self, value, allowed=None, location="$"):
        """Validate a wire object and return its Python form."""
        return self._convert(value, frozenset(allowed) if allowed else None, location, to_wire=False)

    def to_wire(self, value, allowed=None, location="$"):
        """Validate a Python object and return its wire form."""
        return self._convert(value, frozenset(allowed) if allowed else None, location, to_wire=True)

    def _convert(self, value, allowed, location, *, to_wire):
        if not isinstance(value, dict):
            raise _kind_error("tagged object", value, location)
        type_name = value.get("type")
        if not isinstance(type_name, str):
            raise SchemaError("object has no string 'type' field", location)
        schema = self._schemas.get(type_name)
        if schema is None:
            raise SchemaError(f"unknown type {type_name!r} in schema {self.name} {self.version}", location)
        if allowed is not None and type_name not in allowed:
            raise SchemaError(f"type {type_name!r} not allowed here (expected one of {sorted(allowed)})", location)
        unknown = sorted(set(value) - set(schema.fields) - {"type"})
        if unknown:
            raise SchemaError(f"unknown field(s) {unknown} in {type_name}", location)
        out = {"type": type_name}
        for name, spec in schema.fields.items():
            loc = f"{location}.{name}"
            if name not in value:
                if spec.required:
                    raise SchemaError(f"missing required field {name!r} in {type_name}", location)
                continue
            if to_wire:
                out[name] = spec.kind.to_wire(value[name], self, loc)
            else:
                out[name] = spec.kind.from_wire(value[name], self, loc)
        return out


__all__ = [
    "BOOLEAN", "INTEGER", "RATIONAL", "STRING", "ListOf", "Obj", "Field",
    "ObjectSchema", "Registry", "RESERVED_TYPES", "is_semver",
]
