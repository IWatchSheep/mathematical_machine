"""PROJECT-08 artifact 1.0.1 CANDIDATE SOURCE (PROJECT-10 compatibility, approved 2026-12-03).

Not packaged, not released, not accepted. The accepted module is cli.py (artifact 1.0.0, interface 0.2.0), kept
byte-identical beside this one; its tests and its published executable stay the record of the
accepted release. The core is imported unchanged. What follows is the accepted docstring.

PROJECT-08: the command-line program (README §G.5.8, §G.4.3). Stage 2.

    python -m project08_outcomes_logic.cli_1_0_1 outcome --input <file> --output <file>
    python -m project08_outcomes_logic.cli_1_0_1 catalogue --input <file> --output <file>

The plug-in container says what the documents contain and is approved at every start.
The frozen sorter reads, checks and sorts the request and the result.
The accepted stage-1 core evaluates the journey and the catalogue. Its source commit is
342567c8e8cc3735a269365879966ab62e46b723 and core.py is SHA-256
7ec78e148ba5376374fc0260609d3f8a7b728ae56a038a233df9cc83a46c6a77.

A produced episode is accepted only when one upstream curve is named. The
curve's SourceRef role terminal_curve and the episode's SourceRef role
terminal_curve share one source document and the exact Curve key. Identical
copies of that relationship are kept once. A second distinct identity is an
input error. The shape's SourceRef role terminal_shape uses that same source
document and the exact polygon Shape key of that curve. An unrelated key field
is an input error. The supplied polygon class is the PROJECT-05 class of that
curve. A disagreement is an input error. The command does not replace the
shape, the curve, or the valence, and it does not treat equal composition parts
or knot columns as that identity. The valuation's episode_ref is the episode,
and the episode's journey is the supplied journey. A SourceRef is copied with
PROJECT-04's consolidation. A conflicting origin or source run is refused.
"""

import pathlib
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
from project01_ordered_units import SegmentedChain
from project01_ordered_units.cli import Positions, Refused, Unsupported, _fail, _write
from project04_row1_boundaries.cli import _conflict_text, _forward, _key_identity, _relationship
from project05_trajectories import Representation, trajectory
from project07_main_terminal_journeys import Episode, EpisodeStatus, Journey, JourneyResult, JourneyStatus, TerminalStep

from . import adapter, core

COMPONENT = "P08"
INTERFACE_VERSION = "0.2.0"
# Version record (PROJECT-10 compatibility, approved 2026-12-03). Interface 0.2.0 and the rule set are
# unchanged; the accepted 1.0.0 executable's source is commit 77ddbce. This source is the artifact 1.0.1
# candidate: the episode-curve identity is checked only from evidence the request carries, and the one-fixture-document refusal. The core is unchanged. Not packaged.
CANDIDATE_ARTIFACT_VERSION = "1.0.1"
# D-3. Who verifies that the supplied curve is the episode's terminal curve:
#   1.0.0: this command, always (the episode must carry a terminal_curve SourceRef).
#   1.0.1: this command when the episode carries that SourceRef; otherwise PROJECT-10, before invocation.
#          A 1.0.1 outcome published from a request without it is NOT independent evidence of that identity.
CURVE_IDENTITY = {
    "1.0.0": "verified by PROJECT-08",
    "1.0.1": "verified by PROJECT-08 when the episode cites its curve; otherwise by PROJECT-10 (I-07 = I-10)",
}
RULESET = "project08.io"
CONTAINER = pathlib.Path(__file__).resolve().parent / "container"
RULES_FILE, REFERENCE_FILE = "project08_rules.json", "project08_reference.json"
RULES_SHA256 = "4741fd612cbb4aa679771e95ed727d5e15f92f6e48a717954b4e9deeedf900ea"
REFERENCE_SHA256 = "acede71cfe64e903e823a9d01aa3b797c63f1808f6aff4e0681b08c6de7832b8"
SOURCE_COMMIT = "342567c8e8cc3735a269365879966ab62e46b723"
CORE_SHA256 = "7ec78e148ba5376374fc0260609d3f8a7b728ae56a038a233df9cc83a46c6a77"
MAX_DIGITS = 4000
_LIMIT = 10 ** MAX_DIGITS
SELF_CHECK_RUN = "0" * 32
USAGE = ("usage: python -m project08_outcomes_logic.cli_1_0_1 "
         "<outcome|catalogue> --input <file> --output <file>")
_JOURNEY = {
    "main-journey": JourneyStatus.MAIN,
    "not-first-arrival": JourneyStatus.NOT_FIRST,
    "not-arrived": JourneyStatus.NOT_ARRIVED,
}
_EPISODE = {
    "produced": EpisodeStatus.PRODUCED,
    "journey-not-main": EpisodeStatus.JOURNEY_NOT_MAIN,
    "not-arrived": EpisodeStatus.NOT_ARRIVED,
    "terminal-not-valid": EpisodeStatus.TERMINAL_NOT_VALID,
    "no-terminal-supplied": EpisodeStatus.NO_TERMINAL,
}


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
    if "P08.E1" not in text:
        text = f"{text} (P08.E1)"
    raise _input_error(text, location) from None


def _by(rows, *names):
    return sorted(rows, key=lambda row: tuple(row[name] for name in names))


def _text(column, value):
    return {"type": "KeyPart", "column": column, "text": value}


def _key(row, names):
    return [_text(name, row[name]) for name in names]


def _refs(payload, table, key):
    identity = _key_identity(key)
    return [ref for ref in payload.get("sources", ())
            if ref["derived_table"] == table and _key_identity(ref["derived_key"]) == identity]


def _upstream(ref):
    return (ref["source_document_sha256"], ref["source_table"], _key_identity(ref["source_key"]))


def _curve_name(identity):
    """The curve id of an exact Curve key, or None when the key has another field."""

    document, table, key = identity
    if table != "Curve" or len(key) != 1:
        return None
    column, kind, value = key[0]
    if column != "curve_id" or kind != "text" or not value:
        return None
    return document, value


def _require_same_curve(payload, journey, episode, curve, shape, at):
    """P08.V5. One upstream curve, and the polygon key of that curve."""

    where = at.row("curve", curve["curve_id"])
    shape_where = at.row("shape", shape["curve_id"], shape["representation"])
    if episode["journey_id"] != journey["journey_id"]:
        raise _input_error("the episode's journey is not the supplied journey (P08.E1)",
                           at.row("episode", episode["episode_id"]))
    if curve["n1"] != episode["n1"]:
        raise _input_error("the supplied curve count is not the episode's terminal count (P08.E1)", where)
    if shape["curve_id"] != curve["curve_id"] or shape["representation"] != Representation.POLYGON.value:
        raise _input_error("the supplied shape is not the terminal curve's polygon (P08.E1)", shape_where)
    curve_key = _key(curve, ("curve_id",))
    episode_key = _key(episode, ("episode_id",))
    shape_key = _key(shape, ("curve_id", "representation"))
    curve_sources = [ref for ref in _refs(payload, "Curve", curve_key) if ref["role"] == "terminal_curve"]
    episode_sources = [ref for ref in _refs(payload, "Episode", episode_key) if ref["role"] == "terminal_curve"]
    shape_sources = [ref for ref in _refs(payload, "Shape", shape_key) if ref["role"] == "terminal_shape"]
    curve_names = [_curve_name(_upstream(ref)) for ref in curve_sources]
    episode_names = [_curve_name(_upstream(ref)) for ref in episode_sources]
    if not curve_sources or None in curve_names:
        raise _input_error("the curve has no SourceRef to one upstream curve (P08.E1)", where)
    # Artifact 1.0.1 (D-3, transferred responsibility). When the request carries the episode's own
    # terminal_curve SourceRef, this command still compares it with the curve's, exactly as 1.0.0 does.
    # When it does not, this command cannot establish that the curve is the episode's terminal curve and
    # does not claim it: PROJECT-10 verifies that identity (I-07 and I-10 name one published PROJECT-05
    # curve) before it invokes this command. See CURVE_IDENTITY and INTERFACE.md.
    if episode_sources and (None in episode_names or set(curve_names) != set(episode_names)):
        raise _input_error("the curve's SourceRef is not the episode's terminal curve (P08.E1)", where)
    if len(set(curve_names)) != 1:
        raise _input_error("the terminal curve does not have one upstream identity (P08.E1)", where)
    document, curve_name = curve_names[0]
    polygon_key = (("curve_id", "text", curve_name), ("representation", "text", Representation.POLYGON.value))
    expected_shape = (document, "Shape", polygon_key)
    if not shape_sources or any(_upstream(ref) != expected_shape for ref in shape_sources):
        raise _input_error("the shape's SourceRef is not the terminal curve's polygon (P08.E1)", shape_where)
    try:
        found = trajectory(list(curve["composition"]), n1=curve["n1"], curve_id=curve["curve_id"])
    except (TypeError, ValueError) as exc:
        _e1(exc, where)
    polygon = found.shape(Representation.POLYGON).classification.value
    if shape["class"] != polygon:
        raise _input_error("the supplied polygon class is not the class of the terminal curve (P08.E1)",
                           at.row("shape", shape["curve_id"], shape["representation"]))
    return found


def _journey_result(payload, polygon):
    row = payload["journey"][0]
    status = _JOURNEY[row["status"]]
    episode_status = _EPISODE[row["episode_status"]]
    record = Journey(row["journey_id"], status, row.get("first_arrival_index"), row["last_index"], episode_status)
    episode = None
    if episode_status is EpisodeStatus.PRODUCED:
        supplied = payload["episode"][0]
        curve = payload["curve"][0]
        steps = tuple(TerminalStep(knot.j, knot.column, knot.column) for knot in polygon.knots)
        episode = Episode(
            supplied["episode_id"], supplied["journey_id"], supplied["n2"], supplied["n3"], supplied["n1"],
            SegmentedChain.from_composition((supplied["n2"], supplied["n3"], supplied["n1"])), steps,
        )
    return JourneyResult(record, (), (), (), episode, (), (), ())


def _outcome_row(found):
    row = {"type": "Outcome", "evaluation": found.evaluation}
    if found.outcome is not None:
        row["outcome"] = found.outcome
    if found.shape is not None:
        row["shape"] = found.shape
    if found.training_match is not None:
        row["training_match"] = found.training_match
    if found.reason is not None:
        row["reason"] = found.reason
    return row


def _bindings(payload, result, pairs):
    bindings = []
    for source_table, source_key, dest_table, dest_key in pairs:
        bindings.append((source_table, _key_identity(source_key), dest_table, dest_key))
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



def outcome_command(payload, at):
    journey = payload["journey"][0]
    valuation = payload["valuation"][0]
    produced = journey["episode_status"] == EpisodeStatus.PRODUCED
    polygon = None
    composition = None
    curve_id = "terminal"
    if produced:
        episode = payload["episode"][0]
        curve = payload["curve"][0]
        shape = payload["shape"][0]
        if valuation["episode_ref"] != episode["episode_id"]:
            raise _input_error("the valuation does not name the episode (P08.E1)",
                               at.row("valuation", valuation["episode_ref"]))
        polygon = _require_same_curve(payload, journey, episode, curve, shape, at)
        composition = tuple(curve["composition"])
        curve_id = curve["curve_id"]
    elif "reference_c" in valuation:
        raise _input_error("a training match was requested without a terminal curve (P08.E1)",
                           at.row("valuation", valuation["episode_ref"]))
    try:
        found = core.outcome(
            _journey_result(payload, polygon),
            valence=valuation.get("valence"),
            reference_c=valuation.get("reference_c"),
            composition=composition,
            curve_id=curve_id,
        )
    except core.InputError as exc:
        _e1(exc, at.row("valuation", valuation["episode_ref"]))
    if produced and (found.shape != payload["shape"][0]["class"] or found.composition != tuple(
            payload["curve"][0]["composition"])):
        raise RuntimeError("the core result differs from the verified curve and shape")
    result = {"type": "OutcomeResult", "outcome": [_outcome_row(found)]}
    outcome_key = _key(result["outcome"][0], ("evaluation",))
    pairs = [("Journey", _key(journey, ("journey_id",)), "Outcome", outcome_key),
             ("Valuation", _key(valuation, ("episode_ref",)), "Outcome", outcome_key)]
    if produced:
        pairs.append(("Episode", _key(payload["episode"][0], ("episode_id",)), "Outcome", outcome_key))
        pairs.append(("Curve", _key(payload["curve"][0], ("curve_id",)), "Outcome", outcome_key))
        pairs.append(("Shape", _key(payload["shape"][0], ("curve_id", "representation")), "Outcome", outcome_key))
    _carry(payload, result, _bindings(payload, result, pairs))
    return result


def catalogue_command(payload, at):
    seen = set()
    for row in payload.get("complements", ()):
        pair = frozenset((row["attribute"], row["complement"]))
        if pair in seen:
            raise _input_error(
                f"P08.E1: complement pair {row['attribute']}/{row['complement']} is repeated",
                at.row("complements", row["attribute"], row["complement"]))
        seen.add(pair)
    try:
        found = core.catalogue(
            [core.CatalogueItem(row["item_id"], row["attribute"]) for row in payload["items"]],
            [core.Complement(row["attribute"], row["complement"]) for row in payload.get("complements", ())],
            [core.ImplicationRequest(row["implication_id"], tuple(row["premise"]), tuple(row["conclusion"]))
             for row in payload.get("implications", ())],
        )
    except core.InputError as exc:
        _e1(exc, "$.payload.items")
    implications = []
    for row in found.implications:
        item = {"type": "Implication", "implication_id": row.implication_id,
                "valid": row.valid, "vacuous": row.vacuous}
        if row.counterexample is not None:
            item["counterexample"] = row.counterexample
        implications.append(item)
    result = {
        "type": "CatalogueResult",
        "shared": _by([{"type": "Shared", "attribute": row.attribute} for row in found.shared], "attribute"),
        "implications": _by(implications, "implication_id"),
    }
    pairs = []
    for item in payload["items"]:
        if any(row["attribute"] == item["attribute"] for row in result["shared"]):
            pairs.append(("CatalogueItem", _key(item, ("item_id", "attribute")),
                          "Shared", _key({"attribute": item["attribute"]}, ("attribute",))))
    for request in payload.get("implications", ()):
        pairs.append(("ImplicationRequest", _key(request, ("implication_id",)),
                      "Implication", _key(request, ("implication_id",))))
    _carry(payload, result, _bindings(payload, result, pairs))
    return result


COMMANDS = {"outcome": ("OutcomeRequest", outcome_command), "catalogue": ("CatalogueRequest", catalogue_command)}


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
