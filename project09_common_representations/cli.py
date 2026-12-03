"""PROJECT-09: the command-line program (README §G.5.9, §G.4.3). Stage 2.

    python -m project09_common_representations.cli project --input <file> --output <file>
    python -m project09_common_representations.cli correspond --input <file> --output <file>
    python -m project09_common_representations.cli losses --input <file> --output <file>

The plug-in container says what the documents contain and is approved at every start.
The frozen sorter reads, checks and sorts the request and the result.
The accepted stage-1 core projects, compares counts, and classifies losses. Its source
commit is 513ee23674194bc7170dba211edf85e7b458045e and core.py is SHA-256
15475a8c08dc0762bb2720a03c82ddd6ad94a8755b6d0000ba6fdc5f4e78072d.

Story-steps is the number of phase A rows and the number of phase B rows. Both are
required. Those counts are not forced to equal the Row 1 composition. A boundary
union keeps its own chain and its own reading. Correspond stores the supplied
counts and reports a disagreement. A loss journey is the journey named by the
episode, on that episode's source document. w1 and offsets cite one lattice.
A witness carries the skeleton chain of each fixture. A SourceRef is accepted
only when its source document, table and key are the exact upstream identity.
Identical relationships are kept once. A conflicting origin or source run is refused.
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
from project01_ordered_units.cli import Positions, Refused, Unsupported, _fail, _write
from project04_row1_boundaries.cli import _conflict_text, _forward, _key_identity, _relationship

from . import adapter, core

COMPONENT = "P09"
INTERFACE_VERSION = "0.2.0"
RULESET = "project09.io"
CONTAINER = pathlib.Path(__file__).resolve().parent / "container"
RULES_FILE, REFERENCE_FILE = "project09_rules.json", "project09_reference.json"
RULES_SHA256 = "81e42d24fd193e732d090254a3cd5033e3b9ddfb8a173da9bf0413ba42467837"
REFERENCE_SHA256 = "2a8b8dec2a897fc1edc4d1a8334efbb6d674d08ebe7ccfa34d6143cad1c64bdb"
SOURCE_COMMIT = "513ee23674194bc7170dba211edf85e7b458045e"
CORE_SHA256 = "15475a8c08dc0762bb2720a03c82ddd6ad94a8755b6d0000ba6fdc5f4e78072d"
MAX_DIGITS = 4000
_LIMIT = 10 ** MAX_DIGITS
SELF_CHECK_RUN = "0" * 32
USAGE = ("usage: python -m project09_common_representations.cli "
         "<project|correspond|losses> --input <file> --output <file>")
TO_ID = {
    "n": "n", "block order": "block-order", "block lengths": "block-lengths", "equality": "equality",
    "cuts": "cuts", "w1": "w1", "durations": "durations", "sound attributes": "sound-attributes",
    "heights": "heights", "offsets": "offsets", "fit mode": "fit-mode", "states": "states",
    "graph": "graph", "goal": "goal", "valence": "valence",
}
FROM_ID = {value: name for name, value in TO_ID.items()}
CARRIED_IDS = (
    "w1", "durations", "sound-attributes", "heights", "offsets", "fit-mode",
    "states", "graph", "goal", "valence",
)
CITED_IDS = ("w1", "heights", "offsets")
_FULL_SOURCE = {
    "w1": ("row1", "Lattice", (("lattice_id", "text"),)),
    "offsets": ("row1", "Lattice", (("lattice_id", "text"),)),
    "heights": ("row1", "Column", (("piece_index", "int"),)),
    "durations": ("sound", "Sound", (("row_id", "text"), ("group_index", "int"), ("sound_index", "int"))),
    "sound-attributes": ("sound", "Sound", (("row_id", "text"), ("group_index", "int"), ("sound_index", "int"))),
    "fit-mode": ("row1", "Row1", (("row1_id", "text"),)),
    "states": ("graph", "State", (("state", "text"),)),
    "graph": ("graph", "Edge", (("from_state", "text"), ("to_state", "text"))),
    "goal": ("graph", "Goal", (("state", "text"),)),
    "valence": ("outcome", "Outcome", (("evaluation", "text"),)),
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
    if "P09.E1" not in text:
        text = f"{text} (P09.E1)"
    raise _input_error(text, location) from None


def _by(rows, *names):
    return sorted(rows, key=lambda row: tuple(row[name] for name in names))


def _text(column, value):
    return {"type": "KeyPart", "column": column, "text": value}


def _int(column, value):
    return {"type": "KeyPart", "column": column, "int": value}


def _part(column, kind, value):
    return _text(column, value) if kind == "text" else _int(column, value)


def _local(row, columns):
    return [_part(column, kind, row[column]) for column, kind in columns]


def _refs(payload, table, key):
    identity = _key_identity(key)
    return [ref for ref in payload.get("sources", ())
            if ref["derived_table"] == table and _key_identity(ref["derived_key"]) == identity]


def _upstream(ref):
    return (ref["source_document_sha256"], ref["source_table"], _key_identity(ref["source_key"]))


def _shape(identity, columns):
    return tuple((column, kind) for column, kind, _value in identity) == tuple(columns)


def _require(payload, table, key, role, source_table, columns, where):
    """One upstream identity: the named table and exactly those key columns."""

    refs = [ref for ref in _refs(payload, table, key) if ref["role"] == role]
    if not refs:
        raise _input_error(f"P09.E1: {table} has no SourceRef for role {role}", where)
    found = []
    for ref in refs:
        document, src_table, src_key = _upstream(ref)
        if src_table != source_table or not _shape(src_key, columns):
            raise _input_error(
                f"P09.E1: the SourceRef of {table} is not {source_table} with the exact key", where)
        found.append((document, src_table, src_key))
    if len(set(found)) != 1:
        raise _input_error(f"P09.E1: {table} does not have one upstream identity", where)
    return found[0]


def _same_document(identities, where, what):
    documents = {item[0] for item in identities}
    if len(documents) != 1:
        raise _input_error(f"P09.E1: {what} do not share one source document", where)
    return documents.pop()


def _row(rows, column, value, where, what):
    found = [row for row in rows if row[column] == value]
    if len(found) != 1:
        raise _input_error(f"P09.E1: a missing upstream row for {what}", where)
    return found[0]


def _rows(rows, column, value):
    return [row for row in rows if row[column] == value]


def _phase_counts(phases, where):
    counts = {name: sum(row["phase"] == name for row in phases) for name in ("A", "B")}
    if counts["A"] < 1 or counts["B"] < 1:
        raise _input_error(
            "P09.E1: story-steps requires the step counts of phase A and phase B", where)
    return (counts["A"], counts["B"])


def _chain_id(fixture_id, reading):
    if reading in ("row1-columns", "arithmetic"):
        return f"{fixture_id}.row1"
    if reading == "story-steps":
        return f"{fixture_id}.story"
    return f"{fixture_id}.union"


def _check_episode_sources(payload, fixture, episode, chain, phases, at):
    where = at.row("fixtures", fixture["fixture_id"])
    episode_key = _local(episode, (("episode_id", "text"),))
    chain_key = _local(chain, (("chain_id", "text"),))
    episode_id = _require(payload, "Episode", episode_key, "episode", "Episode",
                          (("episode_id", "text"),), at.row("episodes", episode["episode_id"]))
    chain_id = _require(payload, "Chain", chain_key, "episode", "Chain",
                        (("chain_id", "text"),), at.row("chains", chain["chain_id"]))
    if episode_id[2] != (("episode_id", "text", episode["episode_id"]),):
        raise _input_error("P09.E1: the episode SourceRef does not name this episode", where)
    if chain_id[2] != (("chain_id", "text", chain["chain_id"]),):
        raise _input_error("P09.E1: the skeleton SourceRef does not name this chain", where)
    identities = [episode_id, chain_id]
    for phase in phases:
        phase_key = _local(phase, (("fixture_id", "text"), ("step", "int")))
        identity = _require(payload, "Phase", phase_key, "phases", "Phase", (("step", "int"),),
                            at.row("phases", phase["fixture_id"], phase["step"]))
        if identity[2] != (("step", "int", phase["step"]),):
            raise _input_error("P09.E1: the phase SourceRef does not name this step", where)
        identities.append(identity)
    _same_document(identities, where, "the episode, its skeleton and its phases")


def _check_union_sources(payload, fixture, union, chain, at):
    where = at.row("fixtures", fixture["fixture_id"])
    if union["chain_id"] == fixture["skeleton_chain_id"]:
        raise _input_error("P09.E1: the boundary union is not the episode skeleton", where)
    union_key = _local(union, (("union_id", "text"),))
    chain_key = _local(chain, (("chain_id", "text"),))
    union_id = _require(payload, "Union", union_key, "union", "Union", (("union_id", "text"),),
                        at.row("unions", union["union_id"]))
    chain_id = _require(payload, "Chain", chain_key, "union", "Chain", (("chain_id", "text"),),
                        at.row("chains", chain["chain_id"]))
    if union_id[2] != (("union_id", "text", union["union_id"]),):
        raise _input_error("P09.E1: the union SourceRef does not name this union", where)
    if chain_id[2] != (("chain_id", "text", chain["chain_id"]),):
        raise _input_error("P09.E1: the union chain SourceRef does not name this chain", where)
    _same_document((union_id, chain_id), where, "the boundary union and its chain")


def _full_identity(payload, fixture_id, property_id, at):
    """The supplied text and the complete upstream identity of one full property.

    The identity is the source document, the source table, and the source key,
    including the key values. A matching column shape with a different value is
    a different relationship.
    """

    rows = [row for row in payload["full"]
            if row["fixture_id"] == fixture_id and row["property"] == property_id]
    if len(rows) != 1:
        raise _input_error(f"P09.E1: a missing upstream row for {property_id}",
                           at.row("fixtures", fixture_id))
    row = rows[0]
    role, source_table, columns = _FULL_SOURCE[property_id]
    key = _local(row, (("fixture_id", "text"), ("property", "text")))
    identity = _require(payload, "FullProperty", key, role, source_table, columns,
                        at.row("full", fixture_id, property_id))
    return row["text"], identity


def _one_lattice(payload, fixture_id, at):
    """w1 and offsets are one lattice: the same document and the same lattice key."""

    w1, w1_identity = _full_identity(payload, fixture_id, "w1", at)
    offsets, offsets_identity = _full_identity(payload, fixture_id, "offsets", at)
    if w1_identity != offsets_identity:
        raise _input_error("P09.E1: w1 and offsets do not cite the same lattice",
                           at.row("fixtures", fixture_id))
    return w1, offsets


def _project_full(payload, fixture_id, at):
    values = {}
    for property_id in CARRIED_IDS:
        if property_id in ("w1", "offsets"):
            continue
        text, _identity = _full_identity(payload, fixture_id, property_id, at)
        values[FROM_ID[property_id]] = text
    values["w1"], values["offsets"] = _one_lattice(payload, fixture_id, at)
    return tuple(values.items())


def _reading(payload, fixture, at, full):
    where = at.row("fixtures", fixture["fixture_id"])
    episode = _row(payload["episodes"], "episode_id", fixture["episode_id"], where, "the episode")
    if episode["skeleton_chain_id"] != fixture["skeleton_chain_id"]:
        raise _input_error("P09.E1: the episode skeleton is not the cited chain", where)
    chain = _row(payload["chains"], "chain_id", fixture["skeleton_chain_id"], where, "the episode skeleton")
    phases = _rows(payload["phases"], "fixture_id", fixture["fixture_id"])
    counts = _phase_counts(phases, where)
    _check_episode_sources(payload, fixture, episode, chain, phases, at)
    union = None
    union_id = ""
    if "union_id" in fixture:
        union_row = _row(payload.get("unions", ()), "union_id", fixture["union_id"], where, "the boundary union")
        union_chain = _row(payload["chains"], "chain_id", union_row["chain_id"], where, "the boundary-union chain")
        _check_union_sources(payload, fixture, union_row, union_chain, at)
        union = core.SuppliedChain(union_chain["n"], tuple(union_chain["cuts"]))
        union_id = fixture["union_id"]
    return core.FixtureReading(
        fixture["fixture_id"], core.SuppliedChain(chain["n"], tuple(chain["cuts"])),
        episode["n2"], episode["n3"], episode["n1"], counts, union, full,
        episode["episode_id"], union_id,
    ), counts


def _bindings(pairs):
    return [(source_table, _key_identity(source_key), dest_table, dest_key)
            for source_table, source_key, dest_table, dest_key in pairs]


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


def project_command(payload, at):
    readings, counts = [], {}
    for fixture in payload["fixtures"]:
        full = _project_full(payload, fixture["fixture_id"], at)
        reading, phase_counts = _reading(payload, fixture, at, full)
        readings.append(reading)
        counts[fixture["fixture_id"]] = phase_counts
    try:
        found = core.project(readings)
    except core.InputError as exc:
        _e1(exc, at.row("fixtures", payload["fixtures"][0]["fixture_id"]))
    for item in found.projections:
        if item.reading == "story-steps" and item.composition != counts[item.fixture_id]:
            raise RuntimeError("the story-step composition differs from the two phase counts")
        if item.reading == "boundary-union" and item.unit != "cols1":
            raise RuntimeError("the boundary union lost its reading")
    projections, chains = [], {}
    for item in found.projections:
        chain_id = _chain_id(item.fixture_id, item.reading)
        chains[chain_id] = (item.n, item.cuts)
        projections.append({"type": "Projection", "fixture_id": item.fixture_id, "reading": item.reading,
                            "chain_id": chain_id, "unit": item.unit})
    witnesses = []
    for item in found.witnesses:
        witnesses.append({
            "type": "Witness", "witness_id": item.witness_id, "fixture_a": item.fixture_a,
            "fixture_b": item.fixture_b, "same_skeleton": item.same_skeleton,
            "differs_in": [TO_ID[name] for name in item.differs_in],
        })
    result = {
        "type": "ProjectResult",
        "projections": _by(projections, "fixture_id", "reading"),
        "chains": _by([{"type": "Chain", "chain_id": chain_id, "n": n, "cuts": list(cuts)}
                       for chain_id, (n, cuts) in chains.items()], "chain_id"),
        "witnesses": _by(witnesses, "witness_id"),
    }
    pairs = []
    by_id = {row["fixture_id"]: row for row in payload["fixtures"]}
    for projection in result["projections"]:
        fixture = by_id[projection["fixture_id"]]
        dest = _local(projection, (("fixture_id", "text"), ("reading", "text")))
        if projection["reading"] in ("row1-columns", "arithmetic"):
            episode = _row(payload["episodes"], "episode_id", fixture["episode_id"], "$.payload", "the episode")
            pairs.append(("Episode", _local(episode, (("episode_id", "text"),)), "Projection", dest))
            pairs.append(("Chain", _local({"chain_id": fixture["skeleton_chain_id"]}, (("chain_id", "text"),)),
                          "Projection", dest))
        elif projection["reading"] == "story-steps":
            for phase in _rows(payload["phases"], "fixture_id", fixture["fixture_id"]):
                pairs.append(("Phase", _local(phase, (("fixture_id", "text"), ("step", "int"))), "Projection", dest))
        else:
            union = _row(payload["unions"], "union_id", fixture["union_id"], "$.payload", "the boundary union")
            pairs.append(("Union", _local(union, (("union_id", "text"),)), "Projection", dest))
            pairs.append(("Chain", _local({"chain_id": union["chain_id"]}, (("chain_id", "text"),)),
                          "Projection", dest))
    for witness in result["witnesses"]:
        dest = _local(witness, (("witness_id", "text"),))
        for fixture_id in (witness["fixture_a"], witness["fixture_b"]):
            fixture = by_id[fixture_id]
            episode = _row(payload["episodes"], "episode_id", fixture["episode_id"], "$.payload", "the episode")
            pairs.append(("Episode", _local(episode, (("episode_id", "text"),)), "Witness", dest))
            pairs.append(("Chain", _local({"chain_id": fixture["skeleton_chain_id"]}, (("chain_id", "text"),)),
                          "Witness", dest))
            for property_id in CARRIED_IDS:
                pairs.append(("FullProperty", _local({"fixture_id": fixture_id, "property": property_id},
                                                     (("fixture_id", "text"), ("property", "text"))),
                              "Witness", dest))
    _carry(payload, result, _bindings(pairs))
    return result


def _count_identity(payload, table, key, role, source_table, columns, where, value):
    identity = _require(payload, table, key, role, source_table, columns, where)
    if identity[2] != value:
        raise _input_error(f"P09.E1: the SourceRef of {table} does not name this row", where)
    return identity


def correspond_command(payload, at):
    n = payload["n"]
    count = payload["counts"][0]
    census = payload["census"][0]
    integer = payload["integer"][0]
    klass = payload["classes"][0]
    where = "$.payload.n"
    if count["n"] != n or census["n"] != n or integer["value"] != n or census["class"] != "affine":
        raise _input_error("P09.E1: a missing upstream row for correspond", where)
    if klass["integer_id"] != integer["integer_id"]:
        raise _input_error("P09.E1: the class does not name the supplied integer", at.row("classes", klass["integer_id"]))
    pairs = payload.get("coprime_pairs", ())
    factors = payload.get("factor_pairs", ())
    squares = payload.get("square_factors", ())
    for row in (*pairs, *factors, *squares):
        if row["integer_id"] != integer["integer_id"]:
            raise _input_error("P09.E1: an arithmetic row does not name the supplied integer", where)
    count_key = _local(count, (("n", "int"),))
    census_key = _local(census, (("n", "int"), ("class", "text")))
    integer_key = _local(integer, (("integer_id", "text"),))
    class_key = _local(klass, (("integer_id", "text"),))
    count_id = _count_identity(
        payload, "Count", count_key, "counts", "Count", (("n", "int"),), at.row("counts", count["n"]),
        (("n", "int", n),))
    census_id = _count_identity(
        payload, "CensusRow", census_key, "census", "CensusRow", (("n", "int"), ("class", "text")),
        at.row("census", census["n"], census["class"]), (("n", "int", n), ("class", "text", "affine")))
    integer_id = _count_identity(
        payload, "Integer", integer_key, "arithmetic", "Integer", (("integer_id", "text"),),
        at.row("integer", integer["integer_id"]), (("integer_id", "text", integer["integer_id"]),))
    class_id = _count_identity(
        payload, "Class", class_key, "arithmetic", "Class", (("integer_id", "text"),),
        at.row("classes", klass["integer_id"]), (("integer_id", "text", integer["integer_id"]),))
    arithmetic = [integer_id, class_id]
    coprime_keys, factor_keys, square_keys = [], [], []
    for row in pairs:
        key = _local(row, (("integer_id", "text"), ("a", "int")))
        arithmetic.append(_count_identity(
            payload, "CoprimePair", key, "arithmetic", "CoprimePair",
            (("integer_id", "text"), ("a", "int")), at.row("coprime_pairs", row["integer_id"], row["a"]),
            (("integer_id", "text", integer["integer_id"]), ("a", "int", row["a"]))))
        coprime_keys.append(key)
    for row in factors:
        key = _local(row, (("integer_id", "text"), ("a", "int")))
        arithmetic.append(_count_identity(
            payload, "FactorPair", key, "arithmetic", "FactorPair",
            (("integer_id", "text"), ("a", "int")), at.row("factor_pairs", row["integer_id"], row["a"]),
            (("integer_id", "text", integer["integer_id"]), ("a", "int", row["a"]))))
        factor_keys.append(key)
    for row in squares:
        key = _local(row, (("integer_id", "text"), ("d", "int"), ("u", "int")))
        arithmetic.append(_count_identity(
            payload, "SquareFactor", key, "arithmetic", "SquareFactor",
            (("integer_id", "text"), ("d", "int"), ("u", "int")),
            at.row("square_factors", row["integer_id"], row["d"], row["u"]),
            (("integer_id", "text", integer["integer_id"]), ("d", "int", row["d"]), ("u", "int", row["u"]))))
        square_keys.append(key)
    _same_document(arithmetic, where, "the arithmetic rows")
    supplied = core.UpstreamCounts(
        count["partitions"], count["equal_partitions"], census["count"], klass["tau"], klass["omega"],
        len(pairs), len(factors), len(squares),
    )
    try:
        found = core.correspond(n, supplied)
    except core.InputError as exc:
        _e1(exc, where)
    rows = [{
        "type": "Correspondence", "name": item.name, "n": item.n, "left_count": item.left_count,
        "right_count": item.right_count, "method": item.method, "holds": item.holds,
    } for item in found]
    for item in rows:
        if item["name"] == "cuts-compositions" and item["left_count"] != count["partitions"]:
            raise RuntimeError("a supplied partition count was replaced")
        if item["name"] == "equal-divisors" and item["left_count"] != count["equal_partitions"]:
            raise RuntimeError("a supplied equal-partition count was replaced")
        if item["name"] == "affine-divisors" and item["left_count"] != census["count"]:
            raise RuntimeError("a supplied affine count was replaced")
        if item["name"] == "coprime-subsets" and item["left_count"] != len(pairs):
            raise RuntimeError("a supplied coprime count was replaced")
        if item["name"] == "factor-square" and (
                item["left_count"] != len(factors) or item["right_count"] != len(squares)):
            raise RuntimeError("a supplied factor count was replaced")
    result = {"type": "CorrespondResult", "correspondences": _by(rows, "name", "n")}
    links = {
        "cuts-compositions": [("Count", count_key)],
        "equal-divisors": [("Count", count_key), ("Class", class_key)],
        "affine-divisors": [("CensusRow", census_key), ("Class", class_key)],
        "coprime-subsets": [("Class", class_key), *[("CoprimePair", key) for key in coprime_keys]],
        "factor-square": [*[("FactorPair", key) for key in factor_keys],
                          *[("SquareFactor", key) for key in square_keys]],
    }
    pairs_out = []
    for row in result["correspondences"]:
        dest = _local(row, (("name", "text"), ("n", "int")))
        for table, key in links[row["name"]]:
            pairs_out.append((table, key, "Correspondence", dest))
    _carry(payload, result, _bindings(pairs_out))
    return result


def _show_time(value):
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def _loss_values(payload, fixture, at):
    fid = fixture["fixture_id"]
    where = at.row("fixtures", fid)
    sounds = sorted(_rows(payload["sounds"], "fixture_id", fid),
                    key=lambda row: (row["row_id"], row["group_index"], row["sound_index"]))
    if not sounds:
        raise _input_error("P09.E1: a missing upstream row for the sounds", where)
    row1 = _rows(payload["row1"], "fixture_id", fid)
    journeys = _rows(payload["journeys"], "fixture_id", fid)
    outcomes = _rows(payload["outcomes"], "fixture_id", fid)
    if len(row1) != 1 or len(journeys) != 1 or len(outcomes) != 1:
        raise _input_error("P09.E1: a missing upstream row for the fixture", where)
    sound_document = []
    for sound in sounds:
        key = _local(sound, (("fixture_id", "text"), ("row_id", "text"), ("group_index", "int"),
                             ("sound_index", "int")))
        identity = _require(payload, "Sound", key, "sound", "Sound",
                            (("row_id", "text"), ("group_index", "int"), ("sound_index", "int")),
                            at.row("sounds", fid, sound["row_id"], sound["group_index"], sound["sound_index"]))
        if identity[2] != (("row_id", "text", sound["row_id"]), ("group_index", "int", sound["group_index"]),
                           ("sound_index", "int", sound["sound_index"])):
            raise _input_error("P09.E1: the sound SourceRef does not name this sound", where)
        sound_document.append(identity)
    _same_document(sound_document, where, "the sounds")
    journey = journeys[0]
    episode = _row(payload["episodes"], "episode_id", fixture["episode_id"], where, "the episode")
    if journey["journey_id"] != episode["journey_id"]:
        raise _input_error("P09.E1: the supplied journey is not the episode's journey",
                           at.row("journeys", fid, journey["journey_id"]))
    journey_identity = _count_identity(
        payload, "Journey", _local(journey, (("fixture_id", "text"), ("journey_id", "text"))),
        "journey", "Journey", (("journey_id", "text"),),
        at.row("journeys", fid, journey["journey_id"]),
        (("journey_id", "text", journey["journey_id"]),))
    episode_identity = _require(
        payload, "Episode", _local(episode, (("episode_id", "text"),)), "episode", "Episode",
        (("episode_id", "text"),), at.row("episodes", episode["episode_id"]))
    if episode_identity[2] != (("episode_id", "text", episode["episode_id"]),):
        raise _input_error("P09.E1: the episode SourceRef does not name this episode", where)
    if journey_identity[0] != episode_identity[0]:
        raise _input_error("P09.E1: the journey and the episode do not share one source document",
                           at.row("journeys", fid, journey["journey_id"]))
    for state in _rows(payload.get("states", ()), "fixture_id", fid):
        _count_identity(payload, "State", _local(state, (("fixture_id", "text"), ("state", "text"))),
                        "graph", "State", (("state", "text"),),
                        at.row("states", fid, state["state"]), (("state", "text", state["state"]),))
    for edge in _rows(payload.get("edges", ()), "fixture_id", fid):
        _count_identity(payload, "Edge", _local(edge, (("fixture_id", "text"), ("from_state", "text"),
                                                      ("to_state", "text"))),
                        "graph", "Edge", (("from_state", "text"), ("to_state", "text")),
                        at.row("edges", fid, edge["from_state"], edge["to_state"]),
                        (("from_state", "text", edge["from_state"]), ("to_state", "text", edge["to_state"])))
    for goal in _rows(payload.get("goals", ()), "fixture_id", fid):
        _count_identity(payload, "Goal", _local(goal, (("fixture_id", "text"), ("state", "text"))),
                        "graph", "Goal", (("state", "text"),),
                        at.row("goals", fid, goal["state"]), (("state", "text", goal["state"]),))
    outcome = outcomes[0]
    _count_identity(payload, "Outcome", _local(outcome, (("fixture_id", "text"), ("evaluation", "text"))),
                    "outcome", "Outcome", (("evaluation", "text"),),
                    at.row("outcomes", fid, outcome["evaluation"]),
                    (("evaluation", "text", outcome["evaluation"]),))
    _count_identity(payload, "Row1", _local(row1[0], (("fixture_id", "text"), ("row1_id", "text"))),
                    "row1", "Row1", (("row1_id", "text"),),
                    at.row("row1", fid, row1[0]["row1_id"]), (("row1_id", "text", row1[0]["row1_id"]),))
    present = {row["property"] for row in _rows(payload["full"], "fixture_id", fid)}
    if present != set(CITED_IDS):
        raise _input_error("P09.E1: the cited full values are w1, heights and offsets", where)
    if "outcome" in outcome:
        valence = outcome["outcome"]
    elif "reason" in outcome:
        valence = outcome["reason"]
    else:
        valence = outcome["evaluation"]
    width, offset = _one_lattice(payload, fid, at)
    values = {
        "w1": width,
        "durations": tuple(f"{_show_time(row['start'])},{_show_time(row['end'])}" for row in sounds),
        "sound attributes": tuple(row.get("attribute", "") for row in sounds),
        "heights": _full_identity(payload, fid, "heights", at)[0],
        "offsets": offset,
        "fit mode": row1[0]["fit_mode"],
        "states": tuple(row["state"] for row in sorted(_rows(payload.get("states", ()), "fixture_id", fid),
                                                       key=lambda row: row["state"])),
        "graph": tuple((row["from_state"], row["to_state"])
                       for row in sorted(_rows(payload.get("edges", ()), "fixture_id", fid),
                                         key=lambda row: (row["from_state"], row["to_state"]))),
        "goal": tuple(row["state"] for row in sorted(_rows(payload.get("goals", ()), "fixture_id", fid),
                                                     key=lambda row: row["state"])),
        "valence": valence,
    }
    return tuple(values.items())


def losses_command(payload, at):
    readings = []
    for fixture in _by(payload["fixtures"], "fixture_id"):
        full = _loss_values(payload, fixture, at)
        reading, _counts = _reading(payload, fixture, at, full)
        readings.append(reading)
    if len(readings) != 2:
        raise _input_error("P09.E1: losses compares two fixtures", "$.payload.fixtures")
    try:
        found = core.losses(readings[0], readings[1])
    except core.InputError as exc:
        _e1(exc, at.row("fixtures", readings[0].fixture_id))
    pair = f"{readings[0].fixture_id}.{readings[1].fixture_id}"
    rows = [{"type": "Loss", "fixture_pair": pair, "property": TO_ID[item.property], "status": item.status}
            for item in found]
    result = {"type": "LossesResult", "losses": _by(rows, "fixture_pair", "property")}
    structural = {"n", "block-order", "block-lengths", "equality", "cuts"}
    pairs_out = []
    fixtures = {row["fixture_id"]: row for row in payload["fixtures"]}
    for row in result["losses"]:
        dest = _local(row, (("fixture_pair", "text"), ("property", "text")))
        for fixture in fixtures.values():
            if row["property"] in structural:
                pairs_out.append(("Chain", _local({"chain_id": fixture["skeleton_chain_id"]},
                                                  (("chain_id", "text"),)), "Loss", dest))
            elif row["property"] in ("durations", "sound-attributes"):
                for sound in _rows(payload["sounds"], "fixture_id", fixture["fixture_id"]):
                    pairs_out.append(("Sound", _local(sound, (("fixture_id", "text"), ("row_id", "text"),
                                                             ("group_index", "int"), ("sound_index", "int"))),
                                      "Loss", dest))
            elif row["property"] == "fit-mode":
                row1 = _rows(payload["row1"], "fixture_id", fixture["fixture_id"])[0]
                pairs_out.append(("Row1", _local(row1, (("fixture_id", "text"), ("row1_id", "text"))), "Loss", dest))
            elif row["property"] == "states":
                for state in _rows(payload.get("states", ()), "fixture_id", fixture["fixture_id"]):
                    pairs_out.append(("State", _local(state, (("fixture_id", "text"), ("state", "text"))),
                                      "Loss", dest))
            elif row["property"] == "graph":
                for edge in _rows(payload.get("edges", ()), "fixture_id", fixture["fixture_id"]):
                    pairs_out.append(("Edge", _local(edge, (("fixture_id", "text"), ("from_state", "text"),
                                                           ("to_state", "text"))), "Loss", dest))
            elif row["property"] == "goal":
                for goal in _rows(payload.get("goals", ()), "fixture_id", fixture["fixture_id"]):
                    pairs_out.append(("Goal", _local(goal, (("fixture_id", "text"), ("state", "text"))),
                                      "Loss", dest))
            elif row["property"] == "valence":
                outcome = _rows(payload["outcomes"], "fixture_id", fixture["fixture_id"])[0]
                pairs_out.append(("Outcome", _local(outcome, (("fixture_id", "text"), ("evaluation", "text"))),
                                  "Loss", dest))
            else:
                pairs_out.append(("FullProperty", _local(
                    {"fixture_id": fixture["fixture_id"], "property": row["property"]},
                    (("fixture_id", "text"), ("property", "text"))), "Loss", dest))
    _carry(payload, result, _bindings(pairs_out))
    return result


COMMANDS = {
    "project": ("ProjectRequest", project_command),
    "correspond": ("CorrespondRequest", correspond_command),
    "losses": ("LossesRequest", losses_command),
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
