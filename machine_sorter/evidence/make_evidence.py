"""Writes the reviewable S-1/S-2 evidence as rows and columns (CSV) and canonical JSON.

- p01_rules.json, p01_reference.json: the transcribed PROJECT-01 rule document and its
  approved architecture reference, as canonical machine_exchange documents (their SHA-256
  is the fingerprint an approval would record);
- p01_rule_tables/<RuleTable>.csv and p01_reference_tables/<ReferenceTable>.csv: every
  table of both documents, one row per row;
- check_<case>_checks.csv and check_<case>_findings.csv: the checker's reports for the P01
  rule set, the combined document (P01 + routing), the count-only partial build, and the
  literal P01 transcription whose table and bundle are both named CountResult (F-2);
- negative_cases.csv: every negative case, its hand-written expected findings, what the
  checker found (structure and conformity separately) and whether they match.

Run from the repository root:  python machine_sorter/evidence/make_evidence.py
"""

import csv
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from machine_exchange import sha256_hex  # noqa: E402
from machine_sorter import (check_rules, checks_csv, encode_reference, encode_rules, findings_csv,  # noqa: E402
                            read_reference, read_rules)
from machine_sorter.bootstrap import REFERENCE_TABLES, RULE_TABLES  # noqa: E402
from machine_sorter.checker import CONFORMITY_CODES  # noqa: E402
from machine_sorter.tests import fixtures as fx  # noqa: E402
from machine_sorter.tests import test_checker, test_conformity  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent


def cell(value):
    if isinstance(value, list):
        value = "[" + ", ".join(cell(v) for v in value) + "]"
    elif isinstance(value, dict):
        value = "{" + ", ".join(f"{k}={v}" for k, v in value.items() if k != "type") + "}"
    text = str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


def codes_text(codes):
    return " ".join(sorted(f"{check}:{code}" for check, code in codes))


def write_tables(folder_name, tables, payload):
    folder = OUT / folder_name
    folder.mkdir(exist_ok=True)
    for name, field, columns in tables:
        with open(folder / f"{name}.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(list(columns))
            for row in payload[field]:
                w.writerow([cell(row[c]) if c in row else "" for c in columns])
        print(f"{folder_name}/{name}.csv: {len(payload[field])} rows")


def main():
    rules, ref = fx.p01_rules()
    rules_bytes, ref_bytes = encode_rules(rules), encode_reference(ref)
    (OUT / "p01_rules.json").write_bytes(rules_bytes)
    (OUT / "p01_reference.json").write_bytes(ref_bytes)
    doc = read_rules(rules_bytes, require_canonical=True)
    ref_doc = read_reference(ref_bytes, require_canonical=True)
    print(f"p01_rules.json      SHA-256 {sha256_hex(rules_bytes)}  ({len(rules_bytes)} bytes)")
    print(f"p01_reference.json  SHA-256 {sha256_hex(ref_bytes)}  ({len(ref_bytes)} bytes)")
    write_tables("p01_rule_tables", RULE_TABLES, doc.payload)
    write_tables("p01_reference_tables", REFERENCE_TABLES, ref_doc.payload)

    cases = {"p01": fx.p01_rules(), "combined": fx.combined(), "p01_count_only": fx.p01_count_only(),
             "p01_literal_countresult": fx.p01_rules(count_table="CountResult")}
    for name, (r, f) in cases.items():
        report = check_rules(r, f)
        (OUT / f"check_{name}_checks.csv").write_bytes(checks_csv(report))
        (OUT / f"check_{name}_findings.csv").write_bytes(findings_csv(report))
        print(f"check {name}: {'PASS' if report.passed else 'FAIL'}, findings {len(report.findings)} "
              f"{sorted(report.codes())}")

    rows = [("structure", n, b, fn, e, False) for n, b, fn, e in test_checker.CASES]
    rows += [("conformity", n, b, fn, e, True) for n, b, fn, e, _ in test_conformity.CONFORMITY_CASES]
    matches = 0
    with open(OUT / "negative_cases.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["suite", "case", "expected", "found_structure", "found_conformity", "compared", "match"])
        for suite, name, base, fn, expected, exact in rows:
            r, f = test_checker.BASES[base]()
            fn(r, f)
            report = test_checker.run(r, f)
            codes = report.codes()
            found = codes if exact else {c for c in codes if c not in CONFORMITY_CODES or c in expected}
            match = found == expected
            matches += match
            w.writerow([suite, cell(name), codes_text(expected),
                        codes_text({(x.check, x.code) for x in report.by_gate("structure")}),
                        codes_text({(x.check, x.code) for x in report.by_gate("conformity")}),
                        "all findings" if exact else "structure + named conformity", "yes" if match else "NO"])
    print(f"negative_cases.csv: {len(rows)} cases, {matches} match their hand-written expectation")
    stages_s3_to_s5()


def stages_s3_to_s5():
    """S-3 generated fields, S-4 SORT cases, S-5 round trips, as rows and columns."""
    from machine_sorter.generator import generate
    from machine_sorter.sorter import rejections_csv, sort
    from machine_sorter.tagger import normalize, tag, tag_bytes
    from machine_sorter.tests import test_sorter, test_tagger

    rules, _ = fx.p01_rules()
    schema = generate(rules, "project01.io")
    with open(OUT / "s3_generated_fields_project01.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["type", "field", "kind", "required", "list_item_type", "enum_values", "constraints"])
        for row in schema.field_rows():
            w.writerow([cell(v) for v in row])
    print(f"s3_generated_fields_project01.csv: {len(schema.field_rows())} generated fields")

    with open(OUT / "s4_sort_cases.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["case", "expected", "found", "rejections", "payload_produced", "match"])
        matches = 0
        for name, build, expected in test_sorter.CASES:
            doc, writer, approved = build()
            result = sort(approved, doc.bytes(), writer)
            match = result.checks() == expected and result.payload is None
            matches += match
            w.writerow([cell(name), " ".join(sorted(expected)), " ".join(sorted(result.checks())),
                        len(result.rejections), "yes" if result.payload is not None else "no", "yes" if match else "NO"])
    print(f"s4_sort_cases.csv: {len(test_sorter.CASES)} cases, {matches} match")
    e_s6 = test_sorter.fit_doc(n=1)
    e_s6.p["records"][0]["text"] = "C"
    (OUT / "s4_example_rejections.csv").write_bytes(rejections_csv(sort(test_sorter.AP, e_s6.bytes(), test_sorter.FIT)))

    cases = [(test_sorter.AP01, "project01.io", p) for _, p in test_tagger.p01_payloads()]
    cases += [(test_sorter.AP, rs, p) for rs, _, p in test_tagger.example_payloads()]
    with open(OUT / "s5_round_trips.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["ruleset", "bundle", "rows", "records", "accepted", "sort_tag_equals_normalize"])
        equal = 0
        for approved, rs, payload in cases:
            s = approved.schemas[rs]
            records = len(tag(approved, rs, payload)["records"])
            result = sort(approved, tag_bytes(approved, rs, payload), test_tagger.writer_for(approved, s, payload["type"]))
            same = result.accepted and result.payload == normalize(s, payload)
            equal += same
            rows = sum(len(v) for k, v in payload.items() if isinstance(v, list) and k in
                       {f.name for f in s.bundles[payload["type"]].fields.values() if f.kind == "table"})
            w.writerow([rs, payload["type"], rows, records, "yes" if result.accepted else "NO", "yes" if same else "NO"])
    print(f"s5_round_trips.csv: {len(cases)} payloads, {equal} satisfy SORT(TAG(p)) = normalize(p)")
    container_evidence()


def container_evidence():
    """The permanent sorter's fingerprint, and CONTAINER.md section 3 as rows and columns."""
    from machine_sorter.tests.test_container_boundary import sorter_fingerprint
    files, whole = sorter_fingerprint()
    with open(OUT / "sorter_fingerprint.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["module", "sha256"])
        w.writerows(files)
        w.writerow(["(all modules)", whole])
    print(f"sorter_fingerprint.csv: {len(files)} modules, sorter fingerprint {whole}")
    text = (OUT.parent / "CONTAINER.md").read_text(encoding="utf-8")
    section = text[text.index("## 3. What is known"):text.index("## 4.")]
    rows = [line.strip().strip("|").split("|") for line in section.splitlines() if line.startswith("| CR-")
            or line.startswith("| **CR-")]
    header = [h.strip() for h in next(line for line in section.splitlines() if line.startswith("| ID")).strip(
        "|").split("|")]
    with open(OUT / "container_requirements.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        for r in rows:
            w.writerow([cell(c.strip().replace("**", "")) for c in r])
    print(f"container_requirements.csv: {len(rows)} requirements")


if __name__ == "__main__":
    main()
