"""PROJECT-05 — Polygon and staircase trajectories (Stage D; README §F.3, §G.5.5).

Stage 1 is the mathematical core only. A composition of the terminal column count N1
determines the knots, the polygon samples, the staircase samples, both shape classes,
the refinement of every part by a positive integer, and the polygon census. It does not
fit a curve to data, and it does not build a container.

Column counts are PROJECT-01 compositions. Rational heights use PROJECT-02's exact
conversion when a sequence is supplied. The terminal count N1 is the integer PROJECT-04
reports for a valid terminal; this core checks that a supplied composition sums to it.
"""

import enum
from dataclasses import dataclass
from fractions import Fraction

from project01_ordered_units import (
    all_cut_sets,
    count_partitions,
    cuts_to_composition,
    validate_composition,
    validate_n,
)
from project02_uniform_fitting import UnsupportedInput, exact

__all__ = [
    "UnsupportedInput",
    "ShapeClass",
    "Representation",
    "Curve",
    "Knot",
    "Sample",
    "SecondDifference",
    "Shape",
    "Trajectory",
    "Refined",
    "CensusRow",
    "trajectory",
    "refine",
    "census",
    "classify_samples",
]


class ShapeClass(enum.Enum):
    """Exclusive polygon or staircase class. Convex and concave here are not affine."""

    AFFINE = "affine"
    CONVEX = "convex"
    CONCAVE = "concave"
    MIXED = "mixed"


class Representation(enum.Enum):
    POLYGON = "polygon"
    STAIRCASE = "staircase"


@dataclass(frozen=True)
class Curve:
    """P05.T.Curve. composition sums to n1, and every part is a positive integer."""

    curve_id: str
    n1: int
    composition: tuple


@dataclass(frozen=True)
class Knot:
    """P05.T.Knot. column is the partial sum C_j. height is j/J."""

    j: int
    column: int
    height: Fraction


@dataclass(frozen=True)
class Sample:
    """P05.T.Sample. k runs from 0 through n1."""

    representation: Representation
    k: int
    height: Fraction


@dataclass(frozen=True)
class SecondDifference:
    """P05.T.SecondDifference. k runs from 1 through n1 - 1."""

    representation: Representation
    k: int
    value: Fraction


@dataclass(frozen=True)
class Shape:
    """P05.T.Shape. classification is the spec column `class`."""

    representation: Representation
    classification: ShapeClass


@dataclass(frozen=True)
class Trajectory:
    """Knots, both sample sequences, both second-difference sequences, and both shapes."""

    curve: Curve
    knots: tuple
    samples: tuple
    second_differences: tuple
    shapes: tuple

    def heights(self, representation):
        return tuple(item.height for item in self.samples if item.representation is representation)

    def differences(self, representation):
        return tuple(item.value for item in self.second_differences if item.representation is representation)

    def shape(self, representation):
        return next(item for item in self.shapes if item.representation is representation)


@dataclass(frozen=True)
class Refined:
    """P05.T.Refined. The two Booleans are computed from the two classifications."""

    factor: int
    original: Trajectory
    refined: Trajectory
    polygon_class_same: bool
    staircase_class_same: bool


@dataclass(frozen=True)
class CensusRow:
    """P05.T.CensusRow. Polygon classes only. A zero count is still a row."""

    n: int
    classification: ShapeClass
    count: int


def _positive(value, what):
    """A positive int, checked again by PROJECT-01's validate_n."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise UnsupportedInput(f"{what} must be an int, got {type(value).__name__}")
    if value < 1:
        raise ValueError(f"P05.E1: {what} must be positive, got {value}")
    return validate_n(value)


def _parts(composition, n1):
    """The accepted composition check, after refusing values that are not ints."""
    if not isinstance(composition, (list, tuple)):
        raise ValueError(f"P05.E1: composition must be a list or tuple, got {type(composition).__name__}")
    if not composition:
        raise ValueError("P05.E1: composition is empty")
    for part in composition:
        if isinstance(part, bool) or not isinstance(part, int):
            raise UnsupportedInput(f"composition part must be an int, got {type(part).__name__}")
        if part < 1:
            raise ValueError(f"P05.E1: composition part must be positive, got {part}")
    if n1 is not None:
        n1 = _positive(n1, "n1")
    try:
        return validate_composition(composition, n1)
    except ValueError as exc:
        raise ValueError(f"P05.E1: {exc}") from exc


def _curve_id(curve_id):
    if not isinstance(curve_id, str) or not curve_id:
        raise ValueError("P05.E1: curve_id must be a non-empty string")
    return curve_id


def _knots(parts):
    width = len(parts)
    column = 0
    rows = [Knot(0, 0, Fraction(0, 1))]
    for index, part in enumerate(parts, start=1):
        column += part
        rows.append(Knot(index, column, Fraction(index, width)))
    return tuple(rows)


def _polygon(parts):
    """OP.POLYGON. The endpoint of each piece is the start of the next piece."""
    width = len(parts)
    heights = []
    for index, part in enumerate(parts):
        for step in range(part):
            heights.append(Fraction(index, width) + Fraction(step, part * width))
    heights.append(Fraction(1, 1))
    return tuple(heights)


def _staircase(parts):
    """OP.STAIRCASE. Level j is held for c_{j+1} samples, and the last sample is 1."""
    width = len(parts)
    heights = []
    for index, part in enumerate(parts):
        heights.extend([Fraction(index, width)] * part)
    heights.append(Fraction(1, 1))
    return tuple(heights)


def _differences(heights):
    return tuple(
        heights[index + 1] - 2 * heights[index] + heights[index - 1]
        for index in range(1, len(heights) - 1)
    )


def _classify(deltas):
    """OP.CLASSIFY. An empty difference list is affine: two samples determine a line."""
    if all(delta == 0 for delta in deltas):
        return ShapeClass.AFFINE
    if all(delta >= 0 for delta in deltas):
        return ShapeClass.CONVEX
    if all(delta <= 0 for delta in deltas):
        return ShapeClass.CONCAVE
    return ShapeClass.MIXED


def _trajectory(parts, curve_id):
    curve = Curve(curve_id, sum(parts), parts)
    samples = []
    differences = []
    shapes = []
    for representation, heights in (
        (Representation.POLYGON, _polygon(parts)),
        (Representation.STAIRCASE, _staircase(parts)),
    ):
        samples.extend(Sample(representation, index, height) for index, height in enumerate(heights))
        deltas = _differences(heights)
        differences.extend(
            SecondDifference(representation, index, value)
            for index, value in enumerate(deltas, start=1)
        )
        shapes.append(Shape(representation, _classify(deltas)))
    return Trajectory(curve, _knots(parts), tuple(samples), tuple(differences), tuple(shapes))


def trajectory(composition, n1=None, curve_id="curve"):
    """Knots and both representations of one composition.

    n1, when given, must be the composition's sum. That sum is the Row 1 terminal count.
    """
    return _trajectory(_parts(composition, n1), _curve_id(curve_id))


def refine(composition, factor, n1=None, curve_id="curve"):
    """OP.REFINE. Every part is multiplied by factor. Both classes are compared."""
    parts = _parts(composition, n1)
    factor = _positive(factor, "factor")
    name = _curve_id(curve_id)
    scaled = validate_composition(tuple(part * factor for part in parts))
    original = _trajectory(parts, name)
    refined = _trajectory(scaled, f"{name}.f{factor}")
    polygon = Representation.POLYGON
    stair = Representation.STAIRCASE
    return Refined(
        factor,
        original,
        refined,
        original.shape(polygon).classification is refined.shape(polygon).classification,
        original.shape(stair).classification is refined.shape(stair).classification,
    )


def census(n):
    """OP.CENSUS. Every composition of n, classified by its polygon samples."""
    n = _positive(n, "n")
    counts = {kind: 0 for kind in ShapeClass}
    for cuts in all_cut_sets(n):
        parts = cuts_to_composition(n, cuts)
        counts[_classify(_differences(_polygon(parts)))] += 1
    if sum(counts.values()) != count_partitions(n):
        raise RuntimeError("census did not cover every composition of n")
    return tuple(CensusRow(n, kind, counts[kind]) for kind in ShapeClass)


def classify_samples(heights):
    """OP.CLASSIFY on a supplied sequence. Missing samples are not invented."""
    if not isinstance(heights, (list, tuple)):
        raise ValueError(f"P05.E1: heights must be a list or tuple, got {type(heights).__name__}")
    if len(heights) < 2:
        raise ValueError("P05.E1: a supplied trajectory needs at least two heights")
    values = tuple(exact(height, "height") for height in heights)
    return _classify(_differences(values))
