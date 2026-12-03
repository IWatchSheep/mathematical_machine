"""PROJECT-09 stage 2: the container and the project, correspond and losses commands."""

import ast
import hashlib
import pathlib
import tempfile
import unittest
from fractions import Fraction

from machine_exchange import dumps_canonical, sha256_hex
from machine_sorter import check_rules, read_reference, read_rules

from project09_common_representations import adapter, cli
from project09_common_representations.container import make_container

ROOT = pathlib.Path(__file__).resolve().parents[2]
AP = cli.approved_container()
SCHEMA = AP.schemas[cli.RULESET]
HEAD = (b'{"type":"Document","format":"machine-exchange","format_version":"1.0.0","schema":"project09.io",'
        b'"schema_version":"0.2.0","payload":')
EPISODE_DOC = "ab" * 32
UNION_DOC = "cd" * 32
COUNT_DOC = "11" * 32
CENSUS_DOC = "22" * 32
ARITH_DOC = "33" * 32
RUN = "cd" * 16
OTHER_RUN = "ef" * 16
CARRIED = (
    "w1", "durations", "sound-attributes", "heights", "offsets", "fit-mode",
    "states", "graph", "goal", "valence",
)


def wire(payload):
    return HEAD + dumps_canonical(SCHEMA.registry.to_wire(payload, set(SCHEMA.bundles))) + b"}"


def _text(column, value):
    return {"type": "KeyPart", "column": column, "text": value}


def _int(column, value):
    return {"type": "KeyPart", "column": column, "int": value}


def _source(ref_id, table, key, role, source_table, source_key, document, run=RUN):
    return {
        "type": "SourceRef", "ref_id": ref_id, "derived_table": table, "derived_key": key, "role": role,
        "origin": "upstream", "source_run": run, "source_document_sha256": document,
        "source_table": source_table, "source_key": source_key,
    }


def _full_source(fixture_id, property_id):
    role, table, columns = cli._FULL_SOURCE[property_id]
    if table == "Lattice":
        key = [_text("lattice_id", f"{fixture_id}-lattice")]
    elif table == "Column":
        key = [_int("piece_index", 0)]
    elif table == "Sound":
        key = [_text("row_id", "row2"), _int("group_index", 0), _int("sound_index", 0)]
    elif table == "Row1":
        key = [_text("row1_id", f"{fixture_id}-row1")]
    elif table == "State":
        key = [_text("state", "A")]
    elif table == "Edge":
        key = [_text("from_state", "A"), _text("to_state", "B")]
    elif table == "Goal":
        key = [_text("state", "B")]
    else:
        key = [_text("evaluation", "evaluated")]
    return role, table, key


def _phases(fixture_id, counts=(2, 4)):
    rows = []
    step = 1
    for phase, count in zip(("A", "B"), counts):
        for _ in range(count):
            rows.append({"type": "Phase", "fixture_id": fixture_id, "step": step, "phase": phase})
            step += 1
    return rows


def _fixture(fixture_id, composition=(8, 12, 6), phases=(2, 4), union=True, texts=None):
    n2, n3, n1 = composition
    skeleton = f"{fixture_id}-skeleton"
    episode = f"{fixture_id}-episode"
    cuts = {26: [8, 20], 6: [2, 4], 12: [3, 4, 6, 8, 9]}[n2 + n3 + n1]
    payload = {
        "fixtures": [{
            "type": "FixtureReading", "fixture_id": fixture_id, "episode_id": episode,
            "skeleton_chain_id": skeleton,
        }],
        "episodes": [{
            "type": "Episode", "episode_id": episode, "journey_id": f"{fixture_id}-journey",
            "n2": n2, "n3": n3, "n1": n1, "skeleton_chain_id": skeleton,
        }],
        "chains": [{"type": "Chain", "chain_id": skeleton, "n": n2 + n3 + n1, "cuts": cuts}],
        "phases": _phases(fixture_id, phases),
        "full": [],
        "sources": [],
    }
    if union:
        union_id = f"{fixture_id}-union"
        union_chain = f"{fixture_id}-boundary"
        payload["fixtures"][0]["union_id"] = union_id
        payload["unions"] = [{
            "type": "Union", "union_id": union_id, "start": Fraction(0), "chain_id": union_chain, "uniform": False,
        }]
        payload["chains"].append({"type": "Chain", "chain_id": union_chain, "n": 12, "cuts": [3, 4, 6, 8, 9]})
    values = texts or {name: f"{fixture_id}-{name}" for name in CARRIED}
    for property_id in CARRIED:
        payload["full"].append({
            "type": "FullProperty", "fixture_id": fixture_id, "property": property_id, "text": values[property_id],
        })
    payload["sources"].extend((
        _source(f"{fixture_id}-episode", "Episode", [_text("episode_id", episode)], "episode", "Episode",
                [_text("episode_id", episode)], EPISODE_DOC),
        _source(f"{fixture_id}-chain", "Chain", [_text("chain_id", skeleton)], "episode", "Chain",
                [_text("chain_id", skeleton)], EPISODE_DOC),
    ))
    for phase in payload["phases"]:
        payload["sources"].append(_source(
            f"{fixture_id}-p{phase['step']}", "Phase",
            [_text("fixture_id", fixture_id), _int("step", phase["step"])], "phases", "Phase",
            [_int("step", phase["step"])], EPISODE_DOC))
    if union:
        payload["sources"].extend((
            _source(f"{fixture_id}-union", "Union", [_text("union_id", union_id)], "union", "Union",
                    [_text("union_id", union_id)], UNION_DOC),
            _source(f"{fixture_id}-uchain", "Chain", [_text("chain_id", union_chain)], "union", "Chain",
                    [_text("chain_id", union_chain)], UNION_DOC),
        ))
    for row in payload["full"]:
        role, table, key = _full_source(fixture_id, row["property"])
        payload["sources"].append(_source(
            f"{fixture_id}-{row['property']}", "FullProperty",
            [_text("fixture_id", fixture_id), _text("property", row["property"])], role, table, key, EPISODE_DOC))
    return payload


def _merge(left, right):
    out = {"type": "ProjectRequest"}
    for name in ("fixtures", "episodes", "chains", "phases", "full", "sources"):
        out[name] = left[name] + right[name]
    if "unions" in left or "unions" in right:
        out["unions"] = left.get("unions", []) + right.get("unions", [])
    return out


def _master():
    twin = {name: f"twin-{name}" for name in CARRIED}
    return _merge(_fixture("M"), _fixture("twin", texts=twin))


def _correspond(partitions=32, equal=4, affine=4, coprime=4, factors=4, squares=4, n=6):
    payload = {
        "type": "CorrespondRequest", "n": n,
        "counts": [{"type": "Count", "n": n, "partitions": partitions, "equal_partitions": equal}],
        "census": [{"type": "CensusRow", "n": n, "class": "affine", "count": affine}],
        "integer": [{"type": "Integer", "integer_id": "n", "value": n, "role": "other"}],
        "classes": [{
            "type": "Class", "integer_id": "n", "class": "composite", "tau": 4, "omega": 2,
            "b": 4, "squarefree": False,
        }],
        "coprime_pairs": [{"type": "CoprimePair", "integer_id": "n", "a": index, "b": n}
                          for index in range(1, coprime + 1)],
        "factor_pairs": [{"type": "FactorPair", "integer_id": "n", "a": index, "b": n}
                         for index in range(1, factors + 1)],
        "square_factors": [{"type": "SquareFactor", "integer_id": "n", "d": index, "u": 1, "v": n}
                           for index in range(1, squares + 1)],
        "sources": [
            _source("count", "Count", [_int("n", n)], "counts", "Count", [_int("n", n)], COUNT_DOC),
            _source("census", "CensusRow", [_int("n", n), _text("class", "affine")], "census", "CensusRow",
                    [_int("n", n), _text("class", "affine")], CENSUS_DOC),
            _source("integer", "Integer", [_text("integer_id", "n")], "arithmetic", "Integer",
                    [_text("integer_id", "n")], ARITH_DOC),
            _source("class", "Class", [_text("integer_id", "n")], "arithmetic", "Class",
                    [_text("integer_id", "n")], ARITH_DOC),
        ],
    }
    for index in range(1, coprime + 1):
        payload["sources"].append(_source(
            f"c{index}", "CoprimePair", [_text("integer_id", "n"), _int("a", index)], "arithmetic",
            "CoprimePair", [_text("integer_id", "n"), _int("a", index)], ARITH_DOC))
    for index in range(1, factors + 1):
        payload["sources"].append(_source(
            f"f{index}", "FactorPair", [_text("integer_id", "n"), _int("a", index)], "arithmetic",
            "FactorPair", [_text("integer_id", "n"), _int("a", index)], ARITH_DOC))
    for index in range(1, squares + 1):
        payload["sources"].append(_source(
            f"s{index}", "SquareFactor", [_text("integer_id", "n"), _int("d", index), _int("u", 1)],
            "arithmetic", "SquareFactor",
            [_text("integer_id", "n"), _int("d", index), _int("u", 1)], ARITH_DOC))
    return payload


def _loss_pair(left_valence="success", right_valence="disappointment", left_id="E1", right_id="E3"):
    def one(fixture_id, valence):
        base = _fixture(fixture_id, composition=(2, 2, 2), phases=(1, 1), union=False, texts={
            name: "same" for name in CARRIED
        })
        base["type"] = "LossesRequest"
        for row in base["full"]:
            if row["property"] not in ("w1", "heights", "offsets"):
                continue
        base["full"] = [row for row in base["full"] if row["property"] in ("w1", "heights", "offsets")]
        base["sources"] = [ref for ref in base["sources"]
                           if ref["derived_table"] != "FullProperty" or ref["derived_key"][1]["text"] in
                           ("w1", "heights", "offsets")]
        base["sounds"] = [{
            "type": "Sound", "fixture_id": fixture_id, "row_id": "row2", "group_index": 0, "sound_index": 0,
            "start": Fraction(0), "end": Fraction(1, 2), "attribute": "tone",
        }]
        base["row1"] = [{
            "type": "Row1", "fixture_id": fixture_id, "row1_id": "row1", "fit_mode": "G",
            "start_abs": 0, "column_count": 6,
        }]
        journey_id = f"{fixture_id}-journey"
        base["journeys"] = [{
            "type": "Journey", "fixture_id": fixture_id, "journey_id": journey_id, "status": "main-journey",
            "first_arrival_index": 1, "last_index": 1, "episode_status": "produced",
        }]
        base["states"] = [
            {"type": "State", "fixture_id": fixture_id, "state": "A"},
            {"type": "State", "fixture_id": fixture_id, "state": "B"},
        ]
        base["edges"] = [{"type": "Edge", "fixture_id": fixture_id, "from_state": "A", "to_state": "B"}]
        base["goals"] = [{"type": "Goal", "fixture_id": fixture_id, "state": "B"}]
        base["outcomes"] = [{
            "type": "Outcome", "fixture_id": fixture_id, "evaluation": "evaluated", "outcome": valence,
        }]
        base["sources"].extend((
            _source(f"{fixture_id}-sound", "Sound",
                    [_text("fixture_id", fixture_id), _text("row_id", "row2"), _int("group_index", 0),
                     _int("sound_index", 0)],
                    "sound", "Sound", [_text("row_id", "row2"), _int("group_index", 0), _int("sound_index", 0)],
                    EPISODE_DOC),
            _source(f"{fixture_id}-row1", "Row1",
                    [_text("fixture_id", fixture_id), _text("row1_id", "row1")], "row1", "Row1",
                    [_text("row1_id", "row1")], EPISODE_DOC),
            _source(f"{fixture_id}-journey", "Journey",
                    [_text("fixture_id", fixture_id), _text("journey_id", journey_id)], "journey", "Journey",
                    [_text("journey_id", journey_id)], EPISODE_DOC),
            _source(f"{fixture_id}-A", "State", [_text("fixture_id", fixture_id), _text("state", "A")],
                    "graph", "State", [_text("state", "A")], EPISODE_DOC),
            _source(f"{fixture_id}-B", "State", [_text("fixture_id", fixture_id), _text("state", "B")],
                    "graph", "State", [_text("state", "B")], EPISODE_DOC),
            _source(f"{fixture_id}-edge", "Edge",
                    [_text("fixture_id", fixture_id), _text("from_state", "A"), _text("to_state", "B")],
                    "graph", "Edge", [_text("from_state", "A"), _text("to_state", "B")], EPISODE_DOC),
            _source(f"{fixture_id}-goal", "Goal", [_text("fixture_id", fixture_id), _text("state", "B")],
                    "graph", "Goal", [_text("state", "B")], EPISODE_DOC),
            _source(f"{fixture_id}-outcome", "Outcome",
                    [_text("fixture_id", fixture_id), _text("evaluation", "evaluated")], "outcome", "Outcome",
                    [_text("evaluation", "evaluated")], EPISODE_DOC),
        ))
        return base

    left, right = one(left_id, left_valence), one(right_id, right_valence)
    out = {"type": "LossesRequest"}
    for name in ("fixtures", "episodes", "chains", "phases", "full", "sounds", "row1", "journeys", "states",
                 "edges", "goals", "outcomes", "sources"):
        out[name] = left[name] + right[name]
    return out


class Workspace(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="p09cli-")
        self.dir = pathlib.Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def run_cli(self, command, payload, name="case"):
        inp, out = self.dir / f"{name}.in.json", self.dir / f"{name}.out.json"
        inp.write_bytes(wire(payload))
        code = cli.main([command, "--input", str(inp), "--output", str(out)])
        return code, (out.read_bytes() if out.exists() else None)

    def result(self, command, payload, name="case"):
        code, out = self.run_cli(command, payload, name)
        self.assertEqual(code, 0, out)
        return SCHEMA.decode(out, require_canonical=True).payload

    def refused(self, command, payload, name="case"):
        code, out = self.run_cli(command, payload, name)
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
        tree = ast.parse((ROOT / "project09_common_representations/container/reference_source.py").read_text(
            encoding="utf-8"))
        imported = {a.name for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
        imported |= {n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        self.assertFalse(any("rules" in name for name in imported), imported)

    def test_the_accepted_core_file_is_unchanged(self):
        data = (ROOT / "project09_common_representations/core.py").read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), cli.CORE_SHA256)
        self.assertEqual(len(data), 13827)
        self.assertNotIn(b"\r", data)


class ProjectCommand(Workspace):
    def test_master_readings_stay_distinct(self):
        found = self.result("project", _master(), "master")
        rows = {(row["fixture_id"], row["reading"]): row for row in found["projections"]}
        chains = {row["chain_id"]: row for row in found["chains"]}
        row1 = rows[("M", "row1-columns")]
        arithmetic = rows[("M", "arithmetic")]
        story = rows[("M", "story-steps")]
        union = rows[("M", "boundary-union")]
        self.assertEqual(row1["unit"], "cols1")
        self.assertEqual(arithmetic["unit"], "unit(n)")
        self.assertEqual(story["unit"], "step")
        self.assertEqual(union["unit"], "cols1")
        self.assertEqual(row1["chain_id"], arithmetic["chain_id"])
        self.assertNotEqual(story["chain_id"], row1["chain_id"])
        self.assertNotEqual(union["chain_id"], row1["chain_id"])
        self.assertEqual(chains[row1["chain_id"]]["n"], 26)
        self.assertEqual(chains[row1["chain_id"]]["cuts"], [8, 20])
        self.assertEqual(chains[story["chain_id"]]["n"], 6)
        self.assertEqual(chains[story["chain_id"]]["cuts"], [2])
        self.assertEqual(chains[union["chain_id"]]["n"], 12)
        witness = found["witnesses"][0]
        self.assertTrue(witness["same_skeleton"])
        self.assertIn("valence", witness["differs_in"])
        self.assertNotIn("n", witness["differs_in"])
        self.assertNotIn("block-order", witness["differs_in"])
        chains_cited = [ref for ref in found["sources"]
                        if ref["derived_table"] == "Witness" and ref["source_table"] == "Chain"]
        self.assertEqual({ref["source_key"][0]["text"] for ref in chains_cited}, {"M-skeleton", "twin-skeleton"})

    def test_two_phase_counts_may_differ_from_row1(self):
        payload = _fixture("M", phases=(1, 1))
        payload["type"] = "ProjectRequest"
        found = self.result("project", payload, "two")
        rows = {row["reading"]: row for row in found["projections"]}
        chains = {row["chain_id"]: row for row in found["chains"]}
        self.assertEqual(chains[rows["story-steps"]["chain_id"]]["n"], 2)
        self.assertEqual(chains[rows["row1-columns"]["chain_id"]]["cuts"], [8, 20])
        self.assertEqual(found["witnesses"], [])

    def test_one_phase_is_refused(self):
        payload = _fixture("M", phases=(2, 0))
        payload["phases"] = [row for row in payload["phases"] if row["phase"] == "A"]
        payload["sources"] = [ref for ref in payload["sources"] if ref["derived_table"] != "Phase" or
                              ref["ref_id"] in {f"M-p{row['step']}" for row in payload["phases"]}]
        payload["type"] = "ProjectRequest"
        out, report = self.refused("project", payload, "one-phase")
        self.assertIn(b"phase A and phase B", out)
        self.assertIn("P09.E1", report)

    def test_an_equal_union_keeps_its_reading(self):
        payload = _fixture("M")
        payload["chains"][1] = {"type": "Chain", "chain_id": "M-boundary", "n": 26, "cuts": [8, 20]}
        payload["type"] = "ProjectRequest"
        found = self.result("project", payload, "equal-union")
        rows = {row["reading"]: row for row in found["projections"]}
        self.assertEqual(rows["boundary-union"]["unit"], "cols1")
        self.assertNotEqual(rows["boundary-union"]["chain_id"], rows["row1-columns"]["chain_id"])
        chains = {row["chain_id"]: row for row in found["chains"]}
        self.assertEqual(chains[rows["boundary-union"]["chain_id"]]["cuts"], [8, 20])

    def test_a_missing_union_omits_the_reading(self):
        payload = _fixture("M", union=False)
        payload["type"] = "ProjectRequest"
        found = self.result("project", payload, "no-union")
        self.assertEqual({row["reading"] for row in found["projections"]},
                         {"row1-columns", "arithmetic", "story-steps"})

    def test_a_different_arithmetic_chain_is_refused(self):
        payload = _fixture("M")
        payload["episodes"][0]["n1"] = 5
        payload["type"] = "ProjectRequest"
        out, report = self.refused("project", payload, "arithmetic")
        self.assertIn(b"P09.E1", out)
        self.assertIn("P09.E1", report)
        self.assertNotIn(b"ProjectResult", out)

    def test_an_extra_phase_key_and_a_different_document_are_refused(self):
        payload = _fixture("M")
        payload["type"] = "ProjectRequest"
        phase = next(ref for ref in payload["sources"] if ref["ref_id"] == "M-p1")
        phase["source_key"] = [_int("step", 1), _text("phase", "A")]
        out, _report = self.refused("project", payload, "extra-key")
        self.assertIn(b"exact key", out)
        phase["source_key"] = [_int("step", 1)]
        phase["source_document_sha256"] = "ff" * 32
        out, _report = self.refused("project", payload, "document")
        self.assertIn(b"one source document", out)

    def test_the_same_lattice_is_kept_once_and_a_conflict_is_refused(self):
        found = self.result("project", _master(), "once")
        witness = found["witnesses"][0]["witness_id"]
        lattices = [ref for ref in found["sources"]
                    if ref["derived_table"] == "Witness" and ref["derived_key"][0]["text"] == witness
                    and ref["source_table"] == "Lattice" and ref["role"] == "row1"]
        self.assertEqual(len(lattices), 2)
        self.assertEqual({ref["source_key"][0]["text"] for ref in lattices}, {"M-lattice", "twin-lattice"})
        payload = _master()
        offsets = next(ref for ref in payload["sources"] if ref["ref_id"] == "M-offsets")
        offsets["source_run"] = OTHER_RUN
        out, report = self.refused("project", payload, "conflict")
        self.assertIn(b"source_run", out)
        self.assertIn("source_run", report)

    def test_a_missing_chain_and_a_repeated_fixture_are_sorter_errors(self):
        payload = _fixture("M")
        payload["type"] = "ProjectRequest"
        payload["fixtures"][0]["skeleton_chain_id"] = "missing"
        payload["episodes"][0]["skeleton_chain_id"] = "missing"
        out, report = self.refused("project", payload, "missing-chain")
        self.assertIn(b"missing-reference", out)
        self.assertIn("(P09.E1)", report)
        payload = _master()
        payload["fixtures"][1]["fixture_id"] = "M"
        out, report = self.refused("project", payload, "conflict")
        self.assertIn(b"conflict", out)
        self.assertIn("(P09.E1)", report)


class CorrespondCommand(Workspace):
    def test_the_master_counts_hold_and_a_disagreement_is_kept(self):
        found = self.result("correspond", _correspond(), "holds")
        rows = {row["name"]: row for row in found["correspondences"]}
        self.assertEqual(set(rows), {
            "cuts-compositions", "equal-divisors", "affine-divisors", "coprime-subsets", "factor-square",
        })
        self.assertTrue(all(row["holds"] for row in rows.values()))
        self.assertEqual((rows["cuts-compositions"]["left_count"], rows["cuts-compositions"]["right_count"]), (32, 32))
        self.assertEqual(rows["coprime-subsets"]["right_count"], 4)
        changed = _correspond(partitions=31, equal=3, affine=9, coprime=3, factors=5, squares=4)
        found = self.result("correspond", changed, "changed")
        rows = {row["name"]: row for row in found["correspondences"]}
        self.assertEqual(rows["cuts-compositions"]["left_count"], 31)
        self.assertEqual(rows["cuts-compositions"]["right_count"], 32)
        self.assertFalse(rows["cuts-compositions"]["holds"])
        self.assertEqual(rows["equal-divisors"]["left_count"], 3)
        self.assertEqual(rows["equal-divisors"]["right_count"], 4)
        self.assertEqual(rows["affine-divisors"]["left_count"], 9)
        self.assertEqual(rows["coprime-subsets"]["left_count"], 3)
        self.assertEqual(rows["coprime-subsets"]["right_count"], 4)
        self.assertEqual(rows["factor-square"]["left_count"], 5)
        self.assertEqual(rows["factor-square"]["right_count"], 4)

    def test_a_census_of_another_n_is_refused(self):
        payload = _correspond()
        payload["census"][0]["n"] = 5
        census = next(ref for ref in payload["sources"] if ref["ref_id"] == "census")
        census["derived_key"][0]["int"] = 5
        census["source_key"][0]["int"] = 5
        out, report = self.refused("correspond", payload, "census-n")
        self.assertIn(b"P09.E1", out)
        self.assertIn("P09.E1", report)


class LossesCommand(Workspace):
    def test_shared_skeleton_preserves_structure_and_forgets_valence(self):
        found = self.result("losses", _loss_pair(), "valence")
        rows = {row["property"]: row["status"] for row in found["losses"]}
        for name in ("n", "block-order", "block-lengths", "equality", "cuts"):
            self.assertEqual(rows[name], "preserved")
        self.assertEqual(rows["valence"], "forgotten")
        self.assertEqual(rows["w1"], "preserved")
        self.assertEqual(rows["durations"], "preserved")

    def test_an_unrelated_journey_is_refused(self):
        payload = _loss_pair()
        journey = payload["journeys"][0]
        journey["journey_id"] = "other"
        ref = next(item for item in payload["sources"] if item["ref_id"] == "E1-journey")
        ref["derived_key"][1]["text"] = "other"
        ref["source_key"][0]["text"] = "other"
        out, report = self.refused("losses", payload, "other-journey")
        self.assertIn(b"not the episode's journey", out)
        self.assertIn("P09.E1", report)
        payload = _loss_pair()
        ref = next(item for item in payload["sources"] if item["ref_id"] == "E1-journey")
        ref["source_document_sha256"] = "ff" * 32
        out, report = self.refused("losses", payload, "journey-document")
        self.assertIn(b"one source document", out)
        self.assertIn("P09.E1", report)

    def test_w1_and_offsets_must_cite_one_lattice(self):
        payload = _loss_pair()
        offsets = next(item for item in payload["sources"] if item["ref_id"] == "E1-offsets")
        offsets["source_key"] = [_text("lattice_id", "other-lattice")]
        out, report = self.refused("losses", payload, "two-lattices")
        self.assertIn(b"same lattice", out)
        self.assertIn("P09.E1", report)


class Adapter(unittest.TestCase):
    def test_only_the_named_sorter_cases_are_labeled(self):
        missing = adapter.annotate("missing-reference", "FixtureReading", "skeleton_chain_id",
                                   "the whole tuple must match one target row")
        repeated = adapter.annotate("duplicate", "Count", "n", "a key is repeated")
        other = adapter.annotate("wrong-type", "Count", "partitions", "NAT needs an integer >= 0")
        self.assertIn("(P09.E1)", missing)
        self.assertIn("(P09.E1)", repeated)
        self.assertNotIn("P09.E1", other)
