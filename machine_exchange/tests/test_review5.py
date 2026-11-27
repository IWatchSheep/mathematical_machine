"""Regression tests for ChatGPT's review-5 findings (INFRA-01 diagnostics).

1. Separate occurrences sharing kind, path and token must all be reported.
2. A rejection that matches exactly one located occurrence gets its position;
   an ambiguous match keeps the position unknown and drops nothing.
"""

import random
import unittest
from collections import Counter

from machine_exchange import diagnose_json, explain_rejection, loads_strict
from machine_exchange import locate
from machine_exchange.errors import ExchangeError

RAW_KINDS = {"float", "nan-or-infinity", "minus-zero", "duplicate-key", "lone-surrogate",
             "number-too-large", "syntax", "encoding"}


class TestOccurrences(unittest.TestCase):
    def test_key_repeated_three_times(self):
        rows = explain_rejection(b'{"a":1,"a":2,"a":3}')
        self.assertEqual([(r.role, r.kind, r.column) for r in rows],
                         [("rejection", "duplicate-key", 8), ("additional", "duplicate-key", 14)])

    def test_key_repeated_four_times(self):
        rows = explain_rejection(b'{"a":1,"a":2,"a":3,"a":4}')
        self.assertEqual([(r.role, r.column) for r in rows],
                         [("rejection", 8), ("additional", 14), ("additional", 20)])

    def test_same_float_text_at_different_places(self):
        rows = explain_rejection(b'[0.5, 0.5, {"x": 0.5}]')
        self.assertEqual([(r.role, r.path, r.column) for r in rows],
                         [("rejection", "$[0]", 2), ("additional", "$[1]", 7), ("additional", "$[2].x", 18)])


class TestPositionPropagation(unittest.TestCase):
    def test_lone_surrogate_key_gets_its_position(self):
        rows = explain_rejection(b'{"\\ud800":1}')
        self.assertEqual(len(rows), 1)  # the located occurrence IS the rejection
        r = rows[0]
        self.assertEqual((r.role, r.kind, r.path, r.line, r.column),
                         ("rejection", "lone-surrogate", '$["\\ud800"]', 1, 2))
        self.assertEqual(r.message, "key contains a lone surrogate")

    def test_key_and_value_surrogates_are_distinguished(self):
        rows = explain_rejection(b'{"\\ud800":"\\udc01"}')
        self.assertEqual([(r.role, r.column, r.message) for r in rows], [
            ("rejection", 2, "key contains a lone surrogate"),
            ("additional", 11, "string contains a lone surrogate"),
        ])

    def test_lone_surrogate_value_matches_its_occurrence(self):
        rows = explain_rejection(b'{"a":["ok","\\udfff"]}')
        self.assertEqual([(r.role, r.path, r.column) for r in rows], [("rejection", "$.a[1]", 12)])

    def test_ambiguous_match_keeps_unknown_and_drops_nothing(self):
        twin = lambda off: locate.Problem("lone-surrogate", 1, off + 1, off, "$.x", '"?"', "m",
                                          token=("value", "\ud800"))
        original = locate._scan
        locate._scan = lambda data: ([(5, twin(5)), (9, twin(9))], {"$.x": 5}, None)
        try:
            rows = explain_rejection(b'{"x":"\\ud800"}')
        finally:
            locate._scan = original
        self.assertEqual(rows[0].role, "rejection")
        self.assertIsNone(rows[0].line)          # two candidates: not guessed
        self.assertEqual([r.offset for r in rows[1:]], [5, 9])  # both kept


class TestNoProblemLostOrDuplicated(unittest.TestCase):
    def test_random_documents(self):
        rng = random.Random(5)
        bad = ["0.5", "NaN", "-0", "1e2", '"\\ud800"']
        checked = 0
        for trial in range(300):
            def build(depth):
                if depth == 0 or rng.random() < 0.3:
                    return rng.choice(bad) if rng.random() < 0.3 else rng.choice(["1", '"s"', "true"])
                if rng.random() < 0.4:
                    return "[" + ",".join(build(depth - 1) for _ in range(rng.randint(1, 3))) + "]"
                keys = [rng.choice(["a", "b", "\\udc00"]) for _ in range(rng.randint(1, 4))]  # repeats likely
                return "{" + ",".join(f'"{k}":{build(depth - 1)}' for k in keys) + "}"

            data = build(3).encode()
            try:
                loads_strict(data)
                continue
            except ExchangeError as exc:
                kind = exc.kind
            rows = explain_rejection(data)
            scanned = diagnose_json(data)
            with self.subTest(trial=trial, data=data):
                self.assertEqual(rows[0].role, "rejection")
                self.assertEqual(rows[0].kind, kind)
                self.assertIn(kind, RAW_KINDS)
                if rows[0].offset is not None:  # matched: every scanned problem exactly once
                    self.assertEqual(Counter(r.offset for r in rows), Counter(p.offset for p in scanned))
                else:  # unmatched: all scanned problems kept as additional rows
                    self.assertEqual(Counter(r.offset for r in rows[1:]), Counter(p.offset for p in scanned))
                checked += 1
        self.assertGreater(checked, 100)


if __name__ == "__main__":
    unittest.main()
