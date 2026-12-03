"""PROJECT-03 — Common subdivisions and cycles (Stage B; README §C, §F.3, §G.5.3).

Two rational lattices merge in two different ways. M1 is the coarsest uniform lattice
that contains both. M2 is their actual intersection, a repeating shared line, and it
exists only when the offsets are compatible. The boundary union is PROJECT-01's join
of the two equal partitions; it is not the uniform merger and is never offered as Row 1.

Exact arithmetic only. rational_gcd is PROJECT-02's exported function, not a second copy.
The union is PROJECT-01's join. This module does not sort, route, or package.
"""

from dataclasses import dataclass
from fractions import Fraction

from project01_ordered_units import SegmentedChain, equal_partition_cuts, join
from project02_uniform_fitting import Lattice, exact, rational_gcd

__all__ = [
    "Identity",
    "CommonPeriod",
    "CommonCycle",
    "NoCommonCycle",
    "RowUnitCounts",
    "CycleCheck",
    "UnionOnCycle",
    "Merge",
    "NO_COMMON_CYCLE",
    "rational_lcm",
    "merge",
    "shared_lines",
]

NO_COMMON_CYCLE = (
    "the lattices have no common line: (offset_a - offset_b) is not an integer "
    "multiple of gcd(width_a, width_b)"
)


@dataclass(frozen=True)
class Identity:
    """One named identity. holds is absent unless the identity applies (P03.V3–V5)."""

    name: str
    applicable: bool
    holds: bool = None


@dataclass(frozen=True)
class CommonPeriod:
    """lcm(width_a, width_b). A common period of the widths, not a shared line."""

    length: Fraction


@dataclass(frozen=True)
class CommonCycle:
    """The lattices meet at base + period·Z. length_units is ℓ = period / w₁."""

    base: Fraction
    period: Fraction
    length_units: int


@dataclass(frozen=True)
class NoCommonCycle:
    """Well-formed lattices whose intersection is empty. A result, not an error."""

    reason: str = NO_COMMON_CYCLE


@dataclass(frozen=True)
class RowUnitCounts:
    """g_r / w₁, as positive integers. Coprime only when M2 exists."""

    units_a: int
    units_b: int


@dataclass(frozen=True)
class CycleCheck:
    """Whether a supplied time lies on both lattices (P03.V7)."""

    cycle_start: Fraction
    on_a: bool
    on_b: bool
    status: str


@dataclass(frozen=True)
class UnionOnCycle:
    """PROJECT-01 chain of one M2 cycle. uniform is a report, not a requirement."""

    start: Fraction
    chain: SegmentedChain
    uniform: bool


@dataclass(frozen=True)
class Merge:
    """M1, the width period, M2 or its absence, the row units, and the four identities."""

    m1: Lattice
    period: CommonPeriod
    m2: object
    row_units: RowUnitCounts
    identities: tuple
    union: UnionOnCycle = None
    cycle_check: CycleCheck = None


def rational_lcm(left, right):
    """Positive lcm, defined by |left · right| / gcd. The gcd is PROJECT-02's."""

    left, right = exact(left, "width"), exact(right, "width")
    if left <= 0 or right <= 0:
        raise ValueError(f"widths must be > 0, got {left} and {right}")
    return left * right / rational_gcd((left, right))


def _lattices(lattice_a, lattice_b):
    for lattice in (lattice_a, lattice_b):
        if not isinstance(lattice, Lattice):
            raise TypeError(f"expected Lattice, got {type(lattice).__name__}")
    return lattice_a, lattice_b


def _integer(value, what):
    if value.denominator != 1:
        raise ArithmeticError(f"{what} is not an integer: {value}")
    return int(value)


def _shared_base(offset_a, width_a, offset_b, width_b, period):
    """The unique shared line in [0, period). Exists only when M2 exists."""

    step = rational_gcd((width_a, width_b))
    steps_a = _integer(width_a / step, "width_a / gcd")
    steps_b = _integer(width_b / step, "width_b / gcd")
    delta = _integer((offset_b - offset_a) / step, "offset difference / gcd")
    if steps_b == 1:
        count = 0
    else:
        count = (pow(steps_a, -1, steps_b) * delta) % steps_b
    return (offset_a + width_a * count) % period


def shared_lines(cycle, start, end):
    """Shared lines base + k·period lying in the closed interval [start, end].

    The interval is checked before the cycle. An inverted interval or a float is the
    same error whether or not the lattices meet. NoCommonCycle then contributes no lines.
    """

    start, end = exact(start, "start"), exact(end, "end")
    if end < start:
        raise ValueError(f"interval end {end} is before start {start}")
    if isinstance(cycle, NoCommonCycle):
        return ()
    if not isinstance(cycle, CommonCycle):
        raise TypeError(f"expected CommonCycle or NoCommonCycle, got {type(cycle).__name__}")
    first = -(-(start - cycle.base) // cycle.period)  # ceil, exact for Fraction
    last = (end - cycle.base) // cycle.period
    if first > last:
        return ()
    return tuple(cycle.base + cycle.period * k for k in range(int(first), int(last) + 1))


def _union(length, units_a, units_b, start):
    cuts = join(length, equal_partition_cuts(length, units_a), equal_partition_cuts(length, units_b))
    chain = SegmentedChain(length, cuts)
    return UnionOnCycle(start, chain, len(set(chain.composition)) == 1)


def merge(lattice_a, lattice_b, cycle_start=None):
    """OP.M1, OP.PERIOD, OP.M2, and, when a cycle exists and the start is shared, OP.UNION.

    Both arguments are Lattice values. A Fitted result carries a lattice, and reading
    that field is the Stage 2 input adapter (README §F.3, §G.5.3). This function does
    not accept Fitted or Unconstrained.

    cycle_start is optional. A float is UnsupportedInput. A start that is not on both
    lattices does not remove M2; it only withholds the union (P03.V7, P03.N2).
    """

    lattice_a, lattice_b = _lattices(lattice_a, lattice_b)
    if cycle_start is not None:
        cycle_start = exact(cycle_start, "cycle_start")
    width_a, width_b = lattice_a.width, lattice_b.width
    difference = lattice_a.offset - lattice_b.offset
    width = rational_gcd((width_a, width_b, difference))
    m1 = Lattice.through(lattice_a.offset, width)
    units_a = _integer(width_a / width, "width_a / w1")
    units_b = _integer(width_b / width, "width_b / w1")
    scaled_difference = difference / width
    residue_values = (units_a, units_b, scaled_difference)
    if rational_gcd(residue_values) != 1:
        raise ArithmeticError("M1 is not the coarsest common subdivision")
    period = rational_lcm(width_a, width_b)
    width_gcd = rational_gcd((width_a, width_b))
    compatible = ((difference / width_gcd).denominator == 1)
    identities = [
        Identity("width-product", True, width_gcd * period == width_a * width_b),
    ]
    if compatible:
        base = _shared_base(lattice_a.offset, width_a, lattice_b.offset, width_b, period)
        length = _integer(period / width, "lcm / w1")
        m2 = CommonCycle(base, period, length)
        identities.extend((
            Identity("m1-product", True, width * period == width_a * width_b),
            Identity("coprime-units", True, rational_gcd((units_a, units_b)) == 1),
            Identity("cycle-units", True, length == units_a * units_b and length * width == period),
        ))
    else:
        length = None
        m2 = NoCommonCycle()
        identities.extend((
            Identity("m1-product", False),
            Identity("coprime-units", False),
            Identity("cycle-units", False),
        ))
    cycle_check = None
    union = None
    if cycle_start is None:
        if length is not None:
            union = _union(length, units_a, units_b, m2.base)
    else:
        on_a, on_b = lattice_a.contains(cycle_start), lattice_b.contains(cycle_start)
        cycle_check = CycleCheck(cycle_start, on_a, on_b, "shared" if on_a and on_b else "not-shared")
        if on_a and on_b:
            if length is None:
                raise ArithmeticError("a shared line exists but M2 was not reported")
            union = _union(length, units_a, units_b, cycle_start)
    return Merge(m1, CommonPeriod(period), m2, RowUnitCounts(units_a, units_b), tuple(identities), union, cycle_check)
