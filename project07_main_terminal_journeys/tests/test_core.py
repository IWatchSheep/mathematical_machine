"""Independent checks for PROJECT-07 Stage 1.

The oracles below recompute first arrival, the skeleton, and the knots from
PROJECT-01 and PROJECT-05. They do not call the journey implementation's helpers.
"""

import unittest
from dataclasses import replace
from types import SimpleNamespace

from project01_ordered_units import SegmentedChain, cuts_to_composition
from project04_row1_boundaries import Phase, TerminalStatus
from project05_trajectories import trajectory

from project07_main_terminal_journeys import (
    EpisodeStatus,
    InputError,
    JourneyStatus,
    journey,
)
from project07_main_terminal_journeys.demo import (
    COMPOSITION,
    EDGES,
    GOALS,
    PATH,
    STATES,
    master_request,
)


def _first(path, goals):
    return next((index for index, state in enumerate(path) if state in set(goals)), None)


def _span(row_id, group_index, phase, start_abs, end_abs):
    return SimpleNamespace(
        row_id=row_id, group_index=group_index, phase=phase,
        start_abs=start_abs, end_abs=end_abs,
    )


class MasterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spans, cls.groups, cls.terminal = master_request()

    def result(self, path=PATH, groups=None, spans=None, terminal=None, composition=COMPOSITION,
               goals=GOALS, edges=EDGES, states=STATES, supplied_terminal=True):
        return journey(
            path, states, edges, goals,
            self.groups if groups is None else groups,
            self.spans if spans is None else spans,
            terminal=self.terminal if supplied_terminal and terminal is None else terminal,
            composition=composition, journey_id="M",
        )

    def test_master_meets_the_four_checks(self):
        result = self.result()
        self.assertEqual(result.journey.status, JourneyStatus.MAIN)
        self.assertEqual(result.journey.first_arrival_index, 6)
        self.assertEqual(result.journey.last_index, 6)
        self.assertEqual(tuple(step.state for step in result.path), PATH)
        self.assertEqual(result.prefix, ())
        self.assertEqual((result.episode.n2, result.episode.n3, result.episode.n1), (8, 12, 6))
        self.assertEqual(result.episode.skeleton.cuts, (8, 20))
        self.assertEqual(result.episode.skeleton.n, 26)
        steps = tuple(
            (step.level, step.knot_term, step.knot_abs) for step in result.episode.terminal_steps
        )
        self.assertEqual(steps, ((0, 0, 20), (1, 2, 22), (2, 4, 24), (3, 6, 26)))
        self.assertEqual(result.journey.episode_status, EpisodeStatus.PRODUCED)

    def test_properties_hold_by_an_independent_reading(self):
        supplied = list(PATH)
        result = self.result(supplied)
        self.assertEqual(supplied, list(PATH))
        self.assertEqual(_first(supplied, GOALS), result.journey.first_arrival_index)
        self.assertEqual(result.journey.status == JourneyStatus.MAIN,
                         result.journey.first_arrival_index == result.journey.last_index)
        pairs = zip(supplied, supplied[1:])
        self.assertTrue(all(pair in set(EDGES) for pair in pairs))
        letters = [row.phase for row in result.phases]
        self.assertEqual(letters, [Phase.A, Phase.A, Phase.B, Phase.B, Phase.B, Phase.B])
        for left, right in zip(result.phases, result.phases[1:]):
            self.assertEqual(right.start_abs, left.end_abs)
        a_rows = [row for row in result.phases if row.phase is Phase.A]
        b_rows = [row for row in result.phases if row.phase is Phase.B]
        self.assertEqual(b_rows[0].start_abs, a_rows[-1].end_abs)
        self.assertEqual(self.terminal.start_abs, self.terminal.finish_abs)
        self.assertEqual(self.terminal.start_abs, b_rows[-1].end_abs)
        chain = SegmentedChain.from_composition((8, 12, 6))
        self.assertEqual(result.episode.skeleton.cuts, chain.cuts)
        self.assertEqual(
            cuts_to_composition(result.episode.skeleton.n, result.episode.skeleton.cuts),
            (result.episode.n2, result.episode.n3, result.episode.n1),
        )
        knots = trajectory(COMPOSITION, n1=6).knots
        expected = tuple((knot.j, knot.column, 20 + knot.column) for knot in knots)
        found = tuple(
            (step.level, step.knot_term, step.knot_abs) for step in result.episode.terminal_steps
        )
        self.assertEqual(found, expected)

    def test_phase_is_copied_from_the_named_span(self):
        """A row id that usually names phase A does not decide the phase."""

        spans = (
            _span("row3", 0, Phase.A, 0, 4),
            _span("row2", 0, Phase.A, 4, 8),
            _span("row2", 1, Phase.B, 8, 12),
        )
        groups = ((1, "row3", 0), (2, "row2", 0), (3, "row2", 1))
        path = ("A", "A1", "M", "B")
        edges = EDGES + (("M", "B"),)
        result = journey(
            path, STATES, edges, GOALS, groups, spans,
            terminal=None, journey_id="phase-copy",
        )
        self.assertEqual(tuple(row.phase for row in result.phases), (Phase.A, Phase.A, Phase.B))
        self.assertEqual(result.journey.episode_status, EpisodeStatus.NO_TERMINAL)

    def test_no_terminal_is_a_result(self):
        result = self.result(supplied_terminal=False, composition=None)
        self.assertEqual(result.journey.status, JourneyStatus.MAIN)
        self.assertEqual(result.journey.episode_status, EpisodeStatus.NO_TERMINAL)
        self.assertIsNone(result.episode)
        self.assertEqual(tuple(step.state for step in result.path), PATH)

    def test_invalid_terminal_is_a_result(self):
        blocked = replace(self.terminal, status=TerminalStatus.OFF_GRID)
        result = self.result(terminal=blocked, composition=None)
        self.assertEqual(result.journey.status, JourneyStatus.MAIN)
        self.assertEqual(result.journey.episode_status, EpisodeStatus.TERMINAL_NOT_VALID)
        self.assertIsNone(result.episode)

    def test_terminal_that_misses_the_finish_is_not_valid_for_the_journey(self):
        missed = replace(self.terminal, finish_abs=21, start_abs=21)
        result = self.result(terminal=missed)
        self.assertEqual(result.journey.episode_status, EpisodeStatus.TERMINAL_NOT_VALID)
        self.assertIsNone(result.episode)
        shifted = replace(self.terminal, start_abs=19)
        result = self.result(terminal=shifted)
        self.assertEqual(result.journey.episode_status, EpisodeStatus.TERMINAL_NOT_VALID)

    def test_a_main_journey_needs_the_composition_to_place_knots(self):
        with self.assertRaises(InputError) as caught:
            self.result(composition=None)
        self.assertIn("terminal composition was not supplied", str(caught.exception))

    def test_a_composition_that_does_not_sum_to_n1_is_refused(self):
        with self.assertRaises(InputError):
            self.result(composition=(2, 2, 1))


class ArrivalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spans, cls.groups, cls.terminal = master_request()

    def test_n6_keeps_the_supplied_path_and_reports_the_prefix(self):
        path = ["A", "A1", "M", "B1", "B2", "B3", "B", "B3", "B"]
        original = list(path)
        spans = self.spans + (
            _span("row3", 4, Phase.B, 20, 23),
            _span("row3", 5, Phase.B, 23, 26),
        )
        groups = self.groups + ((7, "row3", 4), (8, "row3", 5))
        result = journey(
            path, STATES, EDGES, GOALS, groups, spans,
            terminal=self.terminal, composition=COMPOSITION, journey_id="N-6",
        )
        self.assertEqual(path, original)
        self.assertEqual(tuple(step.state for step in result.path), tuple(original))
        self.assertEqual(result.journey.status, JourneyStatus.NOT_FIRST)
        self.assertEqual(result.journey.first_arrival_index, _first(original, GOALS))
        self.assertEqual(result.journey.first_arrival_index, 6)
        self.assertEqual(result.journey.last_index, 8)
        self.assertEqual(tuple(step.state for step in result.prefix), PATH)
        self.assertNotEqual(
            tuple(step.state for step in result.path),
            tuple(step.state for step in result.prefix),
        )
        self.assertEqual(result.journey.episode_status, EpisodeStatus.JOURNEY_NOT_MAIN)
        self.assertIsNone(result.episode)
        self.assertEqual(result.journey.last_index, len(original) - 1)

    def test_a_final_goal_is_not_enough_for_a_main_journey(self):
        path = ("A", "A1", "M", "B1", "B2", "B3", "B", "B3", "B")
        self.assertIn(path[-1], GOALS)
        self.assertNotEqual(_first(path, GOALS), len(path) - 1)

    def test_n7_missing_edge_is_an_error(self):
        with self.assertRaises(InputError) as caught:
            journey(("A", "M"), STATES, EDGES, GOALS, (), (), journey_id="N-7")
        self.assertIn("edge A→M does not exist", str(caught.exception))

    def test_n11_never_arrives(self):
        path = ("A", "A1", "M", "B1")
        groups = self.groups[:3]
        result = journey(
            path, STATES, EDGES, GOALS, groups, self.spans,
            terminal=self.terminal, composition=COMPOSITION, journey_id="N-11",
        )
        self.assertEqual(result.journey.status, JourneyStatus.NOT_ARRIVED)
        self.assertIsNone(result.journey.first_arrival_index)
        self.assertEqual(result.journey.last_index, 3)
        self.assertEqual(result.prefix, ())
        self.assertEqual(result.journey.episode_status, EpisodeStatus.NOT_ARRIVED)
        self.assertIsNone(result.episode)
        self.assertEqual(tuple(step.state for step in result.path), path)

    def test_empty_goals_do_not_arrive(self):
        result = journey(PATH, STATES, EDGES, (), self.groups, self.spans, journey_id="no-goal")
        self.assertEqual(result.journey.status, JourneyStatus.NOT_ARRIVED)
        self.assertIsNone(result.episode)

    def test_one_state_goal_is_a_main_journey_without_an_episode(self):
        result = journey(("B",), STATES, EDGES, GOALS, (), (), journey_id="point")
        self.assertEqual(result.journey.status, JourneyStatus.MAIN)
        self.assertEqual(result.journey.first_arrival_index, 0)
        self.assertEqual(result.journey.episode_status, EpisodeStatus.NO_TERMINAL)
        blocked = journey(
            ("B",), STATES, EDGES, GOALS, (), (),
            terminal=self.terminal, journey_id="point-terminal",
        )
        self.assertEqual(blocked.journey.episode_status, EpisodeStatus.TERMINAL_NOT_VALID)


class RefusalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spans, cls.groups, cls.terminal = master_request()

    def test_unknown_state(self):
        with self.assertRaises(InputError) as caught:
            journey(("A", "Z"), STATES, EDGES, GOALS, ((1, "row2", 0),), self.spans)
        self.assertIn("unknown state Z", str(caught.exception))

    def test_missing_phase_lookup(self):
        groups = self.groups[:-1] + ((6, "row3", 9),)
        with self.assertRaises(InputError) as caught:
            journey(PATH, STATES, EDGES, GOALS, groups, self.spans)
        self.assertIn("no GroupSpan for row3 group 9", str(caught.exception))

    def test_duplicate_phase_lookup(self):
        extra = _span("row3", 3, Phase.B, 17, 20)
        with self.assertRaises(InputError) as caught:
            journey(PATH, STATES, EDGES, GOALS, self.groups, self.spans + (extra,))
        self.assertIn("duplicate phase lookup for row3 group 3", str(caught.exception))

    def test_a_step_without_a_group_has_no_phase(self):
        with self.assertRaises(InputError) as caught:
            journey(PATH, STATES, EDGES, GOALS, self.groups[:-1], self.spans)
        self.assertIn("step 6 has no phase", str(caught.exception))

    def test_phase_b_before_phase_a_is_refused(self):
        spans = (
            _span("row3", 0, Phase.B, 0, 4),
            _span("row2", 0, Phase.A, 4, 8),
            _span("row2", 1, Phase.B, 8, 12),
        )
        groups = ((1, "row3", 0), (2, "row2", 0), (3, "row2", 1))
        with self.assertRaises(InputError) as caught:
            journey(("A", "A1", "M", "B"), STATES, EDGES + (("M", "B"),), GOALS, groups, spans)
        self.assertIn("not all A followed by all B", str(caught.exception))

    def test_a_gap_between_steps_is_refused(self):
        spans = (
            _span("row2", 0, Phase.A, 0, 4),
            _span("row2", 1, Phase.A, 5, 8),
            _span("row3", 0, Phase.B, 8, 12),
        )
        groups = ((1, "row2", 0), (2, "row2", 1), (3, "row3", 0))
        with self.assertRaises(InputError) as caught:
            journey(("A", "A1", "M", "B"), STATES, EDGES + (("M", "B"),), GOALS, groups, spans)
        self.assertIn("not contiguous", str(caught.exception))

    def test_phase_b_must_start_where_phase_a_ends(self):
        spans = (
            _span("row2", 0, Phase.A, 0, 4),
            _span("row2", 1, Phase.A, 4, 8),
            _span("row3", 0, Phase.B, 9, 12),
        )
        groups = ((1, "row2", 0), (2, "row2", 1), (3, "row3", 0))
        with self.assertRaises(InputError) as caught:
            journey(("A", "A1", "M", "B"), STATES, EDGES + (("M", "B"),), GOALS, groups, spans)
        self.assertIn("phase B does not start where phase A ends", str(caught.exception))

    def test_duplicate_state_edge_and_goal_are_refused(self):
        with self.assertRaises(InputError):
            journey(PATH, STATES + ("A",), EDGES, GOALS, self.groups, self.spans)
        with self.assertRaises(InputError):
            journey(PATH, STATES, EDGES + (("A", "A1"),), GOALS, self.groups, self.spans)
        with self.assertRaises(InputError):
            journey(PATH, STATES, EDGES, GOALS + ("B",), self.groups, self.spans)

    def test_a_boolean_is_not_a_step(self):
        groups = ((True, "row2", 0),)
        with self.assertRaises(InputError):
            journey(("A", "A1"), STATES, EDGES, GOALS, groups, self.spans)

    def test_an_empty_path_is_not_a_journey(self):
        with self.assertRaises(InputError) as caught:
            journey((), STATES, EDGES, GOALS, (), ())
        self.assertIn("path is empty", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
