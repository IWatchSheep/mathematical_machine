# PROJECT-04 — Interface: Row 1 and boundary preservation

**Interface version:** 0.2.0. **Artifact version:** 1.0.0, technically accepted; publication pending (completion record §9).

**Stage 1 status, as reviewed:** implemented, then accepted and committed locally. That record is unchanged below.

**Current status:** ChatGPT granted full technical approval, archive `0f8d3388009857956679fd3f8f7b8db1f443c427f9c8c46e72b8b7f7e6d75f81`. Publication is pending. The local commits are not pushed. `origin/main` is still `3212e1156e0534279210b105c6c0c4b949525624`. The executable was not rebuilt. PROJECT-05 has not been started.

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

## 6. Stage 2 command

```text
python -m project04_row1_boundaries.cli row1 --input <file> --output <file>
```

The container is approved at every start. The frozen sorter checks the request and the result. `core.row1` does the calculation. `core.py` is still SHA-256 `05738407ab86570d3d279baaa6e1c2b6ab37b46f5c0a9e576183b2d272180392`, from commit `1999262228f8e5b5d1d67933774df838a7b4763e`.

The command fits both rows in the one requested mode. Mode `given` is not a value of that mode. The supplied lattice must be that mode's M1, or Λ(φ, w/n) for a positive integer n. A wider lattice, or a finer lattice with a different offset, is `P04.E1` and is not passed to the core. Copied group spans must equal the spans of the sounds.

A source reference keeps its original document, table, and key. The same relationship is recorded once. A disagreement of origin or source run is reported. An input row with no source reference adds none.

`P04.E1`, a provenance conflict, a refused document, and unsupported input each exit 2 and write an error document and a problems CSV. A float or a bool in a time field is an input error on that path.

## 7. Stage 3 executable

```text
python project04_row1_boundaries/packaging/build_exe.py --label <label> --source <commit>
```

This loads PROJECT-01's accepted build tool unchanged and gives it PROJECT-04's names. The backup tool is loaded the same way. The executable is onedir. Its interface is 0.2.0 and its artifact version is 1.0.0. The build reads the selected commit's stored blobs. It does not write `dist/`. Permanent backups are not made by this stage. A records index produced from the staged release is proposed until review and is not trusted.

The first staged candidate is label `p04-rev-52acc2f`, built from commit `52acc2f6f1c589eedd648eac1570104044a9ba1c`. Its executable SHA-256 is `dd82653ef54efc746e4348ad213141c658bd7d4ebe21b6eaeb5a28ec21356b9a` and its manifest SHA-256 is `8ba70042a5af29a33b00ad13ceac350f3f3b47197cbc2dea569561af80f75891`. Those sentences are review notes. They are not in the commit the executable was built from.

The published README still says PROJECT-04 has not been started.

## 8. Trusted release

The expanded records index `045c2e097a2e8725788cf3c73b3904e1a888fcdee66a3096e7158a593e64f16d` is designated trusted configuration. Its bytes were not changed. The seven-record candidate index `a25da3663581da9a265574c76e98b8baafa07885f71ec2cb16c9930d7b96f894` is preserved separately. The same executable is at `dist/project04/v1.0.0/`. It was not rebuilt. Permanent local and external backups were made with the accepted backup tool and were verified. Completion record §9 records full technical acceptance. Publication is pending. Earlier sections record the checkpoints at which the README still said this project had not been started. PROJECT-05 has not been started.
