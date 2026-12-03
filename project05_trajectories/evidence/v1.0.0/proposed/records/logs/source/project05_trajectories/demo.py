"""PROJECT-05 demonstration: fixture M and the stage D checks.

    python -m project05_trajectories.demo
"""

from fractions import Fraction as F

from project02_uniform_fitting import FitMode, Lattice, fit
from project02_uniform_fitting.tests.test_core import ROW2, ROW3
from project03_subdivisions_cycles import merge
from project04_row1_boundaries import Phase, Piece, PlacedRow, row1
from project05_trajectories import Representation, census, refine, trajectory


def main():
    rows = (PlacedRow(ROW2, Phase.A), PlacedRow(ROW3, Phase.B))
    piece = Piece("M", 0, 13, 10, 10, 13)
    lattice = merge(fit(ROW2, FitMode.G).lattice, fit(ROW3, FitMode.G).lattice).m1
    terminal = row1(lattice, FitMode.G, rows, piece).terminal
    master = trajectory((2, 2, 2), n1=terminal.n1, curve_id="M")
    polygon = master.heights(Representation.POLYGON)
    stair = master.heights(Representation.STAIRCASE)
    print(f"fixture M terminal n1 {terminal.n1}")
    print(f"  polygon {', '.join(str(height) for height in polygon)} {master.shape(Representation.POLYGON).classification.value}")
    print(f"  staircase {', '.join(str(height) for height in stair)} {master.shape(Representation.STAIRCASE).classification.value}")
    for parts in ((1, 1, 1, 1, 1, 1), (3, 2, 1), (1, 2, 3), (2, 1, 3), (1, 2, 1), (3, 2)):
        result = trajectory(parts)
        print(
            f"  {parts}: polygon {result.shape(Representation.POLYGON).classification.value}, "
            f"staircase {result.shape(Representation.STAIRCASE).classification.value}"
        )
    changed = refine((1, 1), 2)
    print(
        f"  refine (1, 1) by 2: polygon same {changed.polygon_class_same}, "
        f"staircase {changed.original.shape(Representation.STAIRCASE).classification.value} -> "
        f"{changed.refined.shape(Representation.STAIRCASE).classification.value}"
    )
    fine = row1(Lattice(0, F(1, 4)), FitMode.G, rows, piece).terminal
    grown = refine((2, 2, 2), 2, n1=terminal.n1)
    print(f"  width 1/4 n1 {fine.n1}; refined composition {grown.refined.curve.composition}")
    counts = ", ".join(f"{row.classification.value} {row.count}" for row in census(6))
    print(f"  census 6: {counts}")


if __name__ == "__main__":
    main()
