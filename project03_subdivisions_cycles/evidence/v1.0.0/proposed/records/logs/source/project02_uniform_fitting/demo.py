"""PROJECT-02 demonstration: fixture M, stage A (README §F.5.2 M-A1 ... M-A4, §G.7.2 A).

    python -m project02_uniform_fitting.demo
"""

from fractions import Fraction as F

from project02_uniform_fitting import (FitMode, Interval, RowData, boundaries, fit, fit_set, gaps, native_indices,
                                       skeleton, width_ratio)


def fmt(x):
    return str(x)


def show_row(row):
    print(f"{row.row_id}:")
    fits = {}
    for mode in (FitMode.G, FitMode.S):
        b = boundaries(row, mode)
        f = fit(row, mode)
        fits[mode] = f
        lat = f.lattice
        print(f"  {f.set_id}: B = {{{', '.join(map(fmt, b))}}}  width {lat.width}  offset {lat.offset}  "
              f"native {list(native_indices(b, lat))}  multiples {[m for _, m in gaps(b, lat)]}")
    print(f"  width_G / width_S = {width_ratio(fits[FitMode.G], fits[FitMode.S])}")
    sk = skeleton(row)
    print(f"  skeleton: {list(sk.chain.composition)} on [{sk.chain.n}], blocks {[b.kind for b in sk.blocks]}")


def main():
    row2 = RowData("row2", ((Interval(0, F(3, 2)), Interval(F(3, 2), 2)), (Interval(2, F(7, 2)), Interval(F(7, 2), 4))))
    row3 = RowData("row3", tuple((Interval(a, b), Interval(b, c)) for a, b, c in (
        (4, 5, F(11, 2)), (F(11, 2), F(13, 2), 7), (7, 8, F(17, 2)), (F(17, 2), F(19, 2), 10))))
    print("Fixture M, stage A (README §F.5.2, §G.7.2)")
    show_row(row2)
    show_row(row3)
    print("A row with a gap between its groups (§G.5.2 C): [0, 2] and [4, 6]")
    sk = skeleton(RowData("gapped", ((Interval(0, 2),), (Interval(4, 6),))))
    print(f"  skeleton: {list(sk.chain.composition)} on [{sk.chain.n}], blocks {[b.kind for b in sk.blocks]}")
    print("Direct boundary sets (fit-set):")
    for set_id, points in (("empty", ()), ("single", (F(7, 3),)), ("origins", (F(1, 2), F(7, 2), F(13, 2)))):
        r = fit_set(set_id, points)
        print(f"  {set_id}: {r}")


if __name__ == "__main__":
    main()
