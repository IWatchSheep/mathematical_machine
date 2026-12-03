"""PROJECT-09 stage 1: common mathematical representations.

Three operations, and no container. `project` keeps the four readings distinct.
`correspond` compares supplied upstream counts and leaves a disagreement as it
was supplied. `losses` classifies information by the definition in §G.5.9.

The episode skeleton, the two phase step counts, the boundary-union chain, and
every count are upstream objects. This module translates a chain between cuts
and composition with PROJECT-01, and it enumerates cut sets for the
cuts-compositions correspondence. It does not rebuild an episode from sounds,
and it does not replace a supplied count with a recomputed one.
"""

from dataclasses import dataclass

from project01_ordered_units import (
    SegmentedChain,
    all_cut_sets,
    composition_to_cuts,
    cuts_to_composition,
    is_equal_partition,
    validate_composition,
    validate_n,
)


class InputError(ValueError):
    """The supplied request cannot be read. The message names P09.E1."""


READINGS = ("row1-columns", "arithmetic", "story-steps", "boundary-union")
UNITS = {
    "row1-columns": "cols1",
    "arithmetic": "unit(n)",
    "story-steps": "step",
    "boundary-union": "cols1",
}
CORRESPONDENCES = (
    "cuts-compositions",
    "equal-divisors",
    "affine-divisors",
    "coprime-subsets",
    "factor-square",
)
PROPERTIES = (
    "n",
    "block order",
    "block lengths",
    "equality",
    "cuts",
    "w1",
    "durations",
    "sound attributes",
    "heights",
    "offsets",
    "fit mode",
    "states",
    "graph",
    "goal",
    "valence",
)
STRUCTURAL = PROPERTIES[:5]
CARRIED = PROPERTIES[5:]


@dataclass(frozen=True)
class SuppliedChain:
    """A chain an upstream component already computed. n and cuts are that chain."""

    n: int
    cuts: tuple


@dataclass(frozen=True)
class FixtureReading:
    """P09.T.FixtureReading. The rows are cited. They are not recomputed."""

    fixture_id: str
    skeleton: SuppliedChain
    n2: int
    n3: int
    n1: int
    phase_steps: tuple
    union: SuppliedChain = None
    full: tuple = ()
    episode_id: str = ""
    union_id: str = ""


@dataclass(frozen=True)
class UpstreamCounts:
    """Counts copied from upstream rows. A missing row is None."""

    partitions: int = None
    equal_partitions: int = None
    affine: int = None
    tau: int = None
    omega: int = None
    coprime_pairs: int = None
    factor_pairs: int = None
    square_factors: int = None


@dataclass(frozen=True)
class Projection:
    """P09.T.Projection. The reading name and the unit stay with the chain."""

    fixture_id: str
    reading: str
    n: int
    cuts: tuple
    composition: tuple
    unit: str
    source_table: str
    source_role: str
    source_id: str


@dataclass(frozen=True)
class ReadingDifference:
    """Two readings of one fixture. A difference is reported and neither chain is rewritten."""

    fixture_id: str
    left_reading: str
    right_reading: str
    same_n: bool
    same_composition: bool
    left_n: int
    right_n: int
    left_composition: tuple
    right_composition: tuple
    left_unit: str
    right_unit: str


@dataclass(frozen=True)
class Witness:
    """P09.T.Witness. same_skeleton does not decide the full properties."""

    witness_id: str
    fixture_a: str
    fixture_b: str
    same_skeleton: bool
    differs_in: tuple


@dataclass(frozen=True)
class ProjectResult:
    projections: tuple
    differences: tuple
    witnesses: tuple


@dataclass(frozen=True)
class Correspondence:
    """P09.T.Correspondence. holds is the comparison. The counts are the supplied counts."""

    name: str
    n: int
    left_count: int
    right_count: int
    method: str
    holds: bool
    left_source: str
    right_source: str


@dataclass(frozen=True)
class Loss:
    """P09.T.Loss. forgotten exactly when the full values differ and the projections are equal."""

    fixture_pair: str
    property: str
    status: str
    full_a: object
    full_b: object
    projections_equal: bool


def project(fixtures):
    """OP.PROJECT. Every supplied fixture, in the order given."""
    prepared = _prepare_all(fixtures)
    projections, differences = [], []
    for item in prepared:
        projections.extend(item["projections"])
        differences.extend(item["differences"])
    witnesses = []
    number = 1
    for index, left in enumerate(prepared):
        for right in prepared[index + 1:]:
            witnesses.append(_witness(number, left, right))
            number += 1
    return ProjectResult(tuple(projections), tuple(differences), tuple(witnesses))


def reading(fixture, name):
    """One named reading. An unknown name is P09.E1. An absent union returns None."""
    if name not in READINGS:
        raise InputError(f"P09.E1: a reading with an unknown reading type: {name}")
    result = project((fixture,))
    for item in result.projections:
        if item.reading == name:
            return item
    return None


def correspond(n, counts):
    """OP.CORRESPOND. Five comparisons. A supplied count is stored as supplied."""
    if not isinstance(counts, UpstreamCounts):
        raise InputError("P09.E1: a missing upstream row for correspond")
    try:
        n = validate_n(n)
    except (TypeError, ValueError) as exc:
        raise InputError(f"P09.E1: a missing upstream row for correspond: {exc}") from exc
    partitions = _count(counts.partitions, "partitions")
    equal = _count(counts.equal_partitions, "equal_partitions")
    affine = _count(counts.affine, "affine")
    tau = _count(counts.tau, "tau")
    omega = _count(counts.omega, "omega")
    coprime = _count(counts.coprime_pairs, "coprime_pairs")
    factors = _count(counts.factor_pairs, "factor_pairs")
    squares = _count(counts.square_factors, "square_factors")
    enumerated = _enumerated_cut_sets(n)
    rows = (
        ("cuts-compositions", partitions, enumerated,
         "P01 Count.partitions", "P09 enumeration of the cut sets of [n]"),
        ("equal-divisors", equal, tau,
         "P01 Count.equal_partitions", "P06 Class.tau"),
        ("affine-divisors", affine, tau,
         "P05 CensusRow.affine", "P06 Class.tau"),
        ("coprime-subsets", coprime, 1 << omega,
         "P06 CoprimePair", "2^(P06 Class.omega)"),
        ("factor-square", factors, squares,
         "P06 FactorPair", "P06 SquareFactor"),
    )
    return tuple(
        Correspondence(
            name, n, left, right,
            f"{left_source} compared with {right_source}",
            left == right, left_source, right_source,
        )
        for name, left, right, left_source, right_source in rows
    )


def losses(left, right):
    """OP.LOSSES. One row for every property in the specified list."""
    prepared = {item["fixture"].fixture_id: item for item in _prepare_all((left, right))}
    first, second = prepared[left.fixture_id], prepared[right.fixture_id]
    pair = f"{first['fixture'].fixture_id}|{second['fixture'].fixture_id}"
    projections_equal = first["skeleton"].cuts == second["skeleton"].cuts and first["skeleton"].n == second["skeleton"].n
    rows = []
    for name in PROPERTIES:
        full_a = _property(first, name)
        full_b = _property(second, name)
        forgotten = full_a != full_b and projections_equal
        rows.append(Loss(
            pair, name, "forgotten" if forgotten else "preserved",
            full_a, full_b, projections_equal,
        ))
    return tuple(rows)


def structural_properties(chain):
    """The five properties determined by one chain. Used by the loss rows and the proof."""
    checked = _as_chain(chain, "chain")
    composition = cuts_to_composition(checked.n, checked.cuts)
    return {
        "n": checked.n,
        "block order": composition,
        "block lengths": composition,
        "equality": is_equal_partition(checked.n, checked.cuts),
        "cuts": checked.cuts,
    }


def _prepare_all(fixtures):
    if isinstance(fixtures, FixtureReading):
        raise InputError("P09.E1: fixtures must be a collection of readings")
    try:
        items = tuple(fixtures)
    except TypeError as exc:
        raise InputError("P09.E1: fixtures must be a collection of readings") from exc
    if not items:
        raise InputError("P09.E1: a fixture is required")
    prepared, seen = [], set()
    for fixture in items:
        if not isinstance(fixture, FixtureReading) or not isinstance(fixture.fixture_id, str) or not fixture.fixture_id:
            raise InputError("P09.E1: a fixture needs an id")
        if fixture.fixture_id in seen:
            raise InputError("P09.E1: a fixture id is repeated")
        seen.add(fixture.fixture_id)
        prepared.append(_prepare(fixture))
    return tuple(prepared)


def _prepare(fixture):
    skeleton = _as_chain(fixture.skeleton, "the episode skeleton")
    composition = cuts_to_composition(skeleton.n, skeleton.cuts)
    parts = _parts(fixture.n2, fixture.n3, fixture.n1)
    if sum(parts) != skeleton.n:
        raise InputError("P09.E1: comparing chains of different n as the same fixture")
    if composition != parts:
        raise InputError("P09.E1: the arithmetic composition is not the episode skeleton")
    phases = _phases(fixture.phase_steps)
    story_n, story_cuts = composition_to_cuts(phases)
    union = None
    if fixture.union is not None:
        union = _as_chain(fixture.union, "the boundary-union chain")
    full = _full(fixture.full)
    projections = [
        _projection(fixture, "row1-columns", skeleton, "Episode", "skeleton", fixture.episode_id),
        _projection(fixture, "arithmetic", skeleton, "Episode", "n2+n3+n1", fixture.episode_id),
        _projection(fixture, "story-steps", SegmentedChain(story_n, story_cuts), "Phase", "steps", fixture.episode_id),
    ]
    if union is not None:
        projections.append(_projection(fixture, "boundary-union", union, "Union", "chain", fixture.union_id))
    differences = [
        _difference(fixture.fixture_id, projections[0], projections[2]),
    ]
    if union is not None:
        differences.append(_difference(fixture.fixture_id, projections[0], projections[3]))
    return {
        "fixture": fixture,
        "skeleton": skeleton,
        "story": SegmentedChain(story_n, story_cuts),
        "union": union,
        "full": full,
        "projections": tuple(projections),
        "differences": tuple(differences),
    }


def _projection(fixture, name, chain, table, role, source_id):
    return Projection(
        fixture.fixture_id, name, chain.n, chain.cuts,
        cuts_to_composition(chain.n, chain.cuts), UNITS[name],
        table, role, source_id,
    )


def _difference(fixture_id, left, right):
    return ReadingDifference(
        fixture_id, left.reading, right.reading,
        left.n == right.n, left.composition == right.composition,
        left.n, right.n, left.composition, right.composition, left.unit, right.unit,
    )


def _witness(number, left, right):
    same = left["skeleton"].n == right["skeleton"].n and left["skeleton"].cuts == right["skeleton"].cuts
    names = []
    for name in PROPERTIES:
        if _property_of(left, name) != _property_of(right, name):
            names.append(name)
    return Witness(
        f"W{number}", left["fixture"].fixture_id, right["fixture"].fixture_id,
        same, tuple(names),
    )


def _property(prepared, name):
    return _property_of(prepared, name)


def _property_of(prepared, name):
    if name in STRUCTURAL:
        return structural_properties(prepared["skeleton"])[name]
    if name not in prepared["full"]:
        raise InputError(f"P09.E1: a missing upstream row: {name}")
    return prepared["full"][name]


def _full(items):
    if isinstance(items, dict):
        pairs = tuple(items.items())
    elif isinstance(items, tuple):
        pairs = items
    else:
        raise InputError("P09.E1: full properties must be named values")
    found = {}
    for name, value in pairs:
        if name not in CARRIED:
            raise InputError(f"P09.E1: an unknown full property: {name}")
        if name in found:
            raise InputError(f"P09.E1: the full property {name} is repeated")
        found[name] = value
    return found


def _parts(n2, n3, n1):
    try:
        return validate_composition((n2, n3, n1))
    except (TypeError, ValueError) as exc:
        raise InputError(f"P09.E1: the arithmetic parts are not a composition: {exc}") from exc


def _phases(steps):
    """The step counts of phase A and phase B. Exactly two positive integers."""
    try:
        parts = validate_composition(steps)
    except (TypeError, ValueError) as exc:
        raise InputError(f"P09.E1: the phase steps are not a composition: {exc}") from exc
    if len(parts) != 2:
        raise InputError("P09.E1: story-steps requires the step counts of phase A and phase B")
    return parts


def _as_chain(chain, what):
    if isinstance(chain, SegmentedChain):
        return chain
    if not isinstance(chain, SuppliedChain):
        raise InputError(f"P09.E1: {what} must be a supplied chain")
    try:
        return SegmentedChain(chain.n, chain.cuts)
    except (TypeError, ValueError) as exc:
        raise InputError(f"P09.E1: {what} is not one chain: {exc}") from exc


def _count(value, name):
    if value is None:
        raise InputError("P09.E1: a missing upstream row for correspond")
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise InputError(f"P09.E1: {name} is not a count from an upstream row")
    return value


def _enumerated_cut_sets(n):
    """Every cut set of [n], counted by walking them. The closed form is a check."""
    total = 0
    for _cuts in all_cut_sets(n):
        total += 1
    if total != 1 << (n - 1):
        raise RuntimeError("the cut-set enumeration is not 2^(n-1)")
    return total
