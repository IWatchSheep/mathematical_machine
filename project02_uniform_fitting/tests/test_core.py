"""PROJECT-02 core: acceptance examples with hand-stated results, P02.V1 ... P02.V8, P02.E1 ... P02.E3,
P02.N1, and exhaustive checks against oracles that do not use core.py.

Oracles (written here, independent of the code under test):
- oracle_width: integer scaling by the PRODUCT of the denominators (the code uses their lcm), then the
  largest common divisor of the integer gaps found by ENUMERATION from the smallest gap downwards
  (the code uses math.gcd) — the README's "independent integer scaling and enumeration of common divisors";
- oracle_fits(points, w): some lattice of width w contains every point (checked directly: every point
  minus the first is an integer multiple of w), 02 Def. 10;
- hand-stated values from README §F.5.2 (M-A1 ... M-A4) and §G.7.2 A, CE 3.1, AR-18, §G.5.2 C.
"""

import itertools
import unittest
from decimal import Decimal
from fractions import Fraction as F

from project01_ordered_units import SegmentedChain
from project02_uniform_fitting import (UNCONSTRAINED_REASON, FitMode, Fitted, Interval, Lattice, OffGrid, RowData,
                                       Unconstrained, UnsupportedInput, boundaries, fit, fit_set, gaps, group_spans,
                                       native_indices, rational_gcd, skeleton, width_ratio)


def row(row_id, *groups):
    """A row from groups given as lists of (start, end) pairs."""
    return RowData(row_id, tuple(tuple(Interval(a, b) for a, b in g) for g in groups))


ROW2 = row("row2", [(0, F(3, 2)), (F(3, 2), 2)], [(2, F(7, 2)), (F(7, 2), 4)])
ROW3 = row("row3", [(4, 5), (5, F(11, 2))], [(F(11, 2), F(13, 2)), (F(13, 2), 7)],
           [(7, 8), (8, F(17, 2))], [(F(17, 2), F(19, 2)), (F(19, 2), 10)])


# ---------------------------------------------------------------------------- oracles (no core.py)
def oracle_width(points):
    denominator = 1
    for p in points:
        denominator *= F(p).denominator
    ints = [int(F(p) * denominator) for p in points]
    diffs = [b - a for a, b in zip(ints, ints[1:])]
    for d in range(min(diffs), 0, -1):
        if all(x % d == 0 for x in diffs):
            return F(d, denominator)
    raise AssertionError("unreachable")


def oracle_fits(points, w):
    return all(((F(p) - F(points[0])) / w).denominator == 1 for p in points)


# ---------------------------------------------------------------------------- hand-stated examples
class MasterExample(unittest.TestCase):
    """README §F.5.2 M-A1 ... M-A4 and §G.7.2 A (independently recalculated there by ChatGPT)."""

    EXPECTED = {   # set_id: (B, width, offset, native, multiples)
        "row2.G": ((0, 2, 4), F(2), F(0), (0, 1, 2), (1, 1)),
        "row2.S": ((0, F(3, 2), 2, F(7, 2), 4), F(1, 2), F(0), (0, 3, 4, 7, 8), (3, 1, 3, 1)),
        "row3.G": ((4, F(11, 2), 7, F(17, 2), 10), F(3, 2), F(1), (2, 3, 4, 5, 6), (1, 1, 1, 1)),
        "row3.S": ((4, 5, F(11, 2), F(13, 2), 7, 8, F(17, 2), F(19, 2), 10), F(1, 2), F(0),
                   (8, 10, 11, 13, 14, 16, 17, 19, 20), (2, 1, 2, 1, 2, 1, 2, 1)),
    }

    def test_m_a1_to_m_a3_and_g72(self):
        for r in (ROW2, ROW3):
            for mode in (FitMode.G, FitMode.S):
                f = fit(r, mode)
                b, width, offset, native, multiples = self.EXPECTED[f.set_id]
                with self.subTest(f.set_id):
                    self.assertEqual(boundaries(r, mode), tuple(F(x) for x in b))                 # M-A1
                    self.assertEqual((f.lattice.width, f.lattice.offset), (width, offset))       # M-A2, M-A3
                    self.assertEqual(native_indices(boundaries(r, mode), f.lattice), native)
                    self.assertEqual(tuple(m for _, m in gaps(boundaries(r, mode), f.lattice)), multiples)
                    self.assertEqual((f.row_id, f.mode), (r.row_id, mode))

    def test_m_a3_ratios(self):
        self.assertEqual(width_ratio(fit(ROW2, FitMode.G), fit(ROW2, FitMode.S)), 4)
        self.assertEqual(width_ratio(fit(ROW3, FitMode.G), fit(ROW3, FitMode.S)), 3)

    def test_m_a4_skeletons(self):
        for r, composition, n in ((ROW2, (1, 1), 2), (ROW3, (1, 1, 1, 1), 4)):
            sk = skeleton(r)
            self.assertEqual(sk.chain, SegmentedChain.from_composition(composition))
            self.assertEqual(sk.chain.n, n)
            self.assertEqual([(b.kind, b.group_index, b.length) for b in sk.blocks],
                             [("group", k, 1) for k in range(len(composition))])


class HandExamples(unittest.TestCase):
    def test_gap_between_groups_g52c(self):
        """§G.5.2 C: groups [0, 2] and [4, 6], width 2 -> (1, 1, 1) on [3]: group, gap, group."""
        sk = skeleton(row("r", [(0, 2)], [(4, 6)]))
        self.assertEqual((sk.lattice.width, sk.chain.n, sk.chain.composition), (F(2), 3, (1, 1, 1)))
        self.assertEqual([(b.kind, b.group_index) for b in sk.blocks], [("group", 0), ("gap", None), ("group", 1)])

    def test_ar18_gap_example(self):
        """AR-18: [0, 2], [3, 5] -> width 1, (2, 1, 2)."""
        sk = skeleton(row("r", [(0, 2)], [(3, 5)]))
        self.assertEqual((sk.lattice.width, sk.chain.composition), (F(1), (2, 1, 2)))
        self.assertEqual([b.kind for b in sk.blocks], ["group", "gap", "group"])

    def test_ce31_g_and_s_differ(self):
        """02 CE 3.1: spans [0, 4], [4, 8], one sound [0, 3/2]: g^G = 4, g^S = 1/2."""
        r = row("r", [(0, F(3, 2)), (F(3, 2), 4)], [(4, 8)])
        self.assertEqual(fit(r, FitMode.G).lattice.width, 4)
        self.assertEqual(fit(r, FitMode.S).lattice.width, F(1, 2))
        self.assertEqual(width_ratio(fit(r, FitMode.G), fit(r, FitMode.S)), 8)

    def test_variant_m_prime(self):
        """§F.5.1 M': row 2 group 0 sounds [0, 5/4], [5/4, 2]. G-fit unchanged (2); the S width changes:
        gaps 5/4, 3/4, 3/2, 1/2 -> gcd 1/4."""
        r = row("row2", [(0, F(5, 4)), (F(5, 4), 2)], [(2, F(7, 2)), (F(7, 2), 4)])
        self.assertEqual(fit(r, FitMode.G).lattice, Lattice(0, 2))
        self.assertEqual(fit(r, FitMode.S).lattice, Lattice(0, F(1, 4)))

    def test_different_origins(self):
        """06 §3: B3 = {1/2, 7/2, 13/2} -> width 3, offset 1/2 (shares width 1/2 with B2 but no line)."""
        self.assertEqual(fit_set("B3", (F(1, 2), F(7, 2), F(13, 2))).lattice, Lattice(F(1, 2), 3))

    def test_negative_and_translated_points(self):
        """{-5/2, -1, 1/2}: gaps 3/2 -> width 3/2, offset -5/2 mod 3/2 = 1/2."""
        self.assertEqual(fit_set("t", (F(-5, 2), -1, F(1, 2))).lattice, Lattice(F(1, 2), F(3, 2)))

    def test_gap_inside_a_group_ar1(self):
        """AR-1: a group's span is its outer endpoints; sounds need not fill it."""
        r = row("r", [(0, 1), (3, 4)])
        self.assertEqual(group_spans(r)[0].start, 0)
        self.assertEqual(boundaries(r, FitMode.G), (0, 4))
        self.assertEqual(boundaries(r, FitMode.S), (0, 1, 3, 4))
        self.assertEqual(fit(r, FitMode.G).lattice.width, 4)
        self.assertEqual(fit(r, FitMode.S).lattice.width, 1)

    def test_index_of_and_off_grid(self):
        lat = Lattice(0, F(1, 2))
        self.assertEqual(lat.index_of(F(3, 2)), 3)
        self.assertEqual(lat.index_of(-1), -2)
        off = lat.index_of(F(5, 4))
        self.assertIsInstance(off, OffGrid)
        self.assertEqual((off.t, off.lattice), (F(5, 4), lat))
        self.assertFalse(lat.contains(F(5, 4)))
        self.assertTrue(Lattice(1, F(3, 2)).contains(F(17, 2)))

    def test_points_off_the_lattice_are_refused_as_indices(self):
        """native_indices and gaps never turn an OffGrid point into a number (mutation run 1)."""
        lat = Lattice(0, F(1, 2))
        for points in ((0, F(1, 3)), (F(1, 4), F(1, 2))):
            with self.subTest(points=points):
                with self.assertRaises(ValueError):
                    native_indices(points, lat)
                with self.assertRaises(ValueError):
                    gaps(points, lat)

    def test_rational_gcd(self):
        self.assertEqual(rational_gcd([2, F(3, 2), -1]), F(1, 2))          # M-B1's numbers
        self.assertEqual(rational_gcd([F(5, 4), F(3, 4)]), F(1, 4))
        self.assertEqual(rational_gcd([0, F(-6, 5)]), F(6, 5))
        with self.assertRaises(ValueError):
            rational_gcd([0, 0])


# ---------------------------------------------------------------------------- non-existence and errors
class PublicInterface(unittest.TestCase):
    def test_p02_r1_the_unchecked_helper_is_not_exported(self):
        """P02-R1: only validated operations are public; descending points never fit through the package."""
        import project02_uniform_fitting as pkg
        from project02_uniform_fitting import core
        self.assertNotIn("fit_points", pkg.__all__)
        self.assertFalse(hasattr(pkg, "fit_points"))
        self.assertFalse(any(name.startswith("_") for name in core.__all__))
        self.assertEqual(sorted(pkg.__all__), sorted(core.__all__))
        with self.assertRaises(ValueError):
            pkg.fit_set("s", (2, 1))

    def test_the_exported_names(self):
        import project02_uniform_fitting as pkg
        self.assertEqual(sorted(pkg.__all__), sorted([
            "UnsupportedInput", "FitMode", "Interval", "RowData", "Lattice", "OffGrid", "Fitted", "Unconstrained",
            "GroupSpan", "SkeletonBlock", "GroupSkeleton", "UNCONSTRAINED_REASON", "exact", "rational_gcd",
            "group_spans", "boundaries", "fit", "fit_set", "gaps", "native_indices", "width_ratio", "skeleton"]))


class NonExistence(unittest.TestCase):
    def test_n2_p02_n1_empty_and_singleton(self):
        for points in ((), (F(7, 3),)):
            with self.subTest(points=points):
                r = fit_set("s", points)
                self.assertIsInstance(r, Unconstrained)
                self.assertEqual((r.set_id, r.mode, r.reason), ("s", FitMode.GIVEN, "fewer than 2 boundary points"))
                self.assertEqual(UNCONSTRAINED_REASON, "fewer than 2 boundary points")     # README §G.5.2 B

    def test_rows_are_never_unconstrained(self):
        """Every valid row has >= 2 boundary points in both modes (spans have positive length)."""
        for r in (ROW2, ROW3, row("one", [(0, F(1, 3))])):
            for mode in (FitMode.G, FitMode.S):
                self.assertIsInstance(fit(r, mode), Fitted)


class Errors(unittest.TestCase):
    def test_p02_e3_floats_and_other_inexact_types(self):
        for bad in (0.5, Decimal("0.5"), "1/2", True, None):
            with self.subTest(bad=bad):
                with self.assertRaises(UnsupportedInput):
                    Interval(bad, 2)
                with self.assertRaises(UnsupportedInput):
                    fit_set("s", (0, bad))
                with self.assertRaises(UnsupportedInput):
                    Lattice(0, 1).index_of(bad)
                with self.assertRaises(UnsupportedInput):
                    Lattice(bad, 1)
        self.assertTrue(issubclass(UnsupportedInput, TypeError))

    def test_p02_e1_malformed_rows(self):
        cases = {
            "end equals start": lambda: Interval(1, 1),
            "end before start": lambda: Interval(2, 1),
            "a row with no sounds": lambda: RowData("r", ()),
            "a group with no sounds": lambda: RowData("r", ((Interval(0, 1),), ())),
            "overlapping groups": lambda: row("r", [(0, 2)], [(1, 3)]),
            "groups out of order": lambda: row("r", [(4, 6)], [(0, 2)]),
            "contained group": lambda: row("r", [(0, 6)], [(2, 3)]),
        }
        for name, make in cases.items():
            with self.subTest(name):
                with self.assertRaises(ValueError):
                    make()

    def test_meeting_groups_and_overlapping_sounds_are_allowed(self):
        row("meet", [(0, 2)], [(2, 4)])
        row("inside", [(0, 3), (1, 2)])                 # sounds of one group may overlap (only the span counts)

    def test_wrong_containers(self):
        with self.assertRaises(TypeError):
            RowData("r", [[(0, 1)]])                    # tuples, not Interval
        with self.assertRaises(TypeError):
            fit_set("s", {0, 1})                        # a set loses order
        with self.assertRaises(TypeError):
            boundaries("row2", FitMode.G)

    def test_p02_e2_points_not_strictly_increasing(self):
        for points in ((0, 0), (1, 0), (0, 2, 1), (0, 1, 1), (0, F(1, 2), F(1, 2), 2)):    # (mutation run 1)
            with self.subTest(points=points):
                with self.assertRaises(ValueError):
                    fit_set("s", points)

    def test_modes_are_required_and_never_mixed(self):
        for bad in (None, "G", FitMode.GIVEN):
            with self.subTest(mode=bad):
                with self.assertRaises(ValueError):
                    fit(ROW2, bad)
        g, s = fit(ROW2, FitMode.G), fit(ROW2, FitMode.S)
        for args in ((s, g), (g, g), (g, fit(ROW3, FitMode.S)), (g, fit_set("x", (0, 1), FitMode.S))):
            with self.assertRaises(ValueError):
                width_ratio(*args)

    def test_lattice_must_be_canonical(self):
        for offset, width in ((0, 0), (0, -1), (2, 2), (-1, 2), (F(5, 2), 2)):
            with self.subTest(offset=offset, width=width):
                with self.assertRaises(ValueError):
                    Lattice(offset, width)
        self.assertEqual(Lattice.through(F(5, 2), 2), Lattice(F(1, 2), 2))

    def test_objects_are_immutable(self):
        with self.assertRaises(AttributeError):
            Lattice(0, 1).width = 2
        with self.assertRaises(AttributeError):
            ROW2.row_id = "x"


# ---------------------------------------------------------------------------- exhaustive checks
GRID = [F(k, 6) for k in range(0, 13)]                   # 0, 1/6, ..., 2


def point_sets():
    for size in (2, 3, 4):
        yield from itertools.combinations(GRID, size)


class Exhaustive(unittest.TestCase):
    def test_coarsest_width_against_enumeration(self):
        """Cor. 2.1 and P02.V3, V4, V6 on every 2-, 3- and 4-point subset of {k/6 : 0 <= k <= 12} (1079)."""
        count = 0
        for pts in point_sets():
            lat = fit_set("s", pts).lattice
            g = oracle_width(pts)
            self.assertEqual(lat.width, g, pts)
            self.assertTrue(all(isinstance(i, int) for i in native_indices(pts, lat)))          # V3
            self.assertEqual(math_gcd([m for _, m in gaps(pts, lat)]), 1)                      # V4 coarsest
            self.assertTrue(0 <= lat.offset < lat.width)                                         # V6
            self.assertEqual(lat.offset, pts[0] - lat.width * ((pts[0] - lat.offset) / lat.width))
            count += 1
        self.assertEqual(count, 78 + 286 + 715)

    def test_fitting_widths_are_exactly_g_over_n(self):
        """Cor. 2.1: w fits iff g/w is a positive integer, for w = g*p/q with 1 <= p, q <= 6."""
        for pts in itertools.islice(point_sets(), 0, None, 7):
            g = fit_set("s", pts).lattice.width
            for p in range(1, 7):
                for q in range(1, 7):
                    w = g * F(p, q)
                    self.assertEqual(oracle_fits(pts, w), (g / w).denominator == 1, (pts, w))

    def test_translation_and_scaling(self):
        """Translating every point keeps the width and moves the offset; scaling scales both."""
        for pts in itertools.islice(point_sets(), 0, None, 5):
            lat = fit_set("s", pts).lattice
            for shift in (F(-7, 3), F(5, 4), 3):
                moved = fit_set("s", tuple(p + shift for p in pts)).lattice
                self.assertEqual(moved.width, lat.width)
                self.assertEqual(moved.offset, (lat.offset + shift) % lat.width)
            for factor in (F(3, 2), F(1, 5), 4):
                self.assertEqual(fit_set("s", tuple(p * factor for p in pts)).lattice.width, lat.width * factor)

    def rows(self):
        """Every row of 1 or 2 groups, each with 1 or 2 sounds, from endpoints on a grid of halves."""
        pts = [F(k, 2) for k in range(0, 7)]
        groups = []
        for a, b in itertools.combinations(pts, 2):
            groups.append([(a, b)])
            for m in pts:
                if a < m < b:
                    groups.append([(a, m), (m, b)])
                    groups.append([(a, m), (a, b)])       # overlapping sounds inside one group
        for g in groups:
            yield row("r", g)
        for g1, g2 in itertools.product(groups, groups):
            if max(e for _, e in g1) <= min(s for s, _ in g2):
                yield row("r", g1, g2)

    def test_rows_v2_v5_v7(self):
        count = 0
        for r in self.rows():
            bg, bs = boundaries(r, FitMode.G), boundaries(r, FitMode.S)
            self.assertTrue(set(bg) <= set(bs))                                                   # V2
            fg, fs = fit(r, FitMode.G), fit(r, FitMode.S)
            self.assertEqual((fg.lattice.width, fs.lattice.width), (oracle_width(bg), oracle_width(bs)))
            self.assertGreaterEqual(width_ratio(fg, fs), 1)                                      # V5
            self.assertTrue(all(fg.lattice.contains(p) for p in bg) and all(fs.lattice.contains(p) for p in bs))
            spans = group_spans(r)
            self.assertTrue(all(a.end <= b.start for a, b in zip(spans, spans[1:])))              # V7
            count += 1
        # Independent count (not from the generator): 7 grid points; a span (i, j) carries 1 single-sound
        # group plus 2 per interior point, so 2(j - i) - 1 groups; rows are 1 group, or 2 groups whose
        # spans (i1, j1), (i2, j2) satisfy j1 <= i2.
        weight = {(i, j): 2 * (j - i) - 1 for i, j in itertools.combinations(range(7), 2)}
        one = sum(weight.values())
        two = sum(weight[a] * weight[b] for a in weight for b in weight if a[1] <= b[0])
        self.assertEqual((one, two), (91, 406))
        self.assertEqual(count, one + two)

    def test_skeleton_v8(self):
        """P02.V8 on every enumerated row: lengths, chronological order, no two adjacent gap blocks, sum n."""
        for r in self.rows():
            sk = skeleton(r)
            w = fit(r, FitMode.G).lattice.width
            spans = group_spans(r)
            self.assertEqual(sum(b.length for b in sk.blocks), sk.chain.n)
            self.assertEqual(sk.chain.n, (spans[-1].end - spans[0].start) / w)
            self.assertEqual(tuple(b.length for b in sk.blocks), sk.chain.composition)
            self.assertEqual([b.group_index for b in sk.blocks if b.kind == "group"], list(range(len(spans))))
            expected, t = [], spans[0].start                                      # independent walk in u
            for s in spans:
                if s.start > t:
                    expected.append(("gap", (s.start - t) / w))
                expected.append(("group", (s.end - s.start) / w))
                t = s.end
            self.assertEqual([(b.kind, b.length) for b in sk.blocks], expected)
            for a, b in zip(sk.blocks, sk.blocks[1:]):
                self.assertFalse(a.kind == b.kind == "gap")


def math_gcd(values):
    import math
    return math.gcd(*values)


if __name__ == "__main__":
    unittest.main()
