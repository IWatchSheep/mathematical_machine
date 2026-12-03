"""PROJECT-05: the command-line program (README §G.5.5, §G.4.3). Stage 2.

    python -m project05_trajectories.cli <trajectory|refine|census> --input <file> --output <file>

The plug-in container says what the documents contain and is approved at every start.
The frozen sorter reads, checks and sorts the request and the result.
The accepted stage-1 core does every calculation. Its source commit is
219db56f704c3e545bf452923a1869a50ad6c4e6 and core.py is SHA-256
e3b1006e9f8a1a6666992b64d1d59a605af4beffdf634f0e5e5ec451454bb2d7.

A composition that does not sum to n1, an empty composition, a part below 1, and a
factor below 1 are input errors. A SourceRef on a request curve, including role
terminal_span, is copied onto the rows derived from that curve. The source identity
is not rewritten. The copy uses PROJECT-04's accepted consolidation functions.
Census of n above 20 is an engineering size limit, reported as unsupported input.
"""

import pathlib
import re
import sys
from dataclasses import replace

from machine_exchange import (EXIT_INPUT, EXIT_INTERNAL, EXIT_OK, INPUT_ERROR, KIND_SCHEMA, UNSUPPORTED_INPUT,
                              ExchangeError, Problem, ProvenanceError, SchemaError, encode_document, encode_error,
                              error_from_exception, exit_code_for, explain_rejection, make_provenance,
                              problems_to_csv, sha256_hex)
from machine_exchange.locate import ROLE_ADDITIONAL, ROLE_REJECTION
from machine_sorter import WriterContext, approve_rules, normalize, sort, tag_bytes
from machine_sorter.generator import check_payload
from machine_sorter.sorter import key_text
from project01_ordered_units.cli import Positions, Refused, Unsupported, _fail, _write
from project02_uniform_fitting import UnsupportedInput
from project04_row1_boundaries.cli import (_conflict_text, _forward, _key_identity, _relationship)

from . import adapter, core

COMPONENT = "P05"
INTERFACE_VERSION = "0.2.0"
RULESET = "project05.io"
CONTAINER = pathlib.Path(__file__).resolve().parent / "container"
RULES_FILE, REFERENCE_FILE = "project05_rules.json", "project05_reference.json"
RULES_SHA256 = "01d6422a9cd0d7a6dbec1ae5fe60e408336e7c943aa8fceabf4b25313a257dbf"
REFERENCE_SHA256 = "202e300ca914a37a5e9283f77d8706405473269ef9bc4c494a2d947ea6a04e68"
SOURCE_COMMIT = "219db56f704c3e545bf452923a1869a50ad6c4e6"
CORE_SHA256 = "e3b1006e9f8a1a6666992b64d1d59a605af4beffdf634f0e5e5ec451454bb2d7"
MAX_DIGITS = 4000
CENSUS_MAX = 20
_LIMIT = 10 ** MAX_DIGITS
_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")
SELF_CHECK_RUN = "0" * 32
USAGE = ("usage: python -m project05_trajectories.cli <trajectory|refine|census> "
         "--input <file> --output <file>")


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
    if "P05.E1" not in text:
        text = f"{text} (P05.E1)"
    raise _input_error(text, location) from None


def _curve(curve):
    return {"type": "Curve", "curve_id": curve.curve_id, "n1": curve.n1, "composition": list(curve.composition)}


def _rows_of(outcome, kind, fields):
    rows = []
    for item in fields:
        row = {"type": kind, "curve_id": outcome.curve.curve_id}
        row.update(item)
        rows.append(row)
    return rows


def _geometry(outcome):
    knots = _rows_of(outcome, "Knot", ({"j": knot.j, "column": knot.column, "height": knot.height}
                                       for knot in outcome.knots))
    samples = _rows_of(outcome, "Sample", ({"representation": item.representation.value, "k": item.k,
                                            "height": item.height} for item in outcome.samples))
    differences = _rows_of(outcome, "SecondDifference", (
        {"representation": item.representation.value, "k": item.k, "value": item.value}
        for item in outcome.second_differences))
    shapes = _rows_of(outcome, "Shape", ({"representation": item.representation.value,
                                          "class": item.classification.value} for item in outcome.shapes))
    return knots, samples, differences, shapes


def _by(rows, *names):
    return sorted(rows, key=lambda row: tuple(row[name] for name in names))


def _trajectory(row, where):
    try:
        return core.trajectory(list(row["composition"]), n1=row["n1"], curve_id=row["curve_id"])
    except UnsupportedInput as exc:
        raise Unsupported(str(exc), where) from None
    except ValueError as exc:
        _e1(exc, where + ".n1")


def _text(column, value):
    return {"type": "KeyPart", "column": column, "text": value}


def _int(column, value):
    return {"type": "KeyPart", "column": column, "int": value}


def _key(row, names):
    return [_text(name, row[name]) if isinstance(row[name], str) else _int(name, row[name]) for name in names]


def _bind(source, curve_id, result, differences):
    """Bind one request curve's source onto every result row of one curve id."""

    bindings = []
    tables = (
        ("Curve", ("curve_id",), result["curves"]),
        ("Knot", ("curve_id", "j"), result["knots"]),
        ("Sample", ("curve_id", "representation", "k"), result["samples"]),
        ("Shape", ("curve_id", "representation"), result["shapes"]),
    )
    for table, names, rows in tables:
        for row in rows:
            if row["curve_id"] == curve_id:
                bindings.append((*source, table, _key(row, names)))
    if differences:
        for row in result.get("second_differences", ()):
            if row["curve_id"] == curve_id:
                bindings.append((*source, "SecondDifference", [
                    _text("curve_id", curve_id), _text("representation", row["representation"]),
                    _int("k", row["k"])]))
    return bindings


def _carry(payload, result, bindings):
    """Copy each request curve's sources onto the rows derived from it.

    PROJECT-04's consolidation decides identity, conflict and the copied SourceRef.
    The source document, table and key stay the upstream identity.
    """

    incoming = {}
    for ref in payload.get("sources", ()):
        incoming.setdefault((ref["derived_table"], _key_identity(ref["derived_key"])), []).append(ref)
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
        result["sources"] = [_forward(chosen[identity][0], chosen[identity][1], chosen[identity][2], f"s{index:04d}")
                             for index, identity in enumerate(order, 1)]


def trajectory_command(payload, at):
    curves, knots, samples, differences, shapes = [], [], [], [], []
    for row in payload["curves"]:
        outcome = _trajectory(row, at.row("curves", row["curve_id"]))
        curves.append(_curve(outcome.curve))
        more = _geometry(outcome)
        knots.extend(more[0])
        samples.extend(more[1])
        differences.extend(more[2])
        shapes.extend(more[3])
    result = {
        "type": "TrajectoryResult",
        "curves": _by(curves, "curve_id"),
        "knots": _by(knots, "curve_id", "j"),
        "samples": _by(samples, "curve_id", "representation", "k"),
        "second_differences": _by(differences, "curve_id", "representation", "k"),
        "shapes": _by(shapes, "curve_id", "representation"),
    }
    bindings = []
    for row in payload["curves"]:
        source = ("Curve", _key_identity([_text("curve_id", row["curve_id"])]))
        bindings.extend(_bind(source, row["curve_id"], result, True))
    _carry(payload, result, bindings)
    return result


def _legal_id(value, location):
    if _ID.fullmatch(value) and len(value) <= 64:
        return
    raise _input_error(f"the generated identity {value!r} is not a valid identifier (P05.E1)", location)


def refine_command(payload, at):
    row = payload["curve"][0]
    where = at.row("curve", row["curve_id"])
    factor = payload["factor"]
    try:
        outcome = core.refine(list(row["composition"]), factor, n1=row["n1"], curve_id=row["curve_id"])
    except UnsupportedInput as exc:
        raise Unsupported(str(exc), where) from None
    except ValueError as exc:
        _e1(exc, where + ".n1")
    _legal_id(outcome.refined.curve.curve_id, where + ".curve_id")
    knots, samples, _, shapes = [], [], [], []
    for item in (outcome.original, outcome.refined):
        more = _geometry(item)
        knots.extend(more[0])
        samples.extend(more[1])
        shapes.extend(more[3])
    result = {
        "type": "RefineResult",
        "curves": _by([_curve(outcome.original.curve), _curve(outcome.refined.curve)], "curve_id"),
        "knots": _by(knots, "curve_id", "j"),
        "samples": _by(samples, "curve_id", "representation", "k"),
        "shapes": _by(shapes, "curve_id", "representation"),
        "refined": [{
            "type": "Refined",
            "curve_id": outcome.original.curve.curve_id,
            "factor": factor,
            "refined_curve_id": outcome.refined.curve.curve_id,
            "polygon_class_same": outcome.polygon_class_same,
            "staircase_class_same": outcome.staircase_class_same,
        }],
    }
    source = ("Curve", _key_identity([_text("curve_id", row["curve_id"])]))
    bindings = _bind(source, row["curve_id"], result, False)
    bindings.extend(_bind(source, outcome.refined.curve.curve_id, result, False))
    bindings.append((*source, "Refined", [_text("curve_id", row["curve_id"]), _int("factor", factor)]))
    _carry(payload, result, bindings)
    return result


def census_command(payload, at):
    n = payload["n"]
    if n > CENSUS_MAX:
        raise Unsupported(f"census n = {n} is above the supported size {CENSUS_MAX}", "$.payload.n")
    try:
        rows = core.census(n)
    except UnsupportedInput as exc:
        raise Unsupported(str(exc), "$.payload.n") from None
    except ValueError as exc:
        _e1(exc, "$.payload.n")
    return {"type": "CensusResult", "census": _by([
        {"type": "CensusRow", "n": row.n, "class": row.classification.value, "count": row.count}
        for row in rows], "n", "class")}


COMMANDS = {
    "trajectory": ("TrajectoryRequest", trajectory_command),
    "refine": ("RefineRequest", refine_command),
    "census": ("CensusRequest", census_command),
}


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
                            adapter.annotate(rejection.check, rejection.table, rejection.column, rejection.reason),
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
        if code != EXIT_INPUT:
            return _fail(output_path, error_from_exception(exc, provenance), code,
                         problems_to_csv(problems) if problems else None)
        message = adapter.annotate_schema(exc.message, exc.location)
        problems = [replace(item, message=adapter.annotate_schema(item.message, item.path or exc.location))
                    for item in problems]
        document = encode_error(exc.category, message, exc.location, provenance,
                                kind=exc.kind, line=exc.line, column=exc.column)
        return _fail(output_path, document, code, problems_to_csv(problems) if problems else None)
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
