"""Regression tests for review 9: the Author's row-and-column solution.

Three successful invocations of the SAME component: A (5/7), B (1/9) and
C (5/7 again, a different run). Every (expected invocation, result) pair is
tried; only matching pairs may publish. Rows are altered column by column,
and every publication attempt leaves a CSV comparison table.
"""

import csv
import dataclasses
import io
import itertools
import unittest

from machine_exchange import sha256_hex

import machine_runner as mr
from machine_runner.tests.fixtures import ECHO, echo_input, make_artifact, make_call
from machine_runner.tests.test_runner import _TempCase


def report_rows(path):
    return list(csv.DictReader(io.StringIO(path.read_text(encoding="utf-8"))))


class RowsAndColumns(_TempCase):
    def setUp(self):
        super().setUp()
        self.runner_obj = self.runner(make_artifact(self.root))
        self.runs = {}
        for name, value in (("A", "5/7"), ("B", "1/9"), ("C", "5/7")):
            self.runs[name] = self.prepared(self.runner_obj, "echo", value)  # (invocation, result)
        self.dest = self.root / "accepted.json"
        self.dest.write_bytes(b"PREVIOUS ACCEPTED RESULT")

    def publish(self, result, expected, dest=None):
        return self.runner_obj.publish(result, dest or self.dest, expected=expected)

    def refused(self, result, expected):
        with self.assertRaises(mr.PublicationRefused) as cm:
            self.publish(result, expected)
        self.assertEqual(self.dest.read_bytes(), b"PREVIOUS ACCEPTED RESULT")  # untouched
        return report_rows(cm.exception.report_path)

    @staticmethod
    def mismatches(rows):
        return [r["field"] for r in rows if r["match"] == "no"]

    # ------------------------------------------------------------ the rows

    def test_every_invocation_has_its_own_row(self):
        (ia, ra), (ib, rb), (ic, rc) = self.runs.values()
        self.assertEqual(len({ia.run_id, ib.run_id, ic.run_id}), 3)
        self.assertEqual(ia.input_sha256, ic.input_sha256)      # A and C ask the same question...
        self.assertEqual(ra.verified.sha256, rc.verified.sha256)  # ...and get the same answer...
        self.assertNotEqual(ra.verified.row.run_id, rc.verified.row.run_id)  # ...but are different rows
        for inv, res in self.runs.values():
            self.assertTrue(inv.intact())
            self.assertTrue(res.ok)
            self.assertEqual(res.verified.row.columns()["run_id"], inv.run_id)

    # ------------------------------------------------------------ the matrix

    def test_comparison_matrix(self):
        for expected_name, result_name in itertools.product("ABC", "ABC"):
            inv = self.runs[expected_name][0]
            res = self.runs[result_name][1]
            dest = self.root / f"dest_{expected_name}{result_name}.json"
            with self.subTest(expected=expected_name, result=result_name):
                if expected_name == result_name:
                    self.assertEqual(self.publish(res, inv, dest), res.verified.sha256)
                    self.assertEqual(dest.read_bytes(), res.output_bytes)
                else:
                    self.assertRaises(mr.PublicationRefused, self.publish, res, inv, dest)
                    self.assertFalse(dest.exists())

    def test_reviewers_swap_same_component_different_input(self):
        (ia, ra), (ib, rb), _ = self.runs.values()
        hybrid = dataclasses.replace(ra, verified=rb.verified, output=rb.output)
        rows = self.refused(hybrid, ia)
        self.assertIn("run_id", self.mismatches(rows))
        self.assertIn("input_sha256", self.mismatches(rows))
        self.assertIn("result_run_id", self.mismatches(rows))   # A's object, B's sealed row
        # the same hybrid with B's invocation is still refused: the object says it is run A
        self.assertIn("result_run_id", self.mismatches(self.refused(hybrid, ib)))

    def test_identical_inputs_differ_only_by_run_id(self):
        (ia, ra), _, (ic, rc) = self.runs.values()
        rows = self.refused(rc, ia)
        self.assertEqual(self.mismatches(rows), ["run_id"])  # every other column matches
        self.assertEqual({r["run_id"] for r in rows}, {ia.run_id})

    def test_entire_row_substitution(self):
        (ia, ra), (ib, rb), _ = self.runs.values()
        whole = dataclasses.replace(ra, verified=rb.verified, output=rb.output, run_id=rb.run_id)
        self.assertEqual(self.mismatches(self.refused(whole, ia)), ["run_id", "input_sha256"])

    # ------------------------------------------------------------ column alterations

    def altered(self, row, column):
        value = getattr(row, column)
        if isinstance(value, bool):
            return not value
        if isinstance(value, int):
            return value + 1
        return value[:-1] + ("0" if value[-1:] != "0" else "1")

    def test_each_single_column_alteration_is_refused(self):
        ia, ra = self.runs["A"]
        for column in mr.RESULT_COLUMNS:
            with self.subTest(column=column):
                row = dataclasses.replace(ra.verified.row, **{column: self.altered(ra.verified.row, column)})
                self.assertFalse(row.intact())
                bad = dataclasses.replace(ra, verified=mr.VerifiedOutput(ra.verified.data, row))
                self.assertIn("result_row_seal", self.mismatches(self.refused(bad, ia)))

    def test_multiple_column_alterations_are_refused(self):
        ia, ra = self.runs["A"]
        for columns in itertools.combinations(mr.RESULT_COLUMNS, 3):
            row = dataclasses.replace(ra.verified.row,
                                      **{c: self.altered(ra.verified.row, c) for c in columns})
            bad = dataclasses.replace(ra, verified=mr.VerifiedOutput(ra.verified.data, row))
            with self.subTest(columns=columns):
                self.assertRaises(mr.PublicationRefused, self.publish, bad, ia)
        self.assertEqual(self.dest.read_bytes(), b"PREVIOUS ACCEPTED RESULT")

    def test_incorrect_seal_bytes_and_status(self):
        ia, ra = self.runs["A"]
        resealed = dataclasses.replace(ra.verified.row, seal="0" * 64)
        self.refused(dataclasses.replace(ra, verified=mr.VerifiedOutput(ra.verified.data, resealed)), ia)
        self.refused(dataclasses.replace(ra, verified=mr.VerifiedOutput(b"wrong bytes", ra.verified.row)), ia)
        self.refused(dataclasses.replace(ra, status=mr.CRASH), ia)

    # ------------------------------------------------------------ the expected invocation

    def test_missing_or_incorrect_publication_identity(self):
        ia, ra = self.runs["A"]
        for bad in (None, ra.verified.row, "a run id", dataclasses.replace(ia, input_sha256="0" * 64),
                    dataclasses.replace(ia, seal="0" * 64)):
            with self.subTest(expected=type(bad).__name__):
                rows = self.refused(ra, bad)
                self.assertIn("expected_invocation", self.mismatches(rows))

    def test_genuine_unchanged_row_is_accepted_and_reported(self):
        ia, ra = self.runs["A"]
        self.assertEqual(self.publish(ra, ia), ra.verified.sha256)
        self.assertEqual(self.dest.read_bytes(), ra.output_bytes)
        reports = sorted((self.root / "runs" / "publication_checks").iterdir())
        rows = report_rows(reports[-1])
        self.assertEqual(self.mismatches(rows), [])
        expected_fields = (["expected_invocation", "result_type", "status", "result_row_seal", "runner_record"]
                           + list(mr.INVOCATION_COLUMNS)
                           + ["result_run_id", "result_component", "result_interface_version",
                              "result_artifact_version", "output_bytes_sha256", "output_document_fingerprint",
                              "row_status", "row_exit_code", "verification_completed", "recording_completed"])
        self.assertEqual([r["field"] for r in rows], expected_fields)  # every comparison has its own row

    def test_reports_never_contain_seals(self):
        ia, ra = self.runs["A"]
        self.publish(ra, ia, self.root / "separate.json")
        self.refused(self.runs["B"][1], ia)
        seals ={inv.seal for inv, _ in self.runs.values()} | {r.verified.row.seal for _, r in self.runs.values()}
        for report in (self.root / "runs" / "publication_checks").iterdir():
            text = report.read_text(encoding="utf-8")
            self.assertFalse(any(seal in text for seal in seals), report.name)

    def test_another_runners_result_is_not_in_this_runners_record(self):
        ia, ra = self.runs["A"]
        other = mr.Runner(self.runner_obj.call, self.root, self.root / "runs2")
        rows = report_rows(self._refuse_with(other, ra, ia))
        self.assertEqual(self.mismatches(rows), ["runner_record"])

    def _refuse_with(self, runner, result, expected):
        with self.assertRaises(mr.PublicationRefused) as cm:
            runner.publish(result, self.dest, expected=expected)
        return cm.exception.report_path

    # ------------------------------------------------------------ execution rules

    def test_an_invocation_runs_at_most_once_with_its_own_input(self):
        ia, _ = self.runs["A"]
        self.assertRaises(mr.RunnerError, self.runner_obj.execute, ia, echo_input("5/7"),
                          input_registry=ECHO, output_registry=ECHO)            # already executed
        fresh = self.runner_obj.prepare("echo", echo_input("2/3"))
        self.assertRaises(mr.RunnerError, self.runner_obj.execute, fresh, echo_input("9/10"),
                          input_registry=ECHO, output_registry=ECHO)            # different input bytes
        forged = dataclasses.replace(fresh, component="echo", seal="f" * 64)
        self.assertRaises(mr.RunnerError, self.runner_obj.execute, forged, echo_input("2/3"),
                          input_registry=ECHO, output_registry=ECHO)            # not a genuine row
        self.assertRaises(mr.RunnerError, self.runner_obj.prepare, "echo", echo_input(), command="Run!")

    def test_recording_failure_produces_no_publishable_row(self):
        from unittest import mock
        import pathlib
        import machine_runner.runner as runner_module
        real = runner_module._atomic_write

        def failing(path, data):
            if pathlib.Path(path).name == "run_record.json":
                raise OSError(28, "No space left on device (injected)")
            return real(path, data)
        inv = self.runner_obj.prepare("echo", echo_input("4/5"))
        with mock.patch("machine_runner.runner._atomic_write", failing):
            res = self.runner_obj.execute(inv, echo_input("4/5"), input_registry=ECHO, output_registry=ECHO)
        self.assertEqual((res.status, res.verified), (mr.RECORD_FAILED, None))
        self.assertNotIn(inv.run_id, self.runner_obj._ledger)
        rows = self.refused(res, inv)
        self.assertIn("status", self.mismatches(rows))


if __name__ == "__main__":
    unittest.main()
