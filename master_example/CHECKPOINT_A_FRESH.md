# Checkpoint A fresh record (2026-12-10)

Authorization `AUTHOR-P10-CHECKPOINT-A-RUNNER-CORRECTION-2026-12-10-01`. This record is separate from `CHECKPOINT_A.md`. That earlier record remains the failed checkpoint. Its stdout SHA-256 remains `94f7afff9f7b9b9d85d64f7f3d6fef5f52189ac6c17d24ab66d7ae053d95c213` and its result fingerprint remains `a4677e1e40e80d242c568e3d4b85652c872aa51df4290a1302efb08040aec645`.

The outcome matcher in `run_all_checks.py` was corrected after that failure. No executable was rebuilt. This run used the promoted executables.

## Commands

`python -B -m unittest discover -s master_example -t . -v`

`python -B run_all_checks.py --execute --through A --mode native`

`PYTHONDONTWRITEBYTECODE=1`. `P01_EXE_ARTIFACT` was the PROJECT-01 1.1.0 version directory. `P02_CANDIDATE_EXE` was the PROJECT-02 1.0.1 version directory. `P02_EXE_ARTIFACT` was not set.

## Environment

CPython 3.15.2, Windows, AMD64. Elapsed 159.002 seconds. Captured stderr was empty.

## Results

Master-example tests: exit code 0, six tests, `OK`.

Runner exit code 0. JSON `ok` true. `source_verification` passed. `native_verification` passed. Result fingerprint `bae687ffcf639b3aa80f2cb0342cc5d2d2c334828ba4f9291c4c4f7a16322739`, matching a recomputation of the unmodified stdout. Unmodified stdout is 10,026 bytes, SHA-256 `ac80864d82ff8508edfd3465703454b0ab31fa10c5d81f36b3bf1e01183f3b2c`.

Six of six mathematical outcomes were `ok`. Twenty-five of twenty-five native outcomes were `ok`. Thirty-one mandatory outcomes in total. Failure count 0. Required-executable misses 0.

| Suite | Tests | Skipped | Failures | Errors | Status |
|---|---|---|---|---|---|
| machine_exchange/tests | 59 | 0 | 0 | 0 | passed |
| machine_runner/tests | 69 | 4 | 0 | 0 | passed |
| machine_sorter/tests | 243 | 0 | 0 | 0 | passed |
| project01_ordered_units/tests | 118 | 10 | 0 | 0 | passed |
| project02_uniform_fitting/tests | 105 | 11 | 0 | 0 | passed |

Every suite process returned 0. No mandatory test was skipped. Seven recorded skips are the historical PROJECT-02 1.0.0 gate, `P02_EXE_ARTIFACT is not set`. The other 18 skips are the same per-suite counts as the preserved failed run. They are the existing symbolic-link and junction skips in those suites. They are not mandatory checkpoint tests.

## Executable identities

Hashed before and after. Unchanged.

| Executable | Bytes | SHA-256 |
|---|---|---|
| PROJECT-01 1.1.0 | 2,474,909 | `d1e197682d49b27edb53131d48538bb0b266344ca98134233482d6fef07f476e` |
| PROJECT-02 1.0.1 | 2,505,076 | `ff2dad5453efeace9f892b69449f778fb27eae3ff9cb0381631d2f71f62333f1` |

PROJECT-02 1.0.0 remained `fa9799fab0038078d956b339a003b61ec7e480b39422e6c47b758ca681ba1010`. Manifests remained `e0436267d18a65c08d91924d8b5219e74323520669220dbc4e0eb15023bb5427` and `06d9d30c7890cb90688ec85f9cc736a7f065a13c55eb760d194610e77081cfee`.

## Result

This fresh execution passed. The earlier checkpoint remains not passed. PROJECT-04 was not built. No trusted checkpoint archive was generated.
