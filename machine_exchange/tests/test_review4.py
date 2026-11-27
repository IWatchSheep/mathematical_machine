"""Regression tests for ChatGPT's review-4 findings D1-D4 (INFRA-01).

D4 uses the real Python json parser as the oracle: hooks that record which
token or key the parser stops at, compared with the locator's replay.
"""

import csv
import io
import json
import random
import unittest
from fractions import Fraction

from machine_exchange import (
    ERROR_REGISTRY,
    RATIONAL,
    DuplicateKey,
    ExchangeError,
    MalformedJSON,
    ObjectSchema,
    Registry,
    UnsupportedNumber,
    decode_document,
    diagnose_json,
    encode_document,
    error_from_exception,
    explain_rejection,
    loads_strict,
    parser_first,
    problems_to_csv,
    safe_text,
)

REG = Registry("test.review4", "1.0.0", [ObjectSchema("Interval", {"start": RATIONAL, "end": RATIONAL})])


def line_col(text, offset):
    before = text[:offset].split("\n")
    return len(before), len(before[-1]) + 1


def csv_rows(problems):
    return list(csv.reader(io.StringIO(problems_to_csv(problems).decode("utf-8"))))


class TestD1BomCoordinates(unittest.TestCase):
    def test_positions_count_the_bom(self):
        data = b"\xef\xbb\xbf" + b'{"a":1.5}'
        text = data.decode("utf-8")  # includes U+FEFF at offset 0
        bom, flt = diagnose_json(data)
        self.assertEqual((bom.kind, bom.offset, bom.line, bom.column), ("encoding", 0, 1, 1))
        self.assertEqual(flt.offset, text.index("1.5"))
        self.assertEqual((flt.line, flt.column), line_col(text, text.index("1.5")))
        self.assertEqual((flt.line, flt.column), (1, 7))  # counted by hand: BOM { " a " : 1

    def test_multiline_after_bom(self):
        data = b"\xef\xbb\xbf" + b'{\n "a": [1,\n  NaN]}'
        text = data.decode("utf-8")
        nan = [p for p in diagnose_json(data) if p.kind == "nan-or-infinity"][0]
        self.assertEqual((nan.line, nan.column), line_col(text, text.index("NaN")))
        self.assertEqual((nan.line, nan.column), (3, 3))


class TestD2CompleteReports(unittest.TestCase):
    def test_lone_surrogate_value_is_reported(self):
        data = b'{"x":"\\ud800"}'
        self.assertRaises(MalformedJSON, loads_strict, data)
        [p] = diagnose_json(data)
        self.assertEqual((p.kind, p.path, p.offset), ("lone-surrogate", "$.x", 5))
        rows = explain_rejection(data)
        self.assertEqual(rows[0].role, "rejection")
        self.assertEqual((rows[0].kind, rows[0].path), ("lone-surrogate", "$.x"))
        self.assertEqual((rows[0].line, rows[0].column), (1, 6))  # placed at its value

    def test_every_rejection_gives_a_nonempty_report(self):
        good = encode_document({"type": "Interval", "start": 0, "end": Fraction(1, 2)}, REG)
        bad_inputs = {
            "encoding": b'{"a":"\xff"}',
            "syntax": b'{"a":}',
            "lone-surrogate": b'["\\udc00"]',
            "float": b'[0.5]',
            "duplicate-key": b'{"k":1,"k":2}',
            "number-too-large": b"[" + b"9" * 5000 + b"]",
            "rational": good.replace(b'"1/2"', b'"2/4"'),
            "schema": good.replace(b'"start":"0",', b''),
            "version": good.replace(b'"schema_version":"1.0.0"', b'"schema_version":"9.9.9"'),
        }
        for kind, data in bad_inputs.items():
            with self.subTest(kind=kind):
                rows = explain_rejection(data, REG)
                self.assertTrue(rows, "report must not be empty")
                self.assertEqual(rows[0].role, "rejection")
                self.assertEqual(rows[0].kind, kind)
                self.assertTrue(rows[0].message)
                self.assertEqual(csv_rows(rows)[1][0], "rejection")
        self.assertEqual(explain_rejection(good, REG), [])

    def test_schema_error_is_placed_at_its_value(self):
        good = encode_document({"type": "Interval", "start": 0, "end": Fraction(1, 2)}, REG)
        data = good.replace(b'"1/2"', b'"2/4"')
        text = data.decode("utf-8")
        first = explain_rejection(data, REG)[0]
        self.assertEqual((first.kind, first.path), ("rational", "$.payload.end"))
        self.assertEqual((first.line, first.column), line_col(text, text.index('"2/4"')))

    def test_unknown_positions_are_unknown_not_invented(self):
        good = encode_document({"type": "Interval", "start": 0, "end": Fraction(1, 2)}, REG)
        rows = explain_rejection(good, REG, require_provenance=True)  # nothing in the text to point at
        self.assertEqual(rows[0].kind, "provenance")
        self.assertIsNone(rows[0].line)
        self.assertEqual(csv_rows(rows)[1][2:4], ["unknown", "unknown"])
        [enc] = explain_rejection(b'["\xff"]')
        self.assertIsNone(enc.line)

    def test_syntax_stop_is_stated(self):
        rows = explain_rejection(b'[1.5, 2.5, }, 3.5]')
        kinds = [r.kind for r in rows]
        self.assertEqual(kinds[0], "float")         # the parser's own rejection
        self.assertIn("syntax", kinds)               # where scanning stopped
        self.assertNotIn("3.5", [r.text for r in rows])  # after the stop: not checked, not claimed
        syntax = [r for r in rows if r.kind == "syntax"][0]
        self.assertIn("nothing after this point was checked", syntax.message)


class TestD3SafeDiagnostics(unittest.TestCase):
    def test_surrogate_key_with_float(self):
        data = b'{"\\ud800":1.5}'
        with self.assertRaises(UnsupportedNumber) as cm:
            loads_strict(data)
        exc = cm.exception
        self.assertEqual(exc.location, '$["\\ud800"]')  # escaped spelling, plain ASCII
        doc = decode_document(error_from_exception(exc), ERROR_REGISTRY, require_canonical=True)
        self.assertEqual(doc.payload["location"], '$["\\ud800"]')
        self.assertEqual(doc.payload["kind"], "float")
        csv_bytes = problems_to_csv(explain_rejection(data))
        csv_bytes.decode("utf-8")  # encodable
        self.assertIn('\\ud800', csv_bytes.decode("utf-8"))

    def test_every_output_is_encodable_for_hostile_keys(self):
        hostile = [b'{"\\ud800\\udfff\\ud801":-0}', b'{"\\udc00":{"\\udc00":1,"\\udc00":2}}',
                   b'{"=\\ud800":NaN}', b'[{"\\ud83d\\ude00\\ud800":1e5}]']
        for data in hostile:
            with self.subTest(data=data):
                with self.assertRaises(ExchangeError) as cm:
                    loads_strict(data)
                error_from_exception(cm.exception).decode("utf-8")
                problems_to_csv(explain_rejection(data)).decode("utf-8")
                problems_to_csv(diagnose_json(data)).decode("utf-8")

    def test_safe_text_and_fallback(self):
        self.assertEqual(safe_text("a\ud800b"), "a\\ud800b")
        self.assertEqual(safe_text("\U0001F600"), "\U0001F600")  # valid characters untouched

        class Unprintable(Exception):
            def __str__(self):
                raise RuntimeError("cannot print")
        doc = decode_document(error_from_exception(Unprintable()), ERROR_REGISTRY)
        self.assertEqual(doc.payload["category"], "InternalError")

    def test_original_error_survives_a_broken_locator(self):
        from machine_exchange import locate
        original = locate._scan
        locate._scan = lambda data: (_ for _ in ()).throw(RuntimeError("locator broken"))
        try:
            with self.assertRaises(UnsupportedNumber) as cm:
                loads_strict(b'{"a":0.5}')
            self.assertEqual(cm.exception.location, "$")  # unplaced, but still reported
            rows = explain_rejection(b'{"a":0.5}')
            self.assertEqual((rows[0].role, rows[0].kind), ("rejection", "float"))
        finally:
            locate._scan = original


class _Stop(Exception):
    pass


def oracle_first(text):
    """(kind, token) of the problem Python's json parser stops at."""
    def pairs(ps):
        seen = set()
        for k, _ in ps:
            if k in seen:
                raise _Stop(("duplicate-key", k))
            seen.add(k)
        return dict(ps)

    def flt(t):
        raise _Stop(("float", t))

    def const(t):
        raise _Stop(("nan-or-infinity", t))

    def integer(t):
        if t == "-0":
            raise _Stop(("minus-zero", t))
        return int(t)
    try:
        json.loads(text, object_pairs_hook=pairs, parse_float=flt, parse_constant=const, parse_int=integer)
    except _Stop as s:
        return s.args[0]
    return None


class TestD4ParserOrder(unittest.TestCase):
    def test_review_example(self):
        data = b'{"a":1,"a":2,"b":{"x":1,"x":2}}'
        self.assertEqual(oracle_first(data.decode()), ("duplicate-key", "x"))
        first = parser_first(data)
        self.assertEqual((first.kind, first.path, first.token), ("duplicate-key", "$.b.x", "x"))
        with self.assertRaises(DuplicateKey) as cm:
            loads_strict(data)
        self.assertEqual(cm.exception.location, "$.b.x")
        self.assertIn("'x'", cm.exception.message)
        self.assertEqual([p.path for p in diagnose_json(data)], ["$.a", "$.b.x"])  # file order

    def test_random_documents_against_the_real_parser(self):
        rng = random.Random(4)
        for trial in range(400):
            counter = iter(range(10 ** 6))
            where = {}

            def leaf(path):
                r = rng.random()
                if r < 0.15:
                    tok = f"{next(counter)}.5"
                    where[("float", tok)] = path
                    return tok
                if r < 0.2 and ("nan-or-infinity", "NaN") not in where:
                    where[("nan-or-infinity", "NaN")] = path
                    return "NaN"
                if r < 0.25 and ("minus-zero", "-0") not in where:
                    where[("minus-zero", "-0")] = path
                    return "-0"
                return rng.choice(["7", '"s"', "true", "null"])

            def build(depth, path):
                if depth == 0 or rng.random() < 0.25:
                    return leaf(path)
                if rng.random() < 0.4:
                    return "[" + ",".join(build(depth - 1, f"{path}[{i}]") for i in range(rng.randint(1, 3))) + "]"
                members = []
                for k in rng.sample(["a", "b", "c", "d"], rng.randint(1, 3)):
                    members.append(f'"{k}":' + build(depth - 1, f"{path}.{k}"))
                if rng.random() < 0.3:
                    dup = f"dup{next(counter)}"
                    where[("duplicate-key", dup)] = f"{path}.{dup}"
                    members.insert(rng.randint(0, len(members)), f'"{dup}":1')
                    members.insert(rng.randint(0, len(members)), f'"{dup}":2')
                return "{" + ",".join(members) + "}"

            text = build(4, "$")
            expected = oracle_first(text)
            found = parser_first(text.encode())
            with self.subTest(trial=trial, text=text):
                if expected is None:
                    self.assertTrue(found is None or found.kind == "lone-surrogate")
                    continue
                self.assertEqual((found.kind, found.token), expected)
                self.assertEqual(found.path, where[expected])
                with self.assertRaises(ExchangeError) as cm:
                    loads_strict(text.encode())
                self.assertEqual(cm.exception.location, where[expected])


if __name__ == "__main__":
    unittest.main()
