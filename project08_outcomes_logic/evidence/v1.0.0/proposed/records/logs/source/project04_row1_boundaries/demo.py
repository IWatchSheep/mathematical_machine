"""PROJECT-04 demonstration: fixture M stage C, M-prime, and the terminal statuses.

    python -m project04_row1_boundaries.demo
"""

from fractions import Fraction as F

from project02_uniform_fitting import FitMode, Interval, Lattice, RowData, fit
from project02_uniform_fitting.tests.test_core import ROW2, ROW3
from project03_subdivisions_cycles import merge
from project04_row1_boundaries import Phase, Piece, PlacedRow, row1


def show(title, result):
    terminal = result.terminal
    print(title)
    print(f"  columns {result.column_count} from absolute {result.start_abs}; finish piece {result.finish_piece}")
    print(f"  terminal {terminal.status.value} n1 {terminal.n1}")


def main():
    lattice = merge(fit(ROW2, FitMode.G).lattice, fit(ROW3, FitMode.G).lattice).m1
    rows = (PlacedRow(ROW2, Phase.A), PlacedRow(ROW3, Phase.B))
    master = Piece("M", 0, 13, 10, 10, 13)
    show("fixture M", row1(lattice, FitMode.G, rows, master))
    marked = RowData("row2", (
        (Interval(0, F(5, 4)), Interval(F(5, 4), 2)),
        (Interval(2, F(7, 2)), Interval(F(7, 2), 4)),
    ))
    variant = row1(lattice, FitMode.G, (PlacedRow(marked, Phase.A), PlacedRow(ROW3, Phase.B)), master)
    odd = next(item for item in variant.alignments if item.t == F(5, 4))
    print(f"  M-prime sound 5/4: {odd.status.value}")
    show("N-4", row1(lattice, FitMode.G, rows, Piece("M", 0, 13, 10, 10, F(53, 4))))
    show("N-5 equal end", row1(lattice, FitMode.G, rows, Piece("M", 0, 13, 10, 10, 10)))
    show("N-5 other start", row1(Lattice(0, F(1, 2)), FitMode.G, rows, Piece("M", 0, 13, 10, F(21, 2), 13)))


if __name__ == "__main__":
    main()
