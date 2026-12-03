"""Independent checks for PROJECT-09 Stage 1.

The genuine counts come from PROJECT-01, PROJECT-05 and PROJECT-06. The
correspondence stores the numbers it is given. A disagreement stays a
disagreement. These tests are finite checks. PROOFS.md is the general argument.
"""

import unittest
from dataclasses import replace

from project01_ordered_units import (
    composition_to_cuts,
    count_equal_partitions,
    count_partitions,
    cuts_to_composition,
)
from project05_trajectories import ShapeClass, census
from project06_divisibility.core import counting

from project09_common_representations import (
    STRUCTURAL,
    InputError,
    SuppliedChain,
    UpstreamCounts,
    correspond,
    losses,
    project,
    reading,
    structural_properties,
)
from project09_common_representations.demo import (
    counts_for,
    episode,
    master_fixtures,
    valence_pair,
)


def _by_reading(result, fixture_id):
    return {item.reading: item for item in result.projections if item.fixture_id == fixture_id}


class ProjectReadings(unittest.TestCase):
    def test_master_row1_arithmetic_and_story_steps(self):
        result = project(master_fixtures())
        rows = _by_reading(result, "M")
        self.assertEqual((rows["row1-columns"].n, rows["row1-columns"].cuts), (26, (8, 20)))
        self.assertEqual(rows["row1-columns"].composition, (8, 12, 6))
        self.assertEqual(rows["row1-columns"].unit, "cols1")
        self.assertEqual(rows["row1-columns"].source_table, "Episode")
        self.assertEqual(rows["arithmetic"].composition, (8, 12, 6))
        self.assertEqual(rows["arithmetic"].unit, "unit(n)")
        self.assertEqual(rows["arithmetic"].n, 8 + 12 + 6)
        self.assertEqual(rows["story-steps"].composition, (2, 4))
        self.assertEqual((rows["story-steps"].n, rows["story-steps"].cuts), (6, (2,)))
        self.assertEqual(rows["story-steps"].unit, "step")
        self.assertEqual(rows["story-steps"].source_table, "Phase")

    def test_v1_row1_and_arithmetic_are_the_same_chain(self):
        rows = _by_reading(project(master_fixtures()), "M")
        self.assertEqual(rows["row1-columns"].n, rows["arithmetic"].n)
        self.assertEqual(rows["row1-columns"].composition, rows["arithmetic"].composition)
        self.assertEqual(rows["row1-columns"].cuts, rows["arithmetic"].cuts)

    def test_v2_story_steps_differ_and_row1_is_unchanged(self):
        original = master_fixtures()[0].skeleton
        result = project(master_fixtures())
        rows = _by_reading(result, "M")
        difference = next(
            item for item in result.differences
            if item.fixture_id == "M" and item.right_reading == "story-steps"
        )
        self.assertEqual(difference.left_unit, "cols1")
        self.assertEqual(difference.right_unit, "step")
        self.assertFalse(difference.same_n)
        self.assertFalse(difference.same_composition)
        self.assertEqual(difference.left_composition, (8, 12, 6))
        self.assertEqual(difference.right_composition, (2, 4))
        self.assertEqual((rows["row1-columns"].n, rows["row1-columns"].cuts), (original.n, original.cuts))

    def test_boundary_union_is_not_row1(self):
        rows = _by_reading(project(master_fixtures()), "M")
        union = rows["boundary-union"]
        self.assertEqual(union.reading, "boundary-union")
        self.assertEqual(union.unit, "cols1")
        self.assertEqual(union.composition, (3, 1, 2, 2, 1, 3))
        self.assertEqual((union.n, set(union.cuts)), (12, {3, 4, 6, 8, 9}))
        self.assertEqual(union.source_table, "Union")
        self.assertNotEqual(union.n, rows["row1-columns"].n)
        difference = next(
            item for item in project(master_fixtures()).differences
            if item.fixture_id == "M" and item.right_reading == "boundary-union"
        )
        self.assertEqual(difference.left_reading, "row1-columns")
        self.assertFalse(difference.same_composition)

    def test_an_equal_union_chain_keeps_its_reading(self):
        fixture = episode("same", (8, 12, 6), (2, 4), master_fixtures()[0].full, union=(8, 12, 6))
        rows = _by_reading(project((fixture,)), "same")
        self.assertEqual(rows["boundary-union"].composition, rows["row1-columns"].composition)
        self.assertEqual(rows["boundary-union"].reading, "boundary-union")
        self.assertNotEqual(rows["boundary-union"].source_table, rows["row1-columns"].source_table)

    def test_a_missing_union_is_absent(self):
        fixture = episode("open", (8, 12, 6), (2, 4), master_fixtures()[0].full, union=None)
        self.assertIsNone(reading(fixture, "boundary-union"))
        self.assertEqual(
            {item.reading for item in project((fixture,)).projections},
            {"row1-columns", "arithmetic", "story-steps"},
        )

    def test_cut_and_composition_round_trip(self):
        for composition in ((8, 12, 6), (2, 4), (3, 1, 2, 2, 1, 3), (1,), (2, 2, 2)):
            n, cuts = composition_to_cuts(composition)
            self.assertEqual(cuts_to_composition(n, cuts), composition)
            chain = structural_properties(SuppliedChain(n, cuts))
            self.assertEqual(chain["n"], n)
            self.assertEqual(chain["cuts"], cuts)
            self.assertEqual(chain["block order"], composition)
            self.assertEqual(chain["block lengths"], composition)

    def test_unknown_reading_is_p09_e1(self):
        fixture = master_fixtures()[0]
        with self.assertRaises(InputError) as caught:
            reading(fixture, "row1")
        self.assertIn("P09.E1", str(caught.exception))
        self.assertIn("unknown reading type", str(caught.exception))

    def test_a_different_arithmetic_n_is_refused(self):
        fixture = replace(master_fixtures()[0], n1=5)
        with self.assertRaises(InputError) as caught:
            project((fixture,))
        self.assertIn("comparing chains of different n as the same fixture", str(caught.exception))
        self.assertEqual(fixture.skeleton.cuts, (8, 20))

    def test_a_permuted_arithmetic_composition_is_refused(self):
        fixture = replace(master_fixtures()[0], n2=6, n3=12, n1=8)
        with self.assertRaises(InputError) as caught:
            project((fixture,))
        self.assertIn("P09.E1", str(caught.exception))
        self.assertIn("not the episode skeleton", str(caught.exception))
        self.assertEqual(fixture.skeleton.n, 26)

    def test_one_phase_count_is_refused(self):
        fixture = replace(master_fixtures()[0], fixture_id="one", phase_steps=(1,))
        with self.assertRaises(InputError) as caught:
            project((fixture,))
        self.assertIn("P09.E1", str(caught.exception))
        self.assertIn("phase A and phase B", str(caught.exception))
        self.assertEqual(master_fixtures()[0].skeleton.cuts, (8, 20))

    def test_three_phase_counts_are_refused(self):
        fixture = replace(master_fixtures()[0], fixture_id="three", phase_steps=(2, 4, 1))
        with self.assertRaises(InputError) as caught:
            project((fixture,))
        self.assertIn("P09.E1", str(caught.exception))
        self.assertIn("phase A and phase B", str(caught.exception))
        self.assertEqual(fixture.skeleton.cuts, (8, 20))

    def test_two_phase_counts_may_differ_from_row1(self):
        fixture = replace(master_fixtures()[0], fixture_id="two", phase_steps=(1, 1))
        rows = _by_reading(project((fixture,)), "two")
        self.assertEqual(rows["story-steps"].composition, (1, 1))
        self.assertEqual(rows["story-steps"].n, 2)
        self.assertEqual(rows["story-steps"].unit, "step")
        self.assertEqual(rows["row1-columns"].composition, (8, 12, 6))

    def test_story_steps_of_a_different_n_are_reported(self):
        fixture = episode("short", (8, 12, 6), (1, 1), master_fixtures()[0].full, union=None)
        difference = project((fixture,)).differences[0]
        self.assertEqual(difference.right_composition, (1, 1))
        self.assertEqual(difference.left_composition, (8, 12, 6))
        self.assertFalse(difference.same_n)


class Correspondences(unittest.TestCase):
    def test_v3_master_n6_holds_with_upstream_counts(self):
        rows = {item.name: item for item in correspond(6, counts_for(6))}
        self.assertEqual(set(rows), {
            "cuts-compositions", "equal-divisors", "affine-divisors",
            "coprime-subsets", "factor-square",
        })
        self.assertEqual((rows["cuts-compositions"].left_count, rows["cuts-compositions"].right_count), (32, 32))
        self.assertEqual((rows["equal-divisors"].left_count, rows["equal-divisors"].right_count), (4, 4))
        self.assertEqual((rows["affine-divisors"].left_count, rows["affine-divisors"].right_count), (4, 4))
        self.assertEqual((rows["coprime-subsets"].left_count, rows["coprime-subsets"].right_count), (4, 4))
        self.assertEqual((rows["factor-square"].left_count, rows["factor-square"].right_count), (4, 4))
        self.assertTrue(all(item.holds for item in rows.values()))

    def test_n12_uses_the_cycle_counts(self):
        report = counting(12)
        rows = {item.name: item for item in correspond(12, counts_for(12))}
        self.assertEqual(rows["coprime-subsets"].left_count, len(report.coprime_pairs))
        self.assertEqual(rows["coprime-subsets"].right_count, 1 << report.omega)
        self.assertEqual(rows["factor-square"].left_count, len(report.factor_pairs))
        self.assertEqual(rows["factor-square"].right_count, len(report.square_factors))
        self.assertTrue(rows["factor-square"].holds)
        self.assertEqual(rows["equal-divisors"].right_count, report.tau)

    def test_n1_is_one_composition(self):
        rows = {item.name: item for item in correspond(1, counts_for(1))}
        self.assertEqual(rows["cuts-compositions"].right_count, 1)
        self.assertTrue(all(item.holds for item in rows.values()))

    def test_the_enumeration_matches_every_small_n(self):
        for n in range(1, 9):
            supplied = replace(counts_for(n), partitions=count_partitions(n) + 1)
            row = next(item for item in correspond(n, supplied) if item.name == "cuts-compositions")
            self.assertEqual(row.left_count, count_partitions(n) + 1)
            self.assertEqual(row.right_count, count_partitions(n))
            self.assertFalse(row.holds)

    def test_a_disagreement_is_preserved(self):
        genuine = counts_for(6)
        supplied = replace(
            genuine,
            equal_partitions=3,
            affine=9,
            coprime_pairs=3,
            factor_pairs=5,
        )
        rows = {item.name: item for item in correspond(6, supplied)}
        self.assertEqual(rows["equal-divisors"].left_count, 3)
        self.assertEqual(rows["equal-divisors"].right_count, genuine.tau)
        self.assertFalse(rows["equal-divisors"].holds)
        self.assertEqual(rows["affine-divisors"].left_count, 9)
        self.assertEqual(rows["affine-divisors"].right_count, genuine.tau)
        self.assertFalse(rows["affine-divisors"].holds)
        self.assertEqual((rows["coprime-subsets"].left_count, rows["coprime-subsets"].right_count), (3, 4))
        self.assertFalse(rows["coprime-subsets"].holds)
        self.assertEqual((rows["factor-square"].left_count, rows["factor-square"].right_count), (5, 4))
        self.assertFalse(rows["factor-square"].holds)
        self.assertEqual(supplied.equal_partitions, 3)
        self.assertEqual(supplied.tau, genuine.tau)

    def test_a_missing_upstream_row_is_p09_e1(self):
        supplied = replace(counts_for(6), affine=None)
        with self.assertRaises(InputError) as caught:
            correspond(6, supplied)
        self.assertIn("a missing upstream row for correspond", str(caught.exception))

    def test_the_oracle_counts_are_the_master_numbers(self):
        report = counting(6)
        affine = next(row.count for row in census(6) if row.classification is ShapeClass.AFFINE)
        self.assertEqual(count_partitions(6), 32)
        self.assertEqual(count_equal_partitions(6), report.tau)
        self.assertEqual(affine, 4)
        self.assertEqual(len(report.coprime_pairs), 1 << report.omega)
        self.assertEqual(len(report.factor_pairs), len(report.square_factors))


class WitnessesAndLosses(unittest.TestCase):
    def test_v4_the_integer_twin_shares_the_skeleton(self):
        result = project(master_fixtures())
        witness = result.witnesses[0]
        self.assertTrue(witness.same_skeleton)
        self.assertIn("w1", witness.differs_in)
        self.assertIn("durations", witness.differs_in)
        self.assertIn("valence", witness.differs_in)
        for name in STRUCTURAL:
            self.assertNotIn(name, witness.differs_in)

    def test_e1_and_e3_differ_only_in_valence(self):
        result = project(valence_pair())
        witness = result.witnesses[0]
        self.assertTrue(witness.same_skeleton)
        self.assertEqual(witness.differs_in, ("valence",))
        self.assertEqual(witness.fixture_a, "E1")
        self.assertEqual(witness.fixture_b, "E3")

    def test_v5_structural_properties_are_preserved_when_the_chains_agree(self):
        rows = {item.property: item for item in losses(*master_fixtures())}
        for name in STRUCTURAL:
            self.assertEqual(rows[name].status, "preserved")
            self.assertEqual(rows[name].full_a, rows[name].full_b)
            self.assertTrue(rows[name].projections_equal)
        for name in ("w1", "durations", "sound attributes", "heights", "offsets",
                     "fit mode", "states", "graph", "goal", "valence"):
            self.assertEqual(rows[name].status, "forgotten", name)
            self.assertNotEqual(rows[name].full_a, rows[name].full_b)

    def test_a_different_skeleton_does_not_forget_the_visible_difference(self):
        other = episode("other", (6, 12, 8), (2, 4), master_fixtures()[1].full, union=None)
        rows = {item.property: item for item in losses(master_fixtures()[0], other)}
        self.assertFalse(rows["n"].projections_equal)
        self.assertNotEqual(rows["block order"].full_a, rows["block order"].full_b)
        for name in STRUCTURAL:
            self.assertEqual(rows[name].status, "preserved")
        self.assertEqual(rows["w1"].status, "preserved")

    def test_structural_values_come_from_the_chain(self):
        chain = SuppliedChain(26, (8, 20))
        values = structural_properties(chain)
        self.assertEqual(values["n"], 26)
        self.assertEqual(values["block order"], (8, 12, 6))
        self.assertEqual(values["equality"], False)
        self.assertEqual(values["cuts"], (8, 20))
        equal = structural_properties(SuppliedChain(6, (2, 4)))
        self.assertEqual(equal["block order"], (2, 2, 2))
        self.assertTrue(equal["equality"])

    def test_two_equal_chains_cannot_forget_a_structural_property(self):
        left, right = master_fixtures()
        for item in losses(left, right):
            if item.property in STRUCTURAL:
                self.assertNotEqual(item.status, "forgotten")

    def test_two_unequal_chains_cannot_forget_a_structural_property(self):
        other = episode("other", (1, 1, 1), (1, 1), master_fixtures()[0].full, union=None)
        for item in losses(master_fixtures()[0], other):
            if item.property in STRUCTURAL:
                self.assertEqual(item.status, "preserved")
                self.assertFalse(item.projections_equal)


if __name__ == "__main__":
    unittest.main()
