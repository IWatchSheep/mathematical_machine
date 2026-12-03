"""PROJECT-04 stage 2: the container, the M1/M4 adapter, and the row1 command."""

import ast
import hashlib
import pathlib
import tempfile
import unittest
from fractions import Fraction as F

from machine_exchange import dumps_canonical, sha256_hex
from machine_sorter import check_rules, read_reference, read_rules
from project02_uniform_fitting import FitMode, Fitted, Lattice, Unconstrained, fit

from project04_row1_boundaries import cli
from project04_row1_boundaries.adapter import m1_from_fits, refinement_index
from project04_row1_boundaries.container import make_container
from project04_row1_boundaries.tests.test_core import ROW2, ROW2_MARK, ROW3

ROOT = pathlib.Path(__file__).resolve().parents[2]
AP = cli.approved_container()
SCHEMA = AP.schemas[cli.RULESET]
HEAD = (b'{"type":"Document","format":"machine-exchange","format_version":"1.0.0","schema":"project04.io",'
        b'"schema_version":"0.2.0","payload":')
_OMIT = object()


def wire(payload):
    return HEAD + dumps_canonical(SCHEMA.registry.to_wire(payload, set(SCHEMA.bundles))) + b"}"


def _part(column, value):
    return {"type": "KeyPart", "column": column, "text": value}


def _source(ref_id, table, column, row_id, role, source_id, origin="upstream",
           source_table=None, source_column=None):
    ref = {
        "type": "SourceRef",
        "ref_id": ref_id,
        "derived_table": table,
        "derived_key": [_part(column, row_id)],
        "role": role,
        "origin": origin,
        "source_document_sha256": "ab" * 32,
        "source_table": source_table or table,
        "source_key": [_part(source_column or column, source_id)],
    }
    if origin == "upstream":
        ref["source_run"] = "cd" * 16
    return ref


def _tables(row):
    sounds, groups = [], []
    for group_index, group in enumerate(row.groups):
        groups.append({"type": "Group", "row_id": row.row_id, "group_index": group_index,
                       "span_start": min(sound.start for sound in group),
                       "span_end": max(sound.end for sound in group)})
        for sound_index, sound in enumerate(group):
            sounds.append({"type": "Sound", "row_id": row.row_id, "group_index": group_index,
                           "sound_index": sound_index, "start": sound.start, "end": sound.end})
    return sounds, groups


def request(width=F(1, 2), offset=0, mode="G", row_a=ROW2, row_b=ROW3, finish=10, terminal_start=10,
            terminal_end=13, span_start=0, span_end=13):
    sounds, groups, rows = [], [], []
    for row, phase in ((row_a, "A"), (row_b, "B")):
        rows.append({"type": "Row", "row_id": row.row_id, "phase": phase})
        more_sounds, more_groups = _tables(row)
        sounds.extend(more_sounds)
        groups.extend(more_groups)
    piece = {"type": "Piece", "piece_id": "M", "span_start": span_start, "span_end": span_end}
    if finish is not _OMIT:
        piece["finish"] = finish
    if terminal_start is not _OMIT:
        piece["terminal_start"] = terminal_start
    if terminal_end is not _OMIT:
        piece["terminal_end"] = terminal_end
    return {
        "type": "Row1Request",
        "lattice": [{"type": "Lattice", "lattice_id": "row1", "width": width, "offset": offset}],
        "fit_mode": mode,
        "rows": rows,
        "sounds": sounds,
        "groups": groups,
        "piece": [piece],
    }


class Workspace(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="p04cli-")
        self.dir = pathlib.Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def run_cli(self, payload, name="case"):
        inp, out = self.dir / f"{name}.in.json", self.dir / f"{name}.out.json"
        inp.write_bytes(wire(payload))
        code = cli.main(["row1", "--input", str(inp), "--output", str(out)])
        return code, (out.read_bytes() if out.exists() else None)

    def result(self, payload, name="case"):
        code, out = self.run_cli(payload, name)
        self.assertEqual(code, 0, out)
        return SCHEMA.decode(out, require_canonical=True).payload

    def refused(self, payload, name="case"):
        code, out = self.run_cli(payload, name)
        self.assertEqual(code, 2, out)
        self.assertNotIn(b"InternalError", out)
        report = (self.dir / f"{name}.out.json.problems.csv").read_text(encoding="utf-8")
        self.assertIn("rejection", report)
        return out, report


class Container(unittest.TestCase):
    def test_files_are_the_two_transcriptions(self):
        rules, reference = make_container.documents()
        self.assertEqual((cli.CONTAINER / cli.RULES_FILE).read_bytes(), rules)
        self.assertEqual((cli.CONTAINER / cli.REFERENCE_FILE).read_bytes(), reference)
        self.assertEqual((sha256_hex(rules), sha256_hex(reference)), (cli.RULES_SHA256, cli.REFERENCE_SHA256))

    def test_the_rules_pass_check_against_the_reference(self):
        report = check_rules(read_rules((cli.CONTAINER / cli.RULES_FILE).read_bytes(), require_canonical=True).payload,
                             read_reference((cli.CONTAINER / cli.REFERENCE_FILE).read_bytes(),
                                            require_canonical=True).payload)
        self.assertTrue(report.passed, [(f.check, f.code) for f in report.findings])

    def test_the_reference_is_written_independently(self):
        tree = ast.parse((ROOT / "project04_row1_boundaries/container/reference_source.py").read_text(encoding="utf-8"))
        imported = {a.name for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
        imported |= {n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        self.assertFalse(any("rules" in name for name in imported), imported)

    def test_the_accepted_core_file_is_unchanged(self):
        data = (ROOT / "project04_row1_boundaries/core.py").read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), cli.CORE_SHA256)
        self.assertEqual(len(data), 11171)


class Adapter(unittest.TestCase):
    def test_the_master_fits_are_m1_and_its_half_width_refinement(self):
        m1 = m1_from_fits(fit(ROW2, FitMode.G), fit(ROW3, FitMode.G))
        self.assertEqual(m1, Lattice(0, F(1, 2)))
        self.assertEqual(refinement_index(m1, m1), 1)
        self.assertEqual(refinement_index(Lattice(0, F(1, 4)), m1), 2)

    def test_a_finer_lattice_with_the_wrong_offset_is_not_m4(self):
        m1 = Lattice(0, F(1, 2))
        with self.assertRaises(ValueError) as caught:
            refinement_index(Lattice(F(1, 8), F(1, 4)), m1)
        self.assertIn("offset", str(caught.exception))
        with self.assertRaises(ValueError):
            refinement_index(Lattice(F(1, 4), F(1, 2)), m1)

    def test_a_period_lattice_and_a_coarser_lattice_are_refused(self):
        m1 = Lattice(0, F(1, 2))
        with self.assertRaises(ValueError):
            refinement_index(Lattice(4, 6), m1)
        with self.assertRaises(ValueError):
            refinement_index(Lattice(0, 1), m1)

    def test_mixed_modes_and_an_unconstrained_fit_have_no_m1(self):
        left = Fitted("row2.G", FitMode.G, Lattice(0, F(1, 2)), "row2")
        right = Fitted("row3.S", FitMode.S, Lattice(0, F(1, 4)), "row3")
        with self.assertRaises(ValueError):
            m1_from_fits(left, right)
        with self.assertRaises(ValueError):
            m1_from_fits(Unconstrained("row2.G", FitMode.G), left)

    def test_only_lattices_are_compared(self):
        with self.assertRaises(TypeError):
            refinement_index(fit(ROW2, FitMode.G), Lattice(0, F(1, 2)))


class Command(Workspace):
    def test_master_example(self):
        result = self.result(request())
        self.assertEqual(result["row1"], [{"type": "Row1", "row1_id": "M.G", "fit_mode": "G",
                                           "start_abs": 0, "column_count": 26}])
        self.assertEqual(len(result["columns"]), 26)
        self.assertEqual((result["columns"][0]["start"], result["columns"][0]["end"]), (0, F(1, 2)))
        self.assertEqual(result["columns"][20]["start"], 10)
        groups = {(span["row_id"], span["group_index"]): span["start_abs"] for span in result["group_spans"]}
        self.assertEqual([groups[("row2", i)] for i in range(2)], [0, 4])
        self.assertEqual([groups[("row3", i)] for i in range(4)], [8, 11, 14, 17])
        sounds = [item for item in result["alignments"] if item["kind"] == "sound"]
        self.assertTrue(all(item["status"] == "aligned" and item["required"] is False for item in sounds))
        terminal = result["terminal"][0]
        self.assertEqual(terminal["status"], "valid")
        self.assertEqual((terminal["finish_abs"], terminal["start_abs"], terminal["end_abs"], terminal["n1"]),
                         (20, 20, 26, 6))
        self.assertEqual((terminal["start_piece"], terminal["end_piece"]), (20, 26))
        self.assertNotIn("reason", terminal)
        self.assertNotIn("sources", result)

    def test_a_permitted_refinement_keeps_the_same_piece(self):
        result = self.result(request(width=F(1, 4)), "refine")
        self.assertEqual(result["row1"][0]["column_count"], 52)
        self.assertEqual(result["terminal"][0]["n1"], 12)
        groups = [span["start_abs"] for span in result["group_spans"] if span["row_id"] == "row2"]
        self.assertEqual(groups, [0, 8])

    def test_m_prime_reports_the_sound_and_refuses_the_coarse_s_lattice(self):
        reported = self.result(request(row_a=ROW2_MARK), "mark-g")
        odd = [item for item in reported["alignments"] if item["t"] == F(5, 4)]
        self.assertEqual(len(odd), 1)
        self.assertEqual(odd[0]["status"], "non-aligned")
        self.assertNotIn("abs_index", odd[0])
        self.assertEqual(reported["row1"][0]["column_count"], 26)
        accepted = self.result(request(width=F(1, 4), mode="S", row_a=ROW2_MARK), "mark-s")
        self.assertEqual(accepted["row1"][0]["fit_mode"], "S")
        self.assertEqual(accepted["row1"][0]["column_count"], 52)
        odd = [item for item in accepted["alignments"] if item["t"] == F(5, 4)]
        self.assertEqual(odd[0]["status"], "aligned")
        self.assertTrue(odd[0]["required"])
        out, report = self.refused(request(mode="S", row_a=ROW2_MARK), "mark-coarse")
        self.assertIn(b"P04.E1", out)
        self.assertIn(b"w/n", out)
        self.assertIn("P04.E1", report)

    def test_the_wrong_offset_a_period_and_a_coarser_width_are_refused(self):
        shifted, report = self.refused(request(width=F(1, 4), offset=F(1, 8)), "shift")
        self.assertIn(b"offset", shifted)
        self.assertIn("P04.E1", report)
        for name, width, offset in (("period", 6, 4), ("coarse", 1, 0)):
            out, report = self.refused(request(width=width, offset=offset), name)
            self.assertIn(b"w/n", out)
            self.assertIn("P04.E1", report)

    def test_terminal_statuses_keep_their_fields(self):
        off = self.result(request(terminal_end=F(53, 4)), "n4")["terminal"][0]
        self.assertEqual(off["status"], "off-grid")
        self.assertNotIn("n1", off)
        self.assertNotIn("start_abs", off)
        self.assertIn("reason", off)
        invalid = self.result(request(terminal_end=10), "n5a")["terminal"][0]
        self.assertEqual(invalid["status"], "invalid-span")
        self.assertEqual((invalid["start_abs"], invalid["end_abs"]), (20, 20))
        self.assertNotIn("n1", invalid)
        early = self.result(request(terminal_start=F(21, 2)), "n5b")["terminal"][0]
        self.assertEqual(early["status"], "not-at-finish")
        self.assertNotIn("start_abs", early)
        absent = self.result(request(terminal_start=_OMIT, terminal_end=_OMIT), "absent")["terminal"][0]
        self.assertEqual(absent["status"], "absent")
        self.assertEqual(absent["finish_abs"], 20)
        self.assertNotIn("terminal_end", absent)

    def test_a_point_off_the_accepted_lattice_is_an_input_error(self):
        out, report = self.refused(request(span_start=F(1, 4)), "off-piece")
        self.assertIn(b"P04.E1", out)
        self.assertIn(b"not on the Row 1 lattice", out)
        self.assertIn("P04.E1", report)

    def test_a_copied_group_that_disagrees_with_the_sounds_is_an_error(self):
        payload = request()
        payload["groups"][0]["span_end"] = 3
        out, report = self.refused(payload, "group")
        self.assertIn(b"disagrees", out)
        self.assertIn("P04.E1", report)

    def test_the_two_rows_must_be_one_of_each_phase(self):
        payload = request()
        payload["rows"][1]["phase"] = "A"
        out, _report = self.refused(payload, "phases")
        self.assertIn(b"phase-A", out)

    def test_fit_mode_given_is_refused(self):
        payload = request()
        payload["fit_mode"] = "given"
        out, report = self.refused(payload, "given")
        self.assertIn(b"fit_mode", out)
        self.assertIn(b"bad-enum", out)
        self.assertIn("G", report)

    def test_a_bool_and_a_float_are_input_errors_with_a_problems_csv(self):
        raw = wire(request())
        for name, bad in (("bool", raw.replace(b'"offset":"0"', b'"offset":true', 1)),
                          ("float", raw.replace(b'"offset":"0"', b'"offset":0.5', 1))):
            inp, out = self.dir / f"{name}.in.json", self.dir / f"{name}.out.json"
            inp.write_bytes(bad)
            code = cli.main(["row1", "--input", str(inp), "--output", str(out)])
            self.assertEqual(code, 2, out.read_bytes() if out.exists() else None)
            document = out.read_bytes()
            self.assertNotIn(b"InternalError", document)
            report = (self.dir / f"{name}.out.json.problems.csv").read_text(encoding="utf-8")
            self.assertIn("rejection", report)

    def test_upstream_sources_stay_upstream(self):
        payload = request()
        payload["sources"] = [
            _source("lat", "Lattice", "lattice_id", "row1", "row1_lattice", "m1"),
            _source("piece", "Piece", "piece_id", "M", "piece", "episode"),
            _source("row", "Row", "row_id", "row2", "phase_a", "row2"),
        ]
        result = self.result(payload, "sourced")
        request_sha = hashlib.sha256((self.dir / "sourced.in.json").read_bytes()).hexdigest()
        refs = result["sources"]
        self.assertTrue(all(ref["source_document_sha256"] == "ab" * 32 for ref in refs))
        self.assertTrue(all(ref["source_document_sha256"] != request_sha for ref in refs))
        self.assertTrue(all(ref["origin"] == "upstream" and ref["source_run"] == "cd" * 16 for ref in refs))
        row1 = [ref for ref in refs if ref["derived_table"] == "Row1"]
        self.assertEqual({ref["role"] for ref in row1}, {"row1_lattice", "piece"})
        row2 = [ref for ref in refs if ref["derived_table"] == "Alignment" and ref["derived_key"][0]["text"] == "row2"]
        self.assertTrue(row2)
        self.assertTrue(all(ref["role"] == "phase_a" for ref in row2))
        row3 = [ref for ref in refs if ref["derived_table"] == "Alignment" and ref["derived_key"][0]["text"] == "row3"]
        self.assertEqual(row3, [])

    def test_a_shared_original_source_is_one_relationship(self):
        payload = request()
        payload["sources"] = [
            _source("lat", "Lattice", "lattice_id", "row1", "same", "origin"),
            _source("piece", "Piece", "piece_id", "M", "same", "origin",
                    source_table="Lattice", source_column="lattice_id"),
        ]
        refs = self.result(payload, "shared")["sources"]
        tuples = [(ref["derived_table"], tuple((part.get("text"), part.get("int")) for part in ref["derived_key"]),
                   ref["role"], ref["source_document_sha256"], ref["source_table"],
                   tuple(part["text"] for part in ref["source_key"])) for ref in refs]
        self.assertEqual(len(tuples), len(set(tuples)))
        shared = [ref for ref in refs if ref["derived_table"] == "Row1"]
        self.assertEqual(len(shared), 1)
        self.assertEqual(shared[0]["source_key"][0]["text"], "origin")
        self.assertEqual(len(refs), 28)

    def test_conflicting_source_metadata_is_reported(self):
        payload = request()
        other = _source("piece", "Piece", "piece_id", "M", "same", "origin",
                        source_table="Lattice", source_column="lattice_id")
        other["source_run"] = "ef" * 16
        payload["sources"] = [_source("lat", "Lattice", "lattice_id", "row1", "same", "origin"), other]
        out, report = self.refused(payload, "conflict")
        self.assertIn(b"source_run", out)
        self.assertIn("provenance", report)
        self.assertIn("source_run", report)
        payload["sources"] = [
            _source("lat", "Lattice", "lattice_id", "row1", "same", "origin"),
            _source("piece", "Piece", "piece_id", "M", "same", "origin", origin="fixture",
                    source_table="Lattice", source_column="lattice_id"),
        ]
        out, report = self.refused(payload, "origin")
        self.assertIn(b"origin", out)
        self.assertIn("provenance", report)
        distinct = request()
        distinct["sources"] = [
            _source("lat", "Lattice", "lattice_id", "row1", "same", "left"),
            _source("piece", "Piece", "piece_id", "M", "same", "right",
                    source_table="Lattice", source_column="lattice_id"),
        ]
        row1 = [ref["source_key"][0]["text"] for ref in self.result(distinct, "distinct")["sources"]
                if ref["derived_table"] == "Row1"]
        self.assertEqual(set(row1), {"left", "right"})


if __name__ == "__main__":
    unittest.main()
