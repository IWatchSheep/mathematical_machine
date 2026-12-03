# PROJECT-06 stage 1 — proofs used by the core

These arguments apply to every integer `N ≥ 1`. A test that compares two calculations for `1 ≤ N ≤ 240`, or that enumerates compositions for `1 ≤ N ≤ 12`, checks those values exactly. It does not take the place of an argument, and an argument is not a report that a particular range was run. The zeta identities at the end are reference statements. This core does not evaluate them.

`A(N) = τ(N)` is the number of positive divisors of `N`. `ω(N)` is the number of distinct prime factors, and `ω(1) = 0`. `B(N) = 2^ω(N)`. PROJECT-01's `divisors` lists the positive divisors by trial, and its `count_equal_partitions` is `τ(N)`. The core checks that its prime factorization produces the same divisor list.

## 1. One set counted three ways

A positive divisor `d` of `N` determines the ordered pair `(d, N/d)`. Every ordered pair of positive integers `(a, b)` with `a · b = N` arises once this way. The same pairs written as `(J, c)` are the affine structures: `J` equal transitions of `c` columns, with `J · c = N`. So the number of divisors, the number of factor pairs, and the number of affine structures are the same number, `τ(N)`.

PROJECT-01's equal partitions of the chain `[N]` are also one per divisor: the block length `d` gives the cut set `{d, 2d, …}` inside `{1, …, N − 1}`. That is a fourth reading of the same count, not a second formula.

## 2. Prime, composite, and the unit

The factorization `N = ∏ p_i^{a_i}`, with distinct primes and each `a_i ≥ 1`, is unique. The empty product is `N = 1`.

`N = 1` has one positive divisor. It is the unit: neither prime nor composite. Its one factor pair is `(1, 1)`.

For `N ≥ 2` the following are equivalent:

1. `N` is prime.
2. `τ(N) = 2`.
3. The only positive divisors are `1` and `N`.
4. The only affine structures are `(1, N)` and `(N, 1)`.

If `N` is prime, no other positive divisor exists. If `N ≥ 2` is not prime, some divisor `d` satisfies `1 < d < N`, so there are at least three divisors: `1`, `d`, and `N`. Thus `τ(N) = 2` says that `N` is prime, and the factorization is then the single power `N^1`.

## 3. Coprime pairs are the subsets of the prime factors

A coprime pair is a factor pair `(a, b)` with `gcd(a, b) = 1`. Let the distinct primes of `N` be `p_1, …, p_r`, so `r = ω(N)`.

From a subset `S` of those primes, put into `a` every prime power `p_i^{a_i}` whose prime lies in `S`, and put the remaining prime powers into `b`. Then `a · b = N` and no prime divides both, so `gcd(a, b) = 1`.

Conversely, if `gcd(a, b) = 1` and `a · b = N`, each prime power lies wholly in `a` or wholly in `b`. The primes that lie in `a` are a subset, and that subset recovers `a`.

The two maps invert each other. There are `2^r` subsets, including the empty subset, which gives `(1, N)`. Therefore the number of coprime pairs is `B(N) = 2^ω(N)`. For `N = 1` there is one subset of an empty set, and the only pair is `(1, 1)`, so `B(1) = 1`.

## 4. B is at most A, with equality exactly for squarefree N

Every coprime pair is a factor pair, so `B(N) ≤ A(N)`.

Write `A(N) = ∏ (a_i + 1)` and `B(N) = ∏ 2`, with the empty products equal to `1` when `N = 1`. Each factor satisfies `2 ≤ a_i + 1`, and equality holds exactly when `a_i = 1`. The products are equal exactly when every exponent is `1`, or there are no primes. That is the definition of squarefree, and it includes `N = 1`.

The same statement from the pairs: if a prime square `p^2` divides `N`, the factor pair `(p, N/p)` has `gcd` at least `p`, so the coprime pairs are a proper subset. If `N` is squarefree, a prime shared by `a` and `b` would divide `N` twice, which it does not, so every factor pair is coprime.

## 5. The square-factor bijection

Take a factor pair `(a, b)` and set `d = gcd(a, b)`, `u = a/d`, and `v = b/d`. Then `gcd(u, v) = 1` and `N = d^2 · u · v`, so `d^2` divides `N`.

In the other direction, take `d ≥ 1` with `d^2` dividing `N`, and take a coprime pair `(u, v)` of `N/d^2`. The pair `(d · u, d · v)` multiplies to `N`, and its gcd is `d`. Removing that gcd returns `(u, v)`.

The two maps invert each other, and every factor pair occurs once. Counting the right-hand side by the square divisor `d` gives

`τ(N) = Σ_{d^2 | N} B(N/d^2)`.

The terms with `d ≥ 2` are exactly the excess `A(N) − B(N)`. That excess is `0` exactly when the only square divisor is `1`, which is the squarefree case already proved.

The same identity on a prime power can be counted without the bijection. For `N = p^a` the left side is `a + 1`. The square divisors are `p^k` for `0 ≤ 2k ≤ a`. A term with `a − 2k ≥ 1` contributes `B = 2`. The term with `a = 2k`, which occurs only for even `a`, contributes `B(1) = 1`. An odd `a` therefore contributes `(a + 1)/2` twos. An even `a` contributes `a/2` twos and a one. Both totals are `a + 1`.

Both sides multiply over coprime arguments: the divisor function does, and a square divisor of a product of coprime arguments splits uniquely into square divisors of the arguments. The prime-power case therefore implies the general case as well. The bijection does not need that reduction. The core uses the bijection, and it checks the resulting count against `τ(N)`.

## 6. Affine polygons and the census

PROJECT-05 proves that a polygon is affine exactly when every part of its composition is equal. An equal composition of `N` is `(c, c, …, c)` with `J` parts and `J · c = N`. There is one such composition for each positive divisor `J`. So the number of affine polygon compositions is `τ(N)`.

`verify_affine_census` asks PROJECT-05 to classify every composition of one supplied `N` and compares that affine count with `τ(N)`. For that integer the comparison is exhaustive. The census bound in the tests is `1 ≤ N ≤ 12`. The argument in this section does not stop at `12`.

## 7. A prime total does not make every ending affine

If `N = p` is prime and `1 < J < p`, then `J` does not divide `p`. There is no affine structure with that `J`. Only `(1, p)` and `(p, 1)` are affine, while the compositions of `p` number `2^{p − 1}`. For `p > 2` that is larger than `2`.

The composition `(3, 2)` of `5` has unequal parts, so its polygon is not affine. PROJECT-05 classifies it as convex. A prime column count does not force a linear ending.

## 8. The pair implication

If `gcd(m, n) = 1` and `m · n = ℓ`, then `(m, n)` is a coprime pair of `ℓ` by the definition in section 3. The core reports that only when the supplied integers include exactly one cycle-count whose value is `ℓ`. Two such cycle-counts are not a reason to choose one of them.

The product by itself does not give the implication. `(2, 6)` multiplies to `12` and `gcd(2, 6) = 2`, so `(2, 6)` is not a coprime pair of `12`.

## 9. The terminal count and the cycle length stay apart

`N_1` and `ℓ` are two arguments of the same functions. Nothing above sets them equal. The master example uses `N_1 = 6` and `ℓ = 12`. The identities at `6` and the identities at `12` are both exact, and they are not identities relating those two roles.

## 10. Reference identities that this core does not establish

For real `s > 1`, the sum of `N^{−s}` over squarefree `N` equals `ζ(s) / ζ(2s)`. The natural density of the squarefree integers is `1/ζ(2) = 6/π^2`. These are statements about infinite sums and a density. A count of how many integers from `1` to `100` are squarefree is a finite integer. It is not that sum and not that density.

No zero of the zeta function is located here. The core has no zeta evaluation, and a passing finite check is not a statement about the Riemann hypothesis.
