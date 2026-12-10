"""The fixed tagged-document schema ``machine-sorter.tagged`` 1.0.0 (README §G.4.4.3).

A tagged document is the input of SORT and the output of TAG. It is hand-written
and fixed, like the bootstrap schema, because it is the same for every rule set.

- ``TaggedDocument``: ruleset_id, ruleset_version, ruleset_sha256, bundle, records, sources.
- ``TaggedRecord``: record_id, kind (cell, row, scalar, empty-table), tag, key (KeyPart rows),
  exactly one value field for cells and scalars, unit, source_refs.
- A list value is written ``list``: a list of ``Value`` rows, each with exactly one of
  int, rat, text, bool (finding F-12, accepted).
- A KEY value is written ``key_value``: a list of KeyPart rows. It is a different column
  from ``key``, which addresses the record's own row (finding L-3: a value must never
  take the place of its destination's address).
- ``KeyPart`` and ``SourceRef`` as in §G.1.4.
"""

from machine_exchange import (BOOLEAN, INTEGER, RATIONAL, STRING, Field, ListOf, Obj, ObjectSchema, Registry,
                              decode_document, encode_document)

SCHEMA_NAME = "machine-sorter.tagged"
SCHEMA_VERSION = "1.0.0"
RECORD_KINDS = ("cell", "row", "scalar", "empty-table")
VALUE_FIELDS = ("int", "rat", "text", "bool", "list", "key_value")


def _opt(kind):
    return Field(kind, required=False)


REGISTRY = Registry(SCHEMA_NAME, SCHEMA_VERSION, [
    ObjectSchema("KeyPart", {"column": STRING, "int": _opt(INTEGER), "rat": _opt(RATIONAL), "text": _opt(STRING)}),
    ObjectSchema("Value", {"int": _opt(INTEGER), "rat": _opt(RATIONAL), "text": _opt(STRING),
                           "bool": _opt(BOOLEAN)}),
    ObjectSchema("SourceRef", {
        "ref_id": STRING, "derived_table": STRING, "derived_key": ListOf(Obj("KeyPart")), "role": STRING,
        "origin": STRING, "source_document_sha256": STRING, "source_run": _opt(STRING),
        "source_table": STRING, "source_key": ListOf(Obj("KeyPart"))}),
    ObjectSchema("TaggedRecord", {
        "record_id": STRING, "kind": STRING, "tag": STRING, "key": _opt(ListOf(Obj("KeyPart"))),
        "int": _opt(INTEGER), "rat": _opt(RATIONAL), "text": _opt(STRING), "bool": _opt(BOOLEAN),
        "list": _opt(ListOf(Obj("Value"))), "key_value": _opt(ListOf(Obj("KeyPart"))), "unit": _opt(STRING),
        "source_refs": _opt(ListOf(STRING))}),
    ObjectSchema("TaggedDocument", {
        "ruleset_id": STRING, "ruleset_version": STRING, "ruleset_sha256": STRING, "bundle": STRING,
        "records": ListOf(Obj("TaggedRecord")), "sources": ListOf(Obj("SourceRef"))}),
])


def read_tagged(data):
    """INFRA-01 strict decoding of a tagged document (SORT step 2)."""
    return decode_document(data, REGISTRY, allowed={"TaggedDocument"})


def encode_tagged(payload):
    return encode_document(payload, REGISTRY, allowed={"TaggedDocument"})
