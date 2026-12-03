"""PROJECT-03: the command-line program (README §G.5.3, §G.4.3). Stage 2.

    python -m project03_subdivisions_cycles.cli merge --input <file> --output <file>

The plug-in container says what the documents contain and is approved at every start.
The frozen sorter reads, checks and sorts the request and the result.
The accepted stage-1 core does every calculation. Its source commit is
d76b9d2e69b0552e2f33a80777ffe0d6aae7675b and core.py is SHA-256
2aa598d0a50d98f7e2a2f6ef61b0ff37590472e842b4499fced850a2412ddc1e.

This module adds only what the rule language cannot express: P03.E1 (the two scalar
names are the two distinct lattice rows) and the decision to omit the union when the
cycle is missing or the supplied start is not shared (R-4, R-5).
"""

import pathlib
import sys
from fractions import Fraction

from machine_exchange import (EXIT_INPUT, EXIT_INTERNAL, EXIT_OK, INPUT_ERROR, KIND_SCHEMA, UNSUPPORTED_INPUT,
                              ExchangeError, Problem, ProvenanceError, SchemaError, encode_document, encode_error,
                              error_from_exception, exit_code_for, explain_rejection, make_provenance,
                              problems_to_csv, sha256_hex)
from machine_exchange.locate import ROLE_ADDITIONAL, ROLE_REJECTION
from machine_sorter import WriterContext, approve_rules, normalize, sort, tag_bytes
from machine_sorter.generator import check_payload
from machine_sorter.sorter import key_text
from project01_ordered_units.cli import Refused, Unsupported, _fail, _write

from . import core

COMPONENT = "P03"
INTERFACE_VERSION = "0.2.0"
RULESET = "project03.io"
CONTAINER = pathlib.Path(__file__).resolve().parent / "container"
RULES_FILE, REFERENCE_FILE = "project03_rules.json", "project03_reference.json"
RULES_SHA256 = "42bd301b6f189b69d78e557169b47c06d747c12bf252b742c26763bc4a9cf18d"
REFERENCE_SHA256 = "bc6713492dcb7fff598fe1c85b4bf8a58005b47dd02e9cd38c9d7c5584a8c59a"
SOURCE_COMMIT = "d76b9d2e69b0552e2f33a80777ffe0d6aae7675b"
CORE_SHA256 = "2aa598d0a50d98f7e2a2f6ef61b0ff37590472e842b4499fced850a2412ddc1e"
MAX_DIGITS = 4000
_LIMIT = 10 ** MAX_DIGITS
SELF_CHECK_RUN = "0" * 32
USAGE = "usage: python -m project03_subdivisions_cycles.cli merge --input <file> --output <file>"


class UsageError(Exception):
    pass


def approved_container(folder=CONTAINER):
    folder = pathlib.Path(folder)
    return approve_rules((folder / RULES_FILE).read_bytes(), (folder / REFERENCE_FILE).read_bytes(),
                         trusted_digest=RULES_SHA256, trusted_reference_digest=REFERENCE_SHA256)


def _input_error(message, location):
    return SchemaError(message, location)


def _lattice(row):
    return core.Lattice(row["offset"], row["width"])


def _identity(item):
    row = {"type": "Identity", "identity": item.name, "applicable": item.applicable}
    if item.applicable:
        row["holds"] = item.holds
    return row


def _part_value(part):
    for kind in ("text", "int", "rat"):
        if kind in part:
            return part[kind]
    return None


def _text_key(column, value):
    return [{"type": "KeyPart", "column": column, "text": value}]


def _sources_of(payload):
    """lattice_id -> the request's SourceRef rows for that lattice, original sources unchanged."""

    found = {}
    for ref in payload.get("sources", ()):
        if ref.get("derived_table") != "Lattice":
            continue
        key = tuple(_part_value(part) for part in ref.get("derived_key", ()))
        if len(key) == 1:
            found.setdefault(key[0], []).append(ref)
    return found


def _derived_rows(side, result):
    """Result rows computed from one input lattice. The shared rows are included for each side."""

    rows = [
        ("M1", _text_key("lattice_id", "m1")),
        ("Period", _text_key("period_id", "period")),
        ("M2", _text_key("m2_id", "m2")),
        ("RowUnits", _text_key("lattice", side)),
    ]
    rows.extend(("Identity", _text_key("identity", item["identity"])) for item in result["identities"])
    if "union" in result:
        rows.append(("Union", _text_key("union_id", "union")))
    if "chains" in result:
        rows.append(("Chain", _text_key("chain_id", result["chains"][0]["chain_id"])))
    if "cycle_check" in result:
        rows.append(("CycleCheck", _text_key("check_id", "cycle")))
    return rows


def _key_identity(parts):
    identity = []
    for part in parts:
        kinds = [kind for kind in ("int", "rat", "text") if kind in part]
        if len(kinds) != 1:
            identity.append((part.get("column"), None, None))
            continue
        kind = kinds[0]
        value = part[kind]
        if kind == "rat":
            value = (value.numerator, value.denominator)
        identity.append((part.get("column"), kind, value))
    return tuple(identity)


def _relationship(ref, table, key):
    """The §G.1.4 uniqueness tuple. ref_id, origin and source_run are not part of it."""

    return (table, _key_identity(key), ref["role"], ref["source_document_sha256"],
            ref["source_table"], _key_identity(ref["source_key"]))


def _conflict_text(table, key, kept, challenger):
    fields = []
    if kept[0] != challenger[0]:
        fields.append(f"origin {kept[0]} and {challenger[0]}")
    if kept[1] != challenger[1]:
        fields.append(f"source_run {kept[1]} and {challenger[1]}")
    shown = ", ".join(f"{part.get('column')}={_part_value(part)}" for part in key)
    return f"the same source relationship reaches {table} ({shown}) with conflicting {'; '.join(fields)}"


def _carry_sources(payload, names, result):
    """Copy each input lattice's original sources onto the result rows derived from it (§G.1.4).

    The source document, table and key stay the upstream (or fixture) identity. They are not
    rewritten to this request. A lattice with no SourceRef is locally produced and adds none.
    Two input rows that name the same original source and role contribute one relationship to a
    shared result row. Origin and source_run must agree; a disagreement is reported, not dropped.
    """

    incoming = _sources_of(payload)
    chosen = {}
    order = []
    for side, lattice_id in (("a", names[0]), ("b", names[1])):
        for ref in sorted(incoming.get(lattice_id, ()), key=lambda item: item["ref_id"]):
            meta = (ref["origin"], ref.get("source_run"))
            for table, key in _derived_rows(side, result):
                identity = _relationship(ref, table, key)
                if identity not in chosen:
                    chosen[identity] = (ref, table, key, meta)
                    order.append(identity)
                    continue
                kept = chosen[identity][3]
                if kept != meta:
                    raise ProvenanceError(_conflict_text(table, key, kept, meta), "$.payload.sources")
    if order:
        result["sources"] = [
            _forward(chosen[identity][0], chosen[identity][1], chosen[identity][2], f"s{index:04d}")
            for index, identity in enumerate(order, 1)
        ]


def _forward(ref, table, key, ref_id):
    copied = {
        "type": "SourceRef",
        "ref_id": ref_id,
        "derived_table": table,
        "derived_key": key,
        "role": ref["role"],
        "origin": ref["origin"],
        "source_document_sha256": ref["source_document_sha256"],
        "source_table": ref["source_table"],
        "source_key": [dict(part) for part in ref["source_key"]],
    }
    if "source_run" in ref:
        copied["source_run"] = ref["source_run"]
    return copied


def merge_command(payload):
    """OP.M1, OP.PERIOD, OP.M2, OP.CYCLE and OP.UNION for the two named lattices."""

    names = payload["lattice_a"], payload["lattice_b"]
    rows = {row["lattice_id"]: row for row in payload["lattices"]}
    if names[0] == names[1] or set(names) != set(rows):
        raise _input_error("a merge needs exactly two distinct lattices (P03.E1)", "$.payload.lattice_a")
    start = payload["cycle_start"] if "cycle_start" in payload else None
    merged = core.merge(_lattice(rows[names[0]]), _lattice(rows[names[1]]), start)
    result = {
        "type": "MergeResult",
        "m1": [{"type": "M1", "lattice_id": "m1", "width": merged.m1.width, "offset": merged.m1.offset}],
        "period": [{"type": "Period", "period_id": "period", "lcm": merged.period.length}],
        "row_units": [
            {"type": "RowUnits", "lattice": "a", "units": merged.row_units.units_a},
            {"type": "RowUnits", "lattice": "b", "units": merged.row_units.units_b},
        ],
        "identities": [_identity(item) for item in merged.identities],
    }
    if isinstance(merged.m2, core.CommonCycle):
        result["m2"] = [{"type": "M2", "m2_id": "m2", "status": "exists", "base": merged.m2.base,
                         "period": merged.m2.period, "cycle_units": merged.m2.length_units}]
    else:
        result["m2"] = [{"type": "M2", "m2_id": "m2", "status": "no-common-cycle", "reason": merged.m2.reason}]
    if merged.union is not None:
        result["union"] = [{"type": "Union", "union_id": "union", "start": merged.union.start,
                            "chain_id": "union", "uniform": merged.union.uniform}]
        result["chains"] = [{"type": "Chain", "chain_id": "union", "n": merged.union.chain.n,
                             "cuts": list(merged.union.chain.cuts)}]
    if merged.cycle_check is not None:
        check = merged.cycle_check
        result["cycle_check"] = [{"type": "CycleCheck", "check_id": "cycle", "cycle_start": check.cycle_start,
                                  "on_a": check.on_a, "on_b": check.on_b, "status": check.status}]
    _carry_sources(payload, names, result)
    return result


COMMANDS = {"merge": ("MergeRequest", merge_command)}


def _column_suffix(column):
    if not column or column.startswith("["):
        return ""
    return f".{column}"


def _sort_problems(schema, payload, result):
    bundle = schema.bundles[payload["type"]]
    rows = []
    for i, rejection in enumerate(result.rejections):
        path = "$.payload"
        for field in bundle.fields.values():
            if field.kind == "table" and field.table == rejection.table and field.name in payload:
                spec = schema.tables[field.table]
                for j, row in enumerate(payload[field.name]):
                    if key_text(spec.key, tuple(row.get(k) for k in spec.key)) == rejection.key:
                        path = f"$.payload.{field.name}[{j}]" + _column_suffix(rejection.column)
                        break
        rows.append(Problem(KIND_SCHEMA, None, None, None, path,
                            f"{rejection.table} {rejection.key} {rejection.column}".strip(),
                            f"{rejection.check}: {rejection.reason}",
                            role=ROLE_REJECTION if i == 0 else ROLE_ADDITIONAL))
    return rows


def _too_large(value):
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return abs(value) >= _LIMIT
    if isinstance(value, Fraction):
        return _too_large(value.numerator) or _too_large(value.denominator)
    if isinstance(value, dict):
        return any(_too_large(item) for item in value.values())
    if isinstance(value, list):
        return any(_too_large(item) for item in value)
    return False


def compute(approved, command, data):
    request_bundle, operation = COMMANDS[command]
    schema = approved.fresh().schemas[RULESET]
    doc = schema.decode(data)
    if doc.payload["type"] != request_bundle:
        raise _input_error(f"command {command} needs a {request_bundle}, got {doc.payload['type']}", "$.payload.type")
    writer = WriterContext("fixture", approved.digest, fixture_document_sha256=sha256_hex(data), to_command=command)
    checked = sort(approved, tag_bytes(approved, RULESET, doc.payload), writer)
    if not checked.accepted:
        raise Refused(_sort_problems(schema, doc.payload, checked))
    result = normalize(schema, operation(checked.payload))
    if _too_large(result):
        raise Unsupported(f"the exact result has a number of more than {MAX_DIGITS} digits", "$.payload")
    return result


def self_check(approved, command, payload):
    schema = approved.fresh().schemas[RULESET]
    writer = WriterContext("invocation", approved.digest, component=COMPONENT, command=command, run_id=SELF_CHECK_RUN)
    result = sort(approved, tag_bytes(approved, RULESET, payload), writer)
    if not result.accepted or result.document != schema.encode(payload):
        raise RuntimeError(f"the computed result does not pass SORT ({len(result.rejections)} rejections)")


def _parse(argv):
    if len(argv) != 5 or argv[0] not in COMMANDS:
        raise UsageError(USAGE)
    options = {}
    for flag, value in (argv[1:3], argv[3:5]):
        if flag not in ("--input", "--output") or flag in options:
            raise UsageError(USAGE)
        options[flag] = value
    return argv[0], options["--input"], options["--output"]


def main(argv=None, *, artifact_version="source"):
    """Run one command. artifact_version is "source" for the package, 1.0.0 for a frozen executable."""
    argv = sys.argv[1:] if argv is None else list(argv)
    try:
        command, input_path, output_path = _parse(argv)
    except UsageError as exc:
        print(exc, file=sys.stderr)
        return EXIT_INPUT
    try:
        data = pathlib.Path(input_path).read_bytes()
    except OSError as exc:
        return _fail(output_path, encode_error(INPUT_ERROR, f"cannot read the input file: {exc.strerror}", "$",
                                               kind=KIND_SCHEMA), EXIT_INPUT, None)
    try:
        provenance = make_provenance(COMPONENT, INTERFACE_VERSION, artifact_version, [("input", sha256_hex(data))])
        approved = approved_container()
    except Exception as exc:
        return _fail(output_path, encode_error("InternalError", f"{type(exc).__name__}: {exc}", "$"), EXIT_INTERNAL, None)
    try:
        payload = compute(approved, command, data)
    except Refused as exc:
        first = exc.problems[0]
        return _fail(output_path, encode_error(INPUT_ERROR, first.message, first.path, provenance, kind=KIND_SCHEMA),
                     EXIT_INPUT, problems_to_csv(exc.problems))
    except Unsupported as exc:
        problems = [Problem(KIND_SCHEMA, None, None, None, exc.location, "", exc.message, role=ROLE_REJECTION)]
        return _fail(output_path, encode_error(UNSUPPORTED_INPUT, exc.message, exc.location, provenance,
                                               kind=KIND_SCHEMA), EXIT_INPUT, problems_to_csv(problems))
    except ExchangeError as exc:
        code = exit_code_for(exc)
        problems = explain_rejection(data, approved.fresh().schemas[RULESET].registry) if code == EXIT_INPUT else []
        if code == EXIT_INPUT and not problems:
            problems = [Problem(exc.kind, exc.line, exc.column, None, exc.location, "", exc.message,
                                role=ROLE_REJECTION)]
        return _fail(output_path, error_from_exception(exc, provenance), code,
                     problems_to_csv(problems) if problems else None)
    except core.UnsupportedInput as exc:
        return _fail(output_path, encode_error(UNSUPPORTED_INPUT, str(exc), "$.payload", provenance, kind=KIND_SCHEMA),
                     EXIT_INPUT, None)
    except Exception as exc:
        return _fail(output_path, error_from_exception(exc, provenance), EXIT_INTERNAL, None)
    try:
        self_check(approved, command, payload)
        schema = approved.fresh().schemas[RULESET]
        check_payload(schema, payload)
        _write(output_path, encode_document(payload, schema.registry, provenance, allowed=set(schema.bundles)))
    except Exception as exc:
        return _fail(output_path, error_from_exception(exc, provenance), EXIT_INTERNAL, None)
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
