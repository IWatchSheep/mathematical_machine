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


if __name__ == "__main__":
    main()
