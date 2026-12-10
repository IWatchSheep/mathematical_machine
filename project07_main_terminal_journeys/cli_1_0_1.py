"""PROJECT-07 artifact 1.0.1 CANDIDATE SOURCE (PROJECT-10 compatibility, approved 2026-12-03).

Not packaged, not released, not accepted. The accepted module is cli.py (artifact 1.0.0, interface 0.2.0), kept
byte-identical beside this one; its tests and its published executable stay the record of the
accepted release. The core is imported unchanged. What follows is the accepted docstring.

PROJECT-07: the command-line program (README §G.5.7, §G.4.3). Stage 2.

    python -m project07_main_terminal_journeys.cli_1_0_1 journey --input <file> --output <file>

The plug-in container says what the documents contain and is approved at every start.
The frozen sorter reads, checks and sorts the request and the result.
The accepted stage-1 core classifies the path and builds the episode. Its source commit is
87dc56e0a15cfdcea8c18665208652b360cf2232 and core.py is SHA-256
71ba9968f25cd06393fd7ecc6d21d758e7eb822bc87bdacaec2d99a9c46cf392.

A supplied curve is accepted only when its knots are the knots of that composition.
A knot that disagrees is an input error. The command does not replace it and does not
call the core with a different composition. The supplied path indices must be
0, 1, ..., n - 1. A gap or a nonzero start is an input error, checked before the
states are read. A SourceRef on a request row, including a PROJECT-04 or PROJECT-05
source, is copied onto the rows derived from that row. A StepGroup or GroupSpan that
determines a phase is also copied onto the produced episode and its skeleton, because
those ranges determine n2 and n3. The source identity is not rewritten. The copy uses
PROJECT-04's accepted consolidation functions.
"""

import pathlib
import sys
from dataclasses import replace
from fractions import Fraction
from types import SimpleNamespace

from machine_exchange import (EXIT_INPUT, EXIT_INTERNAL, EXIT_OK, INPUT_ERROR, KIND_SCHEMA, UNSUPPORTED_INPUT,
                              ExchangeError, Problem, ProvenanceError, SchemaError, encode_document, encode_error,
                              error_from_exception, exit_code_for, explain_rejection, make_provenance,
                              problems_to_csv, sha256_hex)
from machine_exchange.locate import ROLE_ADDITIONAL, ROLE_REJECTION
from machine_sorter import WriterContext, approve_rules, normalize, sort, tag_bytes
from machine_sorter.generator import check_payload
from machine_sorter.sorter import key_text
from project01_ordered_units.cli import Positions, Refused, Unsupported, _fail, _write
from project04_row1_boundaries import Phase, Terminal, TerminalStatus
from project04_row1_boundaries.cli import (_conflict_text, _forward, _key_identity, _relationship)
from project05_trajectories import trajectory

from . import adapter, core

COMPONENT = "P07"
INTERFACE_VERSION = "0.2.0"
# Version record (PROJECT-10 compatibility, approved 2026-12-03). Interface 0.2.0 and the rule set are
# unchanged; the accepted 1.0.0 executable's source is commit 77ddbce. This source is the artifact 1.0.1
# candidate: StepGroup -> Journey binding (_bindings), and the one-fixture-document refusal. The core is unchanged. Not packaged.
CANDIDATE_ARTIFACT_VERSION = "1.0.1"
RULESET = "project07.io"
CONTAINER = pathlib.Path(__file__).resolve().parent / "container"
RULES_FILE, REFERENCE_FILE = "project07_rules.json", "project07_reference.json"
RULES_SHA256 = "5fff3f6cf896bffe75235f3b9baa35d96b19fe7e990966415aeebae68747df7b"
REFERENCE_SHA256 = "c778b5cf345e6307e920dbebdf2229347355d19e53ad4b034f31fac13758a207"
SOURCE_COMMIT = "87dc56e0a15cfdcea8c18665208652b360cf2232"
CORE_SHA256 = "71ba9968f25cd06393fd7ecc6d21d758e7eb822bc87bdacaec2d99a9c46cf392"
MAX_DIGITS = 4000
_LIMIT = 10 ** MAX_DIGITS
SELF_CHECK_RUN = "0" * 32
USAGE = "usage: python -m project07_main_terminal_journeys.cli_1_0_1 journey --input <file> --output <file>"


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
    if "P07.E1" not in text:
        text = f"{text} (P07.E1)"
    raise _input_error(text, location) from None


def _by(rows, *names):
    return sorted(rows, key=lambda row: tuple(row[name] for name in names))


def _text(column, value):
    return {"type": "KeyPart", "column": column, "text": value}


def _int(column, value):
    return {"type": "KeyPart", "column": column, "int": value}


def _key(row, names):
    return [_text(name, row[name]) if isinstance(row[name], str) else _int(name, row[name]) for name in names]


def _fraction(value):
    return value if isinstance(value, Fraction) else Fraction(value)


def _span(row):
    return SimpleNamespace(row_id=row["row_id"], group_index=row["group_index"], phase=Phase(row["phase"]),
                           start_abs=row["start_abs"], end_abs=row["end_abs"])


def _terminal_of(row):
    return Terminal(
        TerminalStatus(row["status"]), row["finish"], row["finish_abs"],
        row.get("terminal_start"), row.get("terminal_end"), row.get("start_abs"), row.get("end_abs"),
        row.get("start_piece"), row.get("end_piece"), row.get("n1"), row.get("reason"),
    )


def _expected_knots(curve):
    found = trajectory(list(curve["composition"]), n1=curve["n1"], curve_id=curve["curve_id"])
    return tuple((knot.j, knot.column, knot.height) for knot in found.knots)


def _consistent_curve(payload, at):
    """The supplied composition, or None when no curve was supplied.

    The knots are compared with the PROJECT-05 knots of that same composition first.
    A disagreement is refused here. The core is not given a replacement.
    """

    curves = payload.get("curve", ())
    knots = payload.get("knots", ())
    if knots and not curves:
        raise _input_error("knots were supplied without a curve (P07.E1)", "$.payload.knots")
    if not curves:
        return None
    curve = curves[0]
    where = at.row("curve", curve["curve_id"])
    try:
        expected = _expected_knots(curve)
    except (TypeError, ValueError) as exc:
        _e1(exc, where)
    supplied = tuple(sorted(
        (row["j"], row["column"], _fraction(row["height"]))
        for row in knots if row["curve_id"] == curve["curve_id"]))
    if supplied != expected:
        raise _input_error("the supplied knots do not match the curve composition (P07.E1)", where)
    terminal = payload.get("terminal", ())
    if terminal and terminal[0].get("status") == "valid" and terminal[0].get("n1") != curve["n1"]:
        raise _input_error("the supplied curve count does not match the terminal count (P07.E1)", where)
    return list(curve["composition"])


def _locate(exc):
    text = str(exc)
    if "does not exist" in text:
        return "$.payload.path"
    if "phase" in text or "GroupSpan" in text:
        return "$.payload.step_groups"
    return "$.payload"


def _result_of(outcome):
    journey = {
        "type": "Journey",
        "journey_id": outcome.journey.journey_id,
        "status": outcome.journey.status,
        "last_index": outcome.journey.last_index,
        "episode_status": outcome.journey.episode_status,
    }
    if outcome.journey.first_arrival_index is not None:
        journey["first_arrival_index"] = outcome.journey.first_arrival_index
    result = {
        "type": "JourneyResult",
        "journey": [journey],
        "phases": _by([
            {"type": "Phase", "step": row.step, "phase": row.phase.value,
             "start_abs": row.start_abs, "end_abs": row.end_abs}
            for row in outcome.phases
        ], "step"),
        "states": _by([{"type": "State", "state": state} for state in outcome.states], "state"),
        "edges": _by([
            {"type": "Edge", "from_state": left, "to_state": right} for left, right in outcome.edges
        ], "from_state", "to_state"),
        "goals": _by([{"type": "Goal", "state": goal} for goal in outcome.goals], "state"),
    }
    if outcome.prefix:
        result["prefix"] = _by([
            {"type": "Prefix", "step_index": row.step_index, "state": row.state} for row in outcome.prefix
        ], "step_index")
    episode = outcome.episode
    if episode is not None:
        result["episode"] = [{
            "type": "Episode", "episode_id": episode.episode_id, "journey_id": episode.journey_id,
            "n2": episode.n2, "n3": episode.n3, "n1": episode.n1, "skeleton_chain_id": "skeleton",
        }]
        result["terminal_steps"] = _by([
            {"type": "TerminalStep", "level": row.level, "knot_term": row.knot_term, "knot_abs": row.knot_abs}
            for row in episode.terminal_steps
        ], "level")
        result["chains"] = [{
            "type": "Chain", "chain_id": "skeleton", "n": episode.skeleton.n, "cuts": list(episode.skeleton.cuts),
        }]
    return result


def _indexed_path(payload, at):
    """The states in index order, after the supplied indices are checked.

    The indices must be exactly 0, 1, ..., n - 1. Sorting a valid path is the
    normalization. A gap or a start other than zero is refused before any state
    is passed to the core, so a StepGroup cannot name an index the path does not have.
    """

    rows = _by(payload["path"], "step_index")
    for position, row in enumerate(rows):
        index = row["step_index"]
        if index != position:
            raise _input_error(
                f"path index {index} is not consecutive index {position} (P07.E1)",
                at.row("path", index),
            )
    return [row["state"] for row in rows]


def _bindings(payload, result):
    bindings = []
    for row in payload["states"]:
        key = _key(row, ("state",))
        bindings.append(("State", _key_identity(key), "State", key))
    for row in payload["edges"]:
        key = _key(row, ("from_state", "to_state"))
        bindings.append(("Edge", _key_identity(key), "Edge", key))
    for row in payload.get("goals", ()):
        key = _key(row, ("state",))
        bindings.append(("Goal", _key_identity(key), "Goal", key))
    produced = "episode" in result
    journey_key = _key(result["journey"][0], ("journey_id",))
    episode_key = _key(result["episode"][0], ("episode_id",)) if produced else None
    chain_key = _key(result["chains"][0], ("chain_id",)) if produced else None
    for group in payload["step_groups"]:
        dest = _key({"step": group["step"]}, ("step",))
        step_source = ("StepGroup", _key_identity(_key(group, ("step",))))
        span_source = ("GroupSpan", _key_identity(_key(group, ("row_id", "group_index"))))
        bindings.append((*step_source, "Phase", dest))
        bindings.append((*span_source, "Phase", dest))
        # 1.0.1: the journey is derived from the step assignment, so it keeps the StepGroup sources (I-19).
        bindings.append((*step_source, "Journey", journey_key))
        if produced:
            bindings.append((*step_source, "Episode", episode_key))
            bindings.append((*step_source, "Chain", chain_key))
            bindings.append((*span_source, "Episode", episode_key))
            bindings.append((*span_source, "Chain", chain_key))
    if not produced:
        return bindings
    episode = result["episode"][0]
    chain = result["chains"][0]
    derived = [
        ("Episode", _key(episode, ("episode_id",))),
        ("Chain", _key(chain, ("chain_id",))),
    ]
    derived.extend(("TerminalStep", _key(step, ("level",))) for step in result["terminal_steps"])
    if payload.get("terminal"):
        source = ("TerminalSpan", _key_identity(_key(payload["terminal"][0], ("terminal_id",))))
        for table, key in derived:
            bindings.append((*source, table, key))
    if payload.get("curve"):
        source = ("Curve", _key_identity(_key(payload["curve"][0], ("curve_id",))))
        for table, key in derived:
            bindings.append((*source, table, key))
    steps = {step["level"]: step for step in result["terminal_steps"]}
    for knot in payload.get("knots", ()):
        step = steps.get(knot["j"])
        if step is None:
            continue
        source = ("Knot", _key_identity(_key(knot, ("curve_id", "j"))))
        bindings.append((*source, "TerminalStep", _key(step, ("level",))))
        bindings.append((*source, "Episode", _key(episode, ("episode_id",))))
        bindings.append((*source, "Chain", _key(chain, ("chain_id",))))
    return bindings


def _carry(payload, result, bindings):
    """Copy each request row's sources onto the rows derived from it.

    PROJECT-04's consolidation decides identity, conflict and the copied SourceRef.
    The same relationship is kept once. The source document, table and key stay the
    upstream identity.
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
        refuse_two_fixture_documents(result["sources"])

def refuse_two_fixture_documents(sources, location="$.payload.sources"):
    """Artifact 1.0.1 refusal, the same wording as PROJECT-02 and PROJECT-08 (copied, not imported).

    One derived row may name only one fixture document. Two fixture-origin SourceRefs on the same derived
    row whose source_document_sha256 differ are a ProvenanceError, so nothing is published. Several roles,
    or several sources of one role, from that one document stay legal.
    """
    documents = {}
    for ref in sources:
        if ref.get("origin") != "fixture":
            continue
        row = (ref["derived_table"], _key_identity(ref["derived_key"]))
        documents.setdefault(row, set()).add(ref["source_document_sha256"])
    for (table, key), found in sorted(documents.items(), key=lambda item: repr(item[0])):
        if len(found) > 1:
            shown = ", ".join(f"{column}={value}" for column, _kind, value in key)
            raise ProvenanceError(
                f"{table} ({shown}) names {len(found)} different fixture documents; one derived row may name "
                "only one fixture document", location)



def journey_command(payload, at):
    path = _indexed_path(payload, at)
    composition = _consistent_curve(payload, at)
    terminal = _terminal_of(payload["terminal"][0]) if payload.get("terminal") else None
    try:
        outcome = core.journey(
            path,
            [row["state"] for row in payload["states"]],
            [(row["from_state"], row["to_state"]) for row in payload["edges"]],
            [row["state"] for row in payload.get("goals", ())],
            [(row["step"], row["row_id"], row["group_index"]) for row in payload["step_groups"]],
            [_span(row) for row in payload["group_spans"]],
            terminal=terminal, composition=composition, journey_id="journey",
        )
    except core.InputError as exc:
        _e1(exc, _locate(exc))
    result = _result_of(outcome)
    _carry(payload, result, _bindings(payload, result))
    return result


COMMANDS = {"journey": ("JourneyRequest", journey_command)}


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
    if isinstance(value, Fraction):
        return abs(value.numerator) >= _LIMIT or value.denominator >= _LIMIT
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
