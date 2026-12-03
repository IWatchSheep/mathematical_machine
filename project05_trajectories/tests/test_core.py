"""PROJECT-05 core: hand-stated samples, and oracles that do not use second differences.

The part-order oracle follows 02 Proposition 13: equal, non-increasing, non-decreasing,
or neither. The census oracle follows 06 Proposition 5.4 from that order, from
PROJECT-01's equal-partition count, and from PROJECT-01's composition count.
"""

import unittest
from decimal import Decimal
from fractions import Fraction as F

from project01_ordered_units import (
    all_cut_sets,
    composition_to_cuts,
    count_equal_partitions,
    count_partitions,
    cuts_to_composition,
)
from project02_uniform_fitting import FitMode, Lattice, UnsupportedInput, exact
from project02_uniform_fitting.tests.test_core import ROW2, ROW3
from project03_subdivisions_cycles import merge
from project04_row1_boundaries import Phase, Piece, PlacedRow, TerminalStatus, row1
from project05_trajectories import (
    Representation,
    ShapeClass,
    UnsupportedInput as ReexportedUnsupported,
    census,
    classify_samples,
    refine,
    trajectory,
)


def compositions(n):
    return [cuts_to_composition(n, cuts) for cuts in all_cut_sets(n)]


def part_class(parts):
    """02 Proposition 13, read from the parts. No sample is formed."""
    if all(part == parts[0] for part in parts):
        return ShapeClass.AFFINE
    if all(parts[index] >= parts[index + 1] for index in range(len(parts) - 1)):
        return ShapeClass.CONVEX
    if all(parts[index] <= parts[index + 1] for index in range(len(parts) - 1)):
        return ShapeClass.CONCAVE
    return ShapeClass.MIXED


def monotone_counts(n):
    counts = {ShapeClass.AFFINE: 0, ShapeClass.CONVEX: 0, ShapeClass.CONCAVE: 0, ShapeClass.MIXED: 0}
    for parts in compositions(n):
        counts[part_class(parts)] += 1
    return counts


def low_count(heights, threshold):
    return sum(1 for height in heights if height < threshold)


class Reuse(unittest.TestCase):
    def test_unsupported_input_is_the_project02_class(self):
        self.assertIs(ReexportedUnsupported, UnsupportedInput)

    def test_knots_restore_the_project01_cuts(self):
        result = trajectory((2, 2, 2))
        total, cuts = composition_to_cuts((2, 2, 2))
        self.assertEqual(total, 6)
        self.assertEqual(tuple(knot.column for knot in result.knots), (0,) + cuts + (total,))

    def test_exact_rational_gate_rejects_a_float_height(self):
        with self.assertRaises(UnsupportedInput):
            exact(0.5, "height")
        with self.assertRaises(UnsupportedInput):
            classify_samples((0, 0.5, 1))


class MasterExample(unittest.TestCase):
    def test_m_d1_equal_parts(self):
        result = trajectory((2, 2, 2), n1=6, curve_id="M")
        self.assertEqual(result.curve.n1, 6)
        self.assertEqual(
            [(knot.j, knot.column, knot.height) for knot in result.knots],
            [(0, 0, F(0)), (1, 2, F(1, 3)), (2, 4, F(2, 3)), (3, 6, F(1))],
        )
        self.assertEqual(
            result.heights(Representation.POLYGON),
            (F(0), F(1, 6), F(1, 3), F(1, 2), F(2, 3), F(5, 6), F(1)),
        )
        self.assertEqual(result.differences(Representation.POLYGON), (F(0), F(0), F(0), F(0), F(0)))
        self.assertIs(result.shape(Representation.POLYGON).classification, ShapeClass.AFFINE)
        self.assertEqual(
            result.heights(Representation.STAIRCASE),
            (F(0), F(0), F(1, 3), F(1, 3), F(2, 3), F(2, 3), F(1)),
        )
        self.assertEqual(
            result.differences(Representation.STAIRCASE),
            (F(1, 3), F(-1, 3), F(1, 3), F(-1, 3), F(1, 3)),
        )
        self.assertIs(result.shape(Representation.STAIRCASE).classification, ShapeClass.MIXED)

    def test_m_d2_single_columns(self):
        result = trajectory((1, 1, 1, 1, 1, 1))
        straight = tuple(F(index, 6) for index in range(7))
        self.assertEqual(result.heights(Representation.POLYGON), straight)
        self.assertEqual(result.heights(Representation.STAIRCASE), straight)
        self.assertIs(result.shape(Representation.POLYGON).classification, ShapeClass.AFFINE)
        self.assertIs(result.shape(Representation.STAIRCASE).classification, ShapeClass.AFFINE)

    def test_m_d3_convex(self):
        result = trajectory((3, 2, 1))
        self.assertEqual(
            result.heights(Representation.POLYGON),
            (F(0), F(1, 9), F(2, 9), F(1, 3), F(1, 2), F(2, 3), F(1)),
        )
        self.assertEqual(result.differences(Representation.POLYGON), (F(0), F(0), F(1, 18), F(0), F(1, 6)))
        self.assertIs(result.shape(Representation.POLYGON).classification, ShapeClass.CONVEX)
        self.assertIs(result.shape(Representation.STAIRCASE).classification, ShapeClass.MIXED)

    def test_m_d4_concave(self):
        result = trajectory((1, 2, 3))
        self.assertEqual(
            result.heights(Representation.POLYGON),
            (F(0), F(1, 3), F(1, 2), F(2, 3), F(7, 9), F(8, 9), F(1)),
        )
        self.assertIs(result.shape(Representation.POLYGON).classification, ShapeClass.CONCAVE)
        self.assertIs(result.shape(Representation.STAIRCASE).classification, ShapeClass.MIXED)

    def test_m_d5_mixed(self):
        result = trajectory((2, 1, 3))
        self.assertEqual(
            result.heights(Representation.POLYGON),
            (F(0), F(1, 6), F(1, 3), F(2, 3), F(7, 9), F(8, 9), F(1)),
        )
        self.assertIs(result.shape(Representation.POLYGON).classification, ShapeClass.MIXED)
        self.assertIs(result.shape(Representation.STAIRCASE).classification, ShapeClass.MIXED)

    def test_m_d6_refinement(self):
        grown = refine((2, 2, 2), 2, n1=6)
        self.assertEqual(grown.refined.curve.composition, (4, 4, 4))
        self.assertEqual(grown.refined.curve.n1, 12)
        self.assertTrue(grown.polygon_class_same)
        self.assertIs(grown.refined.shape(Representation.POLYGON).classification, ShapeClass.AFFINE)
        self.assertTrue(grown.staircase_class_same)
        changed = refine((1, 1, 1, 1, 1, 1), 2)
        self.assertEqual(changed.refined.curve.composition, (2, 2, 2, 2, 2, 2))
        self.assertTrue(changed.polygon_class_same)
        self.assertFalse(changed.staircase_class_same)
        self.assertIs(changed.original.shape(Representation.STAIRCASE).classification, ShapeClass.AFFINE)
        self.assertIs(changed.refined.shape(Representation.STAIRCASE).classification, ShapeClass.MIXED)

    def test_m_d7_census_of_six(self):
        rows = {row.classification: row.count for row in census(6)}
        self.assertEqual(rows, {
            ShapeClass.AFFINE: 4,
            ShapeClass.CONVEX: 7,
            ShapeClass.CONCAVE: 7,
            ShapeClass.MIXED: 14,
        })
        self.assertEqual(sum(rows.values()), 32)


class Counterexamples(unittest.TestCase):
    def test_one_two_one_is_mixed(self):
        self.assertIs(trajectory((1, 2, 1)).shape(Representation.POLYGON).classification, ShapeClass.MIXED)

    def test_refining_one_one_changes_the_staircase(self):
        changed = refine((1, 1), 2)
        self.assertEqual(changed.original.heights(Representation.STAIRCASE), (F(0), F(1, 2), F(1)))
        self.assertEqual(changed.refined.heights(Representation.STAIRCASE), (F(0), F(0), F(1, 2), F(1, 2), F(1)))
        self.assertEqual(changed.refined.differences(Representation.STAIRCASE), (F(1, 2), F(-1, 2), F(1, 2)))
        self.assertTrue(changed.polygon_class_same)
        self.assertFalse(changed.staircase_class_same)

    def test_refining_one_part_changes_affine_staircase_to_convex(self):
        changed = refine((1,), 2)
        self.assertIs(changed.refined.shape(Representation.STAIRCASE).classification, ShapeClass.CONVEX)
        self.assertFalse(changed.staircase_class_same)
        self.assertTrue(changed.polygon_class_same)

    def test_n8_prime_total_can_be_convex(self):
        result = trajectory((3, 2), n1=5)
        self.assertIs(result.shape(Representation.POLYGON).classification, ShapeClass.CONVEX)
        intermediate = [parts for parts in compositions(5) if len(parts) not in (1, 5)]
        self.assertTrue(intermediate)
        for parts in intermediate:
            self.assertIsNot(trajectory(parts).shape(Representation.POLYGON).classification, ShapeClass.AFFINE)

    def test_reversal_exchanges_convex_and_concave(self):
        forward = trajectory((3, 2, 1)).heights(Representation.POLYGON)
        backward = trajectory((1, 2, 3)).heights(Representation.POLYGON)
        self.assertEqual(backward, tuple(1 - height for height in reversed(forward)))

    def test_convexity_does_not_imply_increase(self):
        self.assertIs(classify_samples((1, 0, 1)), ShapeClass.CONVEX)

    def test_counterexample_15_2_counts_can_be_equal(self):
        affine = (F(0), F(1, 4), F(1, 2), F(3, 4), F(1))
        curved = (F(0), F(1, 5), F(2, 5), F(7, 10), F(1))
        self.assertIs(classify_samples(affine), ShapeClass.AFFINE)
        self.assertIs(classify_samples(curved), ShapeClass.CONVEX)
        self.assertEqual(low_count(affine, F(9, 10)), 4)
        self.assertEqual(low_count(curved, F(9, 10)), 4)
        self.assertEqual(low_count((F(0), F(1, 2), F(1)), F(1, 2)), 1)
        self.assertEqual(low_count((F(0), F(2, 5), F(1)), F(1, 2)), 2)


class Boundaries(unittest.TestCase):
    def test_one_column_has_no_second_difference(self):
        result = trajectory((1,))
        self.assertEqual(result.heights(Representation.POLYGON), (F(0), F(1)))
        self.assertEqual(result.heights(Representation.STAIRCASE), (F(0), F(1)))
        self.assertEqual(result.second_differences, ())
        self.assertIs(result.shape(Representation.POLYGON).classification, ShapeClass.AFFINE)
        self.assertIs(result.shape(Representation.STAIRCASE).classification, ShapeClass.AFFINE)

    def test_one_part_is_an_affine_polygon_and_a_convex_staircase(self):
        result = trajectory((6,))
        self.assertEqual(result.heights(Representation.POLYGON), tuple(F(index, 6) for index in range(7)))
        self.assertEqual(result.heights(Representation.STAIRCASE), (F(0), F(0), F(0), F(0), F(0), F(0), F(1)))
        self.assertIs(result.shape(Representation.POLYGON).classification, ShapeClass.AFFINE)
        self.assertIs(result.shape(Representation.STAIRCASE).classification, ShapeClass.CONVEX)

    def test_factor_one_keeps_both_classes(self):
        same = refine((3, 2, 1), 1)
        self.assertEqual(same.refined.curve.composition, (3, 2, 1))
        self.assertTrue(same.polygon_class_same)
        self.assertTrue(same.staircase_class_same)

    def test_schema_errors(self):
        with self.assertRaises(ValueError):
            trajectory(())
        with self.assertRaises(ValueError):
            trajectory((0,))
        with self.assertRaises(ValueError):
            trajectory((-1, 2))
        with self.assertRaises(ValueError):
            trajectory((2, 2), n1=5)
        with self.assertRaises(ValueError):
            trajectory((2, 2), n1=0)
        with self.assertRaises(ValueError):
            trajectory((2, 2), curve_id="")
        with self.assertRaises(ValueError):
            refine((1, 1), 0)
        with self.assertRaises(ValueError):
            refine((1, 1), -3)
        with self.assertRaises(ValueError):
            census(0)
        with self.assertRaises(ValueError):
            classify_samples((F(0),))

    def test_unsupported_values_are_not_treated_as_impossible(self):
        for value in (1.0, True, Decimal(1), "1", F(1)):
            with self.assertRaises(UnsupportedInput):
                trajectory((value,))
            with self.assertRaises(UnsupportedInput):
                refine((1, 1), value)
            with self.assertRaises(UnsupportedInput):
                census(value)
        with self.assertRaises(UnsupportedInput):
            trajectory((1, 1), n1=2.0)
        with self.assertRaises(UnsupportedInput):
            classify_samples((0, Decimal("1")))


class CensusIdentities(unittest.TestCase):
    expected = {
        1: (1, 0, 0, 0),
        2: (2, 0, 0, 0),
        3: (2, 1, 1, 0),
        4: (3, 2, 2, 1),
        5: (2, 5, 5, 4),
        6: (4, 7, 7, 14),
        7: (2, 13, 13, 36),
    }

    def test_hand_counts_through_seven(self):
        order = (ShapeClass.AFFINE, ShapeClass.CONVEX, ShapeClass.CONCAVE, ShapeClass.MIXED)
        for n, expected in self.expected.items():
            rows = tuple(row.count for row in census(n))
            self.assertEqual(rows, expected, n)
            self.assertEqual(dict(zip(order, expected)), monotone_counts(n))

    def test_identities_through_ten(self):
        for n in range(1, 11):
            rows = {row.classification: row.count for row in census(n)}
            ordered = monotone_counts(n)
            self.assertEqual(sum(rows.values()), count_partitions(n))
            self.assertEqual(rows[ShapeClass.AFFINE], count_equal_partitions(n))
            self.assertEqual(rows[ShapeClass.AFFINE] + rows[ShapeClass.CONVEX],
                             ordered[ShapeClass.AFFINE] + ordered[ShapeClass.CONVEX])
            self.assertEqual(rows[ShapeClass.AFFINE] + rows[ShapeClass.CONCAVE],
                             ordered[ShapeClass.AFFINE] + ordered[ShapeClass.CONCAVE])
            self.assertEqual(rows, ordered)

    def test_the_only_mixed_composition_of_four_is_one_two_one(self):
        mixed = [parts for parts in compositions(4) if part_class(parts) is ShapeClass.MIXED]
        self.assertEqual(mixed, [(1, 2, 1)])


class Invariants(unittest.TestCase):
    def test_polygon_class_matches_the_part_order(self):
        for n in range(1, 9):
            for parts in compositions(n):
                result = trajectory(parts)
                polygon = result.heights(Representation.POLYGON)
                stair = result.heights(Representation.STAIRCASE)
                self.assertEqual(polygon[0], 0)
                self.assertEqual(polygon[-1], 1)
                self.assertEqual(stair[0], 0)
                self.assertEqual(stair[-1], 1)
                self.assertTrue(all(polygon[index] <= polygon[index + 1] for index in range(n)))
                self.assertTrue(all(stair[index] <= stair[index + 1] for index in range(n)))
                self.assertIs(result.shape(Representation.POLYGON).classification, part_class(parts))
                affine = result.shape(Representation.STAIRCASE).classification is ShapeClass.AFFINE
                self.assertEqual(affine, all(part == 1 for part in parts))
                if part_class(parts) in (ShapeClass.AFFINE, ShapeClass.CONVEX):
                    self.assertTrue(all(polygon[index] <= F(index, n) for index in range(n + 1)))

    def test_refinement_preserves_the_polygon_and_its_samples(self):
        for n in range(1, 7):
            for parts in compositions(n):
                for factor in (1, 2, 3):
                    grown = refine(parts, factor)
                    self.assertTrue(grown.polygon_class_same)
                    original = grown.original.heights(Representation.POLYGON)
                    refined = grown.refined.heights(Representation.POLYGON)
                    self.assertEqual(tuple(refined[factor * index] for index in range(n + 1)), original)


class Row1Count(unittest.TestCase):
    def test_fixture_m_and_its_refinement_use_the_accepted_count(self):
        rows = (PlacedRow(ROW2, Phase.A), PlacedRow(ROW3, Phase.B))
        piece = Piece("M", 0, 13, 10, 10, 13)
        coarse = merge(fit_row(ROW2).lattice, fit_row(ROW3).lattice).m1
        self.assertEqual(coarse, Lattice(0, F(1, 2)))
        terminal = row1(coarse, FitMode.G, rows, piece).terminal
        self.assertIs(terminal.status, TerminalStatus.VALID)
        self.assertEqual(terminal.n1, 6)
        master = trajectory((2, 2, 2), n1=terminal.n1)
        self.assertIs(master.shape(Representation.POLYGON).classification, ShapeClass.AFFINE)
        fine = row1(Lattice(0, F(1, 4)), FitMode.G, rows, piece).terminal
        self.assertIs(fine.status, TerminalStatus.VALID)
        self.assertEqual(fine.n1, 12)
        grown = refine((2, 2, 2), 2, n1=terminal.n1)
        self.assertEqual(grown.refined.curve.n1, fine.n1)
        self.assertTrue(grown.polygon_class_same)


def fit_row(row):
    from project02_uniform_fitting import fit
    return fit(row, FitMode.G)


if __name__ == "__main__":
    unittest.main()
