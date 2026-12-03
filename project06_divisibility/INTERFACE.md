# PROJECT-06 interface — divisibility and counting identities

**Interface version:** 0.2.0 for the `arithmetic` command. **Artifact version:** 1.0.0, accepted and published (completion record §10 and §11), commit `1e9965d58d377218d33ccd6e437506be2f38d09d`. The stage 1 function contract below was reviewed as 0.1.0 and is unchanged.

**Current status:** published in commit `1e9965d58d377218d33ccd6e437506be2f38d09d`. Local `main` and `origin/main` are both that commit. `core.py` is still SHA-256 `aebf0d1d4e95f0ff8ad26303334bfef8c95e9acef16c967bd1ebf0d15e84fa2e`. The executable was not rebuilt. PROJECT-07 has not been started.

**Source:** README §C PROJECT-06, §F.3 Stage E, §F.5.2 M-E1 through M-E4, §F.5.3 N-8, §G.5.6, §G.7.2 stage E, and the arguments those sections cite (03a B1–B3, 04a M11, 05 Bijections 3.1 and 4.1, 06 §5). The arguments are in `PROOFS.md`.

## Functions

```python
from project06_divisibility import arithmetic, counting, verify_affine_census

counting(12)
arithmetic(
    (
        ("n1", 6, "terminal-count"),
        ("ell", 12, "cycle-count"),
        ("m", 4, "row-units"),
        ("n", 3, "row-units"),
    ),
    pairs=(("row-pair", "m", "n"),),
)
verify_affine_census(6)
```

| Spec command | Function | Result |
|---|---|---|
| `arithmetic` on one integer | `counting(value)` | divisors, prime powers, class, factor pairs, coprime pairs, square factors, the square-factor terms, and affine structures |
| `arithmetic` | `arithmetic(integers, pairs=())` | the same rows for every supplied integer, then one pair check per requested pair |
| P06.V6 | `verify_affine_census(value)` | `tau`, PROJECT-05's affine census count, and whether they are equal |

`counting(value).affine_structures` is the same ordered list as `factor_pairs`: `(J, c)` with `J` running through the divisors.

## Objects

- `Integer`: `integer_id`, positive `value`, and `role`. The roles are `terminal-count`, `cycle-count`, `row-units`, and `other`. Every integer is analysed in full. The role keeps `N_1`, `ℓ`, and the row-unit widths apart.
- `Divisor`: `d`, increasing.
- `PrimePower`: prime `p` and `exponent`. `N = 1` has none. `omega` is the number of these rows, and `B = 2^omega`.
- `ClassRow`: `classification` is `unit`, `prime`, or `composite`; `tau`; `omega`; `B`; `squarefree`.
- `FactorPair` and `AffineStructure`: `(a, b)` and `(J, c)` with the product equal to the value.
- `CoprimePair`: a factor pair whose gcd is `1`.
- `SquareFactor`: `(d, u, v)` from `d = gcd(a, b)`, in the same order as the factor pairs. `d^2 · u · v` equals the value and `gcd(u, v) = 1`.
- `SquareTerm`: one summand `B(N / d^2)` for each `d` with `d^2` dividing `N`. Their `B` values add to `tau`.
- `PairCheck`: `coprime`, `product`, and, only when exactly one supplied integer has that product and the role `cycle-count`, `product_integer_id` and `is_coprime_pair_of_product`. Otherwise those two fields are `None`.

## Rules the core checks

- The prime factorization and PROJECT-01's trial divisors are the same list.
- `tau` equals PROJECT-01's equal-partition count, the number of factor pairs, the number of affine structures, and the number of square factors.
- The number of coprime pairs equals `2^omega`.
- `squarefree` is true exactly when `B = tau`.
- The square-factor terms add to `tau`.
- When the cycle-count integer of the product is unique, `(m, n)` is one of its coprime pairs exactly when `gcd(m, n) = 1`.

`verify_affine_census` is exhaustive for the integer it is given. PROJECT-05 classifies every composition. The tests call it for `1` through `12`.

## Errors

`InputError` is P06.E1, a `ValueError`. It is raised for a value that is not a positive `int`, including a Boolean, a float, a `Fraction`, and a string; for an empty integer list; for a duplicate `integer_id` or `pair_id`; for an empty id; for a role outside the four names; and for a pair that names an id that was not supplied.

## Not in stage 1

No JSON command, no `SourceRef`, no executable, and no edit to PROJECT-01 through PROJECT-05. The published README still says PROJECT-06 has not been started. This core does not edit it.

## Limits

The proved identities are in `PROOFS.md` and apply to every positive integer. The enumeration tests stop at `240`. The census comparison stops at `12`. Those bounds are the ranges that were run, not limits of the theorems.

The zeta identities are reference material. This core does not compute a density or a zeta value, and it makes no claim about the Riemann hypothesis. `N_1` and `ℓ` are not identified with each other.

## Stage 2 command

```text
python -m project06_divisibility.cli arithmetic --input <file> --output <file>
```

The container `project06.io` 0.2.0 is approved at every start. The frozen sorter checks the request and the result. `core.py` does every calculation. It is the accepted file, SHA-256 `aebf0d1d4e95f0ff8ad26303334bfef8c95e9acef16c967bd1ebf0d15e84fa2e`, from local commit `2905be525d646634548c5822fc4599a6f734ff52`.

`arithmetic` takes one or more integers and, optionally, pairs of their ids. The result has the integers, the divisors, the prime powers, the class row, the factor pairs, the coprime pairs, the square factors, the affine structures, and one pair check per requested pair. The unit has an empty prime-power field. A request with no pairs has an empty pair-check field.

The spec columns `J` and `B` are the fields `j` and `b`, because a field name starts with a lowercase letter. `cycle_count_supplied` is the same-row controller for the (C:) clause. It is true only when exactly one supplied integer has the product and the role `cycle-count`. The fields `product_integer_id` and `is_coprime_pair_of_product` are present exactly then. Zero matches and two matches leave both fields absent. The command does not choose between two cycle-count integers.

A SourceRef on a request integer is copied onto every result row derived from that integer. A pair check receives the sources of its two endpoints and, when exactly one cycle-count integer is selected, that integer's sources. Zero matches and two matches leave those cycle-count sources off the pair check. The same relationship is kept once. Conflicting origin or source run is a provenance error. The source document, table, key, and role are not rewritten. PROJECT-04's consolidation functions decide identity and conflict.

A value at or below zero, and a repeated `integer_id`, are sorter rejections. The sorter sentence is kept and named P06.E1. A Boolean, a float, and a repeated `pair_id` are refused without that name.

No executable is built in stage 2. The published README still says PROJECT-06 has not been started. This stage does not edit it.

## Stage 3 candidate

The executable `project06_v1.0.0` was built once from packaging commit `fa94a5418017929da25592f48622049d5f672ebf`, using that commit's stored blobs and the pinned environment CPython 3.15.2 and PyInstaller 6.22.3. It was not rebuilt for the evidence. The staged release is `build/stage/p06-rev-fa94a54/release/project06/v1.0.0/`. It has 22 files and 21,974,623 bytes. The executable SHA-256 is `10f3725089b598fa23dd9d23d4ae750adc33684e8b797a1a4b9a5a7b2149cc87`. The manifest SHA-256 is `06f105df19a8a221fad4aa10b5caea5bf3184827e8267ef1519b3eaec857c189`.

The seven-record candidate index is `dfa6392f3cd3a926ec3c35813cdcb8a661a7e2ab8cd00c2c778feb0364587b26`. The proposed index is `c0ddfc37612f00fff4f8066ddf346dffee4ab6c09256a36fd07f932c03f1ef5a`. Neither index is trusted. No permanent backup has been made. The hash sentences in this section are not part of the packaging commit.

The expanded records index `c0ddfc37612f00fff4f8066ddf346dffee4ab6c09256a36fd07f932c03f1ef5a` is designated trusted configuration. Its bytes were not changed. The seven-record candidate index `dfa6392f3cd3a926ec3c35813cdcb8a661a7e2ab8cd00c2c778feb0364587b26` is preserved separately. The same executable is at `dist/project06/v1.0.0/`. It was not rebuilt. Permanent local and external backups were made with the accepted backup tool and were verified. Completion record §9 records that checkpoint. The sentences above describe the evidence before this authorization. PROJECT-07 has not been started.

## 10. Technical acceptance, publication pending

Completion record §10 records full technical approval of version 1.0.0. Section 11 records publication in commit `1e9965d58d377218d33ccd6e437506be2f38d09d`. The trusted index bytes and the indexed limitations were not changed. Earlier sentences record the checkpoints at which publication was still pending. PROJECT-07 has not been started.
