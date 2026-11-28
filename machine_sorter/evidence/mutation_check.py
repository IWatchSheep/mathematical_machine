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
]


def generated_mutants():
    lines = (ROOT / "machine_sorter" / "checker.py").read_text(encoding="utf-8").split("\n")
    mutants = []
    for number, line in enumerate(lines, 1):
        m = re.search(r'f\.add\("(K\d+)", "([a-z-]+)"', line)
        if m:
            mutants.append((f"silence {m.group(1)} {m.group(2)} (checker.py line {number})", "checker.py",
                            number, line.replace("f.add(", SILENCE, 1)))
        m = re.fullmatch(r'    \("(K\d+)", check_k\d+\),', line)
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
        for pkg in ("machine_exchange", "machine_sorter", "project01_ordered_units"):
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
