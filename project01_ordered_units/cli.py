"""PROJECT-01 1.1.0: the command-line program (README §G.5.1, §G.4.3, §F.2.6).

    project01 <command> --input <dir>/input.json --output <dir>/output.json

Commands: describe, equal-partitions, refine, join-meet, count.

Three responsibilities, none duplicated here:
- **the plug-in container** (container/project01_rules.json and project01_reference.json: the
  accepted PROJECT-01 transcription, byte-identical to machine_sorter/evidence/p01_*.json) says
  *what* the documents contain. It is approved at every start against the trusted digests below;
- **the frozen sorter** (INFRA-03, unchanged) reads, checks and sorts the documents: generated
  schema, TAG and SORT of the request (keys, foreign keys, conditions, cardinality), and of the
  result before it is written;
- **the accepted core** (core.py, unchanged) does every calculation.

This module adds only what the generic rule language cannot express (category E, README §G.5.1 F):
cut positions against n, d | n, the two chains of a pair having the same n, a describe request with
exactly one input form (E8), generated chain identities, and the size limit E7. Errors are located at
the row's original position in the request (P01-R1), not at its position after SORT. INFRA-01
supplies the strict JSON, the error documents, the problem CSV and the exit codes.

Exit codes (§F.2.6 E-C): 0 a result; 2 input refused (error document, <output>.problems.csv);
1 internal failure (error document if possible).
"""

import os
import pathlib
import sys
import tempfile

from machine_exchange import (EXIT_INPUT, EXIT_INTERNAL, EXIT_OK, INPUT_ERROR, KIND_SCHEMA, UNSUPPORTED_INPUT,
                              ExchangeError, Problem, SchemaError, encode_document, encode_error,
                              error_from_exception, exit_code_for, explain_rejection, make_provenance,
                              problems_to_csv, sha256_hex)
from machine_exchange.locate import ROLE_ADDITIONAL, ROLE_REJECTION
from machine_sorter import WriterContext, approve_rules, normalize, sort, tag_bytes
from machine_sorter.generator import check_payload

from . import core

COMPONENT = "P01"
INTERFACE_VERSION = "1.1.0"
RULESET = "project01.io"
CONTAINER = pathlib.Path(__file__).resolve().parent / "container"
RULES_FILE, REFERENCE_FILE = "project01_rules.json", "project01_reference.json"
# Trusted configuration: the SHA-256 of the accepted canonical rule document and reference
# (INFRA-03 S-2 review; machine_sorter/evidence/run2_make_evidence.txt).
RULES_SHA256 = "cb315d04107c1c6de50ef9382748583b67941f785fb302c97f8b253c674a8534"
REFERENCE_SHA256 = "bbd46231421d5900c76b0fd8934c14fbdce507d943bc4f7d1385298902560d09"
# E7 (engineering decision, not mathematics): n and every derived length are at most N_MAX, so that
# 2^(n-1) stays far inside INFRA-01's integer limit (4300 digits; 2^9999 has 3010) and every
# result is small. A larger n is refused as UnsupportedInput, never mistaken for a mathematical result.
N_MAX = 10000
SELF_CHECK_RUN = "0" * 32          # the run identity of the result self-check only (never stored)
USAGE = "usage: project01 <command> --input <file> --output <file>; commands: " \
        "describe, equal-partitions, refine, join-meet, count"


class UsageError(Exception):
    pass


class Unsupported(Exception):
    """E7: input outside the supported size (UnsupportedInput, exit 2)."""

    def __init__(self, message, location):
        super().__init__(message)
        self.message, self.location = message, location


class Refused(Exception):
    """The request did not pass SORT: its rejections, as INFRA-01 problem rows."""

    def __init__(self, problems):
        super().__init__(problems[0].message)
        self.problems = problems


def _input_error(message, location):
    """P01.E1: InputError / schema, located at the JSON path of the offending value."""
    return SchemaError(message, location)


# ---------------------------------------------------------------------------- the container
def approved_container(folder=CONTAINER):
    """The approved PROJECT-01 container (INFRA-03 approve_rules: digests first, then S.OP.CHECK)."""
    folder = pathlib.Path(folder)
    return approve_rules((folder / RULES_FILE).read_bytes(), (folder / REFERENCE_FILE).read_bytes(),
                         trusted_digest=RULES_SHA256, trusted_reference_digest=REFERENCE_SHA256)


# ---------------------------------------------------------------------------- category E checks
def _n(value, where):
    if value > N_MAX:
        raise Unsupported(f"n = {value} is larger than the supported maximum {N_MAX} (E7)", where)
    return value


def _chain(row, where):
    """A validated (chain_id, n, cuts) from a Chain row: cuts in 1..n-1 (core.validate_cuts)."""
    n = _n(row["n"], f"{where}.n")
    try:
        cuts = core.validate_cuts(n, row["cuts"])
    except (TypeError, ValueError) as exc:
        raise _input_error(str(exc), f"{where}.cuts") from None
    return row["chain_id"], n, cuts


class Positions:
    """The JSON path of each request row at its ORIGINAL position (finding P01-R1).

    SORT returns the rows in canonical key order, so an index into the sorted payload is not the
    position the requester wrote. Rows are found again by their primary key (unique after SORT)."""

    def __init__(self, schema, payload):
        bundle = schema.bundles[payload["type"]]
        self._index = {}
        for f in bundle.fields.values():
            if f.kind == "table" and f.name in payload:
                key = schema.tables[f.table].key
                self._index[f.name] = {tuple(row[k] for k in key): i for i, row in enumerate(payload[f.name])}

    def row(self, field, *key):
        return f"$.payload.{field}[{self._index[field][key]}]"


def _chains(payload, at, field="chains"):
    out = {}
    for row in payload.get(field, ()):
        cid, n, cuts = _chain(row, at.row(field, row["chain_id"]))
        out[cid] = (n, cuts)
    return out


def _new_id(text, taken, where):
    """A generated chain identity: a valid ID not already used by the request."""
    if len(text) > 64 or text in taken:
        raise _input_error(f"the generated chain identity {text!r} is {'too long' if len(text) > 64 else 'already used'}"
                           " (choose a shorter or different pair_id)", where)
    taken.add(text)
    return text


# ---------------------------------------------------------------------------- result rows
def _chain_rows(cid, n, cuts):
    """The Chain, Block and ChainProperties rows of one chain (OP.DESCRIBE), from the core."""
    chain = core.SegmentedChain(n, cuts)
    composition = chain.composition
    blocks, start = [], 0
    for index, length in enumerate(composition):
        blocks.append({"type": "Block", "chain_id": cid, "block_index": index, "start": start, "length": length})
        start += length
    props = {"type": "ChainProperties", "chain_id": cid, "block_count": chain.block_count,
             "is_equal": chain.is_equal(), "composition": list(composition)}
    if props["is_equal"]:
        props["block_length"] = chain.block_length()
    return {"type": "Chain", "chain_id": cid, "n": n, "cuts": list(chain.cuts)}, blocks, props


def _described(result_type, chains):
    out = {"type": result_type, "chains": [], "blocks": [], "properties": []}
    for cid, (n, cuts) in chains.items():
        chain, blocks, props = _chain_rows(cid, n, cuts)
        out["chains"].append(chain)
        out["blocks"].extend(blocks)
        out["properties"].append(props)
    return out


def _pairs(payload, chains, at):
    """(pair_id, n, a cuts, b cuts) for each pair; both chains must have the same n (P01.E1)."""
    out = []
    for pair in payload["pairs"]:
        (na, a), (nb, b) = chains[pair["a_chain_id"]], chains[pair["b_chain_id"]]   # FKs checked by SORT
        if na != nb:
            raise _input_error(f"pair {pair['pair_id']}: chains {pair['a_chain_id']} (n = {na}) and "
                               f"{pair['b_chain_id']} (n = {nb}) have different n", at.row("pairs", pair["pair_id"]))
        out.append((pair["pair_id"], na, a, b))
    return out


# ---------------------------------------------------------------------------- the five commands
def describe(payload, at):
    """OP.DESCRIBE: chains given by cuts, or by compositions (cuts = proper partial sums).
    Exactly one of the two input forms (E8, as reviewed for the PROJECT-01 container)."""
    if ("chains" in payload) == ("compositions" in payload):
        raise _input_error("describe needs exactly one of chains or compositions", "$.payload")
    chains = _chains(payload, at)
    for row in payload.get("compositions", ()):
        where = at.row("compositions", row["chain_id"])
        total = sum(row["parts"])
        _n(total, f"{where}.parts")
        try:
            n, cuts = core.composition_to_cuts(row["parts"])
        except (TypeError, ValueError) as exc:
            raise _input_error(str(exc), f"{where}.parts") from None
        chains[row["chain_id"]] = (n, cuts)
    return _described("DescribeResult", chains)


def equal_partitions(payload, at):
    """OP.EQUAL: K_d for one d | n, or for every divisor when d is absent. Chain ids are d<d>."""
    n = _n(payload["n"], "$.payload.n")
    if "d" in payload:
        d = payload["d"]
        if n % d:
            raise _input_error(f"d = {d} does not divide n = {n}", "$.payload.d")
        ds = (d,)
    else:
        ds = core.divisors(n)
    return _described("EqualPartitionsResult", {f"d{d}": (n, core.equal_partition_cuts(n, d)) for d in ds})


def refine(payload, at):
    """OP.REFINE: a refines b iff cuts(b) ⊆ cuts(a), both ways."""
    chains = _chains(payload, at)
    rows = [{"type": "Refinement", "pair_id": pid, "a_refines_b": core.refines(n, a, b),
             "b_refines_a": core.refines(n, b, a)} for pid, n, a, b in _pairs(payload, chains, at)]
    return {"type": "RefineResult", "refinements": rows}


def join_meet(payload, at):
    """OP.JOINMEET: join = union and meet = intersection of the cut sets. The result's chains are the
    input chains plus, for each pair, <pair_id>.join and <pair_id>.meet."""
    chains = _chains(payload, at)
    taken = set(chains)
    out_chains = [{"type": "Chain", "chain_id": cid, "n": n, "cuts": list(cuts)} for cid, (n, cuts) in chains.items()]
    rows = []
    for pid, n, a, b in _pairs(payload, chains, at):
        jid = _new_id(f"{pid}.join", taken, at.row("pairs", pid) + ".pair_id")
        mid = _new_id(f"{pid}.meet", taken, at.row("pairs", pid) + ".pair_id")
        out_chains.append({"type": "Chain", "chain_id": jid, "n": n, "cuts": list(core.join(n, a, b))})
        out_chains.append({"type": "Chain", "chain_id": mid, "n": n, "cuts": list(core.meet(n, a, b))})
        rows.append({"type": "JoinMeet", "pair_id": pid, "join_id": jid, "meet_id": mid})
    return {"type": "JoinMeetResult", "chains": out_chains, "joinmeet": rows}


def count(payload, at):
    """OP.COUNT: 2^(n-1) partitions and tau(n) equal partitions."""
    n = _n(payload["n"], "$.payload.n")
    return {"type": "CountResult", "counts": [{"type": "Count", "n": n, "partitions": core.count_partitions(n),
                                               "equal_partitions": core.count_equal_partitions(n)}]}


COMMANDS = {
    "describe": ("DescribeRequest", describe),
    "equal-partitions": ("EqualPartitionsRequest", equal_partitions),
    "refine": ("RefineRequest", refine),
    "join-meet": ("JoinMeetRequest", join_meet),
    "count": ("CountRequest", count),
}


# ---------------------------------------------------------------------------- one request
def _sort_problems(result):
    rows = []
    for i, r in enumerate(result.rejections):
        rows.append(Problem(KIND_SCHEMA, None, None, None, "$.payload", f"{r.table} {r.key} {r.column}".strip(),
                            f"{r.check}: {r.reason}", role=ROLE_REJECTION if i == 0 else ROLE_ADDITIONAL))
    return rows


def compute(approved, command, data):
    """The canonical result payload for one request document (bytes), or an exception:
    ExchangeError (input, exit 2), Unsupported (exit 2), Refused (SORT, exit 2), anything else internal."""
    request_bundle, operation = COMMANDS[command]
    schema = approved.fresh().schemas[RULESET]
    doc = schema.decode(data)                                          # INFRA-01 strict reading + generated schema
    if doc.payload["type"] != request_bundle:
        raise _input_error(f"command {command} needs a {request_bundle}, got {doc.payload['type']}", "$.payload.type")
    writer = WriterContext("fixture", approved.digest, fixture_document_sha256=sha256_hex(data), to_command=command)
    checked = sort(approved, tag_bytes(approved, RULESET, doc.payload), writer)      # INFRA-03 SORT of the request
    if not checked.accepted:
        raise Refused(_sort_problems(checked))
    return normalize(schema, operation(checked.payload, Positions(schema, doc.payload)))


def self_check(approved, command, payload):
    """The result must be exactly what TAG then SORT reproduce (S.V2), as STORE will require later."""
    schema = approved.fresh().schemas[RULESET]
    writer = WriterContext("invocation", approved.digest, component=COMPONENT, command=command, run_id=SELF_CHECK_RUN)
    result = sort(approved, tag_bytes(approved, RULESET, payload), writer)
    if not result.accepted or result.document != schema.encode(payload):
        raise RuntimeError(f"the computed result does not pass SORT ({len(result.rejections)} rejections)")


def _write(path, data):
    """Write to a unique temporary file in the same folder, then rename (§F.2.6 E-B.2)."""
    path = pathlib.Path(path)
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(temp, path)
    except BaseException:
        if os.path.exists(temp):
            os.remove(temp)
        raise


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
    """Run one command. artifact_version is "source" for the package, X.Y.Z for a frozen executable."""
    argv = sys.argv[1:] if argv is None else list(argv)
    try:
        command, input_path, output_path = _parse(argv)
    except UsageError as exc:
        print(exc, file=sys.stderr)
        return EXIT_INPUT
    provenance = None
    try:
        data = pathlib.Path(input_path).read_bytes()
    except OSError as exc:
        return _fail(output_path, encode_error(INPUT_ERROR, f"cannot read the input file: {exc.strerror}", "$",
                                               kind=KIND_SCHEMA), EXIT_INPUT, None)
    try:
        provenance = make_provenance(COMPONENT, INTERFACE_VERSION, artifact_version, [("input", sha256_hex(data))])
        approved = approved_container()
    except Exception as exc:                                          # the container itself: never the input's fault
        return _fail(output_path, encode_error("InternalError", f"{type(exc).__name__}: {exc}", "$"), EXIT_INTERNAL, None)
    try:
        payload = compute(approved, command, data)
    except Refused as exc:
        first = exc.problems[0]
        return _fail(output_path, encode_error(INPUT_ERROR, first.message, "$.payload", provenance, kind=KIND_SCHEMA),
                     EXIT_INPUT, problems_to_csv(exc.problems))
    except Unsupported as exc:
        problems = [Problem(KIND_SCHEMA, None, None, None, exc.location, "", exc.message, role=ROLE_REJECTION)]
        return _fail(output_path, encode_error(UNSUPPORTED_INPUT, exc.message, exc.location, provenance,
                                               kind=KIND_SCHEMA), EXIT_INPUT, problems_to_csv(problems))
    except ExchangeError as exc:
        code = exit_code_for(exc)
        problems = explain_rejection(data, approved.fresh().schemas[RULESET].registry) if code == EXIT_INPUT else []
        if code == EXIT_INPUT and not problems:                       # a value or category-E check after decoding
            problems = [Problem(exc.kind, exc.line, exc.column, None, exc.location, "", exc.message,
                                role=ROLE_REJECTION)]
        return _fail(output_path, error_from_exception(exc, provenance), code,
                     problems_to_csv(problems) if problems else None)
    except Exception as exc:
        return _fail(output_path, error_from_exception(exc, provenance), EXIT_INTERNAL, None)
    try:
        self_check(approved, command, payload)
        schema = approved.fresh().schemas[RULESET]
        check_payload(schema, payload)
        out = encode_document(payload, schema.registry, provenance, allowed=set(schema.bundles))
        _write(output_path, out)
    except Exception as exc:                                          # failing to produce our own output is internal
        return _fail(output_path, error_from_exception(exc, provenance), EXIT_INTERNAL, None)
    return EXIT_OK


def _fail(output_path, error_document, code, problems_csv):
    try:
        if problems_csv is not None:
            _write(f"{output_path}.problems.csv", problems_csv)
        _write(output_path, error_document)
    except Exception as exc:
        print(f"could not write the error document: {exc}", file=sys.stderr)
        return EXIT_INTERNAL
    return code


if __name__ == "__main__":
    sys.exit(main())
