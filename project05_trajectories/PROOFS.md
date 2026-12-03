# PROJECT-05 stage 1 — proofs used by the core

A composition `(c_1, …, c_J)` is a finite sequence of positive integers. Its total is `N = c_1 + … + c_J`, and `J` is its length. The partial sums are `C_0 = 0` and `C_j = c_1 + … + c_j`. Heights are rational. Nothing is rounded, and no sample is fitted to a composition.

PROJECT-01 checks the composition and enumerates every cut set of `[N]`. PROJECT-02's `exact` accepts an integer or a `Fraction` and refuses a float, a Boolean, a decimal, or a string. PROJECT-04's valid terminal count is `N_1 = (t_b − t*) / w` when both ends lie on the Row 1 lattice. A composition passed with `n1` must sum to that integer. This core does not place the lattice.

## 1. Knots

Knot `j` is the point `(C_j, j/J)`, for `j = 0, …, J`. In particular the first knot is `(0, 0)` and the last is `(N, 1)`. The proper partial sums `C_1, …, C_{J−1}` are the cut set PROJECT-01 returns for the same composition. The knot columns are those cuts with the two endpoints restored.

## 2. The polygon

For `C_j ≤ k ≤ C_{j+1}`,

`y_k = j/J + (k − C_j) / (c_{j+1} J)`.

The core writes the `c_{j+1}` values at steps `0, …, c_{j+1} − 1` and lets the next piece write the shared endpoint. At that endpoint the two expressions agree:

`j/J + c_{j+1} / (c_{j+1} J) = (j + 1)/J`.

The last sample is `J/J = 1`. Each step inside piece `j` rises by the slope

`s_j = 1 / (J c_j)`.

So `y_0 = 0`, `y_N = 1`, and the sequence is strictly increasing. Every height is a ratio of integers.

## 3. Second differences of the polygon

Write `Δ²y_k = y_{k+1} − 2 y_k + y_{k−1}` for `1 ≤ k ≤ N − 1`.

Inside one piece the slope is constant, so the second difference is 0. At a knot `k = C_j` with `0 < k < N`, the step arriving at the knot has slope `s_j` and the step leaving it has slope `s_{j+1}`. Their difference is

`Δ²y_k = s_{j+1} − s_j = (c_j − c_{j+1}) / (J c_j c_{j+1})`.

The denominator is positive. The sign of the second difference is the sign of `c_j − c_{j+1}`.

Therefore:

- every second difference is 0 exactly when every part equals the next, which is when all parts are equal;
- every second difference is at least 0 exactly when `c_1 ≥ c_2 ≥ … ≥ c_J`;
- every second difference is at most 0 exactly when `c_1 ≤ c_2 ≤ … ≤ c_J`.

## 4. Classification

The four classes are exclusive. The core applies the first matching line:

1. every second difference is 0: affine;
2. every second difference is at least 0: convex;
3. every second difference is at most 0: concave;
4. otherwise: mixed.

Convex and concave in this list are the curved classes. An affine sequence is not also reported as convex.

Combined with section 3, the polygon is affine exactly when all parts are equal (02 Proposition 13; P05.V2). It is curved convex exactly when the parts are non-increasing and not constant, and curved concave exactly when they are non-decreasing and not constant. Anything else is mixed. `(3, 2, 1)` is curved convex. `(1, 2, 3)` is curved concave. `(1, 2, 1)` and `(2, 1, 3)` are mixed.

If the parts are equal to a common `c`, then `J = N/c` and the slope is `1/(J c) = 1/N`. With `y_0 = 0` this is `y_k = k/N`.

## 5. The staircase

The staircase holds height `(j − 1)/J` for the `c_j` samples of transition `j`, and its last sample is 1. That is `c_1` zeros, then `c_2` copies of `1/J`, and so on, ending with one 1.

This is the same rule as `y_k = j/J` where `j` is the greatest index with `C_j ≤ k` (02a K6a; OP.STAIRCASE). For `C_{j−1} ≤ k < C_j` that greatest index is `j − 1`. At `k = N` it is `J`, and the height is 1.

The sequence starts at 0, ends at 1, and never decreases. It stays constant wherever a part is greater than 1, so it need not be strictly increasing.

Its increments are, for each transition, `c_j − 1` zeros followed by a rise of `1/J`. An affine sequence from 0 to 1 has every increment equal to `1/N > 0`. A zero increment occurs exactly when some `c_j ≥ 2`. If every `c_j = 1`, then `N = J` and `y_k = k/J = k/N`. So the staircase samples are affine exactly when every part is 1 (02a K6a; P05.V3). The same statement is false for the polygon: `(2, 2, 2)` is an affine polygon and a mixed staircase.

## 6. One column cannot show curvature

If `N = 1`, the only composition is `(1)`. Both representations are the two samples `0, 1`. There is no index `k` with `1 ≤ k ≤ N − 1`, so the second-difference list is empty and both classes are affine (02 Proposition 16). Two points determine a line. They do not say whether some unsampled height between them was curved. The core does not add a point in order to answer that.

The supplied sequence `1, 0, 1` has second difference `2 > 0`, so it is convex, and it decreases. Convexity does not imply that a sequence is low-to-high (02 Definition 16).

## 7. A convex sequence lies under the chord

Let `y_0 = 0`, `y_N = 1`, and let every second difference be at least 0. The first differences `s_i = y_i − y_{i−1}` are then non-decreasing, and they sum to 1. The first `k` of a non-decreasing sequence are its smallest `k` terms, so their average is at most the average of all `N` terms:

`(s_1 + … + s_k) / k ≤ 1/N`.

Hence `y_k ≤ k/N` (02 Proposition 15). Every low point of the straight line `k/N` is a low point of `y`. The count need not be strictly larger. At `N = 4` and threshold `9/10`, both `0, 1/4, 1/2, 3/4, 1` and `0, 1/5, 2/5, 7/10, 1` have four samples below the threshold (Counterexample 15.2). The second sequence is supplied. It is not produced by fitting a composition.

Every convex or affine polygon of this core has nonnegative second differences and those endpoints, so it lies under `k/N`.

## 8. Reversal

For `z_k = 1 − y_{N−k}`,

`Δ²z_k = −Δ²y_{N−k}`.

Affine stays affine. Convex and concave exchange. Reversing `(3, 2, 1)` gives `(1, 2, 3)`, and the polygon heights of the second are `1` minus the reversed heights of the first.

## 9. Refinement

Replacing every `c_j` by `m c_j`, for a positive integer `m`, keeps `J` and multiplies `N` by `m`. The new polygon slopes are

`1 / (J m c_j) = s_j / m`.

One positive multiplier does not change which slopes are equal or which slope is larger. Section 4 therefore gives the same polygon class (02 Proposition 14; P05.V4). The core calculates the two classes and compares them. It does not assign the Boolean in advance.

The refined column `m k` sits at the same fraction of the same piece as the original column `k`, because `(m k − m C_j) / (m c_j) = (k − C_j) / c_j`. The refined polygon height there equals the original polygon height. Refinement samples the same polygon on a finer integer grid. It is not a new curve fitted to the old samples.

The staircase has no such invariance. `(1, 1)` has staircase samples `0, 1/2, 1`, which are affine. `(2, 2)` has samples `0, 0, 1/2, 1/2, 1`. Its second differences are `1/2, −1/2, 1/2`, so it is mixed (F1). Refining the single part `(1)` by 2 produces `(2)`, whose staircase `0, 0, 1` is convex rather than affine. In both cases `staircase_class_same` is false. It can also be true: `(2, 2, 2)` and `(4, 4, 4)` are both mixed staircases.

## 10. The census

PROJECT-01's cut sets are all `2^{N−1}` subsets of `{1, …, N−1}`. Each composition arises once. The census classifies the polygon of each of them and returns one row for each of the four classes, including a zero count.

The constant compositions are `(N/d, …, N/d)` for each positive divisor `d` of `N`. There are `τ(N)` of them, which is PROJECT-01's count of equal partitions. By section 4 these are exactly the affine polygons.

A non-increasing composition is a partition of `N` in the sense of 06 Proposition 5.4. Section 4 says these are exactly the polygons that are affine or convex. Reversal gives the same number of non-decreasing compositions, which are the affine or concave polygons. Writing `p(N)` for that common number,

`mixed = 2^{N−1} − 2 p(N) + τ(N)`,

because a composition counted in both monotone families is constant. This is P05.V5. For `N = 6` the four counts are 4, 7, 7, and 14. In particular `p(6) = 11`.

## 11. A prime total with an intermediate number of levels

If `N = p` is prime, the only divisors are 1 and `p`. The only affine polygons are `(p)` and `(1, …, 1)`. For `1 < J < p`, no composition of `p` into `J` parts is affine (06 Proposition 5.3). `(3, 2)` has total 5 and is curved convex. A prime total does not force a straight polygon, and a composite total does not forbid one: `(2, 2, 2)` is affine.

The staircase does not follow this divisor rule. Its only affine composition of any `N` is `N` ones.

## 12. The Row 1 count

On a valid PROJECT-04 terminal, `N_1 = (t_b − t*) / w`. Fixture M has `w = 1/2`, `t* = 10`, and `t_b = 13`, so `N_1 = 6`. The composition `(2, 2, 2)` is a composition of that count. The lattice `Λ(0, 1/4)` still contains the required boundaries of fixture M, and the same times then have terminal count 12. Multiplying `(2, 2, 2)` by 2 produces `(4, 4, 4)`, a composition of 12, with the same polygon class. That is section 9 applied to the accepted count. The width itself is not an input of this core.

`N_1` is not compared with a cycle length.

## 13. What this core does not claim

A supplied height sequence is classified from the values it actually contains. A gap is an error, not a place to interpolate. Two samples remain affine however the omitted height might have behaved. No pitch, emotion, or musical probability is inferred. The zeta identities in the study are not evaluated. The census is the enumeration above, not a rounded approximation of it. Stage 2, the container and the command, is not part of this core.
