"""Negative controls for INFRA-03 S-1 ... S-5: each safeguard, removed on purpose, must be caught.

For each mutant, machine_exchange and machine_sorter are copied into a new
temporary folder, ONE line of machine_sorter is changed, and the full
machine_sorter test suite runs there in a separate process. A mutant is caught
when that suite fails. The unmodified copy must pass.

Mutants (generated from the source, so none can be forgotten):
- every place where the checker reports a finding (``f.add("Kn", "code", ...``)
  is silenced, one at a time;
- every check S.K1-S.K11 is removed from CHECKS, one at a time;
- seven bootstrap safeguards (S-1) and two checker mechanisms (the conformity gate label and
  the approved scope) are weakened, one at a time;
- S-3 ... S-5: every SORT rejection site is silenced, every refusal of the per-value rules
  becomes "valid", every refusal of the generator is removed, and the stage mechanisms
  listed in STAGE_MUTANTS (approval digests, canonical order, no partial output, writer
  checks, schema checks, TAG record kinds, normalize) are weakened, one at a time.

Run from the repository root:  python machine_sorter/evidence/mutation_check.py
Writes a CSV row per mutant to stdout's companion file mutation_results.csv when
--csv PATH is given.
"""

import concurrent.futures
import csv
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
SILENCE = "(lambda *a, **k: None)("

BOOTSTRAP_MUTANTS = [
    ("S-1 ColumnRule.unit optional", "bootstrap.py",
     '"column_type": _S, "list_item_type": _opt(_S), "unit": _S,\n        "presence": _S, "is_key"',
     '"column_type": _S, "list_item_type": _opt(_S), "unit": _opt(_S),\n        "presence": _S, "is_key"'),
    ("S-1 ColumnRule.position accepts text", "bootstrap.py",
     '"position": _I, "column_type": _S,', '"position": _S, "column_type": _S,'),
    ("S-1 Literal.rat not rational", "bootstrap.py",
     '"int": _opt(INTEGER), "rat": _opt(RATIONAL),', '"int": _opt(INTEGER), "rat": _opt(STRING),'),
    ("S-1 read_rules accepts any payload type", "bootstrap.py",
     "return decode_document(data, REGISTRY, allowed=RULES, require_canonical=require_canonical)",
     "return decode_document(data, REGISTRY, allowed=None, require_canonical=require_canonical)"),
    ("S-1 read_rules ignores require_canonical", "bootstrap.py",
     "return decode_document(data, REGISTRY, allowed=RULES, require_canonical=require_canonical)",
     "return decode_document(data, REGISTRY, allowed=RULES, require_canonical=False)"),
    ("S-1 ArchColumn.list_item_type not read", "bootstrap.py",
     '"architecture_id": _S, "column": _S, "column_type": _S, "list_item_type": _opt(_S), "unit": _S,',
     '"architecture_id": _S, "column": _S, "column_type": _S, "unit": _S,'),
    ("S-1 ColumnRule primary key loses 'column'", "bootstrap.py",
     '"ColumnRule": ("ruleset_id", "version", "table", "column"),', '"ColumnRule": ("ruleset_id", "version", "table"),'),
]


CHECKER_MUTANTS = [
    ("every finding labelled structure (no conformity gate)", "checker.py",
     'gate = "conformity" if (check, code) in CONFORMITY_CODES else "structure"', 'gate = "structure"'),
    ("approved scope ignored", "checker.py",
     'self.scope = {(r["component"], r["command"]): r for r in reference["scope"]}', 'self.scope = {}'),
]


STAGE_MUTANTS = [   # S-3 ... S-5 mechanisms that are not a single rejection site
    ("S-4 approval does not verify the bytes", "sorter.py",
     "    approved.verify()                                  # the same check every later use makes", "    pass"),
    ("S-4 approval ignores failing checks", "sorter.py", "    if not report.passed:", "    if False:"),
    ("S-4 rows not in canonical key order (S.V3)", "sorter.py",
     "        for key in sorted(rows.get(f.table, {})):", "        for key in rows.get(f.table, {}):"),
    ("S-4 partial output on rejection (S.V6)", "sorter.py",
     "        return SortResult(found)                                  # S.V6: no partial output",
     "        pass"),
    ("S-4 SourceRef rows dropped from the payload", "sorter.py",
     "    if doc[\"sources\"]:\n        payload[SOURCES]", "    if False:\n        payload[SOURCES]"),
    ("S-4 writer check skipped", "sorter.py", "    if not _writer_ok(approved, bundle, writer):", "    if False:"),
    ("S-4 edge identity taken as the edge, not its producer", "sorter.py",
     '        return {approved.component_of_ruleset(edge["from_ruleset"])} if edge else set()',
     '        return {ctx.edge_id}'),
    ("S-4 assembled contributors not each checked", "sorter.py",
     '        return bool(ctx.contributors) and all(', '        return bool(ctx.contributors) or all('),
    ("S-3 conditional columns required in the schema", "generator.py",
     'Field(_kind(c.rule), required=c.presence == "required")', 'Field(_kind(c.rule), required=c.presence != "optional")'),
    ("S-3 bundle fields never required", "generator.py",
     'spec[f.name] = Field(kind, required=f.presence == "required")', 'spec[f.name] = Field(kind, required=False)'),
    ("S-3 schema value checks skipped on encode", "generator.py",
     '        check_payload(self, payload)\n        return encode_document', '        return encode_document'),
    ("S-3 schema value checks skipped on decode", "generator.py",
     '        check_payload(self, doc.payload)\n        return doc', '        return doc'),
    ("S-5 no empty-table records", "tagger.py", '            add("empty-table", f.table)', '            pass'),
    ("S-5 no row records", "tagger.py", '                first_record[(f.table, key)] = add("row", f.table, key=parts)',
     '                pass'),
    ("S-5 units not written", "tagger.py", '            if rule.unit != "—":', '            if False:'),
    ("S-5 SourceRefs not attached", "tagger.py",
     '            rec.setdefault("source_refs", []).append(ref["ref_id"])', '            pass'),
    ("S-5 normalize does not sort rows", "tagger.py",
     '            out[f.name] = sorted(out[f.name], key=lambda row: tuple(row[k] for k in spec.key))', '            pass'),
    ("S-5 normalize keeps an empty sources list", "tagger.py", '            del out[SOURCES]', '            pass'),
    ("values: strictly-increasing allows equal neighbours", "values.py",
     'any(a >= b for a, b in zip(value, value[1:]))', 'any(a > b for a, b in zip(value, value[1:]))'),
    # corrections L-1 ... L-5, F-13, F-14 (rejection sites and finding sites are generated; these are the rest)
    ("L-2 the rule payload is cached after approval", "sorter.py",
     '        payload = read_rules(self.rule_bytes, require_canonical=True).payload',
     '        payload = self.__dict__.setdefault("_p", read_rules(self.rule_bytes, require_canonical=True).payload)'),
    ("L-2 the generated schemas are cached after approval", "sorter.py",
     '        schemas = {rs["ruleset_id"]: generate(payload, rs["ruleset_id"]) for rs in payload["rulesets"]}\n'
     '        return RulesView',
     '        schemas = self.__dict__.setdefault("_s", {rs["ruleset_id"]: generate(payload, rs["ruleset_id"]) '
     'for rs in payload["rulesets"]})\n        return RulesView'),
    ("L-2 the bytes are never checked against the digests", "sorter.py",
     '        if sha256_hex(self.rule_bytes) != self.digest or sha256_hex(self.reference_bytes) != self.reference_digest:',
     '        if False:'),
    ("L-3 a KEY value is carried in the address field", "values.py",
     '    return "key_value"                                 # KEY: a list of KeyPart rows (never the record\'s own key)',
     '    return "key"'),
    ("L-4 a SourceRef target compared by values only", "sorter.py",
     '    return _key_of_parts(ref["source_key"], target_spec) == target',
     '    return tuple(next(v for k, v in p.items() if k in ("int", "rat", "text")) for p in ref["source_key"]) == target'),
    ("F-14 the field name 'sources' allowed in bundles", "checker.py",
     '                ok, expected = False, "not the reserved field \'sources\'"', '                pass'),
    ("F-14 KeyPart and SourceRef allowed as type names", "checker.py",
     '"Error", "KeyPart", "SourceRef")', '"Error")'),
    # S-6a ROUTE: the pipeline operations
    ("S-6a join ignores its columns", "router.py",
     "                    if all(_same(a, b) for a, b in zip(left, right)):", "                    if True:"),
    ("S-6a filter keeps every tuple", "router.py",
     "            tuples = [t for t in tuples if any(_same(t[table].get(column), w) for w in wanted)]", "            pass"),
    ("S-6a expect never fails", "router.py", "            if not ok:\n                return tuples, ROUTING_ERROR",
     "            if False:\n                return tuples, ROUTING_ERROR"),
    ("S-6a status: blocked values pass", "router.py", "                    blocked.append(value)", "                    pass"),
    ("S-6a status: unknown values pass", "router.py", "                    unknown.append(value)", "                    pass"),
    ("S-6a map collisions allowed", "router.py", '                if slot in cells:', '                if False:'),
    ("S-6a fixture qualification not checked", "router.py",
     "                        if not _row_from_fixture(payload, s_table, s_key, fixture_sha, s_spec):",
     "                        if False:"),
    ("S-6a no explicit empty-table records", "router.py",
     '                records.append({"type": "TaggedRecord", "record_id": f"{edge_id}.{pipeline}.e.{table}",',
     '                (lambda *a: None)({"type": "TaggedRecord", "record_id": f"{edge_id}.{pipeline}.e.{table}",'),
    ("S-6a SourceRef names the wrong run", "router.py",
     '"source_document_sha256": source.sha256, "source_run": source.run_id,',
     '"source_document_sha256": source.sha256, "source_run": "0" * 32,'),
    ("S-6a contribution-level checks skipped", "router.py",
     "    problems = _contribution_rejections(approved, contribution)\n    if problems:",
     "    problems = ()\n    if problems:"),
    # CR-07: conditional bundle fields in SORT
    ("CR-07 a correctly absent conditional controller treated as missing", "sorter.py",
     '                if controller.presence == "conditional" and not controller_present:',
     '                if False:'),
    ("CR-07 a rejected controller value judged anyway", "sorter.py",
     '            elif not found_value[2]:\n                continue',
     '            elif False:\n                continue'),
    ("CR-07 a present empty table counted as absent", "sorter.py",
     '            present = (f.name in scalars) if f.kind == "scalar" else (f.table in rows or f.table in empty_tables)',
     '            present = (f.name in scalars) if f.kind == "scalar" else (f.table in rows)'),
    ("CR-07 conditional fields required by the generated schema", "generator.py",
     '            spec[f.name] = Field(kind, required=f.presence == "required")',
     '            spec[f.name] = Field(kind, required=f.presence != "optional")'),
    # V-1 / V-2
    ("V-1 the copy's producer bundle not compared", "router.py",
     '                      and (edges[m["edge_id"]]["from_ruleset"], edges[m["edge_id"]]["from_bundle"]) ==\n'
     '                      (entry["ruleset_id"], entry["bundle"])]',
     '                      ]'),
    ("V-2 fixture bytes trusted without their digest", "router.py",
     '    fixture_docs = {s.trusted_sha256: s.tagged_bytes for s in fixtures if sha256_hex(s.tagged_bytes) == s.trusted_sha256}',
     '    fixture_docs = {s.trusted_sha256: s.tagged_bytes for s in fixtures}'),
    ("V-3 fixtures read without the contribution-level SORT", "router.py",
     "            if invalid:                       # V-3: the existing SORT validates the fixture before it is read",
     "            if False:"),
    ("V-2 identity-only reported as complete", "router.py",
     '        return not self.problems and not self.identity_only', '        return not self.problems'),
    # S-7: the meta rule set
    ("S-7 meta: every column required", "meta.py",
     '"presence": "required" if required or column in key else "optional"', '"presence": "required"'),
    ("S-7 meta: no foreign keys between rule tables", "meta.py",
     '    for child, columns, parent in PARENTS:', '    for child, columns, parent in ():'),
    ("S-7 meta: literal lists not flattened", "meta.py",
     '                out["step_literals"].append(lit_row)', '                pass'),
    ("S-7 meta: empty literal lists not restored", "meta.py",
     '        for list_name in STEP_LISTS.get(row["op"], ()):', '        for list_name in ():'),
    ("N-2 fixture bytes not checked against their trusted digest", "router.py",
     "        elif isinstance(s, FixtureSource) and sha256_hex(s.tagged_bytes) == s.trusted_sha256:",
     "        elif isinstance(s, FixtureSource):"),
    ("N-4 the contributor digest not recomputed", "store.py",
     '        if contributors_digest(rows) != entry["contributors_sha256"]:', '        if False:'),
    ("N-5 role and writer kind not compared on LOAD", "store.py",
     '            if (role == "output") != (entry["writer_kind"] == "invocation"):', '            if False:'),
    ("N-5 store_request accepts output bundles", "store.py",
     '        if spec is None or spec.role != "input":', '        if spec is None:'),
    ("N-1 ROUTE does not pass the trusted head to LOAD", "router.py",
     '        source = store.load(edge["from_ruleset"], edge["from_bundle"], instance_id, approved=approved,\n'
     '                            trusted_head=trusted_head)',
     '        source = store.load(edge["from_ruleset"], edge["from_bundle"], instance_id, approved=approved)'),
    ("S-6b an empty-table conflict ignored as well", "router.py",
     '            if slot in seen and slot[0] != "empty-table":', '            if False:'),
    # S-6c/d STORE and LOAD mechanisms
    ("S-6c no ledger lock", "store.py", "            self._acquire()\n            temp = None",
     "            temp = None"),
    ("S-6c no thread lock", "store.py", "        with self._thread_lock:", "        if True:"),
    ("S-6c entries not chained", "store.py",
     '        if previous is not None:\n            payload["previous_entry_sha256"] = previous',
     '        if False:\n            payload["previous_entry_sha256"] = previous'),
    ("S-6d chain links not checked", "store.py",
     '            if entry["seq"] != expected_seq or entry.get("previous_entry_sha256") != previous:',
     '            if entry["seq"] != expected_seq:'),
    ("S-6d sizes not compared", "store.py",
     '        if sha256_hex(data) != entry["sha256"] or len(data) != entry["size"]:',
     '        if sha256_hex(data) != entry["sha256"]:'),
    ("S-6d the anchor always reported", "store.py",
     '                             ANCHORED if trusted_head is not None else UNANCHORED)', '                             ANCHORED)'),
    ("S-6c input instance ids reused", "store.py", '        instance = f"in-{uuid.uuid4().hex}"',
     '        instance = "in-" + "0" * 32'),
]


def generated_mutants():
    lines = (ROOT / "machine_sorter" / "checker.py").read_text(encoding="utf-8").split("\n")
    mutants = []
    for number, line in enumerate(lines, 1):
        m = re.search(r'f\.add\("(K\d+)", "([a-z-]+)"', line)
        if m:
            mutants.append((f"silence {m.group(1)} {m.group(2)} (checker.py line {number})", "checker.py",
                            number, line.replace("f.add(", SILENCE, 1)))
        m = re.fullmatch(r'    \("(K\d+)", check_\w+\),', line)
        if m:
            mutants.append((f"remove check {m.group(1)} from CHECKS", "checker.py", number, ""))
    # S-4: every rejection site of SORT is silenced, one at a time
    for number, line in enumerate((ROOT / "machine_sorter" / "sorter.py").read_text(encoding="utf-8").split("\n"), 1):
        if "rej.add(" in line:
            m = re.search(r'rej\.add\(("[a-z-]+"|bad\[0\])', line)
            mutants.append((f"silence SORT {m.group(1).strip(chr(34))} (sorter.py line {number})", "sorter.py",
                            number, line.replace("rej.add(", SILENCE, 1)))
    # the per-value rules: every refusal becomes "valid", one at a time
    for number, line in enumerate((ROOT / "machine_sorter" / "values.py").read_text(encoding="utf-8").split("\n"), 1):
        m = re.search(r'return _bad\("([a-z-]+)", "?([^"]{0,40})', line)
        if m:
            indent = line[:len(line) - len(line.lstrip())]
            mutants.append((f"accept invalid value: {m.group(1)} {m.group(2)} (values.py line {number})", "values.py",
                            number, indent + "return None"))
    # S-6c/d: every refusal of the section store is silenced, one at a time
    for number, line in enumerate((ROOT / "machine_sorter" / "store.py").read_text(encoding="utf-8").split("\n"), 1):
        m = re.search(r'raise StoreRefused\("([a-z-]+)"', line)
        if m:
            mutants.append((f"silence STORE/LOAD {m.group(1)} (store.py line {number})", "store.py", number,
                            line.replace("raise StoreRefused(", SILENCE, 1)))
    # S-6 round 2: every reason entry_problem gives for an inconsistent ledger entry becomes "no problem"
    store_lines = (ROOT / "machine_sorter" / "store.py").read_text(encoding="utf-8").split("\n")
    inside = False
    for number, line in enumerate(store_lines, 1):
        inside = (inside or line.startswith("def entry_problem(")) and not (inside and line.startswith("def ")
                                                                            and not line.startswith("def entry_problem("))
        if inside and re.match(r'\s+return f?"', line):
            indent = line[:len(line) - len(line.lstrip())]
            mutants.append((f"entry_problem accepts (store.py line {number})", "store.py", number, indent + "return None"))
    # S-6 round 2: every X.V problem verify_sources reports is silenced, one at a time
    for number, line in enumerate((ROOT / "machine_sorter" / "router.py").read_text(encoding="utf-8").split("\n"), 1):
        m = re.search(r'problems\.append\(\("(X\.V\d)"', line)
        if m:
            mutants.append((f"silence {m.group(1)} (router.py line {number})", "router.py", number,
                            line.replace("problems.append(", SILENCE, 1)))
    # S-6a/b: every refusal of ROUTE and ASSEMBLE is silenced, one at a time
    for number, line in enumerate((ROOT / "machine_sorter" / "router.py").read_text(encoding="utf-8").split("\n"), 1):
        m = (re.search(r'return result\((ROUTING_ERROR|BLOCKED)', line) or re.search(r'return Assembly\("([a-z-]+)"', line)
             or re.search(r'problems\.append\(\(c\.label, "([a-z-]+)"', line))
        if m and 'Assembly("sorted"' not in line:
            old = "return result(" if "return result(" in line else "return Assembly(" if "return Assembly(" in line \
                else "problems.append("
            mutants.append((f"silence ROUTE/ASSEMBLE {m.group(1)} (router.py line {number})", "router.py", number,
                            line.replace(old, SILENCE, 1)))
    # S-3: every refusal of the generator is removed, one at a time
    for number, line in enumerate((ROOT / "machine_sorter" / "generator.py").read_text(encoding="utf-8").split("\n"), 1):
        if re.match(r"\s+raise (SchemaError|GenerationError)\(", line) and line.rstrip().endswith(")"):
            indent = line[:len(line) - len(line.lstrip())]
            mutants.append((f"generator does not refuse (generator.py line {number})", "generator.py", number,
                            indent + "pass"))
    return mutants


def run_suite(mutate):
    with tempfile.TemporaryDirectory(prefix="sorter-mutant-") as tmp:
        tmp = pathlib.Path(tmp)
        for pkg in ("machine_exchange", "machine_runner", "machine_sorter", "project01_ordered_units"):  # all imported
            shutil.copytree(ROOT / pkg, tmp / pkg, ignore=shutil.ignore_patterns("__pycache__", "evidence"))
        if mutate:
            mutate(tmp)
        proc = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "machine_sorter/tests",
                               "-t", "."], cwd=tmp, capture_output=True, text=True, timeout=600)
        return proc.returncode, (proc.stderr.strip().splitlines() or ["(no output)"])[-1]


def line_mutant(filename, number, new_line):
    def mutate(tmp):
        path = tmp / "machine_sorter" / filename
        lines = path.read_text(encoding="utf-8").split("\n")
        lines[number - 1] = new_line
        path.write_text("\n".join(lines), encoding="utf-8")
    return mutate


def text_mutant(filename, old, new):
    def mutate(tmp):
        path = tmp / "machine_sorter" / filename
        text = path.read_text(encoding="utf-8")
        if text.count(old) != 1:
            raise SystemExit(f"stale mutant pattern in {filename}: {old!r}")
        path.write_text(text.replace(old, new), encoding="utf-8")
    return mutate


def main():
    csv_path = sys.argv[sys.argv.index("--csv") + 1] if "--csv" in sys.argv else None
    code, last = run_suite(None)
    print(f"unmodified copy: {'passes' if code == 0 else 'FAILS'} ({last})")
    if code != 0:
        return 1
    jobs = [(name, line_mutant(f, n, new)) for name, f, n, new in generated_mutants()]
    jobs += [(name, text_mutant(f, old, new)) for name, f, old, new in BOOTSTRAP_MUTANTS + CHECKER_MUTANTS + STAGE_MUTANTS]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda job: (job[0],) + run_suite(job[1]), jobs))
    survived = [r for r in results if r[1] == 0]
    for name, code, last in results:
        print(f"{'caught  ' if code else 'SURVIVED'}  {name}  ->  {last}")
    print(f"\nmutants: {len(results)}; caught: {len(results) - len(survived)}; survived: {len(survived)}")
    if csv_path:
        with open(csv_path, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["mutant", "caught", "suite_last_line"])
            for name, code, last in results:
                w.writerow([name, "yes" if code else "no", last])
    return 1 if survived else 0


if __name__ == "__main__":
    sys.exit(main())
