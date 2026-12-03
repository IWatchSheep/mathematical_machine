"""PROJECT-03 demonstration: fixture M, stage B (README §F.5.2 M-B1 ... M-B5, M-0, N-1, N-12).

    python -m project03_subdivisions_cycles.demo
"""

from fractions import Fraction as F

from project02_uniform_fitting import Lattice
from project03_subdivisions_cycles import NoCommonCycle, merge, shared_lines


def show(title, result):
    units = result.row_units
    print(f"{title}")
    print(f"  M1 width {result.m1.width} offset {result.m1.offset}")
    print(f"  period {result.period.length}; row units {units.units_a}, {units.units_b}")
    if isinstance(result.m2, NoCommonCycle):
        print("  M2 absent")
    else:
        print(f"  M2 base {result.m2.base} period {result.m2.period} length {result.m2.length_units}")
    if result.union is None:
        print("  union withheld")
    else:
        print(f"  union from {result.union.start}: {list(result.union.chain.composition)} "
              f"uniform {result.union.uniform}")
    for item in result.identities:
        print(f"  {item.name}: applicable {item.applicable} holds {item.holds}")


def main():
    master = merge(Lattice(0, 2), Lattice(1, F(3, 2)))
    show("fixture M, G lattices", master)
    print("  shared lines in [0, 13]:", shared_lines(master.m2, 0, 13))
    show("M-0, 4Z and 3Z", merge(Lattice(0, 4), Lattice(0, 3)))
    show("N-1, offset 5/4", merge(Lattice(0, 2), Lattice(F(5, 4), F(3, 2))))
    show("N-12, widths 1/2 and 3/2", merge(Lattice(0, F(1, 2)), Lattice(0, F(3, 2))))


if __name__ == "__main__":
    main()
