# Checkpoint A record (2026-12-10)

Authorization `AUTHOR-P10-P02-PUBLICATION-AND-CHECKPOINT-A-2026-12-10-01`. Publication of PROJECT-02 1.0.1 source and evidence was confirmed before this run. The published runner was not modified. No executable was rebuilt.

## Commands

Master-example tests, from the candidate root:

`python -B -m unittest discover -s master_example -t . -v`

Accepted native procedure, from the candidate root, with `PYTHONDONTWRITEBYTECODE=1`:

`python -B run_all_checks.py --execute --through A --mode native`

`P01_EXE_ARTIFACT` was the PROJECT-01 1.1.0 version directory. `P02_CANDIDATE_EXE` was the PROJECT-02 1.0.1 version directory. `P02_EXE_ARTIFACT` was not set. Historical skips under that variable are not a 1.0.1 pass.

## Environment

CPython 3.15.2, Windows, AMD64. The captured runner stdout is unmodified. Its `result_fingerprint` matches a recomputation that removes `result_fingerprint`, sorts keys, and uses compact separators.

## Master-example results

Six tests, all ok, in 0.003 seconds: M-A1 through M-A3, G versus S ratios, CE 3.1, skeletons, N-2, and N-3. No failures.

## Native procedure results

Process exit code 1. Elapsed 160.966 seconds. Captured stderr was empty. The unmodified stdout is 10,833 bytes, SHA-256 `94f7afff9f7b9b9d85d64f7f3d6fef5f52189ac6c17d24ab66d7ae053d95c213`. It is preserved outside the review archive because each suite command in it names the local candidate root.

JSON: `ok` false. `source_verification` failed. `native_verification` failed. `result_fingerprint` `a4677e1e40e80d242c568e3d4b85652c872aa51df4290a1302efb08040aec645`. Suite total 594, skipped 25. Every suite process returned 0:

| Suite | Tests | Skipped | Failures | Errors |
|---|---|---|---|---|
| machine_exchange/tests | 59 | 0 | 0 | 0 |
| machine_runner/tests | 69 | 4 | 0 | 0 |
| machine_sorter/tests | 243 | 0 | 0 | 0 |
| project01_ordered_units/tests | 118 | 10 | 0 | 0 |
| project02_uniform_fitting/tests | 105 | 11 | 0 | 0 |

Five of the six mandatory mathematical tests were `ok`. Twenty-three of the twenty-five mandatory native tests were `ok`. Three mandatory tests were recorded `absent`:

- `project02_uniform_fitting.tests.test_core.HandExamples.test_ce31_g_and_s_differ`
- `project01_ordered_units.tests.test_runner_store.NativeOnedir.test_the_answer_of_another_question_is_refused`
- `project01_ordered_units.tests.test_runner_store.NativeOnedirTampering.test_modified_library_with_the_exe_unchanged`

Each of those tests has a docstring. Unittest `-v` prints the identifier on one line and ` ... ok` on the docstring line. The published matcher requires both on the same line, so it records `absent`. The one blocking failure kind is `required-test-not-passed` for the CE 3.1 identifier. The two native identifiers are required-executable misses for the same reason. Separate captures of those three tests show the docstring lines ending in ` ... ok`, and the two native tests finished `OK` in 8.244 seconds.

## Executable identities

Both native executables were hashed before and after the procedure. They were unchanged.

| Executable | Bytes | SHA-256 |
|---|---|---|
| PROJECT-01 1.1.0 | 2,474,909 | `d1e197682d49b27edb53131d48538bb0b266344ca98134233482d6fef07f476e` |
| PROJECT-02 1.0.1 | 2,505,076 | `ff2dad5453efeace9f892b69449f778fb27eae3ff9cb0381631d2f71f62333f1` |

PROJECT-02 1.0.0 remained `fa9799fab0038078d956b339a003b61ec7e480b39422e6c47b758ca681ba1010`. Manifests remained `e0436267d18a65c08d91924d8b5219e74323520669220dbc4e0eb15023bb5427` and `06d9d30c7890cb90688ec85f9cc736a7f065a13c55eb760d194610e77081cfee`.

## Result

The accepted procedure did not report `ok` true. Checkpoint A is not passed. PROJECT-04 was not built.
