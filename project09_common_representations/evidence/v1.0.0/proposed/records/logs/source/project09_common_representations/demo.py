"""The master readings for fixture M, its integer twin, and n = 6.

The counts passed to `correspond` are computed here by PROJECT-01, PROJECT-05
and PROJECT-06. `correspond` then stores those counts. It does not ask those
modules for a replacement when two counts disagree.
"""

from project01_ordered_units import count_equal_partitions, count_partitions
from project05_trajectories import ShapeClass, census
from project06_divisibility.core import counting

from project09_common_representations import (
    FixtureReading,
    SuppliedChain,
    UpstreamCounts,
    correspond,
    losses,
    project,
)


def _chain(composition):
    from project01_ordered_units import composition_to_cuts
    n, cuts = composition_to_cuts(composition)
    return SuppliedChain(n, cuts)


def _full(values):
    return tuple(values.items())


MASTER_FULL = _full({
    "w1": "1/2",
    "durations": "row2 groups of 2; row3 groups of 3/2",
    "sound attributes": "fixture M sounds",
    "heights": "polygon affine under H2",
    "offsets": "phi2 0; phi3 1",
    "fit mode": "G",
    "states": ("A", "A1", "M", "B1", "B2", "B3", "B"),
    "graph": (("A", "A1"), ("A1", "M"), ("M", "B1"), ("B1", "B2"), ("B2", "B3"), ("B3", "B"), ("B", "B3")),
    "goal": ("B",),
    "valence": "success",
})

TWIN_FULL = _full({
    "w1": "1",
    "durations": "row2 groups of 4; row3 groups of 3",
    "sound attributes": "integer twin sounds",
    "heights": "integer columns",
    "offsets": "0",
    "fit mode": "S",
    "states": ("P", "Q"),
    "graph": (("P", "Q"),),
    "goal": ("Q",),
    "valence": "disappointment",
})


def episode(fixture_id, composition, phase_steps, full, union=(3, 1, 2, 2, 1, 3), episode_id="episode"):
    """One fixture whose arithmetic parts are the skeleton composition."""
    n2, n3, n1 = composition
    return FixtureReading(
        fixture_id, _chain(composition), n2, n3, n1, phase_steps,
        None if union is None else _chain(union), full, episode_id,
        "" if union is None else "union",
    )


def master_fixtures():
    """Fixture M and the integer twin of M-H3. Both skeletons are (8, 12, 6)."""
    skeleton = (8, 12, 6)
    phases = (2, 4)
    return (
        episode("M", skeleton, phases, MASTER_FULL, episode_id="M"),
        episode("twin", skeleton, phases, TWIN_FULL, episode_id="twin"),
    )


def valence_pair():
    """E1 and E3: the same terminal composition and two supplied valences."""
    shared = _full({
        "w1": "1/2",
        "durations": "terminal",
        "sound attributes": "none",
        "heights": "affine",
        "offsets": "0",
        "fit mode": "G",
        "states": ("A", "B"),
        "graph": (("A", "B"),),
        "goal": ("B",),
        "valence": "success",
    })
    other = tuple((name, "disappointment" if name == "valence" else value) for name, value in shared)
    return (
        episode("E1", (2, 2, 2), (1, 1), shared, union=None, episode_id="E1"),
        episode("E3", (2, 2, 2), (1, 1), other, union=None, episode_id="E3"),
    )


def counts_for(n):
    """Upstream counts for one n, read from PROJECT-01, PROJECT-05 and PROJECT-06."""
    report = counting(n)
    affine = next(row.count for row in census(n) if row.classification is ShapeClass.AFFINE)
    return UpstreamCounts(
        count_partitions(n),
        count_equal_partitions(n),
        affine,
        report.tau,
        report.omega,
        len(report.coprime_pairs),
        len(report.factor_pairs),
        len(report.square_factors),
    )


def main():
    result = project(master_fixtures())
    print("PROJECT-09 demonstration: fixture M\n")
    for item in result.projections:
        if item.fixture_id != "M":
            continue
        print(
            f"  {item.reading}: ({item.n}, {set(item.cuts)}) = {item.composition}"
            f" unit {item.unit} from {item.source_table}.{item.source_role}"
        )
    print("\nDifferences of M:")
    for item in result.differences:
        if item.fixture_id != "M":
            continue
        relation = "same composition" if item.same_composition else "different composition"
        print(
            f"  {item.left_reading} [{item.left_unit}] vs {item.right_reading} [{item.right_unit}]: "
            f"{relation}, n {item.left_n} and {item.right_n}"
        )
    print("\nCorrespondences for n = 6:")
    for item in correspond(6, counts_for(6)):
        mark = "holds" if item.holds else "does not hold"
        print(f"  {item.name}: {item.left_count} and {item.right_count}, {mark}")
    print("\nLosses, M against the integer twin:")
    for item in losses(*master_fixtures()):
        if item.status == "forgotten" or item.property in ("n", "block order", "block lengths", "equality", "cuts"):
            print(f"  {item.property}: {item.status}")


if __name__ == "__main__":
    main()
