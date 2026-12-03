# PROJECT-04 stage 1 — proofs used by the core

The lattice is `Λ(φ, w) = φ + wℤ` with `w > 0` and `0 ≤ φ < w`. Times are rational. The only time-to-integer map is PROJECT-02's `index_of`: `(t − φ) / w` when that quotient is an integer, and off the lattice otherwise. It does not round.

## 1. The index is the unique lattice coordinate

If `t = φ + q w` and `t = φ + r w`, then `(q − r) w = 0`. Since `w > 0`, `q = r`. So an on-lattice time has one integer index, and an off-lattice time has none. A second formula that rounds `q` to a nearby integer would name a different point, `φ + round(q) w`, and is not used.

## 2. Piece and terminal indices are differences

Let `i(t)` be that integer when it exists. For a piece `[a, b]` with both ends on `Λ`,

`i_piece(t) = i(t) − i(a)`, `i_term(t) = i(t) − i(t_s)`.

These are integers because both terms are. They are not absolute indices: adding a constant to every time adds the same constant to every `i(t)`, so the differences stay put while the absolute indices move. Fixtures S-1 and S-2 are that calculation with shifts `+4` and `−3` on `Λ(0, 1/2)`. The absolute indices move by `+8` and `−6`; the piece indices and the terminal count do not.

Negative `i(a)` is allowed. `a = −3` gives `i(a) = −6`. The first column still starts at `a`, because `φ + i(a) w = a`.

## 3. The columns cover the piece exactly

`column_count = i(b) − i(a)`. Because `b > a` and both lie on `Λ`, this difference is a positive integer, and `(b − a) / w` equals it. Column `k` in `0 … column_count − 1` has absolute index `i(a) + k` and time interval

`[φ + (i(a) + k) w, φ + (i(a) + k + 1) w]`.

These intervals meet, the first starts at `a`, and the last ends at `b`. Their number is the coverage of the piece. It is not a count of sounds.

## 4. Required boundaries

Under G-fit the required set is the set of group-span endpoints. Under S-fit it is the set of sound endpoints. PROJECT-02's boundary operation supplies those sets. A point of the required set lies on `Λ` exactly when the row really was fitted to a lattice that `Λ` refines. If it does not, the input contradicts the lattice it names, and the core reports that error instead of inventing an index.

Group-span endpoints are sound endpoints, so a successful S-fit check puts them on `Λ` as well. The core still reads their indices through `index_of`, and it copies the original span times.

G-fit and S-fit are two calls. One result carries one mode.

## 5. An optional boundary keeps its coordinate

Under G-fit a sound endpoint is not required. If `i(t)` exists it is reported with `t`. If it does not, the result is non-aligned and still carries that same `t`. No nearby lattice point is substituted. In variant M′ the time `5/4` on `Λ(0, 1/2)` gives `(5/4) / (1/2) = 5/2`, which is not an integer, so the sound stays `5/4`. The same point is a required sound boundary under S-fit, and then the input is an error rather than a non-aligned record.

## 6. The six terminal statuses

Write `t*` for the finish, `t_s` for the terminal start, and `t_b` for the terminal end. The core applies the first matching line and does not apply a later one:

1. No `t_b` was supplied: `absent`. A supplied `t_s` is not consulted.
2. `t_s ≠ t*`: `not-at-finish`. This is reported even when `t_s` or `t_b` also misses the lattice. `21/2` on `Λ(0, 1/2)` is the integer index 21, and it is still not the finish 10.
3. `t_s` or `t_b` misses `Λ`: `off-grid`. This is reported even when `t_b` is also past the piece. `53/4` gives `(53/4 − 10) / (1/2) = 13/2`, not an integer, and `53/4 > 13`.
4. `t_b ≤ t_s`: `invalid-span`. Both ends are on `Λ` by the previous line, so both indices exist. Their difference is not positive. This is reported even when those times lie outside the piece: a finish at 14 and a terminal `[14, 14]` is an invalid span, not an outside piece.
5. `t_s < a` or `t_b > b`: `outside-piece`. The difference of the indices may be a positive integer. It is not returned as `N₁`, because the terminal is not a span of this piece.
6. Otherwise `valid`.

The finish itself must lie on `Λ`. When it is omitted, it is the end of the last group of the single phase-B row. Zero or two phase-B rows leave that default undefined, which is an input error. An explicit finish does not need that default.

## 7. The valid count

In the valid case both ends lie on `Λ`, `t_s = t*`, and `a ≤ t_s < t_b ≤ b`. Therefore

`N₁ = i(t_b) − i(t_s) = (t_b − t_s) / w`,

a positive integer. For fixture M, `t* = 10`, `t_b = 13`, and `w = 1/2`, so `N₁ = 6`. The absolute indices are 20 and 26. After the shifts of section 2 those absolute indices move and `N₁` stays 6.

A refinement replaces `w` by a divisor of `w` that still contains the required boundaries. The same times then have a larger count. Width `1/4` gives `N₁ = 12` on `[10, 13]`. That is a different lattice, not a rounding of the original count.

## 8. Coverage is not occupancy

The 26 columns of fixture M include the six columns of `[10, 13]`. No sound of rows 2 or 3 meets those columns. The column count is the size of the piece on `Λ`. It does not say that a sound occupies every column.

## 9. What is not a Row 1 lattice

M2 is a common cycle of the two row lattices, not a placement of M1 over the piece. The union of their boundaries is a chain of unequal blocks. Neither value is a `Lattice`, and the core refuses both. The lattice through the M2 base with the M2 period, `Λ(4, 6)`, does not contain the time 0, so the required boundaries of fixture M fail. Choosing M1, or a refinement of M1, is the caller's input. Checking that choice against a merger result is stage 2.
