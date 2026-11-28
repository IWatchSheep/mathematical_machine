"""PROJECT-01 1.1.0: the source CLI (cli.py) against independently stated results (tests/expected.py),
the verification conditions P01.V1 ... P01.V8 (exhaustively, with oracles that do not use core.py),
the errors P01.E1 and P01.E2, and the container.

The accepted 29 mathematical tests of 1.0.0 (test_project01.py) are unchanged and run separately.
"""

import csv
import io
import itertools
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from machine_exchange import ERROR_REGISTRY, decode_document, sha256_hex
from machine_sorter import NotApproved, read_rules

from project01_ordered_units import cli
from project01_ordered_units.tests import expected as X

ROOT = pathlib.Path(__file__).resolve().parents[2]
AP = cli.approved_container()
SCHEMA = AP.schemas[cli.RULESET]


def request_bytes(payload):
    return SCHEMA.encode(payload)


class Workspace(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="p01cli-")
        self.dir = pathlib.Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def run_cli(self, command, data, name="case"):
        """(exit code, output bytes or None, problems CSV bytes or None) of one in-process run."""
        inp, out = self.dir / f"{name}.in.json", self.dir / f"{name}.out.json"
        inp.write_bytes(data)
        code = cli.main([command, "--input", str(inp), "--output", str(out)])
        csv_path = pathlib.Path(f"{out}.problems.csv")
        return (code, out.read_bytes() if out.exists() else None,
                csv_path.read_bytes() if csv_path.exists() else None)

    def result(self, command, payload):
        code, out, _ = self.run_cli(command, request_bytes(payload))
        self.assertEqual(code, 0, out)
        return SCHEMA.decode(out, require_canonical=True).payload


# ---------------------------------------------------------------------------- container
class Container(unittest.TestCase):
    def test_container_is_the_accepted_transcription(self):
        """Byte-identical to the PROJECT-01 rule document and reference accepted in the INFRA-03 review."""
        for mine, accepted, digest in ((cli.RULES_FILE, "p01_rules.json", cli.RULES_SHA256),
                                       (cli.REFERENCE_FILE, "p01_reference.json", cli.REFERENCE_SHA256)):
            data = (cli.CONTAINER / mine).read_bytes()
            self.assertEqual(sha256_hex(data), digest)
            self.assertEqual(data, (ROOT / "machine_sorter" / "evidence" / accepted).read_bytes())

    def test_container_holds_only_the_production_rule_set(self):
        """Test-only rule sets (routing, examples, other containers) stay in machine_sorter/tests."""
        rules = read_rules((cli.CONTAINER / cli.RULES_FILE).read_bytes(), require_canonical=True).payload
        self.assertEqual([r["ruleset_id"] for r in rules["rulesets"]], ["project01.io"])
        self.assertEqual(sorted(c["command"] for c in rules["commands"]),
                         ["count", "describe", "equal-partitions", "join-meet", "refine"])
        self.assertEqual({c["component"] for c in rules["commands"]}, {"P01"})
        self.assertEqual(rules["edges"], [])

    def test_the_five_commands_and_their_bundles(self):
        rules = AP.payload
        got = {c["command"]: (c["request_bundle"], c["result_bundle"]) for c in rules["commands"]}
        self.assertEqual(got, {"describe": ("DescribeRequest", "DescribeResult"),
                               "equal-partitions": ("EqualPartitionsRequest", "EqualPartitionsResult"),
                               "refine": ("RefineRequest", "RefineResult"),
                               "join-meet": ("JoinMeetRequest", "JoinMeetResult"),
                               "count": ("CountRequest", "CountResult")})
        self.assertEqual({k: v[0] for k, v in cli.COMMANDS.items()}, {k: v[0] for k, v in got.items()})

    def test_an_altered_container_is_not_approved(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in (cli.RULES_FILE, cli.REFERENCE_FILE):
                folder = pathlib.Path(tmp) / name
                folder.mkdir()
                for n in (cli.RULES_FILE, cli.REFERENCE_FILE):
                    (folder / n).write_bytes((cli.CONTAINER / n).read_bytes())
                data = (folder / name).read_bytes()
                (folder / name).write_bytes(data.replace(b'"POS"', b'"NAT"', 1))
                with self.assertRaises(NotApproved):
                    cli.approved_container(folder)

    def test_an_altered_container_is_an_internal_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            inp, out = pathlib.Path(tmp) / "in.json", pathlib.Path(tmp) / "out.json"
            inp.write_bytes(request_bytes(X.CASES["X-CNT"][1]))
            with mock.patch.object(cli, "RULES_SHA256", "0" * 64):
                code = cli.main(["count", "--input", str(inp), "--output", str(out)])
            self.assertEqual(code, 1)
            err = decode_document(out.read_bytes(), ERROR_REGISTRY).payload
            self.assertEqual((err["category"], err["kind"]), ("InternalError", "internal"))


# ---------------------------------------------------------------------------- expected results
class ExpectedResults(Workspace):
    def test_every_acceptance_example(self):
        for name, (command, request, expected) in X.CASES.items():
            with self.subTest(name):
                self.assertEqual(self.result(command, request), expected)

    def test_output_document(self):
        """Canonical, schema project01.io 1.0.0, provenance P01 1.1.0 'source' with the input's SHA-256."""
        data = request_bytes(X.CASES["X-CNT"][1])
        code, out, problems = self.run_cli("count", data)
        self.assertEqual((code, problems), (0, None))
        doc = SCHEMA.decode(out, require_canonical=True)
        self.assertEqual((doc.schema, doc.schema_version), X.SCHEMA)
        self.assertEqual(doc.fingerprint, sha256_hex(out))
        producer = doc.provenance["producer"]
        self.assertEqual((producer["component"], producer["interface_version"], producer["artifact_version"]),
                         ("P01", "1.1.0", "source"))
        self.assertEqual(doc.provenance["inputs"], [{"type": "InputFile", "name": "input", "sha256": sha256_hex(data)}])

    def test_deterministic(self):
        data = request_bytes(X.CASES["X-JM"][1])
        outs = {self.run_cli("join-meet", data, name=f"r{i}")[1] for i in range(3)}
        self.assertEqual(len(outs), 1)

    def test_row_order_of_the_request_does_not_matter(self):
        for name in ("X-REF", "X-JM"):
            command, request, expected = X.CASES[name]
            shuffled = dict(request, chains=request["chains"][::-1], pairs=request["pairs"][::-1])
            with self.subTest(name):
                self.assertEqual(self.result(command, shuffled), expected)

    def test_p01_r1_locations_are_original_positions_in_every_order(self):
        """P01-R1: for every ordering of a request with one bad row, the location is where that row is."""
        good = [X.chain("a", 5, [1]), X.chain("m", 5, [2]), X.chain("z", 5, [3])]
        bad = X.chain("k", 5, [5])
        for pos in range(4):
            for order in itertools.permutations(good):
                rows = list(order)
                rows.insert(pos, bad)
                with self.subTest(pos=pos, order=[r["chain_id"] for r in order]):
                    code, out, _ = self.run_cli("describe", _wire_bytes({"type": "DescribeRequest", "chains": rows}),
                                                name=f"r1-{pos}-{''.join(r['chain_id'] for r in order)}")
                    self.assertEqual(code, 2)
                    self.assertEqual(decode_document(out, ERROR_REGISTRY).payload["location"],
                                     f"$.payload.chains[{pos}].cuts")

    def test_a_non_canonical_request_is_read(self):
        """A hand-written request need not be canonical; the result always is."""
        data = X.raw(b'{ "n" : 6 , "type" : "CountRequest" }')
        code, out, _ = self.run_cli("count", data)
        self.assertEqual(code, 0)
        self.assertEqual(SCHEMA.decode(out, require_canonical=True).payload, X.CASES["X-CNT"][2])

    def test_no_temporary_files_are_left(self):
        self.run_cli("count", request_bytes(X.CASES["X-CNT"][1]))
        self.run_cli("count", _wire_bytes({"type": "CountRequest", "n": 0}), name="bad")
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()),
                         ["bad.in.json", "bad.out.json", "bad.out.json.problems.csv", "case.in.json", "case.out.json"])

    def test_every_result_passes_sort_as_an_output_section(self):
        """S.V2 for outputs: TAG then SORT reproduce each result exactly (what STORE will require)."""
        for name, (command, request, expected) in X.CASES.items():
            with self.subTest(name):
                cli.self_check(AP, command, expected)


# ---------------------------------------------------------------------------- oracles (no core.py)
def oracle_cut_sets(n):
    """All subsets of 1..n-1 by itertools, independent of core.all_cut_sets (bit masks)."""
    inner = range(1, n)
    return [list(c) for r in range(n) for c in itertools.combinations(inner, r)]


def oracle_divisors(n):
    return [d for d in range(1, n + 1) if any(d * k == n for k in range(1, n + 1))]


def oracle_blocks(n, cuts):
    lengths, last = [], 0
    for c in list(cuts) + [n]:
        lengths.append(c - last)
        last = c
    return lengths


def oracle_refines(n, a, b):
    """a refines b iff every block of a lies inside one block of b (the block definition, 05 Def. 3.2)."""
    def owner(cuts, unit):           # the index of the block of unit (1..n)
        return sum(1 for c in cuts if c < unit)
    return all(owner(b, u) == owner(b, u + 1) for u in range(1, n) if owner(a, u) == owner(a, u + 1))


class VerificationConditions(Workspace):
    """P01.V1 ... P01.V8 through the CLI, exhaustively for small n."""

    def describe(self, n):
        """Every cut set of [n], described twice: as cuts, and as compositions (two requests, E8);
        the two results are merged here for the checks."""
        cut_sets = oracle_cut_sets(n)
        chains = [X.chain(f"k{i}", n, c) for i, c in enumerate(cut_sets)]
        comps = [{"type": "Composition", "chain_id": f"c{i}", "parts": oracle_blocks(n, c)}
                 for i, c in enumerate(cut_sets)]
        a = self.result("describe", {"type": "DescribeRequest", "chains": chains})
        b = self.result("describe", {"type": "DescribeRequest", "compositions": comps})
        return cut_sets, {k: a[k] + b[k] for k in ("chains", "blocks", "properties")}

    def test_v1_to_v4_describe(self):
        for n in range(1, 9):
            cut_sets, res = self.describe(n)
            blocks = {}
            for b in res["blocks"]:
                blocks.setdefault(b["chain_id"], []).append(b)
            chains = {c["chain_id"]: c for c in res["chains"]}
            props = {p["chain_id"]: p for p in res["properties"]}
            self.assertEqual(len(chains), 2 * len(cut_sets))
            for i, cuts in enumerate(cut_sets):
                for cid in (f"k{i}", f"c{i}"):
                    rows = sorted(blocks[cid], key=lambda b: b["block_index"])
                    lengths = [b["length"] for b in rows]
                    self.assertEqual(sum(lengths), n)                                   # V1
                    self.assertTrue(all(x >= 1 for x in lengths))                       # V1
                    self.assertEqual([b["block_index"] for b in rows], list(range(len(rows))))
                    self.assertEqual(rows[0]["start"], 0)                               # V2
                    for b0, b1 in zip(rows, rows[1:]):
                        self.assertEqual(b1["start"], b0["start"] + b0["length"])       # V2
                    self.assertEqual(chains[cid]["cuts"], cuts)                         # V3 both directions
                    self.assertEqual(lengths, oracle_blocks(n, cuts))                   # V3
                    self.assertEqual(props[cid]["composition"], lengths)
                    equal = len(set(lengths)) == 1
                    self.assertEqual(props[cid]["is_equal"], equal)                     # V4
                    if equal:
                        self.assertEqual(n % props[cid]["block_length"], 0)             # V4
                    else:
                        self.assertNotIn("block_length", props[cid])

    def test_v5_refine(self):
        for n in range(1, 7):
            sets = oracle_cut_sets(n)
            chains = [X.chain(f"k{i}", n, c) for i, c in enumerate(sets)]
            pairs = [X.pair(f"p{i}.{j}", f"k{i}", f"k{j}") for i in range(len(sets)) for j in range(len(sets))]
            res = self.result("refine", {"type": "RefineRequest", "chains": chains, "pairs": pairs})
            got = {r["pair_id"]: (r["a_refines_b"], r["b_refines_a"]) for r in res["refinements"]}
            self.assertEqual(len(got), len(sets) ** 2)
            for i, a in enumerate(sets):
                for j, b in enumerate(sets):
                    inclusion = (set(b) <= set(a), set(a) <= set(b))
                    self.assertEqual(got[f"p{i}.{j}"], inclusion)                       # V5
                    self.assertEqual(inclusion, (oracle_refines(n, a, b), oracle_refines(n, b, a)))

    def test_v6_equal_partitions(self):
        for n in range(1, 31):
            res = self.result("equal-partitions", {"type": "EqualPartitionsRequest", "n": n})
            got = {c["chain_id"]: c for c in res["chains"]}
            ds = oracle_divisors(n)
            self.assertEqual(sorted(got), sorted(f"d{d}" for d in ds))
            for d in ds:
                self.assertEqual(got[f"d{d}"]["cuts"], list(range(d, n, d)))
            pairs = [X.pair(f"p{d}.{e}", f"d{d}", f"d{e}") for d in ds for e in ds]
            ref = self.result("refine", {"type": "RefineRequest", "chains": res["chains"], "pairs": pairs})
            rel = {r["pair_id"]: r["a_refines_b"] for r in ref["refinements"]}
            for d in ds:
                for e in ds:
                    self.assertEqual(rel[f"p{d}.{e}"], e % d == 0, (n, d, e))            # V6: K_d ⊇ K_e ⇔ d | e

    def test_v7_join_meet_lattice(self):
        for n in range(1, 6):
            sets = oracle_cut_sets(n)
            chains = [X.chain(f"k{i}", n, c) for i, c in enumerate(sets)]
            pairs = [X.pair(f"p{i}.{j}", f"k{i}", f"k{j}") for i in range(len(sets)) for j in range(len(sets))]
            res = self.result("join-meet", {"type": "JoinMeetRequest", "chains": chains, "pairs": pairs})
            cuts = {c["chain_id"]: c["cuts"] for c in res["chains"]}
            for row in res["joinmeet"]:
                i, j = (int(x) for x in row["pair_id"][1:].split("."))
                a, b, join, meet = sets[i], sets[j], cuts[row["join_id"]], cuts[row["meet_id"]]
                self.assertTrue(oracle_refines(n, join, a) and oracle_refines(n, join, b))
                for c in sets:                                                              # V7 join
                    if oracle_refines(n, c, a) and oracle_refines(n, c, b):
                        self.assertTrue(oracle_refines(n, c, join))
                self.assertTrue(oracle_refines(n, a, meet) and oracle_refines(n, b, meet))
                for c in sets:                                                              # V7 meet
                    if oracle_refines(n, a, c) and oracle_refines(n, b, c):
                        self.assertTrue(oracle_refines(n, meet, c))

    def test_v8_count(self):
        for n in range(1, 13):
            res = self.result("count", {"type": "CountRequest", "n": n})
            self.assertEqual(res["counts"], [{"type": "Count", "n": n, "partitions": len(oracle_cut_sets(n)),
                                              "equal_partitions": len(oracle_divisors(n))}])

    def test_v8_count_at_the_limit(self):
        res = self.result("count", {"type": "CountRequest", "n": cli.N_MAX})
        self.assertEqual(res["counts"][0]["partitions"], 2 ** (cli.N_MAX - 1))
        self.assertEqual(res["counts"][0]["equal_partitions"], 25)      # 10000 = 2^4 * 5^4: (4+1)(4+1)


# ---------------------------------------------------------------------------- errors
def problem_rows(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8"))))


class Errors(Workspace):
    def check_refusal(self, code, out, problems, category, kind, location):
        self.assertEqual(code, 2)
        err = decode_document(out, ERROR_REGISTRY, require_canonical=True)
        self.assertEqual((err.payload["category"], err.payload["kind"], err.payload["location"]),
                         (category, kind, location))
        rows = problem_rows(problems)
        self.assertGreaterEqual(len(rows), 1)
        self.assertEqual(rows[0]["role"], "rejection")
        return err

    def test_p01_e1(self):
        for name, (command, payload, code, category, kind, location, why) in X.REFUSALS.items():
            with self.subTest(name, why=why):
                data = _wire_bytes(payload)
                err = self.check_refusal(*self.run_cli(command, data, name=name), category, kind, location)
                self.assertEqual(err.provenance["producer"]["component"], "P01")

    def test_p01_e2(self):
        for name, (text, category, kind, location) in X.RAW_REFUSALS.items():
            with self.subTest(name):
                self.check_refusal(*self.run_cli("count", X.raw(text), name=name), category, kind, location)

    def test_p01_e2_document_level(self):
        cases = {"wrong-schema-version": X.raw(b'{"type":"CountRequest","n":6}', schema_version=b"1.1.0"),
                 "not-utf8": b"\xff\xfe",
                 "bom": b"\xef\xbb\xbf" + X.raw(b'{"type":"CountRequest","n":6}'),
                 "not-a-document": b'{"type":"CountRequest","n":6}'}
        for name, data in cases.items():
            with self.subTest(name):
                code, out, problems = self.run_cli("count", data, name=name)
                self.assertEqual(code, 2)
                self.assertEqual(decode_document(out, ERROR_REGISTRY).payload["category"], "InputError")
                self.assertEqual(problem_rows(problems)[0]["role"], "rejection")

    def test_sort_rejections_are_reported_as_rows(self):
        command, payload = X.REFUSALS["E1-missing-chain"][:2]
        _, _, problems = self.run_cli(command, _wire_bytes(payload))
        rows = problem_rows(problems)
        self.assertIn("missing-reference", rows[0]["message"])
        self.assertIn("ChainPair", rows[0]["text"])

    def test_usage_errors(self):
        for argv in ([], ["count"], ["add", "--input", "a", "--output", "b"],
                     ["count", "--input", "a", "--input", "b"], ["count", "--in", "a", "--output", "b"],
                     ["count", "--input", "a", "--output", "b", "extra"]):
            with self.subTest(argv=argv):
                with mock.patch("sys.stderr", io.StringIO()):
                    self.assertEqual(cli.main(argv), 2)
        self.assertEqual(list(self.dir.iterdir()), [])

    def test_missing_input_file(self):
        out = self.dir / "out.json"
        self.assertEqual(cli.main(["count", "--input", str(self.dir / "none.json"), "--output", str(out)]), 2)
        self.assertEqual(decode_document(out.read_bytes(), ERROR_REGISTRY).payload["category"], "InputError")

    def test_an_internal_failure_is_exit_1(self):
        with mock.patch.object(cli, "count", side_effect=RuntimeError("boom")):
            with mock.patch.dict(cli.COMMANDS, {"count": ("CountRequest", cli.count)}):
                code, out, problems = self.run_cli("count", request_bytes(X.CASES["X-CNT"][1]))
        self.assertEqual((code, problems), (1, None))
        err = decode_document(out, ERROR_REGISTRY).payload
        self.assertEqual(err["category"], "InternalError")
        self.assertIn("boom", err["message"])

    def test_a_result_that_fails_sort_is_never_written(self):
        """A wrong computation (here: a block length of 0 is impossible, so give a wrong count row
        with a duplicate key) is caught by the self-check: exit 1, no result document."""
        bad = {"type": "CountResult", "counts": [{"type": "Count", "n": 6, "partitions": 32, "equal_partitions": 4}] * 2}
        with mock.patch.dict(cli.COMMANDS, {"count": ("CountRequest", lambda p, at: bad)}):
            code, out, _ = self.run_cli("count", request_bytes(X.CASES["X-CNT"][1]))
        self.assertEqual(code, 1)
        self.assertEqual(decode_document(out, ERROR_REGISTRY).payload["category"], "InternalError")


def _wire(payload):
    """The canonical payload text of a request that the generated schema may refuse (so it is built
    with INFRA-01's canonical form directly, not through SCHEMA.encode)."""
    from machine_exchange import dumps_canonical
    return dumps_canonical(payload)


def _wire_bytes(payload):
    return X.raw(_wire(payload))


# ---------------------------------------------------------------------------- as a process
class AsProcess(Workspace):
    def test_python_m(self):
        for command, payload, code in (("count", X.CASES["X-CNT"][1], 0), ("count", {"type": "CountRequest", "n": 0}, 2)):
            with self.subTest(code=code):
                inp, out = self.dir / f"{code}.json", self.dir / f"{code}.out.json"
                inp.write_bytes(_wire_bytes(payload))
                proc = subprocess.run([sys.executable, "-B", "-m", "project01_ordered_units.cli", command,
                                       "--input", str(inp), "--output", str(out)], cwd=ROOT, capture_output=True,
                                      timeout=120)
                self.assertEqual(proc.returncode, code, proc.stderr)
                self.assertTrue(out.exists())


if __name__ == "__main__":
    unittest.main()
