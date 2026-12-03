# PROJECT-06 — Completion Record

**Status: stage 1 is committed locally. Stage 2, the container and command, is prepared for review and is not committed. It is not pushed. PROJECT-07 has not been started.**

The Author authorized stage 1 after ChatGPT accepted the PROJECT-05 publication-status documentation, archive `500c5ac5bfa422b7bf12352cc877de94ccd6751f42f915665a53504aa42ce00a`, and authorized committing and pushing those three files. That documentation commit is `87cd127ef39a3f21c4e8fa7e083dd1001bc36f82`, parent `9ff243f9614d5affa33a11f7cde505b9ed144f02`. Stage 1 commit `2905be525d646634548c5822fc4599a6f734ff52` has that parent. `origin/main` remains the documentation commit.

## 1. Project and source

- **Project:** PROJECT-06, divisibility and counting identities (README §C, Stage E).
- **Sources:** README §F.3, §F.5.2 M-E1 through M-E4, §F.5.3 N-8, §G.5.6, §G.7.2 stage E, 03a B1–B3, 04a M11, and 05 Bijections 3.1, 4.1, and 7.1.
- **Reused, not copied:** PROJECT-01's `divisors`, `count_equal_partitions`, `count_partitions`, and `all_cut_sets`; PROJECT-05's `census` and `trajectory`. The demonstration reads the master integers from PROJECT-03's `merge` and PROJECT-04's `row1`.
- **Proofs:** `PROOFS.md` in this package. Those arguments are for every positive integer. The tests are exact checks on a finite range.

## 2. Implemented files

| File | Purpose |
|---|---|
| `core.py` | one integer's arithmetic, the pair check, and the affine-census comparison |
| `__init__.py`, `demo.py` | exports; fixture M's integers, the stage E rows, and the prime-total counterexample |
| `tests/test_core.py` | the master rows, an independent trial oracle through 240, the census comparison through 12, and the counterexamples |
| `INTERFACE.md`, `PROOFS.md`, `COMPLETION_RECORD.md` | this stage's contract, arguments, and status |
| `run_regression.py` | the nine published suites plus this one |

There is no `cli.py`, container, packaging, or evidence tree.

## 3. What the core reports

`counting` returns the divisor list, the prime powers, the class, `tau`, `omega`, `B = 2^omega`, the squarefree test, the factor pairs, the coprime pairs, the square factors, the terms of `Σ B(N/d^2)`, and the affine structures `(J, c)`.

`arithmetic` repeats that analysis for every supplied integer. A pair check reports coprimality and the product. It names the cycle-count integer of that product only when exactly one such integer was supplied.

`verify_affine_census` compares `tau(N)` with the affine row of PROJECT-05's census of that same `N`.

## 4. Not in this stage

No executable and no change to PROJECT-01, PROJECT-02, PROJECT-03, PROJECT-04, PROJECT-05, the three infrastructure packages, the trusted records, or the permanent backups. The published README still says PROJECT-06 has not been started. This core does not edit it.

## 5. Limits

The enumeration oracle covers `1` through `240`. The census comparison covers `1` through `12`. A pass on those ranges is not the proof, and the proof is not a claim that a larger range was executed.

Zeta identities are recorded as reference and are not computed. No claim is made about the Riemann hypothesis. The terminal count and the cycle length are separate integers. Portability of the earlier executables is unchanged, and this stage builds none.

## 6. Review

This section is the stage 1 review checkpoint. ChatGPT accepted it, and the Author authorized the local commit recorded in §7.

## 7. Stage 2 — container and command

ChatGPT accepted the stage 1 archive `1bdcd7459c3e486ee0fcfd0b6d2ab42755a91b1758ec8e39fb194a93e2ec390c`. The Author authorized the local stage 1 commit and this stage. The commit is `2905be525d646634548c5822fc4599a6f734ff52`, parent `87cd127ef39a3f21c4e8fa7e083dd1001bc36f82`. It is the nine accepted files. `core.py` is unchanged: SHA-256 `aebf0d1d4e95f0ff8ad26303334bfef8c95e9acef16c967bd1ebf0d15e84fa2e`. The commit is not pushed.

The command is `arithmetic`. The container is `project06.io` 0.2.0. It carries every §G.5.6 object. `product_integer_id` and `is_coprime_pair_of_product` are present only when `cycle_count_supplied` is true, and that is true only when exactly one cycle-count integer has the product. Two such integers are not resolved by choosing one. A nonpositive value and a duplicate integer id are sorter rejections named P06.E1; the sorter sentence is kept. A Boolean, a float, and a duplicate pair id are not given that name.

A SourceRef on a request integer is copied with PROJECT-04's consolidation functions. A PROJECT-03 source and a PROJECT-04 source keep their document, table, key, and role. A pair check carries the sources of its endpoints and of the one selected product integer. An unselected cycle-count integer keeps its source on its own rows and does not place that source on the pair check. The same relationship is kept once. Conflicting origin or source run remains a provenance error.

No executable is built. PROJECT-01 through PROJECT-05, the trusted records, the permanent backups, and the frozen sorter are unchanged. This stage is not committed until ChatGPT reviews it and the Author authorizes the commit. PROJECT-07 has not been started.
