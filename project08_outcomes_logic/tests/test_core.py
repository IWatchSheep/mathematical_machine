"""Independent checks for PROJECT-08 Stage 1.

The journey is obtained from PROJECT-07. The polygon is obtained from
PROJECT-05. These tests compare those results with the outcome. They do not
reimplement either classification, and they do not stand in for the proofs.
"""

import unittest
from dataclasses import replace

from project05_trajectories import Representation, trajectory
from project07_main_terminal_journeys import EpisodeStatus, JourneyStatus
from project07_main_terminal_journeys.demo import COMPOSITION, EDGES, GOALS, PATH, STATES

from project08_outcomes_logic import (
    CatalogueItem,
    Complement,
    Evaluation,
    ImplicationRequest,
    InputError,
    OutcomeName,
    catalogue,
    outcome,
    training_relation,
)
from project08_outcomes_logic.demo import catalogue_c, master_journey, master_request


def _arrived(path):
    spans, groups, _terminal = master_request()
    return master_journey(path=path, composition=None, groups=groups[:len(path) - 1], journey_id="E5")


def _with_duration(composition, n1, journey_id):
    _spans, _groups, terminal = master_request()
    return master_journey(
        composition=composition,
        terminal=replace(terminal, n1=n1),
        journey_id=journey_id,
    )


class MasterOutcomeTests(unittest.TestCase):
    def test_m_g1_reports_the_supplied_success_and_the_polygon(self):
        result = master_journey()
        found = outcome(result, valence="success", reference_c=2, composition=COMPOSITION)
        polygon = trajectory(COMPOSITION, n1=6).shape(Representation.POLYGON)
        self.assertEqual(result.journey.status, JourneyStatus.MAIN)
        self.assertEqual(result.journey.episode_status, EpisodeStatus.PRODUCED)
        self.assertEqual(found.evaluation, Evaluation.EVALUATED.value)
        self.assertEqual(found.outcome, "success")
        self.assertEqual(found.shape, polygon.classification.value)
        self.assertEqual(found.shape, "affine")
        self.assertIs(found.training_match, True)
        self.assertIsNone(found.reason)
        self.assertEqual(found.composition, (2, 2, 2))
        self.assertEqual(found.curve_id, "terminal")
        self.assertEqual(result.episode.n1, 6)
        self.assertEqual(6, 3 * 2)

    def test_m_g2_keeps_four_completed_combinations_distinct(self):
        variants = (
            ((2, 2, 2), "success", True),
            ((3, 2, 1), "success", False),
            ((2, 2, 2), "disappointment", True),
            ((3, 2, 1), "disappointment", False),
        )
        for composition, valence, matched in variants:
            result = master_journey(composition=composition, journey_id=valence)
            found = outcome(
                result, valence=valence, reference_c=2, composition=composition,
            )
            polygon = trajectory(composition, n1=6).shape(Representation.POLYGON)
            self.assertEqual(found.outcome, valence)
            self.assertEqual(found.shape, polygon.classification.value)
            self.assertEqual(found.shape == "affine", matched)
            self.assertIs(found.training_match, matched)
            self.assertNotEqual(found.outcome, found.shape)

    def test_m_g3_is_incomplete_and_has_no_valence(self):
        result = _arrived(("A", "A1", "M", "B1"))
        self.assertEqual(result.journey.status, JourneyStatus.NOT_ARRIVED)
        self.assertIsNone(result.episode)
        found = outcome(result)
        self.assertEqual(found.evaluation, Evaluation.EVALUATED.value)
        self.assertEqual(found.outcome, OutcomeName.INCOMPLETE.value)
        self.assertIsNone(found.shape)
        self.assertIsNone(found.training_match)
        self.assertIsNone(found.reason)
        self.assertIsNone(found.curve_id)

    def test_m_g4_is_affine_without_matching_the_training_value(self):
        composition = (1, 1, 1, 1, 1, 1)
        relation = training_relation(composition, 2)
        result = master_journey(composition=composition, journey_id="M-G4")
        found = outcome(result, valence="success", reference_c=2, composition=composition)
        self.assertIs(relation.affine, True)
        self.assertIs(relation.matches, False)
        self.assertIs(relation.duration_binds, False)
        self.assertEqual(relation.n1, 6)
        self.assertNotEqual(relation.n1, relation.part_count * relation.reference_c)
        self.assertEqual(found.shape, "affine")
        self.assertIs(found.training_match, False)

    def test_m_g5_keeps_validity_inside_the_catalogue(self):
        found = catalogue_c()
        self.assertEqual(tuple(row.attribute for row in found.shared), ("completed",))
        by_id = {row.implication_id: row for row in found.implications}
        self.assertIs(by_id["success-implies-affine"].valid, False)
        self.assertIs(by_id["success-implies-affine"].vacuous, False)
        self.assertEqual(by_id["success-implies-affine"].counterexample, "E2")
        self.assertEqual(by_id["affine-implies-success"].counterexample, "E3")
        self.assertIs(by_id["incomplete-implies-success"].valid, True)
        self.assertIs(by_id["incomplete-implies-success"].vacuous, True)
        self.assertIsNone(by_id["incomplete-implies-success"].counterexample)


class PropertyTests(unittest.TestCase):
    def test_v1_not_arrived_is_incomplete_and_has_no_valence(self):
        result = _arrived(("A", "A1", "M", "B1"))
        found = outcome(result)
        self.assertEqual(
            result.journey.status is JourneyStatus.NOT_ARRIVED,
            found.outcome == OutcomeName.INCOMPLETE.value,
        )
        self.assertEqual(found.outcome, OutcomeName.INCOMPLETE.value)

    def test_v2_match_implies_affine_and_the_duration_makes_them_agree(self):
        bound = training_relation((2, 2, 2), 2)
        self.assertIs(bound.duration_binds, True)
        self.assertIs(bound.affine, bound.matches)
        unbound = training_relation((4, 1, 1), 2)
        self.assertIs(unbound.duration_binds, True)
        self.assertIs(unbound.affine, False)
        self.assertIs(unbound.matches, False)
        self.assertIs(unbound.affine, unbound.matches)
        for composition, reference in (
            ((2, 2, 2), 2),
            ((4, 4), 4),
            ((5,), 5),
            ((3, 3, 3), 3),
        ):
            relation = training_relation(composition, reference)
            self.assertIs(relation.matches, True)
            self.assertIs(relation.affine, True)
            self.assertIs(relation.duration_binds, True)

    def test_v3_a_non_vacuous_implication_can_be_valid(self):
        found = catalogue_c()
        extra = catalogue(
            (
                CatalogueItem("E1", "completed"), CatalogueItem("E1", "success"),
                CatalogueItem("E1", "affine"),
                CatalogueItem("E2", "completed"), CatalogueItem("E2", "success"),
                CatalogueItem("E2", "non-affine"),
                CatalogueItem("E3", "completed"), CatalogueItem("E3", "disappointment"),
                CatalogueItem("E3", "affine"),
                CatalogueItem("E4", "completed"), CatalogueItem("E4", "disappointment"),
                CatalogueItem("E4", "non-affine"),
            ),
            (
                Complement("completed", "incomplete"),
                Complement("success", "disappointment"),
                Complement("affine", "non-affine"),
            ),
            (ImplicationRequest("success-implies-completed", ("success",), ("completed",)),),
        )
        row = extra.implications[0]
        self.assertIs(row.valid, True)
        self.assertIs(row.vacuous, False)
        self.assertIsNone(row.counterexample)
        self.assertEqual(tuple(item.attribute for item in found.shared), ("completed",))

    def test_v4_rejects_both_sides_and_neither_side(self):
        pairs = (Complement("success", "disappointment"),)
        with self.assertRaises(InputError) as both:
            catalogue(
                (CatalogueItem("E", "success"), CatalogueItem("E", "disappointment")),
                pairs, (),
            )
        self.assertIn("exactly one", str(both.exception))
        with self.assertRaises(InputError) as neither:
            catalogue((CatalogueItem("E", "completed"),), pairs, ())
        self.assertIn("exactly one", str(neither.exception))

    def test_v5_refuses_a_curve_that_is_not_the_episode_terminal(self):
        result = master_journey()
        knots = tuple(step.knot_term for step in result.episode.terminal_steps)
        curve = trajectory(COMPOSITION, n1=result.episode.n1, curve_id="terminal")
        self.assertEqual(tuple(knot.column for knot in curve.knots), knots)
        found = outcome(result, valence="success", composition=COMPOSITION, curve_id="terminal")
        self.assertEqual(found.curve_id, "terminal")
        self.assertEqual(found.composition, COMPOSITION)
        with self.assertRaises(InputError) as caught:
            outcome(result, valence="success", composition=(3, 2, 1), curve_id="other")
        self.assertIn("not the episode terminal", str(caught.exception))


class ErrorTests(unittest.TestCase):
    def test_n9_is_affine_and_is_not_a_training_match(self):
        composition = (3, 3, 3)
        relation = training_relation(composition, 2)
        result = _with_duration(composition, 9, "N-9")
        found = outcome(result, valence="disappointment", reference_c=2, composition=composition)
        self.assertEqual(relation.n1, 9)
        self.assertNotEqual(relation.n1, relation.part_count * 2)
        self.assertIs(relation.affine, True)
        self.assertIs(relation.matches, False)
        self.assertEqual(found.outcome, "disappointment")
        self.assertEqual(found.shape, "affine")
        self.assertIs(found.training_match, False)

    def test_n10_refuses_a_missing_valence_and_a_valence_on_e5(self):
        completed = master_journey()
        with self.assertRaises(InputError) as missing:
            outcome(completed, composition=COMPOSITION)
        self.assertIn("without a supplied valence", str(missing.exception))
        incomplete = _arrived(("A", "A1", "M", "B1"))
        with self.assertRaises(InputError) as supplied:
            outcome(incomplete, valence="success")
        self.assertIn("not a main journey", str(supplied.exception))

    def test_n11_returns_the_incomplete_result_when_the_valence_is_omitted(self):
        result = _arrived(("A", "A1", "M", "B1"))
        found = outcome(result)
        self.assertEqual(found.outcome, "incomplete")
        self.assertIsNone(result.episode)

    def test_a_training_match_needs_the_terminal_curve(self):
        result = _arrived(("A", "A1", "M", "B1"))
        with self.assertRaises(InputError) as caught:
            outcome(result, reference_c=2)
        self.assertIn("without a terminal curve", str(caught.exception))

    def test_not_first_arrival_is_not_evaluated(self):
        spans, groups, terminal = master_request()
        path = ("A", "A1", "M", "B1", "B2", "B3", "B", "B3", "B")
        spans = spans + (
            replace(spans[-1], row_id="row3", group_index=4, start_abs=20, end_abs=23),
            replace(spans[-1], row_id="row3", group_index=5, start_abs=23, end_abs=26),
        )
        groups = groups + ((7, "row3", 4), (8, "row3", 5))
        from project07_main_terminal_journeys import journey
        result = journey(
            path, STATES, EDGES, GOALS, groups, spans,
            terminal=terminal, composition=COMPOSITION, journey_id="N-6",
        )
        found = outcome(result)
        self.assertEqual(result.journey.status, JourneyStatus.NOT_FIRST)
        self.assertEqual(found.evaluation, Evaluation.NOT_EVALUATED.value)
        self.assertIsNone(found.outcome)
        self.assertEqual(found.reason, "the journey is not-first-arrival")
        with self.assertRaises(InputError):
            outcome(result, valence="success")

    def test_a_main_journey_without_an_episode_keeps_the_supplied_valence(self):
        from project07_main_terminal_journeys import journey

        spans, groups, _terminal = master_request()
        result = journey(
            PATH, STATES, EDGES, GOALS, groups, spans,
            terminal=None, composition=None, journey_id="no-terminal",
        )
        self.assertEqual(result.journey.status, JourneyStatus.MAIN)
        self.assertEqual(result.journey.episode_status, EpisodeStatus.NO_TERMINAL)
        found = outcome(result, valence="disappointment")
        self.assertEqual(found.evaluation, Evaluation.EVALUATED.value)
        self.assertEqual(found.outcome, "disappointment")
        self.assertIsNone(found.shape)
        self.assertIsNone(found.training_match)
        with self.assertRaises(InputError) as caught:
            outcome(result, valence="disappointment", reference_c=2)
        self.assertIn("without a terminal curve", str(caught.exception))

    def test_a_boolean_is_not_a_reference_value(self):
        result = master_journey()
        with self.assertRaises(InputError):
            outcome(result, valence="success", reference_c=True, composition=COMPOSITION)


class BoundaryTests(unittest.TestCase):
    def test_the_shape_is_the_polygon_and_not_the_staircase(self):
        result = master_journey()
        found = outcome(result, valence="success", composition=COMPOSITION)
        polygon = trajectory(COMPOSITION, n1=6).shape(Representation.POLYGON)
        staircase = trajectory(COMPOSITION, n1=6).shape(Representation.STAIRCASE)
        self.assertEqual(found.shape, polygon.classification.value)
        self.assertNotEqual(found.shape, staircase.classification.value)
        self.assertIsNone(found.training_match)

    def test_an_empty_premise_is_not_vacuous_when_the_catalogue_has_items(self):
        found = catalogue(
            (CatalogueItem("E1", "completed"), CatalogueItem("E1", "success")),
            (Complement("success", "disappointment"),),
            (ImplicationRequest("anything-implies-success", (), ("success",)),),
        )
        row = found.implications[0]
        self.assertIs(row.vacuous, False)
        self.assertIs(row.valid, True)

    def test_the_first_failing_item_is_the_counterexample(self):
        found = catalogue(
            (
                CatalogueItem("E2", "success"),
                CatalogueItem("E2", "non-affine"),
                CatalogueItem("E4", "disappointment"),
                CatalogueItem("E4", "non-affine"),
            ),
            (
                Complement("success", "disappointment"),
                Complement("affine", "non-affine"),
            ),
            (ImplicationRequest("success-implies-affine", ("success",), ("affine",)),),
        )
        self.assertEqual(found.implications[0].counterexample, "E2")
