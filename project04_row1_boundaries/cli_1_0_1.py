"""PROJECT-04 artifact 1.0.1 CANDIDATE SOURCE (PROJECT-10 compatibility, approved 2026-12-03).

Not packaged, not released, not accepted. The accepted module is cli.py (artifact 1.0.0, interface 0.2.0), kept
byte-identical beside this one; its tests and its published executable stay the record of the
accepted release. The core is imported unchanged. What follows is the accepted docstring.

PROJECT-04: the command-line program (README §G.5.4, §G.4.3). Stage 2.

    python -m project04_row1_boundaries.cli_1_0_1 row1 --input <file> --output <file>

The plug-in container says what the documents contain and is approved at every start.
The frozen sorter reads, checks and sorts the request and the result.
The accepted stage-1 core does every calculation. Its source commit is
1999262228f8e5b5d1d67933774df838a7b4763e and core.py is SHA-256
05738407ab86570d3d279baaa6e1c2b6ab37b46f5c0a9e576183b2d272180392.

This module adds only what the rule language cannot express. The request has one phase-A
row and one phase-B row, both fitted in the one requested mode. The supplied lattice must be
that mode's M1 or an M4 refinement of it. Copied group spans must equal the spans of the
sounds. A required point off the lattice, a provenance conflict, and any other input error
are exit 2, with an error document and a problems CSV. Source identities are copied, not
rewritten to this request.
"""

import pathlib
import re
import sys

from machine_exchange import (EXIT_INPUT, EXIT_INTERNAL, EXIT_OK, INPUT_ERROR, KIND_SCHEMA, UNSUPPORTED_INPUT,
                              ExchangeError, Problem, ProvenanceError, SchemaError, encode_document, encode_error,
                              error_from_exception, exit_code_for, explain_rejection, make_provenance,
                              problems_to_csv, sha256_hex)
from machine_exchange.locate import ROLE_ADDITIONAL, ROLE_REJECTION
from machine_sorter import WriterContext, approve_rules, normalize, sort, tag_bytes
from machine_sorter.generator import check_payload
from machine_sorter.sorter import key_text
from project01_ordered_units.cli import Positions, Refused, Unsupported, _fail, _write
from project02_uniform_fitting import (FitMode, Interval, Lattice, RowData, Unconstrained, UnsupportedInput,
                                       fit, group_spans)

from . import core
from .adapter import m1_from_fits, refinement_index

COMPONENT = "P04"
# Version record (PROJECT-10 compatibility, approved 2026-12-03). Accepted 1.0.0: interface 0.2.0, rule set
# project04.io 0.2.0 (project04_rules.json, project04_reference.json, kept byte-identical), commit 77ddbce.
# This source is the artifact 1.0.1 candidate: interface and rule set 0.3.0 add the optional result field
# `lattice` (the Row 1 lattice, copied from the request). The core is unchanged. Not packaged.
ACCEPTED_INTERFACE_VERSION = "0.2.0"
INTERFACE_VERSION = "0.3.0"
CANDIDATE_ARTIFACT_VERSION = "1.0.1"
RULESET = "project04.io"
CONTAINER = pathlib.Path(__file__).resolve().parent / "container"
ACCEPTED_RULES_FILE, ACCEPTED_REFERENCE_FILE = "project04_rules.json", "project04_reference.json"
ACCEPTED_RULES_SHA256 = "31db4d91ae4b7eb40a94139b40265e700e30171c604cd2102df9b27a884207df"
ACCEPTED_REFERENCE_SHA256 = "a6b33f9a5a018f2f6315527efe28683feb83ad48bb862b816871e4757a86cd5f"
RULES_FILE, REFERENCE_FILE = "project04_rules_0.3.0.json", "project04_reference_0.3.0.json"
RULES_SHA256 = "9368e2e9292e3d107984064872e7eb7f3cc90ca14125a28c2618cb76ee6f8d03"
REFERENCE_SHA256 = "65d7d943426c4cb128a9fb593a3a816f5abb63b304d226b0d715122a0b01703b"
SOURCE_COMMIT = "1999262228f8e5b5d1d67933774df838a7b4763e"
CORE_SHA256 = "05738407ab86570d3d279baaa6e1c2b6ab37b46f5c0a9e576183b2d272180392"
MAX_DIGITS = 4000
_LIMIT = 10 ** MAX_DIGITS
_INDEX = re.compile(r"\[(\d+)\]$")
SELF_CHECK_RUN = "0" * 32
USAGE = "usage: python -m project04_row1_boundaries.cli_1_0_1 row1 --input <file> --output <file>"


class UsageError(Exception):
    pass


def approved_container(folder=CONTAINER):
    folder = pathlib.Path(folder)
    return approve_rules((folder / RULES_FILE).read_bytes(), (folder / REFERENCE_FILE).read_bytes(),
                         trusted_digest=RULES_SHA256, trusted_reference_digest=REFERENCE_SHA256)


def _input_error(message, location):
    return SchemaError(message, location)


def _e1(exc, location):
    text = str(exc)
    if "P04.E1" not in text:
        text = f"{text} (P04.E1)"
    raise _input_error(text, location) from None


def _original(at, field, *key):
    return int(_INDEX.search(at.row(field, *key)).group(1))


def _rows(payload, at):
    """RowData for every Row. Sound and group indices must be 0 ... k-1 (P04.E1)."""

    sounds = {}
    for sound in payload["sounds"]:
        sounds.setdefault(sound["row_id"], []).append(sound)
    out = {}
    for row in payload["rows"]:
        rid, where = row["row_id"], at.row("rows", row["row_id"])
        mine = sounds.get(rid, [])
        groups = {}
        for sound in mine:
            groups.setdefault(sound["group_index"], []).append(sound)
        _contiguous(sorted(groups), mine, "group_index", f"group indices of row {rid}", at)
        built = []
        for index in sorted(groups):
            members = sorted(groups[index], key=lambda sound: sound["sound_index"])
            _contiguous([sound["sound_index"] for sound in members], members, "sound_index",
                        f"sound indices of row {rid}, group {index}", at)
            built.append(tuple(Interval(sound["start"], sound["end"]) for sound in members))
        try:
            out[rid] = RowData(rid, tuple(built))
        except ValueError as exc:
            _e1(exc, where)
    return out


def _contiguous(indices, sounds, column, what, at):
    expected = list(range(len(indices)))
    if indices == expected:
        return
    missing = next(i for i, j in zip(expected, indices) if i != j)
    culprit = min((sound for sound in sounds if sound[column] > missing),
                  key=lambda sound: _original(at, "sounds", sound["row_id"], sound["group_index"],
                                              sound["sound_index"]))
    raise _input_error(
        f"{what} are not 0 ... k-1: {indices} misses {missing} (P04.E1)",
        at.row("sounds", culprit["row_id"], culprit["group_index"], culprit["sound_index"]) + f".{column}")


def _copied_groups(payload, rows, at):
    """The copied spans must be exactly the spans of the sounds. A disagreement is not overwritten."""

    expected = {(rid, span.group_index): (span.start, span.end)
                for rid, row in rows.items() for span in group_spans(row)}
    got = {(group["row_id"], group["group_index"]): (group["span_start"], group["span_end"])
           for group in payload["groups"]}
    for key in sorted(set(got) - set(expected)):
        raise _input_error(f"group {key[0]} {key[1]} is not a span of its sounds (P04.E1)",
                           at.row("groups", *key))
    for key in sorted(set(expected) - set(got)):
        raise _input_error(f"row {key[0]} group {key[1]} has no copied span (P04.E1)", at.row("rows", key[0]))
    for key, times in got.items():
        if times != expected[key]:
            raise _input_error(
                f"copied group span of {key[0]} group {key[1]} disagrees with its sounds (P04.E1)",
                at.row("groups", *key))


def _piece(row):
    values = {"piece_id": row["piece_id"], "span_start": row["span_start"], "span_end": row["span_end"]}
    for name in ("finish", "terminal_start", "terminal_end"):
        if name in row:
            values[name] = row[name]
    return core.Piece(**values)


def _alignment(item):
    row = {"type": "Alignment", "row_id": item.row_id, "kind": item.kind, "boundary_index": item.boundary_index,
           "t": item.t, "required": item.required, "status": item.status.value}
    if item.status is core.AlignmentStatus.ALIGNED:
        row["abs_index"] = item.abs_index
        row["piece_index"] = item.piece_index
    return row


def _terminal(item):
    row = {"type": "TerminalSpan", "terminal_id": "terminal", "status": item.status.value,
           "finish": item.finish, "finish_abs": item.finish_abs}
    if item.status is not core.TerminalStatus.ABSENT:
        row["terminal_start"] = item.terminal_start
        row["terminal_end"] = item.terminal_end
    if item.status in (core.TerminalStatus.VALID, core.TerminalStatus.INVALID_SPAN):
        row["start_abs"] = item.start_abs
        row["end_abs"] = item.end_abs
    if item.status is core.TerminalStatus.VALID:
        row["start_piece"] = item.start_piece
        row["end_piece"] = item.end_piece
        row["n1"] = item.n1
    else:
        row["reason"] = item.reason
    return row


def _part_value(part):
    for kind in ("text", "int", "rat"):
        if kind in part:
            return part[kind]
    return None


def _text(column, value):
    return {"type": "KeyPart", "column": column, "text": value}


def _int(column, value):
    return {"type": "KeyPart", "column": column, "int": value}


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


def _carry_sources(payload, result):
    """Copy each input row's original sources onto the result rows derived from it.

    The source document, table and key stay the upstream identity. They are not rewritten to
    this request. The same relationship is kept once. Origin and source_run must agree.
    An input row with no SourceRef adds none.
    """

    incoming = {}
    for ref in payload.get("sources", ()):
        incoming.setdefault((ref["derived_table"], _key_identity(ref["derived_key"])), []).append(ref)
    lattice = payload["lattice"][0]
    piece = payload["piece"][0]
    lat_ident = _key_identity([_text("lattice_id", lattice["lattice_id"])])
    piece_ident = _key_identity([_text("piece_id", piece["piece_id"])])
    bindings = []
    shared = [("Row1", [_text("row1_id", result["row1"][0]["row1_id"])])]
    # 1.0.1: the published Row 1 lattice keeps the request lattice's sources (I-03: P03 M1) and the piece's.
    shared.append(("Lattice", [_text("lattice_id", lattice["lattice_id"])]))
    shared.extend(("Column", [_int("piece_index", column["piece_index"])]) for column in result["columns"])
    for table, key in shared:
        bindings.append(("Lattice", lat_ident, table, key))
        bindings.append(("Piece", piece_ident, table, key))
    bindings.append(("Piece", piece_ident, "TerminalSpan",
                     [_text("terminal_id", result["terminal"][0]["terminal_id"])]))
    for row in payload["rows"]:
        rid = row["row_id"]
        derived = []
        for item in result["alignments"]:
            if item["row_id"] == rid:
                derived.append(("Alignment", [_text("row_id", rid), _text("kind", item["kind"]),
                                              _int("boundary_index", item["boundary_index"])]))
        for item in result["group_spans"]:
            if item["row_id"] == rid:
                derived.append(("GroupSpan", [_text("row_id", rid), _int("group_index", item["group_index"])]))
        origins = [("Row", _key_identity([_text("row_id", rid)]))]
        for sound in payload["sounds"]:
            if sound["row_id"] == rid:
                origins.append(("Sound", _key_identity([
                    _text("row_id", rid), _int("group_index", sound["group_index"]),
                    _int("sound_index", sound["sound_index"])])))
        for group in payload["groups"]:
            if group["row_id"] == rid:
                origins.append(("Group", _key_identity([
                    _text("row_id", rid), _int("group_index", group["group_index"])])))
        for src_table, src_ident in origins:
            for dest_table, dest_key in derived:
                bindings.append((src_table, src_ident, dest_table, dest_key))
    chosen, order = {}, []
    for src_table, src_ident, dest_table, dest_key in bindings:
        for ref in sorted(incoming.get((src_table, src_ident), ()), key=lambda item: item["ref_id"]):
            meta = (ref["origin"], ref.get("source_run"))
            identity = _relationship(ref, dest_table, dest_key)
            if identity not in chosen:
                chosen[identity] = (ref, dest_table, dest_key, meta)
                order.append(identity)
                continue
            if chosen[identity][3] != meta:
                raise ProvenanceError(_conflict_text(dest_table, dest_key, chosen[identity][3], meta),
                                      "$.payload.sources")
    if order:
        result["sources"] = [
            _forward(chosen[identity][0], chosen[identity][1], chosen[identity][2], f"s{index:04d}")
            for index, identity in enumerate(order, 1)
        ]


def row1_command(payload, at):
    """OP.ROW1 and OP.TERMINAL. One mode, then that mode's M1 or an M4 refinement."""

    mode = FitMode(payload["fit_mode"])
    phases = [row["phase"] for row in payload["rows"]]
    if sorted(phases) != ["A", "B"]:
        raise _input_error("Row 1 needs one phase-A row and one phase-B row (P04.E1)", "$.payload.rows")
    rows = _rows(payload, at)
    _copied_groups(payload, rows, at)
    by_phase = {row["phase"]: row["row_id"] for row in payload["rows"]}
    fitted = {}
    for rid, row in rows.items():
        found = fit(row, mode)
        if isinstance(found, Unconstrained):
            raise _input_error(f"{rid} is unconstrained in mode {mode.value} (P04.E1)", at.row("rows", rid))
        fitted[rid] = found
    lattice_row = payload["lattice"][0]
    try:
        supplied = Lattice(lattice_row["offset"], lattice_row["width"])
        m1 = m1_from_fits(fitted[by_phase["A"]], fitted[by_phase["B"]])
        refinement_index(supplied, m1)
    except ValueError as exc:
        _e1(exc, at.row("lattice", lattice_row["lattice_id"]))
    piece_row = payload["piece"][0]
    row1_id = f"{piece_row['piece_id']}.{mode.value}"
    if len(row1_id) > 64:
        raise _input_error(f"the generated identity {row1_id!r} is longer than 64 characters (P04.E1)",
                           at.row("piece", piece_row["piece_id"]) + ".piece_id")
    placed = tuple(core.PlacedRow(rows[by_phase[phase]], core.Phase(phase)) for phase in ("A", "B"))
    try:
        outcome = core.row1(supplied, mode, placed, _piece(piece_row))
    except ValueError as exc:
        _e1(exc, at.row("piece", piece_row["piece_id"]))
    if outcome.row1_id != row1_id:
        raise RuntimeError("the core identity does not match the command identity")
    result = {
        "type": "Row1Result",
        "row1": [{"type": "Row1", "row1_id": outcome.row1_id, "fit_mode": mode.value,
                  "start_abs": outcome.start_abs, "column_count": outcome.column_count}],
        "columns": [{"type": "Column", "piece_index": column.piece_index, "abs_index": column.abs_index,
                     "start": column.start, "end": column.end} for column in outcome.columns],
        "alignments": [_alignment(item) for item in outcome.alignments],
        "group_spans": [
            {"type": "GroupSpan", "row_id": span.row_id, "group_index": span.group_index, "phase": span.phase.value,
             "span_start": span.span_start, "span_end": span.span_end, "start_abs": span.start_abs,
             "end_abs": span.end_abs, "start_piece": span.start_piece, "end_piece": span.end_piece}
            for span in outcome.group_spans],
        "terminal": [_terminal(outcome.terminal)],
        # 1.0.1: a copy of the request's Row 1 lattice row. No value is computed here.
        "lattice": [dict(payload["lattice"][0])],
    }
    _carry_sources(payload, result)
    return result


COMMANDS = {"row1": ("Row1Request", row1_command)}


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
    if isinstance(value, tuple) and len(value) == 2 and all(isinstance(part, int) for part in value):
        return _too_large(value[0]) or _too_large(value[1])
    from fractions import Fraction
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
    result = normalize(schema, operation(checked.payload, Positions(schema, doc.payload)))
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


def _problems_for(data, approved, exc):
    code = exit_code_for(exc)
    problems = explain_rejection(data, approved.fresh().schemas[RULESET].registry) if code == EXIT_INPUT else []
    if code == EXIT_INPUT and not problems:
        problems = [Problem(exc.kind, exc.line, exc.column, None, exc.location, "", exc.message, role=ROLE_REJECTION)]
    return code, problems


def main(argv=None, *, artifact_version="source"):
    """Run one command. artifact_version is "source" for the package."""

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
        code, problems = _problems_for(data, approved, exc)
        return _fail(output_path, error_from_exception(exc, provenance), code,
                     problems_to_csv(problems) if problems else None)
    except UnsupportedInput as exc:
        problems = [Problem(KIND_SCHEMA, None, None, None, "$.payload", "", str(exc), role=ROLE_REJECTION)]
        return _fail(output_path, encode_error(UNSUPPORTED_INPUT, str(exc), "$.payload", provenance, kind=KIND_SCHEMA),
                     EXIT_INPUT, problems_to_csv(problems))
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
