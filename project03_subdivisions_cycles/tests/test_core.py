"""PROJECT-03 core: hand-stated master examples and oracles that do not call merge.

The gcd oracle scales by the product of the denominators and searches downward for a
common divisor. PROJECT-02's rational_gcd, which this package calls, uses math.lcm and
math.gcd. The two methods are independent.
"""

import math
import unittest
from fractions import Fraction as F

from project01_ordered_units import meet
from project02_uniform_fitting import FitMode, Fitted, Lattice, fit
from project02_uniform_fitting.core import rational_gcd as exported_gcd
from project02_uniform_fitting.tests.test_core import ROW2, ROW3
from project03_subdivisions_cycles import (
    CommonCycle,
    NoCommonCycle,
    merge,
    rational_lcm,
    shared_lines,
)
from project03_subdivisions_cycles.core import rational_gcd as used_gcd


def oracle_gcd(values):
    nonzero = [F(v) for v in values if F(v) != 0]
    if not nonzero:
        raise AssertionError("oracle asked for gcd of only zeros")
    scale = 1
    for value in nonzero:
        scale *= value.denominator
    numbers = [abs(int(value * scale)) for value in nonzero]
    width = min(numbers)
    while any(number % width for number in numbers):
        width -= 1
    return F(width, scale)


def oracle_union(units_a, units_b):
    """Equal-partition boundary union on [lcm], built from sets, not from PROJECT-01."""

    length = units_a * units_b // math.gcd(units_a, units_b)
    cuts = set(range(units_a, length, units_a)) | set(range(units_b, length, units_b))
    points = (0,) + tuple(sorted(cuts)) + (length,)
    return tuple(points[i + 1] - points[i] for i in range(len(points) - 1))


def lattice(width, offset=0):
    return Lattice(F(offset), F(width))


class Reuse(unittest.TestCase):
    def test_the_gcd_is_project02s_function(self):
        self.assertIs(used_gcd, exported_gcd)

    def test_fixture_rows_flow_through_project02_before_the_merger(self):
        left, right = fit(ROW2, FitMode.G).lattice, fit(ROW3, FitMode.G).lattice
        result = merge(left, right)
        self.assertEqual(result.m1, Lattice(0, F(1, 2)))
        self.assertEqual((result.row_units.units_a, result.row_units.units_b), (4, 3))


class MasterExample(unittest.TestCase):
    def setUp(self):
        self.result = merge(lattice(2, 0), lattice(F(3, 2), 1))

    def test_m_b1_coarsest_subdivision(self):
        self.assertEqual(self.result.m1.width, F(1, 2))
        self.assertEqual(self.result.m1.offset, 0)
        self.assertEqual(oracle_gcd((2, F(3, 2), -1)), F(1, 2))

    def test_m_b2_row_units_are_coprime(self):
        self.assertEqual((self.result.row_units.units_a, self.result.row_units.units_b), (4, 3))

    def test_m_b3_shared_cycle(self):
        cycle = self.result.m2
        self.assertIsInstance(cycle, CommonCycle)
        self.assertEqual(cycle.base, 4)
        self.assertEqual(cycle.period, 6)
        self.assertEqual(cycle.length_units, 12)
        self.assertEqual(shared_lines(cycle, 0, 13), (4, 10))

    def test_m_b4_product_identity(self):
        found = {item.name: item for item in self.result.identities}
        self.assertTrue(all(item.applicable and item.holds for item in found.values()))
        self.assertEqual(self.result.m1.width * self.result.period.length, 2 * F(3, 2))

    def test_m_b5_union_is_not_uniform_and_the_meet_is_one_block(self):
        union = self.result.union
        self.assertEqual(union.start, 4)
        self.assertEqual(union.chain.composition, (3, 1, 2, 2, 1, 3))
        self.assertFalse(union.uniform)
        self.assertEqual(union.chain.n, 12)
        self.assertEqual(union.chain.cuts, (3, 4, 6, 8, 9))
        common = meet(12, (4, 8), (3, 6, 9))
        self.assertEqual(common, ())
        self.assertEqual(oracle_union(4, 3), (3, 1, 2, 2, 1, 3))

    def test_m0_common_origin_has_the_same_union_in_row_units(self):
        result = merge(lattice(4), lattice(3))
        self.assertEqual(result.m1, Lattice(0, 1))
        self.assertEqual(result.period.length, 12)
        self.assertEqual(result.m2.length_units, 12)
        self.assertEqual(result.union.chain.composition, (3, 1, 2, 2, 1, 3))
        self.assertEqual(result.union.start, 0)


class NegativeAndCounterexamples(unittest.TestCase):
    def test_n1_incompatible_offset_has_no_common_cycle(self):
        result = merge(lattice(2, 0), lattice(F(3, 2), F(5, 4)))
        self.assertEqual(result.m1.width, F(1, 4))
        self.assertEqual(result.m1.offset, 0)
        self.assertEqual((result.row_units.units_a, result.row_units.units_b), (8, 6))
        self.assertIsInstance(result.m2, NoCommonCycle)
        self.assertEqual(result.period.length, 6)
        self.assertIsNone(result.union)
        found = {item.name: item for item in result.identities}
        self.assertTrue(found["width-product"].applicable and found["width-product"].holds)
        for name in ("m1-product", "coprime-units", "cycle-units"):
            self.assertFalse(found[name].applicable)
            self.assertIsNone(found[name].holds)
        self.assertNotEqual(result.m1.width * result.period.length, 2 * F(3, 2))

    def test_n12_one_unit_makes_the_union_uniform(self):
        result = merge(lattice(F(1, 2)), lattice(F(3, 2)))
        self.assertEqual(result.m1.width, F(1, 2))
        self.assertEqual((result.row_units.units_a, result.row_units.units_b), (1, 3))
        self.assertEqual(result.m2.length_units, 3)
        self.assertEqual(result.union.chain.composition, (1, 1, 1))
        self.assertTrue(result.union.uniform)

    def test_a_start_that_is_not_shared_does_not_erase_the_cycle(self):
        result = merge(lattice(2, 0), lattice(F(3, 2), 1), cycle_start=0)
        self.assertIsInstance(result.m2, CommonCycle)
        self.assertEqual(result.cycle_check.status, "not-shared")
        self.assertTrue(result.cycle_check.on_a)
        self.assertFalse(result.cycle_check.on_b)
        self.assertIsNone(result.union)

    def test_a_shared_start_is_the_union_origin(self):
        # S-1: every master-example time shifted by 4. M2 base in [0, 6) is 2; 8 is shared.
        result = merge(lattice(2, 0), lattice(F(3, 2), F(1, 2)), cycle_start=8)
        self.assertEqual(result.m2.base, 2)
        self.assertEqual(result.cycle_check.status, "shared")
        self.assertEqual(result.union.start, 8)
        self.assertEqual(result.union.chain.composition, (3, 1, 2, 2, 1, 3))

    def test_a_float_start_is_unsupported(self):
        with self.assertRaises(Exception) as caught:
            merge(lattice(2), lattice(3), cycle_start=0.5)
        self.assertEqual(type(caught.exception).__name__, "UnsupportedInput")

    def test_a_fitted_result_is_not_read_by_this_core(self):
        fitted = Fitted("row2.G", FitMode.G, lattice(2, 0), "row2")
        with self.assertRaises(TypeError):
            merge(fitted, lattice(3))

    def test_the_interval_is_checked_even_when_there_is_no_cycle(self):
        absent = merge(lattice(2, 0), lattice(F(3, 2), F(5, 4))).m2
        self.assertIsInstance(absent, NoCommonCycle)
        self.assertEqual(shared_lines(absent, 0, 13), ())
        with self.assertRaises(ValueError):
            shared_lines(absent, 13, 0)
        with self.assertRaises(Exception) as caught:
            shared_lines(absent, 0.0, 1)
        self.assertEqual(type(caught.exception).__name__, "UnsupportedInput")
        present = merge(lattice(2, 0), lattice(F(3, 2), 1)).m2
        with self.assertRaises(ValueError):
            shared_lines(present, 13, 0)

    def test_swapping_the_lattices_does_not_move_m1(self):
        forward = merge(lattice(2, 0), lattice(F(3, 2), 1))
        backward = merge(lattice(F(3, 2), 1), lattice(2, 0))
        self.assertEqual(forward.m1, backward.m1)
        self.assertEqual(forward.m2.base, backward.m2.base)
        self.assertEqual(forward.union.chain.composition, backward.union.chain.composition)


class Exhaustive(unittest.TestCase):
    def test_merge_matches_the_union_oracle_through_30(self):
        for left in range(1, 31):
            for right in range(1, 31):
                result = merge(lattice(left), lattice(right))
                units = (result.row_units.units_a, result.row_units.units_b)
                self.assertEqual(result.union.chain.composition, oracle_union(*units))
                self.assertEqual(result.union.uniform, left % right == 0 or right % left == 0)

    def test_union_uniformity_for_block_counts_through_30(self):
        for left in range(1, 31):
            for right in range(1, 31):
                parts = oracle_union(left, right)
                uniform = len(set(parts)) == 1
                one_divides = left % right == 0 or right % left == 0
                self.assertEqual(uniform, one_divides, (left, right, parts))
                if math.gcd(left, right) == 1:
                    self.assertEqual(uniform, min(left, right) == 1)

    def test_small_rational_lattices_against_the_oracle(self):
        widths = (1, 2, 3, 4, F(1, 2), F(3, 2), F(1, 3), F(2, 3), F(4, 3), F(5, 2))
        for width_a in widths:
            for width_b in widths:
                for offset_a in (0, F(width_a) / 2):
                    for offset_b in (0, F(width_b) / 3):
                        if not 0 <= offset_a < width_a or not 0 <= offset_b < width_b:
                            continue
                        result = merge(lattice(width_a, offset_a), lattice(width_b, offset_b))
                        difference = F(offset_a) - F(offset_b)
                        self.assertEqual(result.m1.width, oracle_gcd((width_a, width_b, difference)))
                        self.assertEqual(result.period.length, rational_lcm(width_a, width_b))
                        self.assertTrue(result.m1.contains(offset_a))
                        self.assertTrue(result.m1.contains(offset_b))
                        self.assertEqual(result.m1.contains(offset_a + width_a), True)
                        width_only = oracle_gcd((width_a, width_b))
                        compatible = (difference / width_only).denominator == 1
                        self.assertEqual(isinstance(result.m2, CommonCycle), compatible)
                        found = {item.name: item for item in result.identities}
                        self.assertTrue(found["width-product"].holds)
                        self.assertEqual(found["m1-product"].applicable, compatible)
                        if compatible:
                            self.assertTrue(all(item.holds for item in found.values()))
                            self.assertEqual(result.union.chain.composition,
                                             oracle_union(result.row_units.units_a, result.row_units.units_b))
                            self.assertTrue(result.m1.contains(result.m2.base))
                            other = Lattice(offset_b, width_b)
                            self.assertTrue(other.contains(result.m2.base))
                        else:
                            self.assertIsNone(result.union)
                            self.assertGreater(math.gcd(result.row_units.units_a, result.row_units.units_b), 1)


if __name__ == "__main__":
    unittest.main()
