# INFRA-01 — Completion Record: `machine_exchange`

**Review decision:** **ACCEPTED: FULL APPROVAL** of `machine_exchange` 1.0.0 within its defined scope (ChatGPT, round-3 review, 2026-11-27). No further implementation corrections were requested for this version. See section 9b.
**Authorized commit ID:** none. Nothing is committed; publication needs review and the Author's authorization.
**Date:** 2026-11-27 · **Implemented by:** Claude (Opus 5.5)

## 1. Scope and source

- **What:** INFRA-01, the exact exchange format of README §F.2.6 E-D, written once for all components (E-G.1, decision E-18). Assigned by ChatGPT's consolidation review; INFRA-02 (`machine_runner`) is not started.
- **Not a mathematical project.** It contains no domain algorithms: no lattices, partitions or journeys. Components register their own types.
- **Dependencies:** Python standard library only (`json`, `re`, `hashlib`, `fractions`, `math`, `dataclasses`). PROJECT-01 was not modified.

## 2. Interface

See `INTERFACE.md` (interface 1.0.0, format 1.0.0). Engineering decisions made here, for review:

| # | Decision | Reason |
|---|---|---|
| X1 | Rationals are always JSON **strings**, even integer-valued ones (`"4"`); integers are JSON integers | one representation per kind; JSON numbers are never ambiguous with floats |
| X2 | Canonical rational = lowest terms, denominator > 1 if written, zero as `"0"`, no `-0` | one spelling per value, so fingerprints are stable |
| X3 | JSON `null` is never accepted; optional fields are absent | README E-D "unsupported field types" |
| X4 | Format and schema versions must match exactly | compatibility is never inferred; a newer reader must be an explicit new version |
| X5 | `artifact_version` is `X.Y.Z` or `"source"` | honest provenance when run from the package instead of a frozen exe |
| X6 | Canonical string escaping = Python's `json` module with `ensure_ascii=False` | precisely defined, and stable across the three interpreters tested |
| X7 | Encode failures are the producer's fault, so CLIs report them as internal (exit 1) | documented in INTERFACE §6, since `encode_document` raises `ExchangeError` subclasses |
| X8 | Problem locator re-scans the text only to *explain* a refusal; it never decides acceptance, and if it fails the original error is kept | the decision stays with the standard-library parser; a locator bug cannot let bad input through |
| X9 | CSV problem report: one row per problem; cells starting with `= + - @`, tab or CR get an apostrophe prefix | the Author asked for a rows-and-columns report for problem solving; prefixing stops spreadsheet formula injection from hostile input |

## 3. Files

| File | Purpose |
|---|---|
| `errors.py` | error hierarchy, categories |
| `codec.py` | rationals, strict JSON, canonical bytes, SHA-256 |
| `locate.py` | problem locator (path, line, column) and CSV problem report |
| `schema.py` | kinds, object schemas, versioned registries |
| `document.py` | envelope, provenance, error documents, exit codes |
| `__init__.py` | public exports, `__version__ = "1.0.0"` |
| `demo.py` | standalone demonstration |
| `tests/test_exchange.py` | 28 tests |
| `tests/test_locate.py` | 10 tests for the locator and CSV report |
| `evidence/mutation_check.py` | negative control for the fraction oracle |
| `evidence/run*.txt` | raw outputs |
| `INTERFACE.md`, `COMPLETION_RECORD.md` | documentation |

## 4. Verification and independent oracles

| Requirement (ChatGPT's INFRA-01 list) | Test | Oracle |
|---|---|---|
| Exact rational representation; malformed fractions; zero denominators; normalization | `test_exhaustive_short_strings_against_oracle` (**every** string of length 0–5 over `-01246/`: 19,608 strings), `test_named_cases`, `test_too_many_digits` | `oracle_fraction`: plain string handling and `math.gcd` (the code uses regular expressions); the **exact** exception class must match |
| Canonical formatting | `test_format_and_round_trip` (all p/q, \|p\| ≤ 30, 1 ≤ q ≤ 30) | strings built independently from `math.gcd` |
| Strict JSON: duplicate keys, floats, NaN, Infinity, bad bytes | `TestStrictJSON` (7 tests) | hand-listed inputs, including nested duplicates, BOM, invalid UTF-8, trailing data, lone surrogates, 100,000-deep nesting, a 5,000-digit integer |
| Integers vs booleans | `test_booleans_are_not_integers_and_vice_versa` | both directions, encode and decode |
| Schema validation | `TestSchema` (7 tests) | unknown type, field and untyped object; missing field; wrong kinds; null; disallowed type; JSON paths; construction rules |
| Canonical serialization | `test_hand_written_canonical_bytes`, `test_key_order_and_whitespace_do_not_matter` | **hand-written expected bytes**, including non-ASCII, quotes, backslash, control characters |
| Fingerprints | `test_hand_written_document_bytes_and_fingerprint`, `test_sha256` | complete document bytes written by hand, hashed with `hashlib`; the NIST "abc" SHA-256 test vector |
| Round trips | `test_random_round_trips` (300 seeded random documents) | decode(encode(x)) = x; re-indented, unsorted, ASCII-escaped copies give the same fingerprint |
| Versioned documents, provenance | `test_envelope_checks`, `test_canonical_requirement`, `test_provenance_rules` | wrong format, versions, schema, type, extra or missing fields; tampered hash; duplicate input names |
| Structured errors | `test_error_documents_and_exit_codes` | categories, JSON path, exit-code mapping |
| Error locations and CSV report | `tests/test_locate.py`: paths and positions for every problem kind; strings containing `1.5`, `NaN`, braces and quotes not misread; escaped duplicate keys (`"a"` vs `"a"`); 300 random documents with one bad token planted at a **known path**; `loads_strict` errors carry paths; CSV round trip through Python's `csv` reader; formula neutralization | expected offsets from `str.index` or from construction; line and column by splitting the text, independent of the scanner |

**Negative control (`evidence/mutation_check.py`).** Three deliberately broken parsers were compared with the same exhaustive oracle. The real parser had 0 mismatches. "Accepts unreduced fractions" had 1,132, "accepts -0" had 1, and "accepts leading zeros" had 780. So the exhaustive test does detect bugs of these kinds.

## 5. Environment and commands

Windows 11 Pro (10.0.26300). Three interpreter configurations of **CPython 3.15.2**: the project virtual environment, the system installation, and the system free-threaded build. From the repository root:

```
.venv\Scripts\python.exe -m unittest discover -s machine_exchange/tests -t . -v
"C:\Program Files\Python315\python.exe"      -m unittest discover -s machine_exchange/tests -t . -v
"C:\Program Files\Python315\python3.15t.exe" -m unittest discover -s machine_exchange/tests -t . -v
(5 times) .venv\Scripts\python.exe -m unittest discover -s machine_exchange/tests -t .
.venv\Scripts\python.exe machine_exchange/evidence/mutation_check.py
.venv\Scripts\python.exe -m machine_exchange.demo
```

## 6. Results

| Run | Evidence | Result |
|---|---|---|
| 0 | `run0_first_run.txt` | 28 tests, OK (first run; nothing failed) |
| 1 | `run1_tests_venv.txt` | 28 tests, OK |
| 2 | `run2_tests_system_cpython3152.txt` | 28 tests, OK |
| 3 | `run3_tests_freethreaded_cpython3152.txt` | 28 tests, OK |
| 4 | `run4_repeat_5_fresh_processes.txt` | 5 × OK |
| 5 | `run5_mutation_check.txt` | PASS (0 / 1132 / 1 / 780) |
| 6 | `run6_demo_output.txt` | as expected: six rejected inputs, each with a structured error (first version, before the locator) |
| 7 | `run7_locator_first_run.txt` | **FAILED (failures=1)**: test bug, see §7 |
| 8 | `run8_tests_venv.txt` | 38 tests, OK |
| 9 | `run9_tests_system_cpython3152.txt` | 38 tests, OK |
| 10 | `run10_tests_freethreaded_cpython3152.txt` | 38 tests, OK |
| 11 | `run11_repeat_5_fresh_processes.txt` | 5 × OK |
| 12 | `run12_mutation_check.txt` | PASS |
| 13 | `run13_demo_output.txt` | errors with paths, line and column; CSV report with 4 rows |

The hand-written canonical bytes and document fingerprint test passed on all three configurations, so the canonical form was identical across them. PROJECT-01's 29 tests still pass; it was not modified.

## 7. Failures and corrections

- Round 1: no test failed. Because a first-time pass can hide weak tests, the mutation check (§4) was added to show that the main oracle detects real bugs.
- **Run 7, test bug, not code bug:** `test_csv_rows_round_trip` expected column 10 for `0.5` in `{"a,b": 0.5`, but `0` is the 9th character, so the locator's 9 was right. The NaN column I had hand-counted (24) was also wrong; it is 23. The test now computes both with the independent `line_col` helper and also asserts the hand-checked values (9, 23). The code was not changed; the failed output is kept.
- **Found during review of my own code before the first run:** `ObjectSchema` modified the caller's `fields` dict while normalizing it. This was fixed before testing, and a test now checks that the caller's dict is left unchanged. A stray name in `schema.__all__` was also removed.

## 8. Limitations

- ~~Error locations during raw parsing~~ **resolved at the Author's request:** the problem locator now gives the JSON path, line and column for floats, NaN/Infinity, `-0` and duplicate keys, and the CSV problem report lists every problem in a file. *Remaining limit:* if the locator could not place a problem (none known), the error falls back to location `$`. Positions are character-based. After a byte order mark, positions count from just after it.
- No size limits beyond Python's own (the integer digit limit and recursion depth). Exes reading untrusted large files may need limits, which INFRA-02 can impose (for example by file size).
- Version compatibility is exact-match only (X4). A deliberate compatibility rule would be a reviewed new version.
- Canonical escaping is defined by Python's `json` module (X6). A non-Python reader would need the same rules, which are stated in INTERFACE §3.
- This package does not run processes, check manifests or verify artifacts; that is INFRA-02.
- Verified on Windows only by Claude. Independent verification by ChatGPT on Linux would be source-level.

## 9. Round 2: corrections after ChatGPT's review 4

All four diagnostic findings and the archive-tool finding were **reproduced first**, before any change (`evidence/run14_reproduce_review4_findings.txt`). That run also showed that D4 was worse than reported: `loads_strict` named the wrong key (`'a'` instead of `'x'`), because the old `_located` copied the message of the first problem of the same kind.

| # | Finding | Correction | Tests |
|---|---|---|---|
| D1 | Positions after a BOM were shifted by one | Positions count characters of the original decoded text **including** the BOM (BOM = line 1, column 1) | `TestD1BomCoordinates` (offsets from `str.index`, also counted by hand) |
| D2 | Empty reports (lone surrogate); schema errors not covered | Lone surrogates are located (keys and values). New `explain_rejection`: a rejected input **always** gives a non-empty report whose first row is the original rejection, for any kind including `rational`, `schema`, `version`, `provenance` and `internal`. Schema and value errors are placed at their value through a path-to-position map. Unknown positions are `None`/`unknown`, and root-level errors are never placed at "line 1". A syntax stop is stated in the row. Every error has a `kind` | `TestD2CompleteReports` (9 rejection kinds, schema placement, unknown positions, syntax stop) |
| D3 | Diagnostics could fail on hostile input (`UnicodeEncodeError`) | Input text is made safe once, at error and problem creation (`safe_text`: each lone surrogate is written as its escape, for example backslash-u-d-8-0-0). Error documents gained `kind`, `line`, `column`. `error_from_exception` is designed not to raise on ordinary failures (two-level fallback, ending in a fixed, verified document) | `TestD3SafeDiagnostics` (hostile keys; JSON and CSV both encodable; an unprintable exception; locator deliberately broken, original error still reported) |
| D4 | Duplicate discovery order differed from the parser | Policy: **report the occurrence the parser stops at.** `parser_first` replays the parser's event order (numbers when read; duplicate keys when their object closes). `loads_strict` uses the position only if kind and token or key match the parser's own error | `TestD4ParserOrder`: the review example, plus **400 random documents compared with the real `json` parser as oracle** (kind, token, path) |
| Archive | Index hashed before the tests, files re-read afterwards | Tests first → one snapshot → index from those bytes → the same bytes written → temporary zip verified (every size and hash, no extra entries, tables) before replacing the old archive. New column `modified_during_tests`. Formula neutralization in both review CSVs. Previous archive kept if verification fails | `tools/tests/` (4 tests in throwaway directories: a test modifying a fixture; failures reported and archive still built; formula neutralization; new/changed/unchanged/removed) |

**Negative controls (mutation):**
- `evidence/mutation_check.py` now also checks D4. The replay has 0 mismatches against the real parser, and a mutant using the old "first in file order" rule has 100 (`run17`).
- `evidence/run16_archive_tool_mutant_caught.txt`: a copy of the archive tool with the original defect, run against the new tool tests, **fails** the fixture test, and its built-in verification refuses to replace the archive ("index mismatch … previous archive kept").

**Failures during round 2, all kept:**
- After the format changes (CSV `role` column, error `kind` field), 4 existing tests failed as expected and were updated to the new formats. There was no other change in behaviour.
- `run15_review4_fixes_first_run.txt`: **2 failures in the new tests.**
  1. **Code bug:** `child_path` escaped a surrogate key twice, producing two backslashes. It now quotes as JSON first, then escapes only lone surrogates.
  2. **Design correction:** a missing-provenance error (location `$`) was placed at line 1, column 1. Root-level errors now keep an unknown position, as ChatGPT required.
- **Incident while writing this record:** a helper script failed with `UnicodeEncodeError` because its own text contained an escape that Python turned into a real lone surrogate. That is the same class of problem as D3, but in my one-off tooling, not in the package. Its write had already opened this file, so **the file was left empty.** It was restored from the previous review archive, and the restored bytes were checked against the SHA-256 in that archive's `ARCHIVE_INDEX.csv` before this section was added. Lesson applied: this section was written without escape processing. *I guess* future record edits should write to a temporary file and rename it, as the archive tool now does.

| Run | Evidence | Result |
|---|---|---|
| 14 | `run14_reproduce_review4_findings.txt` | D1–D4 reproduced before the changes |
| 15 | `run15_review4_fixes_first_run.txt` | **FAILED (failures=2)**, see above |
| 16 | `run16_archive_tool_mutant_caught.txt` | the mutant tool is caught |
| 17 | `run17_mutation_check.txt` | PASS (0 / 1132 / 1 / 780; D4 0 / 100) |
| 18 | `run18_tests_venv.txt` | 51 tests, OK |
| 19 | `run19_tests_system_cpython3152.txt` | 51 tests, OK |
| 20 | `run20_tests_freethreaded_cpython3152.txt` | 51 tests, OK |
| 21 | `run21_repeat_5_fresh_processes.txt` | 5 × OK |
| 22 | `run22_demo_output.txt` | rejection-first CSV reports, including a schema-level row |
| 23 | `run23_tools_tests.txt` | 4 tool tests, OK |

PROJECT-01's 29 tests still pass; it was not modified.

**Limitations after round 2:**
- `diagnose_json` covers raw-JSON problems only, and stops at the first syntax error; it does not claim completeness.
- A schema error's row has an empty `text` cell (the schema check does not keep the raw token); its path and position identify the value.
- Formula neutralization is not a guarantee for every spreadsheet application.
- The parser-order replay models CPython's `json` module and was checked against it on CPython 3.15.2 (and by ChatGPT on 3.13.5). A future change in that module's event order would be caught by the real-parser oracle test.

## 9a. Round 3: corrections after ChatGPT's review 5

Both findings were **reproduced first** (`evidence/run24_reproduce_review5.txt`): `{"a":1,"a":2,"a":3}` gave only the column-8 row, and `{"\ud800":1}` (written with a JSON escape) gave a rejection row with an unknown position while the extra row knew line 1, column 2.

| # | Finding | Correction |
|---|---|---|
| R5-1 | Separate occurrences sharing kind, path and token were merged | `explain_rejection` now matches the rejection to **one exact occurrence**: same kind, path and token, **and** the same line and column when the error has them. Only that occurrence leaves the additional rows. Every other occurrence stays, even if it shares kind, path and token |
| R5-2 | Known position not passed to the rejection row | If exactly one located occurrence matches, its offset, line and column (and text) go into the rejection row. If several match, the position stays unknown and **all** rows are kept; nothing is guessed or dropped. To make matching unambiguous, a lone-surrogate error now names the member path and says whether the **key** or the **value** contains it (tokens `("key", …)` / `("value", …)`, also in the scanner) |
| R5-3 | Wording | "never raises" claims replaced by "designed not to raise on ordinary diagnostic failures", stating that no function can promise this under hardware failure, resource exhaustion or operating-system termination |
| R5-4 | File preservation | Evidence for this round was written to `*.tmp` and renamed; documentation edits went through temporary files or the editor |

**Tests:** `tests/test_review5.py` (8 tests):
- a key repeated three and four times;
- the same float text at three paths;
- surrogate-key position propagation;
- key versus value surrogates;
- a value surrogate in an array;
- an ambiguous match (two identical candidates injected): position unknown, both rows kept;
- an invariant over 300 random documents, which have heavily repeated keys including surrogate keys, NaN, `-0` and floats: **every problem the scanner finds appears exactly once in the report.**

All 59 INFRA-01 tests pass.

**Negative control:** `evidence/run26_review5_mutant_caught.txt`. The old kind+path+token filter restored in a mutant makes **10 failures** in the new tests (the repeated-key tests, the ambiguity test and several random-invariant trials). The real function has 0. *The first mutant attempt did not exercise the mutant*, because the test module kept its own imported reference to the real function, and it showed 0 failures. That is recorded in the same file; the mutant was then injected into the tests' own reference.

| Run | Evidence | Result |
|---|---|---|
| 24 | `run24_reproduce_review5.txt` | both findings reproduced |
| 25 | `run25_review5_first_run.txt` | 59 tests, OK (first run) |
| 26 | `run26_review5_mutant_caught.txt` | mutant caught (10 failures); the first attempt is recorded |
| 27 | `run27_tests_venv.txt` | 59 tests, OK |
| 28 | `run28_tests_system_cpython3152.txt` | 59 tests, OK |
| 29 | `run29_tests_freethreaded_cpython3152.txt` | 59 tests, OK |
| 30 | `run30_repeat_5_fresh_processes.txt` | 5 × OK |
| 31 | `run31_mutation_check.txt` | PASS |
| 32 | `run32_tools_tests.txt` | 4 tool tests, OK |
| 33 | `run33_demo_output.txt` | as before |

The strict parser's acceptance rules were not changed. PROJECT-01 was not modified.

## 9b. Independent approval (ChatGPT, round-3 review)

- **Decision:** FULL APPROVAL; `machine_exchange` 1.0.0 is accepted within its defined scope.
- **Archive reviewed:** `CHATGPT_REVIEW.zip` with SHA-256 `21d6dfdd5fa357ab420a022077e9c5091ea1659308309610bf243b38ab261864`, 228,704 bytes, 80 entries (78 indexed payload files plus 2 CSV tables). Integrity passed; every indexed size and hash matched.
- **Independent execution (Linux, CPython 3.13.5):** INFRA-01 59/59 (0.431 s), PROJECT-01 29/29 (0.349 s), archive tool 4/4 (3.670 s), so 92/92 in total. The standalone demonstration passed.
- **Corrections confirmed independently:**
  - a key repeated three times gives rows at columns 8 and 14;
  - a lone-surrogate key is located at 1:2;
  - a bad key and a bad value are told apart at columns 2 and 11;
  - nested duplicates are attributed to the parser's own rejection.
- **Mutation script rerun independently:** 0 / 1132 / 1 / 780, and the D4 replay 0 / 100. The review-5 occurrence mutant (`run26`) was examined as evidence, including the unsuccessful first attempt, but not rerun.
- **Scope of that review:** the uploaded archive and its implementation; not the live GitHub repository or Windows hardware reliability.
- **Publication:** authorized by the Author on 2026-11-27. The commit ID is recorded in git history; a commit cannot contain its own ID.

## 10. Dependency versions

None. Python standard library only (CPython 3.15.2).
