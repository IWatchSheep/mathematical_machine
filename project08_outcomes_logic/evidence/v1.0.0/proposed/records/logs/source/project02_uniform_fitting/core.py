"""PROJECT-02 — Independent uniform column fitting (Stage A; README §C, §F.3, §G.5.2).

Each temporary row gets its own coarsest uniform columns, exactly as in the embedded study:
02 Def. 7 (row, boundary sets), Def. 9 (uniform structure Λ(φ, w)), Def. 10 (exact fit, G-fit and
S-fit), Def. 11 (difference group D(B)), Prop. 1 (B^G ⊆ B^S), Prop. 2 and Cor. 2.1 (the fitting
widths are exactly g/n; the coarsest is g), Remark 2.3 (0 or 1 point: every width fits, no coarsest),
Prop. 3 (g^G is an integer multiple of g^S); 02a K1 (G-fit primary, S-fit kept, never mixed);
06 §3. Engineering decisions are listed in INTERFACE.md.

Exact arithmetic only: coordinates are int or fractions.Fraction. Floats, Decimals, strings and bools
are refused with UnsupportedInput (README §F.2.2: a float is unsupported, not impossible).
The only conversion from time to an integer is Lattice.index_of (P02.OP.INDEX), which never rounds.
"""

import enum
import math
from dataclasses import dataclass
from fractions import Fraction

from project01_ordered_units import SegmentedChain

__all__ = [
    "UnsupportedInput",
    "FitMode",
    "Interval",
    "RowData",
    "Lattice",
    "OffGrid",
    "Fitted",
    "Unconstrained",
    "GroupSpan",
    "SkeletonBlock",
    "GroupSkeleton",
    "UNCONSTRAINED_REASON",
    "exact",
    "rational_gcd",
    "group_spans",
    "boundaries",
    "fit",
    "fit_set",
    "gaps",
    "native_indices",
    "width_ratio",
    "skeleton",
]

UNCONSTRAINED_REASON = "fewer than 2 boundary points"


class UnsupportedInput(TypeError):
    """A value the machine cannot treat exactly (float, Decimal, str, bool, ...). Defined once, here."""


def exact(value, what="coordinate"):
    """value as a Fraction if it is an int or a Fraction; otherwise UnsupportedInput.

    bool is refused (True == 1 in Python would otherwise pass silently)."""
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise UnsupportedInput(f"{what} must be an int or a Fraction, got {type(value).__name__}")
    return Fraction(value)


class FitMode(enum.Enum):
    """Which boundary set is fitted. Required: there is no default (§F.3).

    G: group boundaries (02 Def. 10, primary, 02a K1); S: sound boundaries (the stricter candidate);
    GIVEN: a boundary set supplied directly (fit-set), not derived from a row."""
    G = "G"
    S = "S"
    GIVEN = "given"


@dataclass(frozen=True)
class Interval:
    """A sound [start, end] with exact endpoints and start < end (P02.V1)."""
    start: Fraction
    end: Fraction

    def __post_init__(self):
        start, end = exact(self.start, "start"), exact(self.end, "end")
        if not start < end:
            raise ValueError(f"a sound needs start < end, got [{start}, {end}]")
        object.__setattr__(self, "start", start)
        object.__setattr__(self, "end", end)


@dataclass(frozen=True)
class RowData:
    """A temporary row: groups in chronological order, each a non-empty tuple of sounds.

    A group's span is derived from its sounds (02 Prop. 1; AR-1): [min start, max end]. Sounds need
    not fill the span. Groups may not overlap: span_end_k <= span_start_{k+1} (P02.V7, AR-2); they
    may meet or leave a gap. Malformed rows raise ValueError (P02.E1); they never become unconstrained."""
    row_id: str
    groups: tuple

    def __post_init__(self):
        if not isinstance(self.row_id, str) or not self.row_id:
            raise ValueError("row_id must be a non-empty string")
        if not isinstance(self.groups, (tuple, list)):
            raise TypeError(f"groups must be a tuple of groups, got {type(self.groups).__name__}")
        groups = []
        for k, group in enumerate(self.groups):
            if not isinstance(group, (tuple, list)):
                raise TypeError(f"group {k} must be a tuple of Interval, got {type(group).__name__}")
            if not group:
                raise ValueError(f"group {k} of row {self.row_id} has no sounds")
            for sound in group:
                if not isinstance(sound, Interval):
                    raise TypeError(f"group {k} holds a {type(sound).__name__}, not an Interval")
            groups.append(tuple(group))
        if not groups:
            raise ValueError(f"row {self.row_id} has no sounds")
        object.__setattr__(self, "groups", tuple(groups))
        spans = group_spans(self)
        for left, right in zip(spans, spans[1:]):
            if left.end > right.start:
                raise ValueError(f"groups {left.group_index} and {right.group_index} of row {self.row_id} overlap: "
                                 f"span_end {left.end} > span_start {right.start} (P02.V7)")


@dataclass(frozen=True)
class GroupSpan:
    group_index: int
    start: Fraction
    end: Fraction


@dataclass(frozen=True)
class Lattice:
    """Λ(offset, width) = offset + width·Z, canonical 0 <= offset < width (E-3), width > 0."""
    offset: Fraction
    width: Fraction

    def __post_init__(self):
        offset, width = exact(self.offset, "offset"), exact(self.width, "width")
        if width <= 0:
            raise ValueError(f"width must be > 0, got {width}")
        if not 0 <= offset < width:
            raise ValueError(f"offset must satisfy 0 <= offset < width, got {offset} with width {width}")
        object.__setattr__(self, "offset", offset)
        object.__setattr__(self, "width", width)

    @classmethod
    def through(cls, point, width):
        """The lattice of the given width through point, with its canonical offset point mod width."""
        point, width = exact(point, "point"), exact(width, "width")
        if width <= 0:
            raise ValueError(f"width must be > 0, got {width}")
        return cls(point % width, width)

    def index_of(self, t):
        """P02.OP.INDEX: the native index q = (t - offset)/width if it is an integer, else OffGrid.

        The only time-to-integer conversion of the machine (U1). It never rounds."""
        q = (exact(t, "t") - self.offset) / self.width
        return int(q) if q.denominator == 1 else OffGrid(Fraction(t), self)

    def contains(self, t):
        return not isinstance(self.index_of(t), OffGrid)


@dataclass(frozen=True)
class OffGrid:
    """t does not lie on the lattice: (t - offset)/width is not an integer. A result, not an error."""
    t: Fraction
    lattice: Lattice
    reason: str = "not on the lattice: (t - offset)/width is not an integer"


@dataclass(frozen=True)
class Fitted:
    """The coarsest exact fit of one boundary set (02 Cor. 2.1). set_id is <row_id>.<mode> for a row."""
    set_id: str
    mode: FitMode
    lattice: Lattice
    row_id: str = None


@dataclass(frozen=True)
class Unconstrained:
    """0 or 1 boundary points: every width fits, so no coarsest width exists (02 Remark 2.3; P02.N1)."""
    set_id: str
    mode: FitMode
    reason: str = UNCONSTRAINED_REASON
    row_id: str = None


def rational_gcd(values):
    """The positive generator g of the subgroup of Q generated by values (at least one non-zero).

    Exact: scale by the lcm L of the denominators, take the integer gcd of the numerators, divide by L."""
    values = [exact(v, "value") for v in values]
    nonzero = [v for v in values if v != 0]
    if not nonzero:
        raise ValueError("the gcd needs at least one non-zero value")
    scale = math.lcm(*(v.denominator for v in nonzero))
    return Fraction(math.gcd(*(int(v * scale) for v in nonzero)), scale)


def group_spans(row):
    """OP.BOUNDARIES (groups): each group's [min start, max end], in group order (02 Prop. 1)."""
    return tuple(GroupSpan(k, min(s.start for s in group), max(s.end for s in group))
                 for k, group in enumerate(row.groups))


def boundaries(row, mode):
    """OP.BOUNDARIES: B^G = the group span endpoints; B^S = all sound endpoints. Sorted, distinct."""
    if not isinstance(row, RowData):
        raise TypeError(f"expected RowData, got {type(row).__name__}")
    if mode is FitMode.G:
        points = {p for span in group_spans(row) for p in (span.start, span.end)}
    elif mode is FitMode.S:
        points = {p for group in row.groups for s in group for p in (s.start, s.end)}
    else:
        raise ValueError(f"a row is fitted in mode G or S (required, no default), got {mode!r}")
    return tuple(sorted(points))


def _fit_points(points):
    """The coarsest lattice through a strictly increasing tuple of points, or None for 0 or 1 points.

    PRIVATE (finding P02-R1): it does not check its precondition. Callers pass only boundaries(...) or
    _checked_points(...) output; the public operation for supplied sets is the validated fit_set.
    The public results are Fitted and Unconstrained, never None (§F.2.3)."""
    if len(points) < 2:
        return None
    width = rational_gcd([b - a for a, b in zip(points, points[1:])])
    return Lattice.through(points[0], width)


def _checked_points(points):
    if not isinstance(points, (tuple, list)):
        raise TypeError(f"points must be a tuple or list, got {type(points).__name__}")
    pts = tuple(exact(p, "point") for p in points)
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        if not a < b:
            raise ValueError(f"points must be strictly increasing (P02.E2): point {i + 1} = {b} after {a}")
    return pts


def fit(row, mode):
    """OP.FIT for one row in one mode: Fitted(<row_id>.<mode>, ...) or Unconstrained."""
    pts = boundaries(row, mode)
    set_id = f"{row.row_id}.{mode.value}"
    lattice = _fit_points(pts)
    if lattice is None:                     # cannot happen for a valid row (spans have positive length)
        return Unconstrained(set_id, mode, row_id=row.row_id)
    return Fitted(set_id, mode, lattice, row_id=row.row_id)


def fit_set(set_id, points, mode=FitMode.GIVEN):
    """OP.FIT for a directly given boundary set (fit-set). It may be empty or a singleton (P02.N1).

    The default mode GIVEN is a Python convenience only; the wire BoundarySet must state its mode
    explicitly (§G.5.2 A), which the CLI enforces."""
    if not isinstance(set_id, str) or not set_id:
        raise ValueError("set_id must be a non-empty string")
    if not isinstance(mode, FitMode):
        raise ValueError(f"mode must be a FitMode, got {mode!r}")
    pts = _checked_points(points)
    lattice = _fit_points(pts)
    return Unconstrained(set_id, mode) if lattice is None else Fitted(set_id, mode, lattice)


def native_indices(points, lattice):
    """The native index of each point (nat(L)); every point must lie on the lattice."""
    out = []
    for p in points:
        i = lattice.index_of(p)
        if isinstance(i, OffGrid):
            raise ValueError(f"point {p} is not on the lattice {lattice}")
        out.append(i)
    return tuple(out)


def gaps(points, lattice):
    """(gap, multiple) of consecutive points: gap in u, multiple = gap/width as an index difference."""
    idx = native_indices(points, lattice)
    return tuple((b - a, j - i) for a, b, i, j in zip(points, points[1:], idx, idx[1:]))


def width_ratio(fit_g, fit_s):
    """g^G / g^S for one row fitted in both modes: a positive integer (02 Prop. 3; P02.V5)."""
    for f, mode in ((fit_g, FitMode.G), (fit_s, FitMode.S)):
        if not isinstance(f, Fitted) or f.mode is not mode:
            raise ValueError(f"width_ratio needs a G fit and an S fit, got {f!r}")
    if fit_g.row_id is None or fit_g.row_id != fit_s.row_id:
        raise ValueError("width_ratio compares the two fits of one row")
    ratio = fit_g.lattice.width / fit_s.lattice.width
    if ratio.denominator != 1:
        raise ArithmeticError(f"g^G/g^S = {ratio} is not an integer, contradicting 02 Prop. 3")
    return int(ratio)


@dataclass(frozen=True)
class SkeletonBlock:
    block_index: int
    kind: str                   # "group" or "gap"
    length: int                 # cols(L), L the row's G lattice
    group_index: int = None     # for kind "group"


@dataclass(frozen=True)
class GroupSkeleton:
    """The row's groups and the gaps between them as a P01 segmented chain in its own G units (M-A4)."""
    row_id: str
    lattice: Lattice
    chain: SegmentedChain
    blocks: tuple


def skeleton(row):
    """OP.SKELETON (§G.5.2, R2-3, AR-18): n = (last span_end - first span_start)/width_G, a cut at every
    group start and end inside the span; group blocks and gap blocks in chronological order."""
    f = fit(row, FitMode.G)
    if not isinstance(f, Fitted):
        raise ValueError(f"row {row.row_id} has no G fit")
    lat = f.lattice
    spans = group_spans(row)
    base = lat.index_of(spans[0].start)
    n = lat.index_of(spans[-1].end) - base
    cuts = sorted({lat.index_of(p) - base for s in spans for p in (s.start, s.end)} - {0, n})
    chain = SegmentedChain(n, cuts)                     # PROJECT-01, accepted and unchanged
    blocks, position, k = [], 0, 0
    for length in chain.composition:
        start = lat.offset + lat.width * (base + position)       # back to u only for comparison
        if k < len(spans) and spans[k].start == start:
            blocks.append(SkeletonBlock(len(blocks), "group", length, spans[k].group_index))
            k += 1
        else:
            blocks.append(SkeletonBlock(len(blocks), "gap", length))
        position += length
    return GroupSkeleton(row.row_id, lat, chain, tuple(blocks))
