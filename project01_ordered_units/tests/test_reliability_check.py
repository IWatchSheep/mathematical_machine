"""Tests for the reliability-check helpers (no subprocesses are started)."""

import unittest

from project01_ordered_units.reliability_check import (
    DEFAULT_RUNS,
    REFERENCE_FINGERPRINT,
    is_sha256_hex,
    parse_runs,
)


class TestParseRuns(unittest.TestCase):
    def test_default_and_valid(self):
        self.assertEqual(parse_runs([]), DEFAULT_RUNS)
        self.assertEqual(parse_runs(["1"]), 1)
        self.assertEqual(parse_runs(["5"]), 5)
        self.assertEqual(parse_runs([" 3 "]), 3)

    def test_rejects_zero_negative_and_non_integers(self):
        for bad in (["0"], ["-1"], ["-5"], ["2.5"], ["abc"], [""], ["1e3"], ["3", "4"]):
            with self.subTest(argv=bad):
                self.assertRaises(ValueError, parse_runs, bad)


class TestFingerprintFormat(unittest.TestCase):
    def test_reference_is_well_formed(self):
        self.assertTrue(is_sha256_hex(REFERENCE_FINGERPRINT))

    def test_rejects_malformed(self):
        good = REFERENCE_FINGERPRINT
        for bad in (good[:-1], good + "0", good.upper(), "g" + good[1:], "",
                    " " + good[1:], None, 123):
            with self.subTest(value=bad):
                self.assertFalse(is_sha256_hex(bad))


if __name__ == "__main__":
    unittest.main()
