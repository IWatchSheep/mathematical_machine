# PROJECT-03 interface — stage 1, mathematical core

Version 0.1.0, not yet accepted. This is the Python core only. There is no production container, command-line tool, or executable.

## Operation

`merge(lattice_a, lattice_b, cycle_start=None) -> Merge`

Both arguments are PROJECT-02 `Lattice` values: `offset + width·Z`, with `width > 0` and `0 ≤ offset < width`.

README §F.3 also allows the operation to start from two `Fitted` results. A `Fitted` value holds its lattice in `.lattice`, and an `Unconstrained` result has none. Choosing two fitted results of one mode, and passing their lattices here, is the Stage 2 input adapter (README §G.5.3). This core does not read a `Fitted` value. Passing one raises `TypeError`.

| Result | Meaning |
|---|---|
| `m1` | Coarsest lattice containing both. `w₁ = gcd(width_a, width_b, offset_a − offset_b)`, offset `offset_a mod w₁`. |
| `period.length` | `lcm(width_a, width_b)`. Always defined. Not a claim that a line is shared. |
| `m2` | `CommonCycle(base, period, ℓ)` when the lattices meet, otherwise `NoCommonCycle`. |
| `row_units` | The positive integers `width_a / w₁` and `width_b / w₁`. |
| `identities` | `width-product` always. `m1-product`, `coprime-units`, and `cycle-units` only when M2 exists. |
| `union` | One cycle as a PROJECT-01 `SegmentedChain`, or absent when there is no cycle or the supplied start is not on both lattices. |
| `cycle_check` | Present only when `cycle_start` was supplied. |

`rational_lcm(left, right)` is `|left · right| / gcd`, and that gcd is PROJECT-02's exported `rational_gcd`.

`shared_lines(cycle, start, end)` lists the shared lines inside a closed interval. It is a reading of M2, not a second merger. The interval is validated first: a float raises `UnsupportedInput`, and an end before the start raises `ValueError`, including when the cycle is `NoCommonCycle`. A validated interval over `NoCommonCycle` returns no lines.

## What this stage does not do

It does not read JSON, choose Row 1's coverage, classify a terminal shape, or call the sorter. A float raises PROJECT-02's `UnsupportedInput`. Two lattices are enough; an empty boundary set is PROJECT-02's `Unconstrained` and is not a merger input.
