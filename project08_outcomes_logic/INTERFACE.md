# PROJECT-08 interface

Stage 1 is a Python function for one PROJECT-07 journey and a Python function
for one catalogue. There is no command, no container, and no executable.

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

## Limits

Stage 1 does not copy SourceRef rows, does not open the sorter, and does not
change PROJECT-01 through PROJECT-07. The README still lists PROJECT-08 as
planned. This package is prepared for review and is not committed.
