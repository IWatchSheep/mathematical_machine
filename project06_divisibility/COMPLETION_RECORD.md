# PROJECT-06 — Completion Record

**Status: stage 1 mathematical core, prepared for review. Not committed.**

The Author authorized this stage after ChatGPT accepted the PROJECT-05 publication-status documentation, archive `500c5ac5bfa422b7bf12352cc877de94ccd6751f42f915665a53504aa42ce00a`, and authorized committing and pushing those three files. That documentation commit is `87cd127ef39a3f21c4e8fa7e083dd1001bc36f82`, parent `9ff243f9614d5affa33a11f7cde505b9ed144f02`. Local `main` and `origin/main` are both that commit. This core is not part of it.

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

This record stops at the stage 1 mathematical review. Nothing here is committed until ChatGPT reviews it and the Author authorizes the commit. Stage 2 has not been started. PROJECT-07 has not been started.
