"""PROJECT-06 stage 2: the container and the arithmetic command."""

import ast
import hashlib
import pathlib
import tempfile
import unittest

from machine_exchange import ProvenanceError, dumps_canonical, sha256_hex
from machine_sorter import check_rules, read_reference, read_rules

from project06_divisibility import adapter, cli
from project06_divisibility.container import make_container

ROOT = pathlib.Path(__file__).resolve().parents[2]
AP = cli.approved_container()
SCHEMA = AP.schemas[cli.RULESET]
HEAD = (b'{"type":"Document","format":"machine-exchange","format_version":"1.0.0","schema":"project06.io",'
        b'"schema_version":"0.2.0","payload":')


def wire(payload):
    return HEAD + dumps_canonical(SCHEMA.registry.to_wire(payload, set(SCHEMA.bundles))) + b"}"


def integer_row(integer_id, value, role):
    return {"type": "Integer", "integer_id": integer_id, "value": value, "role": role}


def pair_row(pair_id, m_id, n_id):
    return {"type": "RowPair", "pair_id": pair_id, "m_id": m_id, "n_id": n_id}


def request(integers, pairs=None):
    payload = {"type": "ArithmeticRequest", "integers": list(integers)}
    if pairs is not None:
        payload["pairs"] = list(pairs)
    return payload


def master():
    return request(
        (
            integer_row("n1", 6, "terminal-count"),
            integer_row("ell", 12, "cycle-count"),
            integer_row("m", 4, "row-units"),
            integer_row("n", 3, "row-units"),
        ),
        (pair_row("row-pair", "m", "n"),),
    )


def _part(column, value, kind="text"):
    return {"type": "KeyPart", "column": column, kind: value}


def _source(ref_id, integer_id, role, source_table, source_id, origin="upstream", source_run="cd" * 16):
    ref = {
        "type": "SourceRef",
        "ref_id": ref_id,
        "derived_table": "Integer",
        "derived_key": [_part("integer_id", integer_id)],
        "role": role,
        "origin": origin,
        "source_document_sha256": "ab" * 32,
        "source_table": source_table,
        "source_key": [_part("source_id", source_id)],
    }
    if origin == "upstream":
        ref["source_run"] = source_run
    return ref


class Workspace(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="p06cli-")
        self.dir = pathlib.Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def run_cli(self, payload, name="case"):
        inp, out = self.dir / f"{name}.in.json", self.dir / f"{name}.out.json"
        inp.write_bytes(wire(payload))
        code = cli.main(["arithmetic", "--input", str(inp), "--output", str(out)])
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
        tree = ast.parse((ROOT / "project06_divisibility/container/reference_source.py").read_text(encoding="utf-8"))
        imported = {a.name for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
        imported |= {n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        self.assertFalse(any("rules" in name for name in imported), imported)

    def test_the_core_file_is_the_accepted_stage_1_bytes(self):
        digest = hashlib.sha256((ROOT / "project06_divisibility/core.py").read_bytes()).hexdigest()
        self.assertEqual(digest, cli.CORE_SHA256)
        self.assertEqual(cli.SOURCE_COMMIT, "2905be525d646634548c5822fc4599a6f734ff52")


class MasterExample(Workspace):
    def test_fixture_m_keeps_the_four_roles_and_the_pair(self):
        result = self.result(master(), "master")
        classes = {row["integer_id"]: row for row in result["classes"]}
        self.assertEqual(classes["n1"]["class"], "composite")
        self.assertEqual((classes["n1"]["tau"], classes["n1"]["omega"], classes["n1"]["b"], classes["n1"]["squarefree"]),
                         (4, 2, 4, True))
        self.assertEqual((classes["ell"]["tau"], classes["ell"]["b"], classes["ell"]["squarefree"]), (6, 4, False))
        self.assertEqual(classes["n"]["class"], "prime")
        roles = {row["integer_id"]: row["role"] for row in result["integers"]}
        self.assertEqual(roles, {"n1": "terminal-count", "ell": "cycle-count", "m": "row-units", "n": "row-units"})
        six = [row for row in result["affine_structures"] if row["integer_id"] == "n1"]
        self.assertEqual([(row["j"], row["c"]) for row in six], [(1, 6), (2, 3), (3, 2), (6, 1)])
        coprime = [(row["a"], row["b"]) for row in result["coprime_pairs"] if row["integer_id"] == "ell"]
        self.assertEqual(coprime, [(1, 12), (3, 4), (4, 3), (12, 1)])
        check = result["pair_checks"][0]
        self.assertTrue(check["coprime"])
        self.assertEqual(check["product"], 12)
        self.assertTrue(check["cycle_count_supplied"])
        self.assertEqual(check["product_integer_id"], "ell")
        self.assertTrue(check["is_coprime_pair_of_product"])

    def test_one_is_the_unit_and_has_no_prime_power(self):
        result = self.result(request((integer_row("unit", 1, "other"),)), "unit")
        self.assertEqual(result["classes"][0]["class"], "unit")
        self.assertEqual(result["classes"][0]["omega"], 0)
        self.assertEqual(result["prime_powers"], [])
        self.assertEqual(result["pair_checks"], [])

    def test_a_product_alone_does_not_make_a_coprime_pair(self):
        payload = request(
            (integer_row("m", 2, "row-units"), integer_row("n", 6, "row-units"),
             integer_row("ell", 12, "cycle-count")),
            (pair_row("shared", "m", "n"),),
        )
        check = self.result(payload, "shared")["pair_checks"][0]
        self.assertFalse(check["coprime"])
        self.assertTrue(check["cycle_count_supplied"])
        self.assertEqual(check["product_integer_id"], "ell")
        self.assertFalse(check["is_coprime_pair_of_product"])

    def test_zero_and_two_cycle_counts_leave_the_conditional_fields_absent(self):
        none = request((integer_row("m", 4, "row-units"), integer_row("n", 3, "row-units")),
                       (pair_row("row-pair", "m", "n"),))
        missing = self.result(none, "none")["pair_checks"][0]
        self.assertFalse(missing["cycle_count_supplied"])
        self.assertNotIn("product_integer_id", missing)
        self.assertNotIn("is_coprime_pair_of_product", missing)
        two = request(
            (integer_row("m", 4, "row-units"), integer_row("n", 3, "row-units"),
             integer_row("ell-a", 12, "cycle-count"), integer_row("ell-b", 12, "cycle-count")),
            (pair_row("row-pair", "m", "n"),),
        )
        ambiguous = self.result(two, "two")["pair_checks"][0]
        self.assertFalse(ambiguous["cycle_count_supplied"])
        self.assertNotIn("product_integer_id", ambiguous)
        self.assertNotIn("is_coprime_pair_of_product", ambiguous)


class Diagnostics(Workspace):
    def test_a_nonpositive_value_names_p06_e1(self):
        for name, value in (("zero", 0), ("negative", -3)):
            out, report = self.refused(request((integer_row("n1", value, "terminal-count"),)), name)
            self.assertIn(b"wrong-type: POS needs an integer >= 1", out)
            self.assertIn(b"P06.E1", out)
            self.assertIn("wrong-type: POS needs an integer >= 1", report)
            self.assertIn("P06.E1", report)

    def test_a_repeated_integer_id_names_p06_e1(self):
        same = request((integer_row("n1", 6, "terminal-count"), integer_row("n1", 6, "terminal-count")))
        out, report = self.refused(same, "same")
        self.assertIn(b"duplicate", out)
        self.assertIn(b"same value", out)
        self.assertIn(b"P06.E1", out)
        self.assertIn("P06.E1", report)
        clash = request((integer_row("n1", 6, "terminal-count"), integer_row("n1", 12, "cycle-count")))
        out, report = self.refused(clash, "clash")
        self.assertIn(b"conflict", out)
        self.assertIn(b"nothing is overwritten", out)
        self.assertIn(b"P06.E1", out)
        self.assertIn("P06.E1", report)

    def test_a_repeated_pair_id_keeps_the_sorter_sentence(self):
        payload = request(
            (integer_row("m", 4, "row-units"), integer_row("n", 3, "row-units")),
            (pair_row("row-pair", "m", "n"), pair_row("row-pair", "n", "m")),
        )
        out, report = self.refused(payload, "pair")
        self.assertIn(b"conflict", out)
        self.assertIn(b"nothing is overwritten", out)
        self.assertNotIn(b"P06.E1", out)
        self.assertNotIn("P06.E1", report)

    def test_a_bool_and_a_float_are_not_labeled_p06_e1(self):
        raw = wire(request((integer_row("n1", 6, "terminal-count"),)))
        for name, bad in (("bool", raw.replace(b'"value":6', b'"value":true', 1)),
                          ("float", raw.replace(b'"value":6', b'"value":6.5', 1))):
            inp, out = self.dir / f"{name}.in.json", self.dir / f"{name}.out.json"
            inp.write_bytes(bad)
            code = cli.main(["arithmetic", "--input", str(inp), "--output", str(out)])
            self.assertEqual(code, 2, out.read_bytes() if out.exists() else None)
            document = out.read_bytes()
            self.assertNotIn(b"InternalError", document)
            self.assertNotIn(b"P06.E1", document)
            report = (self.dir / f"{name}.out.json.problems.csv").read_text(encoding="utf-8")
            self.assertIn("rejection", report)
            self.assertNotIn("P06.E1", report)


class Provenance(Workspace):
    def test_project03_and_project04_sources_are_copied_and_not_rewritten(self):
        payload = master()
        payload["sources"] = [
            _source("term", "n1", "terminal_span", "TerminalSpan", "span"),
            _source("cycle", "ell", "cycle", "M2", "cycle"),
            _source("width-m", "m", "row_units", "RowUnits", "m"),
            _source("width-n", "n", "row_units", "RowUnits", "n"),
        ]
        result = self.result(payload, "sources")
        request_sha = hashlib.sha256((self.dir / "sources.in.json").read_bytes()).hexdigest()
        refs = result["sources"]
        self.assertTrue(all(ref["source_document_sha256"] == "ab" * 32 for ref in refs))
        self.assertTrue(all(ref["source_document_sha256"] != request_sha for ref in refs))
        n1 = [ref for ref in refs if ref["source_table"] == "TerminalSpan"]
        self.assertTrue(n1)
        self.assertTrue(all(ref["role"] == "terminal_span" for ref in n1))
        self.assertTrue(all(ref["source_run"] == "cd" * 16 for ref in n1))
        self.assertIn("Divisor", {ref["derived_table"] for ref in n1})
        self.assertIn("AffineStructure", {ref["derived_table"] for ref in n1})
        pair = [ref for ref in refs if ref["derived_table"] == "PairCheck"]
        self.assertEqual({ref["source_table"] for ref in pair}, {"RowUnits", "M2"})
        self.assertEqual({ref["role"] for ref in pair}, {"row_units", "cycle"})
        selected = [ref for ref in pair if ref["source_table"] == "M2"]
        self.assertEqual(len(selected), 1)
        self.assertEqual(selected[0]["derived_key"][0]["text"], "row-pair")
        self.assertEqual(selected[0]["source_key"][0]["text"], "cycle")
        self.assertEqual(selected[0]["source_document_sha256"], "ab" * 32)
        self.assertTrue(all(ref["derived_table"] != "PairCheck" for ref in n1))
        ell = [ref for ref in refs if ref["source_table"] == "M2"]
        self.assertTrue(all(ref["derived_key"][0]["text"] == "ell" or ref["derived_table"] == "PairCheck"
                            for ref in ell))
        self.assertTrue(all(ref["source_table"] != "Integer" for ref in refs))

    def test_a_repeated_source_link_is_refused_and_two_roles_are_kept(self):
        payload = request((integer_row("n1", 6, "terminal-count"),))
        payload["sources"] = [
            _source("a", "n1", "terminal_span", "TerminalSpan", "span"),
            _source("b", "n1", "terminal_span", "TerminalSpan", "span"),
        ]
        out, report = self.refused(payload, "twice")
        self.assertIn(b"same source link", out)
        self.assertIn("duplicate", report)
        payload["sources"] = [
            _source("a", "n1", "terminal_span", "TerminalSpan", "span"),
            _source("b", "n1", "reading", "TerminalSpan", "span"),
        ]
        result = self.result(payload, "roles")
        self.assertEqual({ref["role"] for ref in result["sources"]}, {"terminal_span", "reading"})

    def test_only_the_selected_cycle_source_reaches_the_pair_check(self):
        endpoints = (
            _source("width-m", "m", "row_units", "RowUnits", "m"),
            _source("width-n", "n", "row_units", "RowUnits", "n"),
        )

        def pair_tables(result):
            return {ref["source_table"] for ref in result["sources"] if ref["derived_table"] == "PairCheck"}

        none = request(
            (integer_row("m", 4, "row-units"), integer_row("n", 3, "row-units"),
             integer_row("other", 5, "cycle-count")),
            (pair_row("row-pair", "m", "n"),),
        )
        none["sources"] = [*endpoints, _source("cycle", "other", "cycle", "M2", "other")]
        missed = self.result(none, "none")
        self.assertEqual(pair_tables(missed), {"RowUnits"})
        own = [ref for ref in missed["sources"] if ref["derived_table"] == "Class" and ref["source_table"] == "M2"]
        self.assertEqual([ref["derived_key"][0]["text"] for ref in own], ["other"])

        one = request(
            (integer_row("m", 4, "row-units"), integer_row("n", 3, "row-units"),
             integer_row("ell", 12, "cycle-count")),
            (pair_row("row-pair", "m", "n"),),
        )
        one["sources"] = [*endpoints, _source("cycle", "ell", "cycle", "M2", "cycle")]
        chosen = self.result(one, "one")
        self.assertEqual(pair_tables(chosen), {"RowUnits", "M2"})
        on_pair = [ref for ref in chosen["sources"]
                   if ref["derived_table"] == "PairCheck" and ref["source_table"] == "M2"]
        self.assertEqual(len(on_pair), 1)
        self.assertEqual(on_pair[0]["source_key"][0]["text"], "cycle")

        two = request(
            (integer_row("m", 4, "row-units"), integer_row("n", 3, "row-units"),
             integer_row("ell-a", 12, "cycle-count"), integer_row("ell-b", 12, "cycle-count")),
            (pair_row("row-pair", "m", "n"),),
        )
        two["sources"] = [
            *endpoints,
            _source("a", "ell-a", "cycle", "M2", "a"),
            _source("b", "ell-b", "cycle", "CycleRecord", "b"),
        ]
        ambiguous = self.result(two, "two")
        self.assertEqual(pair_tables(ambiguous), {"RowUnits"})
        kept = {(ref["derived_key"][0]["text"], ref["source_table"])
                for ref in ambiguous["sources"] if ref["derived_table"] == "Class"}
        self.assertIn(("ell-a", "M2"), kept)
        self.assertIn(("ell-b", "CycleRecord"), kept)

    def test_a_shared_relationship_is_kept_once_and_a_conflict_is_refused(self):
        def payload(second):
            body = request(
                (integer_row("m", 4, "row-units"), integer_row("n", 3, "row-units"),
                 integer_row("ell", 12, "cycle-count")),
                (pair_row("row-pair", "m", "n"),),
            )
            body["sources"] = [
                _source("width", "m", "row_units", "RowUnits", "shared"),
                second,
            ]
            return body

        shared = self.result(payload(_source("cycle", "ell", "row_units", "RowUnits", "shared")), "shared")
        on_pair = [ref for ref in shared["sources"]
                   if ref["derived_table"] == "PairCheck" and ref["source_key"][0]["text"] == "shared"]
        self.assertEqual(len(on_pair), 1)
        self.assertEqual(on_pair[0]["role"], "row_units")
        self.assertEqual(on_pair[0]["source_run"], "cd" * 16)
        owners = {ref["derived_key"][0]["text"] for ref in shared["sources"]
                  if ref["derived_table"] == "Integer" and ref["source_key"][0]["text"] == "shared"}
        self.assertEqual(owners, {"m", "ell"})

        clash = payload(_source("cycle", "ell", "row_units", "RowUnits", "shared", source_run="ef" * 16))
        out, report = self.refused(clash, "runs")
        self.assertIn(b"PairCheck", out)
        self.assertIn(b"source_run", out)
        self.assertIn("source_run", report)
        origin = payload(_source("cycle", "ell", "row_units", "RowUnits", "shared", origin="fixture"))
        out, report = self.refused(origin, "origins")
        self.assertIn(b"PairCheck", out)
        self.assertIn(b"origin", out)
        self.assertIn("origin", report)

    def test_conflicting_forwarded_metadata_is_a_provenance_error(self):
        payload = {"sources": [
            _source("a", "n1", "terminal_span", "TerminalSpan", "span"),
            _source("b", "n1", "terminal_span", "TerminalSpan", "span", source_run="ef" * 16),
        ]}
        source = ("Integer", cli._integer_key("n1"))
        key = [_part("integer_id", "n1")]
        bindings = [(*source, "Integer", key)]
        with self.assertRaises(ProvenanceError) as caught:
            cli._carry(payload, {"integers": [integer_row("n1", 6, "terminal-count")]}, bindings)
        self.assertIn("source_run", str(caught.exception))


class Adapter(unittest.TestCase):
    def test_only_the_named_sorter_cases_are_labeled(self):
        value = adapter.annotate("wrong-type", "Integer", "value", "POS needs an integer >= 1")
        repeated = adapter.annotate("duplicate", "Integer", "value", "same value as r00001")
        clash = adapter.annotate("conflict", "Integer", "", "nothing is overwritten")
        self.assertIn("(P06.E1)", value)
        self.assertIn("POS needs an integer >= 1", value)
        self.assertIn("(P06.E1)", repeated)
        self.assertIn("same value", repeated)
        self.assertIn("(P06.E1)", clash)
        for args in (
            ("duplicate", "RowPair", "", "the row is already declared by j0001"),
            ("wrong-type", "Divisor", "d", "POS needs an integer >= 1"),
            ("wrong-type", "Integer", "value", "POS needs an integer"),
        ):
            text = adapter.annotate(*args)
            self.assertNotIn("P06.E1", text)
        located = adapter.annotate_schema("wrong-type: POS needs an integer >= 1", "$.payload.integers[0].value")
        self.assertIn("(P06.E1)", located)
        self.assertNotIn("P06.E1", adapter.annotate_schema(
            "wrong-type: expected an integer", "$.payload.integers[0].value"))
