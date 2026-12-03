"""PROJECT-06: the command-line program (README §G.5.6, §G.4.3). Stage 2.

    python -m project06_divisibility.cli arithmetic --input <file> --output <file>

The plug-in container says what the documents contain and is approved at every start.
The frozen sorter reads, checks and sorts the request and the result.
The accepted stage-1 core does every calculation. Its source commit is
2905be525d646634548c5822fc4599a6f734ff52 and core.py is SHA-256
aebf0d1d4e95f0ff8ad26303334bfef8c95e9acef16c967bd1ebf0d15e84fa2e.

A nonpositive integer value and a duplicate integer id are input errors. The command
does not choose between two cycle-count integers with the same product. A SourceRef on
a request integer, including a PROJECT-03 or PROJECT-04 source, is copied onto the rows
derived from that integer. A pair check also receives the source of its two endpoints
and, when one cycle-count integer is selected, that integer's source. An unselected
cycle-count integer is not copied onto the pair check. The source identity is not
rewritten. The copy uses PROJECT-04's accepted consolidation functions.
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
from project02_uniform_fitting import UnsupportedInput
from project04_row1_boundaries.cli import (_conflict_text, _forward, _key_identity, _relationship)

from . import adapter, core

COMPONENT = "P06"
INTERFACE_VERSION = "0.2.0"
RULESET = "project06.io"
CONTAINER = pathlib.Path(__file__).resolve().parent / "container"
RULES_FILE, REFERENCE_FILE = "project06_rules.json", "project06_reference.json"
RULES_SHA256 = "28fbdd72b3138cc59dc0ae6c7041eafe6442bd2db4902d41070403e1dab8364f"
REFERENCE_SHA256 = "81b9ac75b8943b08366bbf9f2dd881014311e885a559cdfe27f649b9915ccecf"
SOURCE_COMMIT = "2905be525d646634548c5822fc4599a6f734ff52"
CORE_SHA256 = "aebf0d1d4e95f0ff8ad26303334bfef8c95e9acef16c967bd1ebf0d15e84fa2e"
MAX_DIGITS = 4000
_LIMIT = 10 ** MAX_DIGITS
SELF_CHECK_RUN = "0" * 32
USAGE = "usage: python -m project06_divisibility.cli arithmetic --input <file> --output <file>"

_DERIVED = (
    ("Integer", ("integer_id",), "integers"),
    ("Divisor", ("integer_id", "d"), "divisors"),
    ("PrimePower", ("integer_id", "p"), "prime_powers"),
    ("Class", ("integer_id",), "classes"),
    ("FactorPair", ("integer_id", "a"), "factor_pairs"),
    ("CoprimePair", ("integer_id", "a"), "coprime_pairs"),
    ("SquareFactor", ("integer_id", "d", "u"), "square_factors"),
    ("AffineStructure", ("integer_id", "j"), "affine_structures"),
)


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
    if "P06.E1" not in text:
        text = f"{text} (P06.E1)"
    raise _input_error(text, location) from None


def _by(rows, *names):
    return sorted(rows, key=lambda row: tuple(row[name] for name in names))


def _text(column, value):
    return {"type": "KeyPart", "column": column, "text": value}


def _int(column, value):
    return {"type": "KeyPart", "column": column, "int": value}


def _key(row, names):
    return [_text(name, row[name]) if isinstance(row[name], str) else _int(name, row[name]) for name in names]


def _integer_key(integer_id):
    return _key_identity([_text("integer_id", integer_id)])


def _pair_row(check):
    row = {
        "type": "PairCheck",
        "pair_id": check.pair_id,
        "m_id": check.m_id,
        "n_id": check.n_id,
        "coprime": check.coprime,
        "product": check.product,
        "cycle_count_supplied": check.product_integer_id is not None,
    }
    if check.product_integer_id is not None:
        row["product_integer_id"] = check.product_integer_id
        row["is_coprime_pair_of_product"] = check.is_coprime_pair_of_product
    return row


def _result_of(outcome):
    integers = [{"type": "Integer", "integer_id": item.integer_id, "value": item.value, "role": item.role}
                for item in outcome.integers]
    divisors = [{"type": "Divisor", "integer_id": row.integer_id, "d": row.d} for row in outcome.divisors]
    powers = [{"type": "PrimePower", "integer_id": row.integer_id, "p": row.p, "exponent": row.exponent}
              for row in outcome.prime_powers]
    classes = [{"type": "Class", "integer_id": row.integer_id, "class": row.classification, "tau": row.tau,
                "omega": row.omega, "b": row.B, "squarefree": row.squarefree} for row in outcome.classes]
    factors = [{"type": "FactorPair", "integer_id": row.integer_id, "a": row.a, "b": row.b}
               for row in outcome.factor_pairs]
    coprime = [{"type": "CoprimePair", "integer_id": row.integer_id, "a": row.a, "b": row.b}
               for row in outcome.coprime_pairs]
    squares = [{"type": "SquareFactor", "integer_id": row.integer_id, "d": row.d, "u": row.u, "v": row.v}
               for row in outcome.square_factors]
    affine = [{"type": "AffineStructure", "integer_id": row.integer_id, "j": row.J, "c": row.c}
              for row in outcome.affine_structures]
    checks = [_pair_row(row) for row in outcome.pair_checks]
    return {
        "type": "ArithmeticResult",
        "integers": _by(integers, "integer_id"),
        "divisors": _by(divisors, "integer_id", "d"),
        "prime_powers": _by(powers, "integer_id", "p"),
        "classes": _by(classes, "integer_id"),
        "factor_pairs": _by(factors, "integer_id", "a"),
        "coprime_pairs": _by(coprime, "integer_id", "a"),
        "square_factors": _by(squares, "integer_id", "d", "u"),
        "affine_structures": _by(affine, "integer_id", "j"),
        "pair_checks": _by(checks, "pair_id"),
    }


def _bindings(payload, result):
    bindings = []
    for row in payload["integers"]:
        source = ("Integer", _integer_key(row["integer_id"]))
        for table, names, field in _DERIVED:
            for item in result[field]:
                if item["integer_id"] == row["integer_id"]:
                    bindings.append((*source, table, _key(item, names)))
        for item in result["pair_checks"]:
            named = {item["m_id"], item["n_id"]}
            if item["cycle_count_supplied"]:
                named.add(item["product_integer_id"])
            if row["integer_id"] in named:
                bindings.append((*source, "PairCheck", _key(item, ("pair_id",))))
    return bindings


def _carry(payload, result, bindings):
    """Copy each request integer's sources onto the rows derived from it.

    A pair check is derived from its endpoints and from the one selected product integer.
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


def arithmetic_command(payload, at):
    integers = [(row["integer_id"], row["value"], row["role"]) for row in payload["integers"]]
    pairs = [(row["pair_id"], row["m_id"], row["n_id"]) for row in payload.get("pairs", ())]
    try:
        outcome = core.arithmetic(integers, pairs)
    except UnsupportedInput as exc:
        raise Unsupported(str(exc), at.row("integers", payload["integers"][0]["integer_id"])) from None
    except ValueError as exc:
        _e1(exc, "$.payload.integers")
    result = _result_of(outcome)
    _carry(payload, result, _bindings(payload, result))
    return result


COMMANDS = {"arithmetic": ("ArithmeticRequest", arithmetic_command)}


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
