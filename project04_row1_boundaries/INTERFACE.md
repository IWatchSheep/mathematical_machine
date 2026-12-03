# PROJECT-04 — Interface: Row 1 and boundary preservation

**Interface version:** 1.0.0 (candidate). **Stage 1 of 3: the mathematical core only.** Stage 2 would add the production container and the command `row1`. Stage 3 would add the executable. Neither has been started.

**Status:** implemented, not reviewed, not committed.

**Source:** README §C (PROJECT-04), §F.3, §F.4 assumptions A1, A2, and A4, §F.5.2 M-C1 through M-C5, §F.5.3 N-4 and N-5, §G.1.3, §G.5.4, §G.7.3 S-1 and S-2, §G.8.

**Language:** Python 3, `fractions.Fraction`, and the accepted PROJECT-02 and PROJECT-03 functions named below. The core does not reimplement fitting or the merger.

```python
from project04_row1_boundaries import Phase, Piece, PlacedRow, row1
```

## 1. Objects

| Object | Meaning | Python |
|---|---|---|
| placed row | a PROJECT-02 `RowData` plus a supplied phase A or B | `PlacedRow(row, Phase.A)` |
| piece | `[span_start, span_end]`, optional finish, optional terminal start and end | `Piece` |
| Row 1 | one lattice, one fit mode, the columns, alignments, group spans, and terminal | `Row1` |
| column | one piece-local interval of length `w₁` | `Column(piece_index, abs_index, start, end)` |
| alignment | one source boundary, required or not | `Alignment` |
| group span | one source group, with copied times and Row 1 indices | `Row1GroupSpan` (table `P04.T.GroupSpan`) |
| terminal | one of the six statuses | `Terminal` |

`row1(lattice, mode, rows, piece)` takes a `Lattice`. A `Fitted` result, a common cycle, and a boundary union are refused. The lattice is M1 or a refinement of M1 only because the caller supplies that lattice. G and S are separate calls.

## 2. Indices

`Lattice.index_of` is the only conversion from a time to an integer. `piece_index = abs_index − start_abs`. The finish's piece index is `finish_abs − start_abs`, available as `Row1.finish_piece`. A valid terminal's `n1` is `end_abs − start_abs`.

## 3. Alignments

| Mode | Required set | The other set |
|---|---|---|
| G | group-span endpoints | sound endpoints, each `aligned` or `non-aligned`, never rounded |
| S | sound endpoints | group-span endpoints, reported and not required |

A required point off the lattice raises `ValueError` (`P04.E1`). The source coordinate is the point PROJECT-02's `boundaries` returned.

## 4. Terminal precedence

The first matching status is the result:

1. no terminal end → `absent`
2. terminal start ≠ finish → `not-at-finish`
3. either terminal endpoint off the lattice → `off-grid`
4. terminal end ≤ terminal start → `invalid-span`
5. terminal start before the piece, or terminal end after it → `outside-piece`
6. otherwise `valid`, with `n1 > 0`

An omitted finish is the end of the last group of the unique phase-B row. Any other number of phase-B rows is `P04.E1` when the finish was omitted. An omitted terminal start means the finish. A float or a bool is `UnsupportedInput`, including `True`.

## 5. Not in this stage

No command, container, executable, backup, or change to PROJECT-01, PROJECT-02, PROJECT-03, or the frozen infrastructure. The published README still says PROJECT-04 has not been started. This stage does not edit that sentence.
