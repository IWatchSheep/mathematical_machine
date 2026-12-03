# PROJECT-08 interface

Stage 2 container `project08.io`, version 0.2.0. **Artifact version:** 1.0.0,
accepted and published (completion record §8 and §9), commit
`d48ddb3e790cca64badd071fc7af748dc8aae522`.

**Current status:** published in commit
`d48ddb3e790cca64badd071fc7af748dc8aae522`. Local `main` and `origin/main` are
both that commit. The executable was not rebuilt. The trusted index bytes are
unchanged. PROJECT-09 has not been started.

## outcome

```text
outcome(journey_result, valence=None, reference_c=None, composition=None, curve_id="terminal")
```

`journey_result` is a PROJECT-07 `JourneyResult`. The valence is `success` or
`disappointment` when it is supplied. `reference_c` is `c*`. `composition` is
the terminal composition. `curve_id` is the identity recorded for a later
SourceRef check.

| Journey status | Evaluation | Outcome | Shape | Training match |
| --- | --- | --- | --- | --- |
| `not-first-arrival` | `not-evaluated` | absent | absent | absent |
| `not-arrived` | `evaluated` | `incomplete` | absent | absent |
| main journey, no episode | `evaluated` | the supplied valence | absent | absent |
| main journey, episode produced | `evaluated` | the supplied valence | polygon class | present only when `c*` is supplied |

The shape is `trajectory(composition, n1=episode.n1).shape(POLYGON)`. It is
not the staircase class. The training match is true when every part equals
`c*`. A match implies an affine polygon. An affine polygon matches `c*` when
`n1 = J × c*`, and not in general. `PROOFS.md` gives that argument.

The curve is accepted only when its PROJECT-05 knots are the episode's
terminal knot columns. The result's `curve_id` and `composition` are that
curve. A different curve is `P08.E1`.

## catalogue

```text
catalogue(items, complements, implications)
```

Each item is a `CatalogueItem`. The shared result is the intersection of the
items' attribute sets, in the order the names first appear.

Each `Complement` is a pair. Every item must carry exactly one name from each
pair.

Each `ImplicationRequest` has a premise list and a conclusion list. The item
satisfies a list when it carries every name in the list. The result is valid
when every item that satisfies the premise satisfies the conclusion. It is
vacuous when no item satisfies the premise. A vacuous implication is valid
and has no counterexample. An invalid implication names the first supplied
item that satisfies the premise and misses the conclusion.

## P08.E1

`InputError` names `P08.E1` for:

- a valence on a journey that is not a main journey
- a main journey with no supplied valence
- `c*`, or a composition, when the journey has no terminal curve
- a completed episode with no composition
- a composition that is not the episode's terminal
- a catalogue item that carries both names of a complement pair, or neither
- a non-positive integer, or a boolean, used as `c*` or as a part

## Commands

```text
python -m project08_outcomes_logic.cli outcome --input <file> --output <file>
python -m project08_outcomes_logic.cli catalogue --input <file> --output <file>
```

The container is `project08.io` 0.2.0. `episode`, `curve` and `shape` are
present exactly when the journey's `episode_status` is `produced`. The
valuation is always present. Its `episode_ref` is the episode when an episode
is present.

A produced episode is accepted only when the curve and the episode share one
`terminal_curve` source: one source document and the exact Curve key. Identical
copies of that relationship are kept once. A second distinct identity is
`P08.E1`. The shape's `terminal_shape` source uses that same document and the
exact polygon key `(curve_id, representation)`. An unrelated key field is
`P08.E1`. The supplied polygon class is the class of that curve. Equal parts
and equal knot columns do not establish that identity. A disagreement is
`P08.E1`, reported in the error document and the problems CSV. The command
does not write a replacement shape, curve, or valence.

`shape` and `training_match` are omitted unless an episode was produced and,
for the match, `c*` was supplied. The command does not fill them in.

A SourceRef is copied onto the result row derived from its request row. The
source document, table, key and role stay as they were. The same relationship
is kept once. A conflicting origin or source run is refused.

These sorter rejections are named `P08.E1` and keep the sorter's sentence: a
shape whose curve is absent, an episode whose journey is absent, and a
repeated catalogue item, complement, or implication. The frozen sorter is not
modified. A Boolean or a float keeps the sorter's own sentence.

## Limits

The command does not open an upstream document. It checks the SourceRef
identity carried in this request.

## Executable

The onedir executable is `project08_v1.0.0`. Its commands are `outcome` and
`catalogue`. Interface version 0.2.0. Artifact version 1.0.0. It was built
once from commit `76d587a01340ebbf205c79be576cc0bb1e4f78af` and copied to
`dist/project08/v1.0.0/` without a rebuild. The expanded records index is
designated trusted. The seven-record candidate index is preserved separately.
Native acceptance of the restored external backup included the three corrected
source-identity refusals. No permanent backup was overwritten. The local
commits are not pushed. PROJECT-09 has not been started.

## 8. Technical acceptance, publication pending

Completion record §8 records full technical approval of version 1.0.0.
Section 9 records publication in commit
`d48ddb3e790cca64badd071fc7af748dc8aae522`. The trusted index bytes and the
indexed limitations were not changed. Earlier sentences record the checkpoints
at which publication was still pending. PROJECT-09 has not been started.
