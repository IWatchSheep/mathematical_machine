"""Tests for PROJECT-01.

The oracles below are written independently of core.py: they use different
algorithms (recursion, itertools.combinations, block walking, brute-force
lattice search) and hand-written tables, never the functions under test.
"""

import itertools
import unittest
from fractions import Fraction

from project01_ordered_units import (
    SegmentedChain,
    all_cut_sets,
    composition_to_cuts,
    count_equal_partitions,
    count_partitions,
    cuts_to_composition,
    divisors,
    equal_block_length,
    equal_partition_cuts,
    equal_partitions,
    is_equal_partition,
    join,
    meet,
    refines,
    validate_composition,
    validate_cuts,
    validate_n,
)

N_RANGE = range(1, 9)  # N = 1..8, as required by the assignment

# ---------------------------------------------------------------- oracles

# Hand-written divisor table (not computed).
HAND_DIVISORS = {
    1: (1,),
    2: (1, 2),
    3: (1, 3),
    4: (1, 2, 4),
    5: (1, 5),
    6: (1, 2, 3, 6),
    7: (1, 7),
    8: (1, 2, 4, 8),
}


def oracle_compositions(n):
    """All compositions of n by recursion on the first part."""
    if n == 0:
        return [()]
    result = []
    for first in range(1, n + 1):
        for rest in oracle_compositions(n - first):
            result.append((first,) + rest)
    return result


def oracle_cut_subsets(n):
    """All subsets of 1..n-1 via itertools.combinations, by size."""
    positions = range(1, n)
    return [c for r in range(n) for c in itertools.combinations(positions, r)]


def oracle_composition_of(n, cuts):
    """Block lengths by walking the units 1..n and counting until each cut."""
    cut_set = set(cuts)
    blocks, length = [], 0
    for unit in range(1, n + 1):
        length += 1
        if unit in cut_set or unit == n:
            blocks.append(length)
            length = 0
    return tuple(blocks)


def oracle_refines(finer_comp, coarser_comp):
    """True iff every coarser block is a sum of consecutive finer blocks."""
    i = 0
    for target in coarser_comp:
        acc = 0
        while acc < target:
            acc += finer_comp[i]
            i += 1
        if acc != target:
            return False
    return i == len(finer_comp)


def comp(n, cuts):
    return oracle_composition_of(n, cuts)


# ---------------------------------------------------------------- tests


class TestHandExamples(unittest.TestCase):
    def test_assignment_example(self):
        # N = 6, K = {2, 4}, C = (2, 2, 2)
        self.assertEqual(cuts_to_composition(6, {2, 4}), (2, 2, 2))
        self.assertEqual(composition_to_cuts((2, 2, 2)), (6, (2, 4)))
        chain = SegmentedChain(6, [4, 2])
        self.assertEqual(chain.cuts, (2, 4))
        self.assertTrue(chain.is_equal())
        self.assertEqual(chain.block_length(), 2)
        self.assertEqual(chain.block_count, 3)

    def test_all_partitions_of_4_by_hand(self):
        expected = {
            (): (4,),
            (1,): (1, 3),
            (2,): (2, 2),
            (3,): (3, 1),
            (1, 2): (1, 1, 2),
            (1, 3): (1, 2, 1),
            (2, 3): (2, 1, 1),
            (1, 2, 3): (1, 1, 1, 1),
        }
        got = {k: cuts_to_composition(4, k) for k in all_cut_sets(4)}
        self.assertEqual(got, expected)

    def test_n_equals_1(self):
        self.assertEqual(list(all_cut_sets(1)), [()])
        self.assertEqual(cuts_to_composition(1, ()), (1,))
        self.assertEqual(composition_to_cuts([1]), (1, ()))
        self.assertEqual(count_partitions(1), 1)
        self.assertEqual(count_equal_partitions(1), 1)
        self.assertTrue(is_equal_partition(1, []))

    def test_unequal_is_valid_but_not_uniform(self):
        chain = SegmentedChain.from_composition((1, 2, 1))
        self.assertEqual(chain.n, 4)
        self.assertFalse(chain.is_equal())
        self.assertIsNone(chain.block_length())

    def test_study_union_example_4_and_3_on_12(self):
        # 06 §8 / 05 Prop. 6.1: K_4 ∪ K_3 on [12] gives [3,1,2,2,1,3]; meet is empty.
        k4, k3 = equal_partition_cuts(12, 4), equal_partition_cuts(12, 3)
        self.assertEqual(cuts_to_composition(12, join(12, k4, k3)), (3, 1, 2, 2, 1, 3))
        self.assertFalse(is_equal_partition(12, join(12, k4, k3)))
        self.assertEqual(meet(12, k4, k3), ())

    def test_refinement_is_reflexive_and_by_inclusion(self):
        self.assertTrue(refines(6, (2, 4), (2, 4)))
        self.assertTrue(refines(6, (1, 2, 3, 4, 5), (2, 4)))
        self.assertFalse(refines(6, (2, 4), (3,)))
        self.assertTrue(refines(6, (2, 4), ()))


class TestExhaustive(unittest.TestCase):
    """Every N in 1..8, against the independent oracles."""

    def test_cut_enumeration_matches_oracle(self):
        for n in N_RANGE:
            with self.subTest(n=n):
                got = list(all_cut_sets(n))
                self.assertEqual(len(got), len(set(got)))  # no repeats
                self.assertEqual(set(got), set(oracle_cut_subsets(n)))

    def test_bijection_cuts_compositions(self):
        for n in N_RANGE:
            with self.subTest(n=n):
                images = [cuts_to_composition(n, k) for k in oracle_cut_subsets(n)]
                # injective and onto the independently enumerated compositions
                self.assertEqual(len(images), len(set(images)))
                self.assertEqual(set(images), set(oracle_compositions(n)))

    def test_round_trips(self):
        for n in N_RANGE:
            for k in oracle_cut_subsets(n):
                with self.subTest(n=n, cuts=k):
                    c = cuts_to_composition(n, k)
                    self.assertEqual(c, oracle_composition_of(n, k))
                    self.assertEqual(composition_to_cuts(c), (n, k))
            for c in oracle_compositions(n):
                with self.subTest(n=n, composition=c):
                    m, k = composition_to_cuts(c)
                    self.assertEqual(m, n)
                    self.assertEqual(cuts_to_composition(m, k), c)

    def test_positivity_and_total_length(self):
        for n in N_RANGE:
            for k in all_cut_sets(n):
                with self.subTest(n=n, cuts=k):
                    c = cuts_to_composition(n, k)
                    self.assertTrue(all(isinstance(b, int) and b >= 1 for b in c))
                    self.assertEqual(sum(c), n)
                    self.assertEqual(len(c), len(k) + 1)

    def test_partition_count(self):
        for n in N_RANGE:
            with self.subTest(n=n):
                self.assertEqual(count_partitions(n), 2 ** (n - 1))
                self.assertEqual(len(oracle_compositions(n)), 2 ** (n - 1))
                self.assertEqual(sum(1 for _ in all_cut_sets(n)), count_partitions(n))

    def test_equal_partitions_against_divisors(self):
        for n in N_RANGE:
            with self.subTest(n=n):
                self.assertEqual(divisors(n), HAND_DIVISORS[n])
                # block lengths of equal compositions found by brute force
                equal_lengths = sorted(
                    c[0] for c in oracle_compositions(n) if len(set(c)) == 1
                )
                self.assertEqual(tuple(equal_lengths), HAND_DIVISORS[n])
                # classifier agrees on every partition
                for k in oracle_cut_subsets(n):
                    c = comp(n, k)
                    expected_d = c[0] if len(set(c)) == 1 else None
                    self.assertEqual(equal_block_length(n, k), expected_d)
                    self.assertEqual(is_equal_partition(n, k), expected_d is not None)
                # constructor K_d and the list of equal partitions
                parts = equal_partitions(n)
                self.assertEqual(len(parts), len(HAND_DIVISORS[n]))
                self.assertEqual(count_equal_partitions(n), len(HAND_DIVISORS[n]))
                for d, chain in zip(HAND_DIVISORS[n], parts):
                    self.assertEqual(chain.composition, (d,) * (n // d))
                    self.assertEqual(chain.block_length(), d)

    def test_refinement_against_block_oracle(self):
        for n in N_RANGE:
            subsets = oracle_cut_subsets(n)
            for a in subsets:
                for b in subsets:
                    with self.subTest(n=n, finer=a, coarser=b):
                        expected = oracle_refines(comp(n, a), comp(n, b))
                        self.assertEqual(refines(n, a, b), expected)
                        self.assertEqual(
                            SegmentedChain(n, a).refines(SegmentedChain(n, b)), expected
                        )

    def test_join_and_meet_by_brute_force_lattice_search(self):
        for n in range(1, 7):  # 2^(N-1) cubed comparisons; 1..6 keeps it fast
            subsets = oracle_cut_subsets(n)
            for a in subsets:
                for b in subsets:
                    ca, cb = comp(n, a), comp(n, b)
                    common_ref = [x for x in subsets
                                  if oracle_refines(comp(n, x), ca)
                                  and oracle_refines(comp(n, x), cb)]
                    coarsest = [x for x in common_ref
                                if all(oracle_refines(comp(n, y), comp(n, x))
                                       for y in common_ref)]
                    common_coarse = [x for x in subsets
                                     if oracle_refines(ca, comp(n, x))
                                     and oracle_refines(cb, comp(n, x))]
                    finest = [x for x in common_coarse
                              if all(oracle_refines(comp(n, x), comp(n, y))
                                     for y in common_coarse)]
                    with self.subTest(n=n, a=a, b=b):
                        self.assertEqual(len(coarsest), 1)
                        self.assertEqual(len(finest), 1)
                        self.assertEqual(join(n, a, b), coarsest[0])
                        self.assertEqual(meet(n, a, b), finest[0])

    def test_prop_3_3_refinement_equals_divisibility(self):
        # 05 Prop. 3.3 with the 05a P2 convention.
        for n in N_RANGE:
            for d in HAND_DIVISORS[n]:
                for e in HAND_DIVISORS[n]:
                    with self.subTest(n=n, d=d, e=e):
                        kd, ke = equal_partition_cuts(n, d), equal_partition_cuts(n, e)
                        # block length: K_d ⊇ K_e  iff  d | e   (anti-isomorphism)
                        self.assertEqual(refines(n, kd, ke), e % d == 0)
                        # block count b = N/d: K_(N/b) ⊆ K_(N/b') iff b | b'
                        # (05a P2). refines(n, ke, kd) asks whether K_d ⊆ K_e.
                        b, b2 = n // d, n // e
                        self.assertEqual(refines(n, ke, kd), b2 % b == 0)


class TestInvalidInput(unittest.TestCase):
    def test_nonpositive_n(self):
        for bad in (0, -1, -8):
            with self.subTest(n=bad):
                self.assertRaises(ValueError, validate_n, bad)
                self.assertRaises(ValueError, cuts_to_composition, bad, ())
                self.assertRaises(ValueError, count_partitions, bad)
                self.assertRaises(ValueError, lambda: list(all_cut_sets(bad)))

    def test_n_wrong_type(self):
        for bad in (6.0, Fraction(6), "6", None, True, False, [6]):
            with self.subTest(n=bad):
                self.assertRaises(TypeError, validate_n, bad)
                self.assertRaises(TypeError, cuts_to_composition, bad, ())

    def test_cut_out_of_range(self):
        for bad in ((0,), (6,), (7,), (-1,), (2, 6)):
            with self.subTest(cuts=bad):
                self.assertRaises(ValueError, validate_cuts, 6, bad)
        self.assertRaises(ValueError, validate_cuts, 1, (1,))  # N=1 has no cut positions

    def test_duplicate_cuts_rejected(self):
        self.assertRaises(ValueError, validate_cuts, 6, [2, 2])
        self.assertRaises(ValueError, validate_cuts, 6, (2, 4, 2))
        self.assertRaises(ValueError, SegmentedChain, 6, [4, 4])

    def test_unordered_cuts_accepted_and_canonicalized(self):
        self.assertEqual(validate_cuts(6, [4, 2]), (2, 4))
        self.assertEqual(validate_cuts(6, {4, 2}), (2, 4))
        self.assertEqual(SegmentedChain(6, (4, 2)), SegmentedChain(6, {2, 4}))

    def test_cut_wrong_types(self):
        for bad in ([2.0], [True], ["2"], [None], [Fraction(2)]):
            with self.subTest(cuts=bad):
                self.assertRaises(TypeError, validate_cuts, 6, bad)
        for bad in ("24", b"\x02", {2: 1}, 2, None, iter([2]), range(1, 3)):
            with self.subTest(container=type(bad).__name__):
                self.assertRaises(TypeError, validate_cuts, 6, bad)

    def test_malformed_compositions(self):
        for bad in ((), [], (0,), (2, 0, 4), (-1, 7), (3, -3)):
            with self.subTest(composition=bad):
                self.assertRaises(ValueError, validate_composition, bad)
                self.assertRaises(ValueError, composition_to_cuts, bad)
        for bad in ((2.0, 4), (True, 5), ("2",), (None,)):
            with self.subTest(composition=bad):
                self.assertRaises(TypeError, validate_composition, bad)
        for bad in ({1, 2}, "12", 6, None, iter([1, 2])):
            with self.subTest(container=type(bad).__name__):
                self.assertRaises(TypeError, composition_to_cuts, bad)
        self.assertRaises(ValueError, validate_composition, (2, 2), 5)  # wrong sum
        self.assertEqual(validate_composition([2, 3], 5), (2, 3))

    def test_equal_partition_requires_divisor(self):
        self.assertRaises(ValueError, equal_partition_cuts, 6, 4)
        self.assertRaises(ValueError, equal_partition_cuts, 6, 0)
        self.assertRaises(TypeError, equal_partition_cuts, 6, 2.0)

    def test_chains_with_different_n(self):
        a, b = SegmentedChain(4, ()), SegmentedChain(6, ())
        self.assertRaises(ValueError, a.refines, b)
        self.assertRaises(ValueError, a.join, b)
        self.assertRaises(TypeError, a.meet, (1, 2))

    def test_chain_is_immutable(self):
        chain = SegmentedChain(6, (2, 4))
        with self.assertRaises(Exception):
            chain.n = 7  # frozen dataclass


if __name__ == "__main__":
    unittest.main()
