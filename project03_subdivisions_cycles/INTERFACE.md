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

## Stage 2

`adapter.lattices_from_fitted(fitted_a, fitted_b)` returns the two lattices when both values are `Fitted` and their modes are equal. A different mode, or an `Unconstrained` result, is refused. The core function is unchanged and still does not accept a `Fitted` value.

The command `merge` reads a `MergeRequest` and writes a `MergeResult`, as README §G.5.3. The container is approved by the frozen sorter on every run. The calculation is the stage 1 core.

A SourceRef on an input lattice is copied onto the result rows derived from that lattice. The source identity stays the original document. When both lattices cite the same original source and role, a shared result row keeps that one relationship. A disagreement in origin or source run is reported. A malformed request, including two lattice names that are not the two distinct rows, is an error document and a problems CSV.

## Stage 3

The onedir executable is built by loading PROJECT-01's accepted `build_exe.py` and giving it PROJECT-03's names. PROJECT-01's file is not modified. The build environment is the pinned one (`build/env-pyinstaller`, PyInstaller 6.22.3, CPython 3.15.2). A revision build uses that commit's stored blobs.

The interface version stays `0.2.0`. The artifact version of the executable is `1.0.0`. `packaging/exe_entry.py` calls `cli.main` with that artifact version. A source run keeps artifact version `source`.

The executable for this checkpoint was built once, at `build/stage/p03-rev-fb3c0f5/release/project03/v1.0.0/`, and copied without a rebuild to `dist/project03/v1.0.0/`. The expanded records index `97f8f76dea7926e5ae3630fab2e65e78b4da31499a8652c16173c20110c2f8ff` is designated trusted. The seven-record candidate index `90a5eaee7d0ca1f40351498fa0b001251e4dd71807a036f173e196162bdd9a8a` is preserved separately. The backups, the external restoration, and the limits of that checkpoint are in COMPLETION_RECORD.md §10. Section 11 records full technical acceptance. Section 12 records publication in commit `7c20667b8b69d644f817a9ac45f4b2ea555969ed`. The executable was not rebuilt, and PROJECT-04 has not been started.

```
python project03_subdivisions_cycles/packaging/build_exe.py --label <new label> --source <git revision>
```
