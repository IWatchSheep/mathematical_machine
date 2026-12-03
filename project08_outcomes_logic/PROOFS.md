# PROJECT-08 proofs

Stage 1 separates two kinds of support. The arguments in this file hold for
every positive-integer composition. The master examples and
`tests/test_core.py` check particular journeys, catalogues, and compositions.
A passing test is not the proof, and the proof does not depend on those
examples.

## 1. Definitions

Let `c = (c_1, ..., c_J)` be a composition of positive integers, with `J ≥ 1`.
Write `n1 = c_1 + ... + c_J`. Let `c*` be a positive integer.

**Training match.** `c` matches `c*` exactly when `c_j = c*` for every `j`.
This is the definition used by `outcome`. It is not inferred from a shape.

**Affine polygon.** PROJECT-05 builds the polygon samples of `c` as follows.
There are `n1 + 1` samples. The first is `0` and the last is `1`. Part `j`
runs from height `(j − 1) / J` to height `j / J`, and the samples inside that
part advance by `1 / (J · c_j)`. PROJECT-05 calls the polygon affine when
every second difference of those samples is zero. An empty difference list,
which occurs only for `n1 = 1`, is affine.

**Duration condition.** The duration binds the match when `n1 = J · c*`.

Journey status and episode existence are PROJECT-07 facts. This file does not
reprove them.

## 2. The polygon is affine exactly when every part is equal

The increment inside part `j` is constant, and it equals `1 / (J · c_j)`.
A second difference is the difference of two successive increments. Every
second difference is therefore zero exactly when every successive increment
is the same number.

Adjacent parts have the same increment exactly when `c_j = c_{j+1}`, because
`J` is fixed and the increment is `1 / (J · c_j)`. By induction on `J`, every
increment is the same exactly when `c_1 = c_2 = ... = c_J`.

If `J = 1`, there is only one part, so the parts are equal. If that part is
`1`, the difference list is empty and the polygon is affine. The stated
equivalence still holds.

Thus the polygon is affine if and only if all parts are equal. This argument
uses the PROJECT-05 sample rule and the definition of a second difference. It
does not inspect a finite list of compositions.

## 3. P08.V2

**Training match implies affine, with no duration hypothesis.** If every
`c_j` equals `c*`, then all parts are equal. By section 2 the polygon is
affine. The same hypothesis also forces `n1 = J · c*`, but the implication
does not need that equality to be supplied in advance.

**Affine does not imply a training match.** Section 2 says only that the
parts are equal to one another. It does not say that the common value is
`c*`. The compositions `(1, 1, 1, 1, 1, 1)` and `(3, 3, 3)` are affine. For
`c* = 2` neither matches. These two compositions are counterexamples to the
unrestricted converse. They are not a proof of the restricted equivalence.

**Under the duration condition, affine and training match agree.** Suppose
`n1 = J · c*` and the polygon is affine. By section 2 there is a positive
integer `c` such that every part equals `c`. Then `n1 = J · c`. Cancel `J`,
which is at least `1`, to get `c = c*`. Every part equals `c*`, which is a
training match.

Combined with the first paragraph: when `n1 = J · c*`, the polygon is affine
if and only if the composition matches `c*`.

If the duration condition fails, the equivalence is not claimed. A constant
composition whose common part is not `c*` is affine and is not a match.
A non-constant composition is neither affine nor, unless every part happens
to be `c*`, a match. Both can occur when `n1` is not `J · c*`. When
`n1 = J · c*` and the parts are not all equal, section 2 says the polygon is
not affine, and the definition says it is not a match, so the two sides
still agree.

## 4. P08.V1

PROJECT-07 classifies a path as `not-arrived` exactly when no state of the
path is in the goal set. `outcome` returns `incomplete` for that status and
for no other status. A supplied valence on that path is refused, so the
incomplete result does not carry a valence.

A main journey is evaluated. Its outcome is the supplied valence. Missing
valence on a main journey is an input error, not an inferred success or
disappointment. A main journey can exist without a produced episode. That
result still carries the supplied valence, and it carries no shape. Episode
existence and the outcome are different facts.

A `not-first-arrival` journey is not evaluated. The reason names that status.
It has no outcome, no shape, and no training match. A supplied valence is
refused.

## 5. P08.V3

An item satisfies a list of attributes when it carries every name in the
list. The empty list is satisfied by every item.

An implication is valid when every item that satisfies the premise also
satisfies the conclusion. It is vacuous when no item satisfies the premise.
A condition that quantifies over an empty collection holds, so a vacuous
implication is valid. A valid implication has no counterexample.

If some item satisfies the premise and lacks one conclusion attribute, that
item is a counterexample and the implication is not valid. `catalogue`
reports the first such item in the order the items were supplied.

These statements are about the supplied catalogue. Validity of
`success ⇒ affine` in fixture C is a statement about E1 through E4. It is
not a statement about every journey.

## 6. P08.V4

A complement pair is two distinct attribute names. For each supplied item,
the item carries exactly one of the two names. Carrying both, or carrying
neither, is an input error. The check does not add the missing name and does
not remove the extra one.

## 7. P08.V5

PROJECT-07 stores, on a produced episode, the knot columns of the composition
it accepted. `outcome` builds the PROJECT-05 curve of the composition it is
given, at the episode's `n1`, and accepts that curve only when its knot
columns are those stored columns. The returned `curve_id` and composition
are that accepted curve.

A later SourceRef check has to name this same `curve_id` and this same
composition. Stage 1 does not copy SourceRef rows. A composition whose knots
differ is an input error. It is not substituted for the episode's terminal.

## 8. What the tests check

`tests/test_core.py` checks the master journey, the four completed
combinations, the incomplete path, the two affine non-matches, fixture C,
one bound duration, complement failures, one foreign curve, and the named
input errors. Each of those is one finite case. Section 3 is the reason the
duration condition is the exact condition for the equivalence.

## 9. What the container checks

The command's SourceRef check is not a proof of section 3. It is a check
that the supplied curve, the supplied polygon, the valuation, and the episode
name one terminal curve. That identity is one source document and the exact
Curve key, whose only field is `curve_id`. A second distinct document or key
is refused. The shape source uses that same document and the exact Shape key
`(curve_id, polygon)`. An additional key field is a different key and is
refused. Identical copies of one relationship remain one relationship. Equal
composition parts, and equal knot columns built from those parts, do not
establish that agreement. A supplied polygon class that is not the class of
that curve is refused.
The result does not contain a class calculated in its place. The finite
command tests check particular documents. They do not replace section 3.
