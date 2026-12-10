"""PROJECT-02: the command-line program (README §G.5.2, §G.4.3, §F.2.6). Stage 2.

    project02 <command> --input <dir>/input.json --output <dir>/output.json

Commands: fit-rows, fit-set, skeleton.

Three responsibilities, none duplicated (the PROJECT-01 pattern):
- the plug-in container (container/project02_rules.json, project02_reference.json; trusted digests below)
  says what the documents contain; it is approved at every start (INFRA-03 approve_rules);
- the frozen sorter reads, checks and sorts the request (generated schema, TAG, SORT) and the result;
- the accepted stage-1 core (core.py, protected fingerprint 2a92e8f7...) does every calculation.

This module adds only the wire-level and mathematical conditions the rule language cannot express (category E):
P02.E1 (index gaps, a row without sounds, overlapping groups, phase uniqueness for skeleton), the `modes` list
(non-empty, no repeats), generated identity lengths, and the exchange-size limit C7. Every location is the
row's ORIGINAL position in the request (the PROJECT-01 P01-R1 lesson), also for SORT rejections.
PROJECT-01's accepted CLI helpers are reused by import (atomic writing, error output, original positions).
"""

import pathlib
import re
import sys
from fractions import Fraction

from machine_exchange import (EXIT_INPUT, EXIT_INTERNAL, EXIT_OK, INPUT_ERROR, KIND_SCHEMA, UNSUPPORTED_INPUT,
                              ExchangeError, Problem, SchemaError, encode_document, encode_error,
                              error_from_exception, exit_code_for, explain_rejection, make_provenance,
                              problems_to_csv, sha256_hex)
from machine_exchange.locate import ROLE_ADDITIONAL, ROLE_REJECTION
from machine_sorter import WriterContext, approve_rules, normalize, sort, tag_bytes
from machine_sorter.generator import check_payload
from machine_sorter.sorter import key_text
from project01_ordered_units.cli import Positions, Refused, Unsupported, _fail, _write

from . import core

COMPONENT = "P02"
INTERFACE_VERSION = "1.0.0"
RULESET = "project02.io"
CONTAINER = pathlib.Path(__file__).resolve().parent / "container"
RULES_FILE, REFERENCE_FILE = "project02_rules.json", "project02_reference.json"
# Trusted configuration: the SHA-256 of the canonical rule document and reference (container/make_container.py).
RULES_SHA256 = "80aaea1790c83e2e830a5f3533770a6f03085728fbb7d2003828c572e7c535ca"
REFERENCE_SHA256 = "e3a28d38e742f86ad4899c74763f13a1cdd26348e8152b802c80b083d087ed20"
# C7 (engineering decision): every integer and every numerator and denominator of a result stays at most
# this many decimal digits, well inside INFRA-01's limit (4300). A request whose exact answer is larger is
# refused as UnsupportedInput, never rounded and never reported as an internal failure.
MAX_DIGITS = 4000
_LIMIT = 10 ** MAX_DIGITS
_INDEX = re.compile(r"\[(\d+)\]$")
SELF_CHECK_RUN = "0" * 32
USAGE = "usage: project02 <command> --input <file> --output <file>; commands: fit-rows, fit-set, skeleton"


class UsageError(Exception):
    pass


def _original(at, field, *key):
    """The ORIGINAL index (int) of a request row, from its location path."""
    return int(_INDEX.search(at.row(field, *key)).group(1))


def _input_error(message, location):
    """P02.E1 / P02.E2: InputError / schema at the JSON path of the offending value."""
    return SchemaError(message, location)


def approved_container(folder=CONTAINER):
    folder = pathlib.Path(folder)
    return approve_rules((folder / RULES_FILE).read_bytes(), (folder / REFERENCE_FILE).read_bytes(),
                         trusted_digest=RULES_SHA256, trusted_reference_digest=REFERENCE_SHA256)


# ---------------------------------------------------------------------------- rows from the wire tables
def _rows(payload, at):
    """RowData for every Row, from the Sound table (P02.E1 checks; the core checks overlap and end > start)."""
    sounds = {}
    for s in payload["sounds"]:
        sounds.setdefault(s["row_id"], []).append(s)
    out = {}
    for r in payload["rows"]:
        rid, where = r["row_id"], at.row("rows", r["row_id"])
        mine = sounds.get(rid, [])          # a row without sounds is refused by the core (RowData), below
        groups = {}
        for s in mine:
            groups.setdefault(s["group_index"], []).append(s)
        _contiguous(sorted(groups), mine, "group_index", f"group indices of row {rid}", at)
        built = []
        for g in sorted(groups):
            members = sorted(groups[g], key=lambda s: s["sound_index"])
            _contiguous([s["sound_index"] for s in members], members, "sound_index",
                        f"sound indices of row {rid}, group {g}", at)
            built.append(tuple(core.Interval(s["start"], s["end"]) for s in members))
        try:
            out[rid] = core.RowData(rid, tuple(built))
        except ValueError as exc:            # no sounds, overlapping groups (P02.E1, P02.V7, AR-2)
            raise _input_error(f"{exc} (P02.E1)", where) from None
    return out


def _contiguous(indices, sounds, column, what, at):
    """indices (sorted, distinct) must be 0 ... k-1; otherwise point at the first sound that skips one."""
    expected = list(range(len(indices)))
    if indices == expected:
        return
    missing = next(i for i, j in zip(expected, indices) if i != j)
    culprit = min((s for s in sounds if s[column] > missing),
                  key=lambda s: _original(at, "sounds", s["row_id"], s["group_index"], s["sound_index"]))
    raise _input_error(f"{what} are not 0 ... k-1: {indices} misses {missing} (P02.E1)",
                       at.row("sounds", culprit["row_id"], culprit["group_index"], culprit["sound_index"])
                       + f".{column}")


def _modes(payload):
    modes = payload["modes"]
    if not modes:
        raise _input_error("modes must name at least one fitting mode (G or S)", "$.payload.modes")
    if len(set(modes)) != len(modes):
        raise _input_error(f"modes {modes} repeat a mode", "$.payload.modes")
    return [core.FitMode(m) for m in sorted(modes)]


def _id(text, where):
    if len(text) > 64:
        raise _input_error(f"the generated identity {text!r} is longer than 64 characters "
                           "(choose a shorter identifier)", where)
    return text


# ---------------------------------------------------------------------------- result rows
def _fit_rows(set_id, mode, points, fitted, row_id=None):
    """Boundary, Fit, Lattice, Membership and Gap rows of one boundary set, from the core's results."""
    out = {"boundaries": [{"type": "Boundary", "set_id": set_id, "boundary_index": i, "t": p}
                          for i, p in enumerate(points)],
           "fits": [], "lattices": [], "memberships": [], "gaps": []}
    fit = {"type": "Fit", "set_id": set_id, "mode": mode.value}
    if row_id is not None:
        fit["row_id"] = row_id
    if isinstance(fitted, core.Fitted):
        lat = fitted.lattice
        fit.update(status="fitted", lattice_id=set_id)
        out["lattices"].append({"type": "Lattice", "lattice_id": set_id, "width": lat.width, "offset": lat.offset})
        out["memberships"] = [{"type": "Membership", "set_id": set_id, "boundary_index": i, "native_index": k}
                              for i, k in enumerate(core.native_indices(points, lat))]
        out["gaps"] = [{"type": "Gap", "set_id": set_id, "gap_index": i, "gap": g, "multiple": m}
                       for i, (g, m) in enumerate(core.gaps(points, lat))]
    else:
        fit.update(status="unconstrained", reason=fitted.reason)
    out["fits"].append(fit)
    return out


def _merge(result, parts):
    for key, rows in parts.items():
        result[key].extend(rows)


# ---------------------------------------------------------------------------- the three commands
def fit_rows(payload, at):
    """OP.BOUNDARIES and OP.FIT for every row in every requested mode; Row and Sound copied (I-04, I-18)."""
    modes = _modes(payload)
    rows = _rows(payload, at)
    result = {"type": "FitRowsResult", "rows": [dict(r) for r in payload["rows"]],
              "sounds": [dict(s) for s in payload["sounds"]], "groups": [], "boundaries": [], "fits": [],
              "lattices": [], "memberships": [], "gaps": []}
    for rid, row in rows.items():
        for span in core.group_spans(row):
            result["groups"].append({"type": "Group", "row_id": rid, "group_index": span.group_index,
                                     "span_start": span.start, "span_end": span.end})
        for mode in modes:
            fitted = core.fit(row, mode)
            _id(fitted.set_id, at.row("rows", rid) + ".row_id")
            _merge(result, _fit_rows(fitted.set_id, mode, core.boundaries(row, mode), fitted, row_id=rid))
    return result


def fit_set(payload, at):
    """OP.FIT for each supplied set, with its EXPLICIT wire mode (never the Python default)."""
    result = {"type": "FitSetResult", "fits": [], "boundaries": [], "lattices": [], "memberships": [], "gaps": []}
    for s in payload["sets"]:
        mode = core.FitMode(s["mode"])                    # required by the schema; no default is ever used
        fitted = core.fit_set(s["set_id"], tuple(s["points"]), mode)
        _merge(result, _fit_rows(s["set_id"], mode, tuple(s["points"]), fitted))
    return result


def skeleton(payload, at):
    """OP.SKELETON for every row (G-fit): the GroupSkeleton, its P01 Chain and its group and gap blocks."""
    seen = {}
    for r in sorted(payload["rows"], key=lambda r: _original(at, "rows", r["row_id"])):   # as written (C5)
        if r["phase"] in seen:
            raise _input_error(f"phase {r['phase']} is used by rows {seen[r['phase']]} and {r['row_id']}; "
                               "a skeleton request has at most one row per phase (P02.E1)",
                               at.row("rows", r["row_id"]) + ".phase")
        seen[r["phase"]] = r["row_id"]
    rows = _rows(payload, at)
    result = {"type": "SkeletonResult", "skeletons": [], "chains": [], "blocks": []}
    for rid, row in rows.items():
        sk = core.skeleton(row)
        chain_id = _id(f"{rid}.skeleton", at.row("rows", rid) + ".row_id")
        result["skeletons"].append({"type": "GroupSkeleton", "row_id": rid, "chain_id": chain_id})
        result["chains"].append({"type": "Chain", "chain_id": chain_id, "n": sk.chain.n, "cuts": list(sk.chain.cuts)})
        for b in sk.blocks:
            block = {"type": "SkeletonBlock", "row_id": rid, "block_index": b.block_index, "kind": b.kind,
                     "length": b.length}
            if b.kind == "group":
                block["group_index"] = b.group_index
            result["blocks"].append(block)
    return result


COMMANDS = {
    "fit-rows": ("FitRowsRequest", fit_rows),
    "fit-set": ("FitSetRequest", fit_set),
    "skeleton": ("SkeletonRequest", skeleton),
}


# ---------------------------------------------------------------------------- one request
def _sort_problems(schema, payload, result):
    """SORT rejections as problem rows, each located at its row's ORIGINAL position when it can be found."""
    bundle = schema.bundles[payload["type"]]
    rows = []
    for i, r in enumerate(result.rejections):
        path = "$.payload"
        for f in bundle.fields.values():
            if f.kind == "table" and f.table == r.table and f.name in payload:
                spec = schema.tables[f.table]
                for j, row in enumerate(payload[f.name]):
                    if key_text(spec.key, tuple(row.get(k) for k in spec.key)) == r.key:
                        path = f"$.payload.{f.name}[{j}]" + _column_suffix(r.column)
                        break
        rows.append(Problem(KIND_SCHEMA, None, None, None, path, f"{r.table} {r.key} {r.column}".strip(),
                            f"{r.check}: {r.reason}", role=ROLE_REJECTION if i == 0 else ROLE_ADDITIONAL))
    return rows


def _column_suffix(column):
    """'.col' for one column; a foreign key's column list '[a]' gives '.a', '[a, b]' gives no suffix (run 12)."""
    if not column:
        return ""
    if column.startswith("["):
        names = [c.strip() for c in column.strip("[]").split(",") if c.strip()]
        return f".{names[0]}" if len(names) == 1 else ""
    return f".{column}"


def _too_large(value):
    """True if any integer, numerator or denominator has more than MAX_DIGITS digits (numeric test: no str())."""
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return abs(value) >= _LIMIT
    if isinstance(value, Fraction):
        return _too_large(value.numerator) or _too_large(value.denominator)
    if isinstance(value, dict):
        return any(_too_large(v) for v in value.values())
    if isinstance(value, list):
        return any(_too_large(v) for v in value)
    return False


def compute(approved, command, data):
    """The canonical result payload for one request (bytes), or an exception: ExchangeError (input, exit 2),
    Unsupported (exit 2), Refused (SORT, exit 2), anything else internal (exit 1)."""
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
        raise Unsupported(f"the exact result has a number of more than {MAX_DIGITS} digits (C7)", "$.payload")
    return result


def self_check(approved, command, payload):
    """The result must be exactly what TAG then SORT reproduce (S.V2), as STORE will require."""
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
    """Run one command. artifact_version is "source" for the package, X.Y.Z for a frozen executable."""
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
        out = encode_document(payload, schema.registry, provenance, allowed=set(schema.bundles))
        _write(output_path, out)
    except Exception as exc:
        return _fail(output_path, error_from_exception(exc, provenance), EXIT_INTERNAL, None)
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
