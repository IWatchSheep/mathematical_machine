"""PROJECT-05 — Polygon and staircase trajectories. Stage 1 core: see INTERFACE.md."""

from project02_uniform_fitting import UnsupportedInput

from .core import (
    CensusRow,
    Curve,
    Knot,
    Refined,
    Representation,
    Sample,
    SecondDifference,
    Shape,
    ShapeClass,
    Trajectory,
    census,
    classify_samples,
    refine,
    trajectory,
)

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
