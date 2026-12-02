# PROJECT-03 stage 1 — proofs used by the core

The proofs below are the ones the implementation relies on. They are for rational widths and offsets. Incommensurable real widths are outside this core, as README §F.2.2 already limits the machine to `int` and `Fraction`.

## 1. M1 is the coarsest lattice containing both

A lattice `Λ(φ, g)` is contained in `Λ(ψ, w)` exactly when `w` divides `g` and `φ ≡ ψ (mod w)`.

So one `w` serves both input lattices exactly when `w` divides `width_a`, `width_b`, and `offset_a − offset_b`. For rationals those three values generate a cyclic subgroup `w₁ℤ`, and `w₁` is their positive gcd. Every common subdivision divides `w₁`, so `w₁` is the coarsest.

The canonical offset `offset_a mod w₁` works for the second lattice because `w₁` divides the offset difference, so the two offsets are the same modulo `w₁`.

## 2. M2 exists exactly when the widths' gcd divides the offset difference

The two lattices meet when `offset_a − offset_b` is an integer combination of the two widths. The set of those combinations is `gcd(width_a, width_b)·ℤ`. Dividing by that gcd therefore lands on an integer precisely when a shared line exists.

This is not the same test as M1. M1 can use a finer width so that both lattices still sit inside it even though they never touch. N-1 is that case: `w₁ = 1/4`, while `gcd(2, 3/2) = 1/2` does not divide `−5/4`.

## 3. The two product identities

For positive rationals, `gcd(a, b) · lcm(a, b) = a·b` by the definition `lcm = a·b / gcd`. That identity does not mention offsets, so it is reported for every pair.

`w₁ · lcm(width_a, width_b) = width_a · width_b` needs `w₁ = gcd(width_a, width_b)`. Section 2 says that equality holds exactly when M2 exists. When M2 is absent, `w₁` is a proper divisor of the width gcd, and this second product is not claimed. N-1 gives `1/4 · 6 = 3/2`, while `2 · 3/2 = 3`.

## 4. Coprime row units, and the cycle length

Write `d = gcd(width_a, width_b)`. When M2 exists, `w₁ = d`, so the row units `width_a/d` and `width_b/d` are coprime integers. Then

`ℓ = lcm / w₁ = (width_a · width_b / d) / d = (width_a/d) · (width_b/d)`.

When M2 is absent the units need not be coprime. N-1 gives 8 and 6.

## 5. The boundary union is not M1

On a cycle of `ℓ` row-units, the equal partitions of block lengths `m'` and `n'` have cut sets `{m', 2m', …}` and `{n', 2n', …}`. Their union is PROJECT-01's join over all partitions. For 4 and 3 on a chain of 12 the cuts are `{3, 4, 6, 8, 9}` and the blocks are `(3, 1, 2, 2, 1, 3)`.

M1, by contrast, is the join inside the equal partitions only: one block length, `gcd(m', n')`. Those are different ordered sets. The union is reported so the distinction stays visible. It is not a candidate for Row 1.

For positive integers `m, n` and chain length `lcm(m, n)`, that union is a single repeated block length exactly when one of `m, n` divides the other. If they are coprime, this happens exactly when the smaller one is 1. The tests check both statements for every pair through 30.

## 6. Where the shared line sits

When M2 exists, reduce by `d = gcd(width_a, width_b)`. The equation `width_a·t ≡ offset_b − offset_a (mod width_b)` becomes an equation of coprime integer coefficients modulo `width_b/d`. It has one solution class. Adding `width_a` moves by one step, and `lcm(width_a, width_b)` is the period, so exactly one shared line lies in `[0, lcm)`.
