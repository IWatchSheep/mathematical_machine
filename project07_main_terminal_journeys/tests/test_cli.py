"""PROJECT-07 stage 2: the container and the journey command."""

import ast
import hashlib
import pathlib
import tempfile
import unittest
from fractions import Fraction as F

from machine_exchange import dumps_canonical, sha256_hex
from machine_sorter import check_rules, read_reference, read_rules
from project05_trajectories import trajectory

from project07_main_terminal_journeys import adapter, cli
from project07_main_terminal_journeys.container import make_container
from project07_main_terminal_journeys.demo import EDGES, GOALS, PATH, STATES, master_request

ROOT = pathlib.Path(__file__).resolve().parents[2]
AP = cli.approved_container()
SCHEMA = AP.schemas[cli.RULESET]
HEAD = (b'{"type":"Document","format":"machine-exchange","format_version":"1.0.0","schema":"project07.io",'
        b'"schema_version":"0.2.0","payload":')


def wire(payload):
    return HEAD + dumps_canonical(SCHEMA.registry.to_wire(payload, set(SCHEMA.bundles))) + b"}"


def state(name):
    return {"type": "State", "state": name}


def edge(left, right):
    return {"type": "Edge", "from_state": left, "to_state": right}


def goal(name):
    return {"type": "Goal", "state": name}


def step(index, name):
    return {"type": "PathStep", "step_index": index, "state": name}


def group(index, row_id, group_index):
    return {"type": "StepGroup", "step": index, "row_id": row_id, "group_index": group_index}


def span_row(span):
    return {
        "type": "GroupSpan", "row_id": span.row_id, "group_index": span.group_index, "phase": span.phase.value,
        "span_start": span.span_start, "span_end": span.span_end, "start_abs": span.start_abs,
        "end_abs": span.end_abs, "start_piece": span.start_piece, "end_piece": span.end_piece,
    }


def plain_span(row_id, group_index, phase, start, end):
    return {
        "type": "GroupSpan", "row_id": row_id, "group_index": group_index, "phase": phase,
        "span_start": F(start), "span_end": F(end), "start_abs": start, "end_abs": end,
        "start_piece": start, "end_piece": end,
    }


def terminal_row(item, terminal_id="terminal"):
    row = {"type": "TerminalSpan", "terminal_id": terminal_id, "status": item.status.value,
           "finish": item.finish, "finish_abs": item.finish_abs}
    if item.status.value != "absent":
        row["terminal_start"] = item.terminal_start
        row["terminal_end"] = item.terminal_end
    if item.status.value in ("valid", "invalid-span"):
        row["start_abs"] = item.start_abs
        row["end_abs"] = item.end_abs
    if item.status.value == "valid":
        row["start_piece"] = item.start_piece
        row["end_piece"] = item.end_piece
        row["n1"] = item.n1
    else:
        row["reason"] = item.reason
    return row


def curve_row(curve_id="M", n1=6, composition=(2, 2, 2)):
    return {"type": "Curve", "curve_id": curve_id, "n1": n1, "composition": list(composition)}


def knot_rows(curve_id="M", n1=6, composition=(2, 2, 2)):
    found = trajectory(list(composition), n1=n1, curve_id=curve_id)
    return [{"type": "Knot", "curve_id": curve_id, "j": knot.j, "column": knot.column, "height": knot.height}
            for knot in found.knots]


def request(path=PATH, edges=EDGES, goals=GOALS, groups=None, spans=None, terminal=None, curve=None, knots=None):
    payload = {
        "type": "JourneyRequest",
        "states": [state(name) for name in STATES],
        "edges": [edge(*pair) for pair in edges],
        "goals": [goal(name) for name in goals],
        "path": [step(index, name) for index, name in enumerate(path)],
        "step_groups": [] if groups is None else [group(*item) for item in groups],
        "group_spans": [] if spans is None else list(spans),
    }
    if terminal is not None:
        payload["terminal"] = [terminal]
    if curve is not None:
        payload["curve"] = [curve]
    if knots is not None:
        payload["knots"] = list(knots)
    return payload


def _part(column, value, kind="text"):
    return {"type": "KeyPart", "column": column, kind: value}


def _source(ref_id, table, key, role, source_table, source_key, origin="upstream", source_run="cd" * 16):
    ref = {
        "type": "SourceRef", "ref_id": ref_id, "derived_table": table, "derived_key": key, "role": role,
        "origin": origin, "source_document_sha256": "ab" * 32, "source_table": source_table,
        "source_key": source_key,
    }
    if origin == "upstream":
        ref["source_run"] = source_run
    return ref


class Workspace(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="p07cli-")
        self.dir = pathlib.Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def run_cli(self, payload, name="case"):
        inp, out = self.dir / f"{name}.in.json", self.dir / f"{name}.out.json"
        inp.write_bytes(wire(payload))
        code = cli.main(["journey", "--input", str(inp), "--output", str(out)])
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
        tree = ast.parse((ROOT / "project07_main_terminal_journeys/container/reference_source.py").read_text(
            encoding="utf-8"))
        imported = {a.name for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
        imported |= {n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        self.assertFalse(any("rules" in name for name in imported), imported)

    def test_the_accepted_core_file_is_unchanged(self):
        data = (ROOT / "project07_main_terminal_journeys/core.py").read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), cli.CORE_SHA256)
        self.assertEqual(len(data), 13173)
        self.assertNotIn(b"\r", data)


class JourneyCommand(Workspace):
    @classmethod
    def setUpClass(cls):
        cls.spans, cls.groups, cls.terminal = master_request()
        cls.span_rows = tuple(span_row(span) for span in cls.spans)
        cls.terminal_row = terminal_row(cls.terminal)
        cls.curve = curve_row()
        cls.knots = knot_rows()

    def master(self, **changes):
        payload = request(
            groups=self.groups, spans=self.span_rows, terminal=self.terminal_row,
            curve=self.curve, knots=self.knots,
        )
        payload.update(changes)
        return payload

    def test_master_publishes_the_episode(self):
        result = self.result(self.master(), "master")
        journey = result["journey"][0]
        self.assertEqual(journey["status"], "main-journey")
        self.assertEqual(journey["first_arrival_index"], 6)
        self.assertEqual(journey["last_index"], 6)
        self.assertEqual(journey["episode_status"], "produced")
        self.assertNotIn("prefix", result)
        self.assertEqual([(row["step"], row["phase"], row["start_abs"], row["end_abs"]) for row in result["phases"]],
                         [(1, "A", 0, 4), (2, "A", 4, 8), (3, "B", 8, 11), (4, "B", 11, 14),
                          (5, "B", 14, 17), (6, "B", 17, 20)])
        episode = result["episode"][0]
        self.assertEqual((episode["n2"], episode["n3"], episode["n1"]), (8, 12, 6))
        self.assertEqual(result["chains"][0]["cuts"], [8, 20])
        self.assertEqual(result["chains"][0]["n"], 26)
        self.assertEqual([(row["level"], row["knot_term"], row["knot_abs"]) for row in result["terminal_steps"]],
                         [(0, 0, 20), (1, 2, 22), (2, 4, 24), (3, 6, 26)])
        self.assertEqual([row["state"] for row in result["states"]], sorted(STATES))
        self.assertEqual(len(result["edges"]), len(EDGES))

    def test_n6_reports_the_prefix_and_keeps_the_longer_journey(self):
        path = ("A", "A1", "M", "B1", "B2", "B3", "B", "B3", "B")
        spans = self.span_rows + (plain_span("row3", 4, "B", 20, 23), plain_span("row3", 5, "B", 23, 26))
        groups = self.groups + ((7, "row3", 4), (8, "row3", 5))
        payload = request(path, groups=groups, spans=spans, terminal=self.terminal_row,
                          curve=self.curve, knots=self.knots)
        result = self.result(payload, "n6")
        journey = result["journey"][0]
        self.assertEqual(journey["status"], "not-first-arrival")
        self.assertEqual((journey["first_arrival_index"], journey["last_index"]), (6, 8))
        self.assertEqual(journey["episode_status"], "journey-not-main")
        self.assertEqual([row["state"] for row in result["prefix"]], list(PATH))
        self.assertNotIn("episode", result)
        self.assertNotIn("terminal_steps", result)
        self.assertNotIn("chains", result)
        self.assertEqual(len(result["states"]), len(STATES))

    def test_n7_names_the_missing_edge(self):
        payload = request(("A", "M"), groups=((1, "row2", 0),), spans=self.span_rows)
        out, report = self.refused(payload, "n7")
        self.assertIn(b"edge A", out)
        self.assertIn(b"M", out)
        self.assertIn(b"P07.E1", out)
        self.assertIn("P07.E1", report)

    def test_n11_does_not_arrive(self):
        payload = request(("A", "A1", "M", "B1"), groups=self.groups[:3], spans=self.span_rows,
                          terminal=self.terminal_row, curve=self.curve, knots=self.knots)
        result = self.result(payload, "n11")
        journey = result["journey"][0]
        self.assertEqual(journey["status"], "not-arrived")
        self.assertEqual(journey["episode_status"], "not-arrived")
        self.assertNotIn("first_arrival_index", journey)
        self.assertNotIn("prefix", result)
        self.assertNotIn("episode", result)

    def test_no_terminal_and_an_invalid_terminal_are_results(self):
        bare = request(groups=self.groups, spans=self.span_rows)
        result = self.result(bare, "no-terminal")
        self.assertEqual(result["journey"][0]["episode_status"], "no-terminal-supplied")
        blocked = dict(self.terminal_row)
        blocked["status"] = "off-grid"
        blocked["reason"] = "the terminal end is off the lattice"
        for name in ("start_abs", "end_abs", "start_piece", "end_piece", "n1"):
            blocked.pop(name, None)
        payload = request(groups=self.groups, spans=self.span_rows, terminal=blocked)
        result = self.result(payload, "off-grid")
        self.assertEqual(result["journey"][0]["status"], "main-journey")
        self.assertEqual(result["journey"][0]["episode_status"], "terminal-not-valid")
        self.assertNotIn("episode", result)

    def test_inconsistent_knots_are_refused_without_a_replacement(self):
        knots = [dict(row) for row in self.knots]
        knots[1]["column"] = 3
        payload = request(groups=self.groups, spans=self.span_rows, terminal=self.terminal_row,
                          curve=self.curve, knots=knots)
        out, report = self.refused(payload, "knots")
        self.assertIn(b"supplied knots do not match", out)
        self.assertIn(b"P07.E1", out)
        self.assertNotIn(b"JourneyResult", out)
        self.assertNotIn(b"knot_abs", out)
        self.assertIn("supplied knots", report)

    def test_a_curve_count_that_disagrees_with_the_terminal_is_refused(self):
        terminal = dict(self.terminal_row)
        terminal["n1"] = 5
        payload = request(groups=self.groups, spans=self.span_rows, terminal=terminal,
                          curve=self.curve, knots=self.knots)
        out, _report = self.refused(payload, "count")
        self.assertIn(b"does not match the terminal count", out)
        self.assertNotIn(b"JourneyResult", out)

    def test_an_unknown_state_and_a_duplicate_span_are_sorter_errors(self):
        payload = request(groups=self.groups, spans=self.span_rows)
        payload["path"] = [step(0, "A"), step(1, "Z")]
        out, report = self.refused(payload, "unknown")
        self.assertIn(b"P07.E1", out)
        self.assertIn(b"missing-reference", out)
        self.assertIn("P07.E1", report)
        duplicated = request(groups=self.groups, spans=self.span_rows + (self.span_rows[-1],))
        out, report = self.refused(duplicated, "duplicate-span")
        self.assertIn(b"duplicate", out)
        self.assertIn(b"P07.E1", out)
        self.assertIn("GroupSpan", report)
        self.assertIn("P07.E1", report)

    def test_a_step_without_a_phase_is_named(self):
        payload = request(groups=self.groups[:-1], spans=self.span_rows)
        out, report = self.refused(payload, "no-phase")
        self.assertIn(b"no phase", out)
        self.assertIn(b"P07.E1", out)
        self.assertIn("P07.E1", report)

    def test_a_gap_in_the_path_indices_is_refused(self):
        payload = self.master()
        last = max(payload["path"], key=lambda row: row["step_index"])
        last["step_index"] = 99
        out, report = self.refused(payload, "gap")
        self.assertIn(b"path index 99 is not consecutive index 6", out)
        self.assertIn(b"P07.E1", out)
        self.assertNotIn(b"JourneyResult", out)
        self.assertIn("path index 99", report)
        self.assertIn("P07.E1", report)

    def test_a_path_that_does_not_start_at_zero_is_refused(self):
        payload = self.master()
        for row in payload["path"]:
            row["step_index"] += 1
        out, report = self.refused(payload, "start")
        self.assertIn(b"path index 1 is not consecutive index 0", out)
        self.assertIn(b"P07.E1", out)
        self.assertNotIn(b"JourneyResult", out)
        self.assertIn("P07.E1", report)

    def test_unsorted_consecutive_indices_keep_the_path(self):
        payload = self.master()
        payload["path"] = list(reversed(payload["path"]))
        result = self.result(payload, "unsorted")
        master = self.result(self.master(), "unsorted-master")
        self.assertEqual(result["journey"], master["journey"])
        self.assertEqual(result["phases"], master["phases"])
        self.assertEqual(result["episode"], master["episode"])
        self.assertEqual(result["chains"], master["chains"])
        self.assertEqual(result["terminal_steps"], master["terminal_steps"])


class Provenance(Workspace):
    @classmethod
    def setUpClass(cls):
        cls.spans, cls.groups, cls.terminal = master_request()
        cls.span_rows = tuple(span_row(span) for span in cls.spans)
        cls.terminal_row = terminal_row(cls.terminal)

    def master(self):
        return request(groups=self.groups, spans=self.span_rows, terminal=self.terminal_row,
                       curve=curve_row(), knots=knot_rows())

    def test_project04_and_project05_sources_are_copied_unchanged(self):
        payload = self.master()
        payload["sources"] = [
            _source("span", "GroupSpan", [_part("row_id", "row2"), _part("group_index", 0, "int")],
                    "group_span", "GroupSpan", [_part("row_id", "row2"), _part("group_index", 0, "int")]),
            _source("term", "TerminalSpan", [_part("terminal_id", "terminal")],
                    "terminal_span", "TerminalSpan", [_part("terminal_id", "terminal")]),
            _source("curve", "Curve", [_part("curve_id", "M")],
                    "terminal_curve", "Curve", [_part("curve_id", "M")]),
            _source("knot", "Knot", [_part("curve_id", "M"), _part("j", 1, "int")],
                    "terminal_curve", "Knot", [_part("curve_id", "M"), _part("j", 1, "int")]),
        ]
        result = self.result(payload, "sources")
        phase = next(ref for ref in result["sources"]
                     if ref["derived_table"] == "Phase" and ref["derived_key"][0]["int"] == 1)
        self.assertEqual(phase["role"], "group_span")
        self.assertEqual(phase["source_document_sha256"], "ab" * 32)
        self.assertEqual(phase["source_table"], "GroupSpan")
        self.assertEqual(phase["source_run"], "cd" * 16)
        self.assertEqual([(part["column"], part.get("text"), part.get("int")) for part in phase["source_key"]],
                         [("row_id", "row2", None), ("group_index", None, 0)])
        episode = [ref for ref in result["sources"] if ref["derived_table"] == "Episode"]
        roles = {ref["role"] for ref in episode}
        self.assertEqual(roles, {"group_span", "terminal_span", "terminal_curve"})
        self.assertTrue(any(ref["source_table"] == "GroupSpan" for ref in episode))
        self.assertTrue(any(ref["source_table"] == "TerminalSpan" for ref in episode))
        self.assertTrue(any(ref["source_table"] == "Curve" for ref in episode))
        self.assertTrue(any(ref["source_table"] == "Knot" for ref in episode))
        chain = next(ref for ref in result["sources"]
                     if ref["derived_table"] == "Chain" and ref["source_table"] == "GroupSpan")
        self.assertEqual(chain["source_document_sha256"], "ab" * 32)
        self.assertEqual([(part["column"], part.get("text"), part.get("int")) for part in chain["source_key"]],
                         [("row_id", "row2", None), ("group_index", None, 0)])
        step = next(ref for ref in result["sources"]
                    if ref["derived_table"] == "TerminalStep" and ref["source_table"] == "Knot")
        self.assertEqual(step["derived_key"][0]["int"], 1)
        self.assertEqual(step["source_key"][1]["int"], 1)
        self.assertFalse(any(ref["derived_table"] == "State" for ref in result["sources"]))

    def test_a_missing_source_adds_none_and_a_duplicate_is_kept_once(self):
        payload = self.master()
        upstream = [_part("terminal_id", "terminal")]
        payload["sources"] = [
            _source("term", "TerminalSpan", upstream, "terminal_span", "TerminalSpan", upstream),
            _source("curve", "Curve", [_part("curve_id", "M")], "terminal_span", "TerminalSpan", upstream),
        ]
        result = self.result(payload, "once")
        copied = [ref for ref in result["sources"] if ref["derived_table"] == "Episode"]
        self.assertEqual(len(copied), 1)
        self.assertEqual(copied[0]["source_table"], "TerminalSpan")
        self.assertEqual(copied[0]["source_run"], "cd" * 16)
        self.assertFalse(any(ref["derived_table"] == "State" for ref in result["sources"]))

    def test_conflicting_source_metadata_is_refused(self):
        payload = self.master()
        upstream = [_part("terminal_id", "terminal")]
        payload["sources"] = [
            _source("term", "TerminalSpan", upstream, "terminal_span", "TerminalSpan", upstream),
            _source("curve", "Curve", [_part("curve_id", "M")], "terminal_span", "TerminalSpan", upstream,
                    source_run="ef" * 16),
        ]
        out, report = self.refused(payload, "runs")
        self.assertIn(b"source_run", out)
        self.assertIn("source_run", report)
        payload["sources"][1] = _source(
            "curve", "Curve", [_part("curve_id", "M")], "terminal_span", "TerminalSpan", upstream, origin="fixture")
        out, report = self.refused(payload, "origins")
        self.assertIn(b"origin", out)
        self.assertIn("origin", report)

    def test_step_group_and_group_span_sources_reach_the_episode_and_chain(self):
        payload = self.master()
        span_key = [_part("row_id", "row2"), _part("group_index", 0, "int")]
        step_key = [_part("step", 1, "int")]
        payload["sources"] = [
            _source("span", "GroupSpan", span_key, "group_span", "GroupSpan", span_key),
            _source("step", "StepGroup", step_key, "step_group", "StepGroup", step_key),
        ]
        result = self.result(payload, "phase-sources")
        for table in ("Episode", "Chain"):
            found = {ref["source_table"] for ref in result["sources"] if ref["derived_table"] == table}
            self.assertEqual(found, {"GroupSpan", "StepGroup"})
        phase = [ref for ref in result["sources"]
                 if ref["derived_table"] == "Phase" and ref["derived_key"][0]["int"] == 1]
        self.assertEqual({ref["source_table"] for ref in phase}, {"GroupSpan", "StepGroup"})
        self.assertTrue(all(ref["source_document_sha256"] == "ab" * 32 for ref in result["sources"]))

    def test_phase_sources_stay_on_the_phase_when_no_episode_is_produced(self):
        payload = request(groups=self.groups, spans=self.span_rows)
        span_key = [_part("row_id", "row2"), _part("group_index", 0, "int")]
        step_key = [_part("step", 1, "int")]
        payload["sources"] = [
            _source("span", "GroupSpan", span_key, "group_span", "GroupSpan", span_key),
            _source("step", "StepGroup", step_key, "step_group", "StepGroup", step_key),
        ]
        result = self.result(payload, "no-episode-source")
        self.assertEqual(result["journey"][0]["episode_status"], "no-terminal-supplied")
        self.assertNotIn("episode", result)
        self.assertNotIn("chains", result)
        self.assertEqual({ref["derived_table"] for ref in result["sources"]}, {"Phase"})

    def test_a_repeated_phase_relationship_is_kept_once_and_a_conflict_is_refused(self):
        payload = self.master()
        upstream = [_part("row_id", "row2"), _part("group_index", 0, "int")]
        first = [_part("row_id", "row2"), _part("group_index", 0, "int")]
        second = [_part("row_id", "row2"), _part("group_index", 1, "int")]
        payload["sources"] = [
            _source("one", "GroupSpan", first, "phase_range", "GroupSpan", upstream),
            _source("two", "GroupSpan", second, "phase_range", "GroupSpan", upstream),
        ]
        result = self.result(payload, "phase-once")
        episode = [ref for ref in result["sources"]
                   if ref["derived_table"] == "Episode" and ref["role"] == "phase_range"]
        chain = [ref for ref in result["sources"]
                 if ref["derived_table"] == "Chain" and ref["role"] == "phase_range"]
        phases = [ref for ref in result["sources"]
                  if ref["derived_table"] == "Phase" and ref["role"] == "phase_range"]
        self.assertEqual(len(episode), 1)
        self.assertEqual(len(chain), 1)
        self.assertEqual(len(phases), 2)
        self.assertEqual(episode[0]["source_run"], "cd" * 16)
        payload["sources"][1] = _source(
            "two", "GroupSpan", second, "phase_range", "GroupSpan", upstream, source_run="ef" * 16)
        out, report = self.refused(payload, "phase-runs")
        self.assertIn(b"source_run", out)
        self.assertIn(b"Episode", out)
        self.assertIn("source_run", report)
        self.assertNotIn(b"JourneyResult", out)


class Adapter(unittest.TestCase):
    def test_only_the_named_sorter_cases_are_labeled(self):
        unknown = adapter.annotate("missing-reference", "PathStep", "state",
                                   "the whole tuple must match one target row")
        missing = adapter.annotate("missing-reference", "StepGroup", "row_id, group_index",
                                   "the whole tuple must match one target row")
        repeated = adapter.annotate("duplicate", "GroupSpan", "", "the row is already declared by j0001")
        clash = adapter.annotate("conflict", "GroupSpan", "phase", "nothing is overwritten")
        self.assertIn("(P07.E1)", unknown)
        self.assertIn("the whole tuple must match one target row", unknown)
        self.assertIn("(P07.E1)", missing)
        self.assertIn("(P07.E1)", repeated)
        self.assertIn("(P07.E1)", clash)
        for args in (
            ("duplicate", "State", "", "the row is already declared by j0001"),
            ("missing-reference", "Knot", "curve_id", "the whole tuple must match one target row"),
            ("wrong-type", "StepGroup", "step", "POS needs an integer >= 1"),
        ):
            self.assertNotIn("P07.E1", adapter.annotate(*args))
        self.assertNotIn("P07.E1", adapter.annotate_schema(
            "wrong-type: expected an integer", "$.payload.path[1].state"))


if __name__ == "__main__":
    unittest.main()
