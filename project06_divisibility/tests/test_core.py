"""PROJECT-06 core.

The oracles below enumerate divisors, factor pairs, and equal compositions
directly. They do not call the core. Agreement on 1..240, and with the
PROJECT-05 census on 1..12, is a finite exact check. PROOFS.md is the argument
for every positive integer. Neither one replaces the other.
"""

import math
import unittest
from fractions import Fraction

from project01_ordered_units import (
    all_cut_sets,
    count_equal_partitions,
    count_partitions,
    cuts_to_composition,
    divisors,
)
from project05_trajectories import Representation, ShapeClass, census, trajectory
from project06_divisibility import (
    InputError,
    NumberClass,
    Role,
    arithmetic,
    counting,
    verify_affine_census,
)

ENUMERATION_BOUND = 240
CENSUS_BOUND = 12


def oracle_divisors(n):
    return tuple(d for d in range(1, n + 1) if n % d == 0)


def oracle_factors(n):
    factors = []
    rest = n
    prime = 2
    while prime * prime <= rest:
        exponent = 0
        while rest % prime == 0:
            rest //= prime
            exponent += 1
        if exponent:
            factors.append((prime, exponent))
        prime = 3 if prime == 2 else prime + 2
    if rest > 1:
        factors.append((rest, 1))
    return tuple(factors)


def oracle(n):
    """Direct trial enumeration. This function does not import the core."""
    listed = oracle_divisors(n)
    factors = oracle_factors(n)
    pairs = tuple((d, n // d) for d in listed)
    coprime = tuple((a, b) for a, b in pairs if math.gcd(a, b) == 1)
    squares = []
    for a, b in pairs:
        d = math.gcd(a, b)
        squares.append((d, a // d, b // d))
    square_divisors = tuple(d for d in range(1, n + 1) if d * d <= n and n % (d * d) == 0)
    omega = len(factors)
    big_b = 1 << omega
    terms = tuple((d, n // (d * d), 1 << len(oracle_factors(n // (d * d)))) for d in square_divisors)
    squarefree = factors == () or all(exponent == 1 for _, exponent in factors)
    if n == 1:
        classification = NumberClass.UNIT
    elif len(listed) == 2:
        classification = NumberClass.PRIME
    else:
        classification = NumberClass.COMPOSITE
    return {
        "divisors": listed,
        "factors": factors,
        "pairs": pairs,
        "coprime": coprime,
        "squares": tuple(squares),
        "terms": terms,
        "tau": len(listed),
        "omega": omega,
        "B": big_b,
        "squarefree": squarefree,
        "classification": classification,
        "sum_b": sum(term[2] for term in terms),
    }


def equal_composition_count(n):
    count = 0
    for cuts in all_cut_sets(n):
        parts = cuts_to_composition(n, cuts)
        if all(part == parts[0] for part in parts):
            count += 1
    return count


class MasterExample(unittest.TestCase):
    def test_terminal_count_six(self):
        report = counting(6)
        self.assertEqual(report.divisors, (1, 2, 3, 6))
        self.assertEqual(report.classification, NumberClass.COMPOSITE)
        self.assertEqual(report.tau, 4)
        self.assertEqual(report.omega, 2)
        self.assertEqual(report.prime_powers, ((2, 1), (3, 1)))
        self.assertEqual(report.B, 4)
        self.assertTrue(report.squarefree)
        self.assertEqual(report.B, report.tau)
        self.assertEqual(report.affine_structures, ((1, 6), (2, 3), (3, 2), (6, 1)))
        self.assertEqual(report.coprime_pairs, report.factor_pairs)

    def test_cycle_count_twelve(self):
        report = counting(12)
        self.assertEqual(report.divisors, (1, 2, 3, 4, 6, 12))
        self.assertEqual(report.tau, 6)
        self.assertEqual(report.omega, 2)
        self.assertEqual(report.B, 4)
        self.assertFalse(report.squarefree)
        self.assertEqual(report.coprime_pairs, ((1, 12), (3, 4), (4, 3), (12, 1)))
        self.assertEqual(
            report.square_factors,
            ((1, 1, 12), (2, 1, 3), (1, 3, 4), (1, 4, 3), (2, 3, 1), (1, 12, 1)),
        )
        self.assertEqual(sum(1 for d, _, _ in report.square_factors if d == 1), 4)
        self.assertEqual(sum(1 for d, _, _ in report.square_factors if d == 2), 2)
        self.assertEqual(tuple((term.d, term.argument, term.B) for term in report.square_terms), ((1, 12, 4), (2, 3, 2)))
        self.assertEqual(sum(term.B for term in report.square_terms), report.tau)

    def test_row_units_four_and_three(self):
        four, three = counting(4), counting(3)
        self.assertEqual(four.divisors, (1, 2, 4))
        self.assertEqual(four.classification, NumberClass.COMPOSITE)
        self.assertEqual((four.tau, four.omega, four.B, four.squarefree), (3, 1, 2, False))
        self.assertEqual(three.divisors, (1, 3))
        self.assertEqual(three.classification, NumberClass.PRIME)
        self.assertEqual((three.tau, three.omega, three.B, three.squarefree), (2, 1, 2, True))

    def test_pair_four_three_is_a_coprime_pair_of_twelve(self):
        result = arithmetic(
            (
                ("n1", 6, Role.TERMINAL_COUNT),
                ("ell", 12, Role.CYCLE_COUNT),
                ("m", 4, Role.ROW_UNITS),
                ("n", 3, Role.ROW_UNITS),
            ),
            pairs=(("row-pair", "m", "n"),),
        )
        check = result.pair_checks[0]
        self.assertTrue(check.coprime)
        self.assertEqual(check.product, 12)
        self.assertEqual(check.product_integer_id, "ell")
        self.assertTrue(check.is_coprime_pair_of_product)
        self.assertIn((4, 3), result.counting_of("ell").coprime_pairs)
        self.assertEqual(result.counting_of("n1").affine_structures, ((1, 6), (2, 3), (3, 2), (6, 1)))

    def test_affine_census_of_the_master_integers(self):
        for value in (6, 12, 4, 3):
            agreement = verify_affine_census(value)
            self.assertTrue(agreement.agrees)
            self.assertEqual(agreement.affine_census, agreement.tau)


class Identities(unittest.TestCase):
    def test_one_is_the_unit(self):
        report = counting(1)
        self.assertEqual(report.classification, NumberClass.UNIT)
        self.assertNotEqual(report.classification, NumberClass.PRIME)
        self.assertNotEqual(report.classification, NumberClass.COMPOSITE)
        self.assertEqual(report.divisors, (1,))
        self.assertEqual(report.prime_powers, ())
        self.assertEqual((report.tau, report.omega, report.B), (1, 0, 1))
        self.assertTrue(report.squarefree)
        self.assertEqual(report.factor_pairs, ((1, 1),))
        self.assertEqual(report.coprime_pairs, ((1, 1),))
        self.assertEqual(report.square_factors, ((1, 1, 1),))
        self.assertEqual(tuple((term.d, term.argument, term.B) for term in report.square_terms), ((1, 1, 1),))

    def test_eight_splits_into_two_square_terms(self):
        report = counting(8)
        self.assertEqual(report.tau, 4)
        self.assertEqual(report.B, 2)
        self.assertEqual(tuple((term.d, term.argument, term.B) for term in report.square_terms), ((1, 8, 2), (2, 2, 2)))
        self.assertEqual(sum(term.B for term in report.square_terms), 4)

    def test_enumeration_matches_the_formulas_through_the_bound(self):
        for n in range(1, ENUMERATION_BOUND + 1):
            report = counting(n)
            direct = oracle(n)
            self.assertEqual(report.divisors, direct["divisors"])
            self.assertEqual(report.divisors, divisors(n))
            self.assertEqual(report.tau, count_equal_partitions(n))
            self.assertEqual(report.prime_powers, direct["factors"])
            self.assertEqual(report.factor_pairs, direct["pairs"])
            self.assertEqual(report.coprime_pairs, direct["coprime"])
            self.assertEqual(report.square_factors, direct["squares"])
            self.assertEqual(tuple((term.d, term.argument, term.B) for term in report.square_terms), direct["terms"])
            self.assertEqual(report.B, direct["B"])
            self.assertEqual(report.B, len(direct["coprime"]))
            self.assertEqual(report.tau, direct["sum_b"])
            self.assertEqual(report.squarefree, direct["squarefree"])
            self.assertEqual(report.classification, direct["classification"])
            self.assertLessEqual(report.B, report.tau)
            self.assertEqual(report.squarefree, report.B == report.tau)

    def test_census_and_equal_compositions_agree_through_the_census_bound(self):
        for n in range(1, CENSUS_BOUND + 1):
            agreement = verify_affine_census(n)
            rows = census(n)
            affine = next(row.count for row in rows if row.classification is ShapeClass.AFFINE)
            self.assertTrue(agreement.agrees)
            self.assertEqual(affine, count_equal_partitions(n))
            self.assertEqual(affine, equal_composition_count(n))
            self.assertEqual(sum(row.count for row in rows), count_partitions(n))
            self.assertEqual(count_partitions(n), 1 << (n - 1))


class Counterexamples(unittest.TestCase):
    def test_a_prime_total_does_not_force_an_affine_polygon(self):
        report = counting(5)
        shape = trajectory((3, 2), n1=5)
        self.assertEqual(report.classification, NumberClass.PRIME)
        self.assertEqual(report.tau, 2)
        self.assertEqual(report.affine_structures, ((1, 5), (5, 1)))
        self.assertEqual(shape.shape(Representation.POLYGON).classification, ShapeClass.CONVEX)
        self.assertEqual(count_partitions(5), 16)
        self.assertGreater(count_partitions(5), report.tau)

    def test_a_product_alone_is_not_a_coprime_pair(self):
        result = arithmetic(
            (("m", 2, Role.ROW_UNITS), ("n", 6, Role.ROW_UNITS), ("ell", 12, Role.CYCLE_COUNT)),
            pairs=(("shared-factor", "m", "n"),),
        )
        check = result.pair_checks[0]
        self.assertFalse(check.coprime)
        self.assertEqual(check.product, 12)
        self.assertEqual(check.product_integer_id, "ell")
        self.assertFalse(check.is_coprime_pair_of_product)
        self.assertNotIn((2, 6), result.counting_of("ell").coprime_pairs)

    def test_without_one_cycle_count_the_conditional_fields_stay_empty(self):
        result = arithmetic(
            (("m", 8, Role.ROW_UNITS), ("n", 3, Role.OTHER)),
            pairs=(("widths", "m", "n"),),
        )
        check = result.pair_checks[0]
        self.assertTrue(check.coprime)
        self.assertEqual(check.product, 24)
        self.assertIsNone(check.product_integer_id)
        self.assertIsNone(check.is_coprime_pair_of_product)

    def test_two_cycle_counts_of_the_same_product_are_not_chosen_between(self):
        result = arithmetic(
            (
                ("m", 4, Role.ROW_UNITS),
                ("n", 3, Role.ROW_UNITS),
                ("ell-a", 12, Role.CYCLE_COUNT),
                ("ell-b", 12, Role.CYCLE_COUNT),
            ),
            pairs=(("row-pair", "m", "n"),),
        )
        check = result.pair_checks[0]
        self.assertTrue(check.coprime)
        self.assertIsNone(check.product_integer_id)
        self.assertIsNone(check.is_coprime_pair_of_product)

    def test_the_same_value_keeps_two_roles_apart(self):
        result = arithmetic(
            (("n1", 6, Role.TERMINAL_COUNT), ("other-six", 6, Role.OTHER)),
        )
        self.assertEqual(result.counting_of("n1").divisors, result.counting_of("other-six").divisors)
        self.assertEqual([row.integer_id for row in result.divisors if row.d == 1], ["n1", "other-six"])

    def test_finite_squarefree_count_is_only_a_count(self):
        counted = sum(1 for n in range(1, 101) if counting(n).squarefree)
        direct = sum(1 for n in range(1, 101) if oracle(n)["squarefree"])
        self.assertEqual(counted, direct)
        self.assertIsInstance(counted, int)


class Errors(unittest.TestCase):
    def test_non_positive_and_non_integer_values(self):
        for value in (0, -3, True, False, 6.0, "6", Fraction(6, 1)):
            with self.assertRaises(InputError):
                counting(value)

    def test_duplicate_and_unknown_ids(self):
        with self.assertRaises(InputError):
            arithmetic((("n", 6, Role.TERMINAL_COUNT), ("n", 12, Role.CYCLE_COUNT)))
        with self.assertRaises(InputError):
            arithmetic((("n", 6, Role.TERMINAL_COUNT),), pairs=(("p", "n", "missing"),))
        with self.assertRaises(InputError):
            arithmetic(())
        with self.assertRaises(InputError):
            arithmetic((("n", 6, "width-ratio"),))
        with self.assertRaises(InputError):
            arithmetic((("", 6, Role.OTHER),))
