"""Tests for the problem locator and CSV problem report.

Expected positions are computed independently: the offending token's offset
is found with str.index / known construction, and line/column come from
splitting the text, not from the scanner.
"""

import csv
import io
import json
import random
import unittest

from machine_exchange import (
    DuplicateKey,
    MalformedJSON,
    NonCanonicalNumber,
    UnsupportedNumber,
    loads_strict,
)
from machine_exchange.locate import (
    CONSTANT,
    CSV_HEADER,
    DUPLICATE_KEY,
    ENCODING,
    FLOAT,
    MINUS_ZERO,
    SYNTAX,
    diagnose_json,
    problems_to_csv,
)


def line_col(text, offset):
    before = text[:offset].split("\n")
    return len(before), len(before[-1]) + 1


class TestLocator(unittest.TestCase):
    def test_paths_and_positions(self):
        text = ('{\n  "payload": {"parts": [{"end": "1/2"}, {"end": 0.5}],\n'
                '    "x": NaN, "y": -0, "parts": 1, "=k": 1e3, "z": -Infinity}\n}')
        found = diagnose_json(text.encode())
        expected = [
            (FLOAT, "$.payload.parts[1].end", text.index("0.5")),
            (CONSTANT, "$.payload.x", text.index("NaN")),
            (MINUS_ZERO, "$.payload.y", text.index("-0,")),
            (DUPLICATE_KEY, "$.payload.parts", text.index('"parts": 1')),
            (FLOAT, '$.payload["=k"]', text.index("1e3")),
            (CONSTANT, "$.payload.z", text.index("-Infinity")),
        ]
        self.assertEqual([(p.kind, p.path, p.offset) for p in found], expected)
        for p, (_, _, off) in zip(found, expected):
            self.assertEqual((p.line, p.column), line_col(text, off))

    def test_strings_are_not_misread(self):
        text = '{"a": "1.5", "b": "NaN, -0, {\\"c\\": 2.5}", "c\\"d": [true, false, null, 10, -3]}'
        self.assertEqual(diagnose_json(text.encode()), [])
        self.assertEqual(loads_strict(text.encode())["c\"d"], [True, False, None, 10, -3])

    def test_escaped_duplicate_keys(self):
        text = '{"a": 1, "\\u0061": 2}'  # same key after decoding
        [p] = diagnose_json(text.encode())
        self.assertEqual((p.kind, p.path, p.offset), (DUPLICATE_KEY, "$.a", text.index('"\\u0061"')))

    def test_nested_duplicate_in_array_of_objects(self):
        text = '[{"k": 1}, {"k": 1, "k": 2}]'
        [p] = diagnose_json(text.encode())
        self.assertEqual((p.kind, p.path), (DUPLICATE_KEY, "$[1].k"))
        self.assertEqual(p.offset, text.rindex('"k"'))

    def test_syntax_encoding_and_bom(self):
        [p] = diagnose_json(b'{"a": 1,, "b": 2}')
        self.assertEqual((p.kind, p.offset), (SYNTAX, 8))
        [p] = diagnose_json(b'[1, 2] x')
        self.assertEqual((p.kind, p.offset), (SYNTAX, 7))
        problems = diagnose_json(b'[1.5, 2')
        self.assertEqual([q.kind for q in problems], [FLOAT, SYNTAX])  # problems before the stop are kept
        [p] = diagnose_json(b'["\xff"]')
        self.assertEqual((p.kind, p.offset), (ENCODING, 2))
        self.assertEqual(diagnose_json(b"\xef\xbb\xbf{}")[0].kind, ENCODING)
        self.assertRaises(TypeError, diagnose_json, "{}")

    def test_loads_strict_errors_now_carry_paths(self):
        cases = [
            (b'{"payload": {"w": [1, 2.25]}}', UnsupportedNumber, "$.payload.w[1]"),
            (b'{"p": {"q": Infinity}}', UnsupportedNumber, "$.p.q"),
            (b'{"p": [0, -0]}', NonCanonicalNumber, "$.p[1]"),
            (b'{"p": {"a": 1, "a": 1}}', DuplicateKey, "$.p.a"),
            (b'{"a": 1, "a": {"b": 2.5}}', UnsupportedNumber, "$.a.b"),  # float met before the dup closes
        ]
        for data, exc_type, path in cases:
            with self.subTest(data=data):
                with self.assertRaises(exc_type) as cm:
                    loads_strict(data)
                self.assertEqual(cm.exception.location, path)
                self.assertIn("line 1, column", cm.exception.message)
        with self.assertRaises(MalformedJSON) as cm:
            loads_strict(b'{\n"a": }')
        self.assertIn("line 2, column 6", cm.exception.message)

    def test_random_injected_problems_are_found_at_their_paths(self):
        rng = random.Random(1127)
        bad_tokens = [(FLOAT, "0.5"), (FLOAT, "1e-3"), (CONSTANT, "NaN"), (CONSTANT, "-Infinity"),
                      (MINUS_ZERO, "-0")]
        for _ in range(300):
            leaves = []

            def build(depth, path):
                if depth == 0 or rng.random() < 0.3:
                    leaves.append(path)
                    return f"<{len(leaves) - 1}>"
                if rng.random() < 0.5:
                    n = rng.randint(1, 3)
                    return "[" + ", ".join(build(depth - 1, f"{path}[{i}]") for i in range(n)) + "]"
                keys = rng.sample(["a", "b", "c_1", "w"], rng.randint(1, 3))
                return "{" + ", ".join(f'"{k}": ' + build(depth - 1, f"{path}.{k}") for k in keys) + "}"

            skeleton = build(4, "$")
            target = rng.randrange(len(leaves))
            kind, token = rng.choice(bad_tokens)
            text = skeleton
            for i in range(len(leaves)):
                text = text.replace(f"<{i}>", token if i == target else rng.choice(['"3/2"', "7", "true"]), 1)
            [p] = diagnose_json(text.encode())
            self.assertEqual((p.kind, p.path), (kind, leaves[target]), text)
            self.assertEqual(p.text, token)
            self.assertEqual((p.line, p.column), line_col(text, p.offset))
            self.assertEqual(text[p.offset:p.offset + len(token)], token)
            json.loads(text, parse_constant=lambda c: None)  # skeleton is valid JSON apart from the token


class TestProblemCSV(unittest.TestCase):
    def test_csv_rows_round_trip(self):
        text = '{"a,b": 0.5, "q\\"x": [NaN]}'
        problems = diagnose_json(text.encode())
        rows = list(csv.reader(io.StringIO(problems_to_csv(problems).decode("utf-8"))))
        self.assertEqual(rows[0], CSV_HEADER)
        self.assertEqual(len(rows), 3)
        col_float = line_col(text, text.index("0.5"))[1]
        col_nan = line_col(text, text.index("NaN"))[1]
        self.assertEqual((col_float, col_nan), (9, 23))  # also counted by hand, character by character
        self.assertEqual(rows[1][:6], ["additional", "float", "1", str(col_float), '$["a,b"]', "0.5"])
        self.assertEqual(rows[2][:6], ["additional", "nan-or-infinity", "1", str(col_nan), '$["q\\"x"][0]', "NaN"])

    def test_spreadsheet_formulas_are_neutralized(self):
        problems = diagnose_json(b'{"=cmd": 1.5, "@x": -0, "+y": -Infinity}')
        rows = list(csv.reader(io.StringIO(problems_to_csv(problems).decode("utf-8"))))[1:]
        for row in rows:
            for cell in row:
                self.assertNotIn(cell[:1], ("=", "+", "-", "@"), row)
        self.assertEqual(rows[1][5], "'-0")
        self.assertEqual(rows[2][5], "'-Infinity")

    def test_empty_report(self):
        self.assertEqual(problems_to_csv([]), b"role,kind,line,column,path,text,message\n")


if __name__ == "__main__":
    unittest.main()
