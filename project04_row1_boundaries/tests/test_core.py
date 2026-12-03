"""PROJECT-04 core: hand-stated Row 1 results and an index oracle that does not call index_of.

The oracle divides by the width with Fraction and accepts the quotient only when its denominator
is 1. PROJECT-02's Lattice.index_of, which this package calls, is a different function. The tests
compare the two.
"""

import unittest
from decimal import Decimal
from fractions import Fraction as F

from project02_uniform_fitting import FitMode, Interval, Lattice, RowData, UnsupportedInput, fit
from project02_uniform_fitting.tests.test_core import ROW2, ROW3
from project03_subdivisions_cycles import merge
from project04_row1_boundaries import (
    AlignmentStatus,
    Phase,
    Piece,
    PlacedRow,
    TerminalStatus,
    row1,
)


def oracle_index(offset, width, t):
    quotient = (F(t) - F(offset)) / F(width)
    if quotient.denominator != 1:
        return None
    return int(quotient)


def shift(row, delta):
    groups = tuple(tuple(Interval(sound.start + delta, sound.end + delta) for sound in group) for group in row.groups)
    return RowData(row.row_id, groups)


def placed(row, phase):
    return PlacedRow(row, phase)


ROW2_MARK = RowData("row2", (
    (Interval(0, F(5, 4)), Interval(F(5, 4), 2)),
    (Interval(2, F(7, 2)), Interval(F(7, 2), 4)),
))


def master_lattice():
    merged = merge(fit(ROW2, FitMode.G).lattice, fit(ROW3, FitMode.G).lattice)
    return merged.m1


def master_rows():
    return (placed(ROW2, Phase.A), placed(ROW3, Phase.B))


def piece(**changes):
    values = dict(piece_id="M", span_start=0, span_end=13, finish=10, terminal_start=10, terminal_end=13)
    values.update(changes)
    return Piece(**values)


class Reuse(unittest.TestCase):
    def test_the_master_lattice_is_the_accepted_merger(self):
        self.assertEqual(master_lattice(), Lattice(0, F(1, 2)))

    def test_indices_match_the_independent_oracle(self):
        result = row1(master_lattice(), FitMode.G, master_rows(), piece())
        for alignment in result.alignments:
            oracle = oracle_index(0, F(1, 2), alignment.t)
            if alignment.status is AlignmentStatus.ALIGNED:
                self.assertEqual(alignment.abs_index, oracle)
            else:
                self.assertIsNone(oracle)


class MasterExample(unittest.TestCase):
    def setUp(self):
        self.result = row1(master_lattice(), FitMode.G, master_rows(), piece())

    def test_m_c1_twenty_six_columns_cover_the_piece(self):
        result = self.result
        self.assertEqual(result.column_count, 26)
        self.assertEqual(result.start_abs, 0)
        self.assertEqual(len(result.columns), 26)
        self.assertEqual(result.columns[0].start, 0)
        self.assertEqual(result.columns[-1].end, 13)
        self.assertEqual([column.piece_index for column in result.columns], list(range(26)))
        self.assertEqual([column.abs_index for column in result.columns], list(range(26)))
        self.assertTrue(all(column.end - column.start == F(1, 2) for column in result.columns))

    def test_m_c2_required_group_indices_and_unchanged_coordinates(self):
        groups = {(item.row_id, item.t): item.abs_index
                  for item in self.result.alignments if item.kind == "group"}
        self.assertEqual(groups, {("row2", 0): 0, ("row2", 2): 4, ("row2", 4): 8,
                                  ("row3", 4): 8, ("row3", F(11, 2)): 11, ("row3", 7): 14,
                                  ("row3", F(17, 2)): 17, ("row3", 10): 20})
        self.assertTrue(all(item.required and item.status is AlignmentStatus.ALIGNED
                            for item in self.result.alignments if item.kind == "group"))
        self.assertEqual(ROW2.groups[0][0].start, 0)
        self.assertEqual(ROW3.groups[-1][-1].end, 10)

    def test_m_c2s_sound_boundaries_are_aligned_but_not_required(self):
        sounds = {(item.row_id, item.boundary_index): item.abs_index
                  for item in self.result.alignments if item.kind == "sound"}
        self.assertEqual(sounds[("row2", 0)], 0)
        self.assertEqual([sounds[("row2", i)] for i in range(5)], [0, 3, 4, 7, 8])
        self.assertEqual([sounds[("row3", i)] for i in range(9)], [8, 10, 11, 13, 14, 16, 17, 19, 20])
        self.assertTrue(all(item.status is AlignmentStatus.ALIGNED and not item.required
                            for item in self.result.alignments if item.kind == "sound"))

    def test_m_c3_and_m_c4_finish_and_terminal(self):
        terminal = self.result.terminal
        self.assertEqual(terminal.status, TerminalStatus.VALID)
        self.assertEqual((terminal.finish, terminal.finish_abs, self.result.finish_piece), (10, 20, 20))
        self.assertEqual((terminal.start_abs, terminal.end_abs, terminal.n1), (20, 26, 6))
        self.assertEqual((terminal.start_piece, terminal.end_piece), (20, 26))
        self.assertEqual((terminal.terminal_end - terminal.terminal_start) / F(1, 2), 6)

    def test_group_spans_copy_the_source_spans(self):
        spans = self.result.group_spans
        self.assertEqual([(span.row_id, span.phase, span.span_start, span.span_end, span.start_abs, span.end_abs)
                          for span in spans], [
            ("row2", Phase.A, 0, 2, 0, 4),
            ("row2", Phase.A, 2, 4, 4, 8),
            ("row3", Phase.B, 4, F(11, 2), 8, 11),
            ("row3", Phase.B, F(11, 2), 7, 11, 14),
            ("row3", Phase.B, 7, F(17, 2), 14, 17),
            ("row3", Phase.B, F(17, 2), 10, 17, 20),
        ])
        self.assertTrue(all(span.start_piece == span.start_abs - self.result.start_abs for span in spans))

    def test_s_fit_of_the_same_fixture_uses_the_sound_boundaries_as_required(self):
        result = row1(Lattice(0, F(1, 2)), FitMode.S, master_rows(), piece())
        self.assertTrue(all(item.required for item in result.alignments if item.kind == "sound"))
        self.assertTrue(all(not item.required and item.status is AlignmentStatus.ALIGNED
                            for item in result.alignments if item.kind == "group"))
        self.assertEqual(result.column_count, 26)


class VariantAndCounterexamples(unittest.TestCase):
    def test_m_prime_keeps_the_off_grid_sound_and_the_same_row(self):
        rows = (placed(ROW2_MARK, Phase.A), placed(ROW3, Phase.B))
        result = row1(Lattice(0, F(1, 2)), FitMode.G, rows, piece())
        odd = [item for item in result.alignments if item.t == F(5, 4)]
        self.assertEqual(len(odd), 1)
        self.assertEqual(odd[0].status, AlignmentStatus.NON_ALIGNED)
        self.assertFalse(odd[0].required)
        self.assertIsNone(odd[0].abs_index)
        self.assertEqual(odd[0].t, F(5, 4))
        self.assertEqual(result.column_count, 26)
        self.assertEqual(result.terminal.n1, 6)

    def test_the_same_sound_is_an_error_when_s_fit_requires_it(self):
        rows = (placed(ROW2_MARK, Phase.A), placed(ROW3, Phase.B))
        with self.assertRaises(ValueError) as caught:
            row1(Lattice(0, F(1, 2)), FitMode.S, rows, piece())
        self.assertIn("required sound boundary 5/4", str(caught.exception))

    def test_n4_off_grid_terminal_is_not_outside_the_piece(self):
        result = row1(master_lattice(), FitMode.G, master_rows(), piece(terminal_end=F(53, 4)))
        self.assertEqual(result.terminal.status, TerminalStatus.OFF_GRID)
        self.assertIsNone(result.terminal.n1)
        self.assertIsNone(result.terminal.start_abs)
        self.assertGreater(F(53, 4), 13)

    def test_n5a_equal_endpoints_are_an_invalid_span(self):
        terminal = row1(master_lattice(), FitMode.G, master_rows(), piece(terminal_end=10)).terminal
        self.assertEqual(terminal.status, TerminalStatus.INVALID_SPAN)
        self.assertEqual((terminal.start_abs, terminal.end_abs), (20, 20))
        self.assertIsNone(terminal.n1)

    def test_n5b_a_different_terminal_start_is_not_at_the_finish(self):
        terminal = row1(master_lattice(), FitMode.G, master_rows(),
                        piece(terminal_start=F(21, 2))).terminal
        self.assertEqual(terminal.status, TerminalStatus.NOT_AT_FINISH)
        self.assertEqual(terminal.terminal_start, F(21, 2))
        self.assertEqual(oracle_index(0, F(1, 2), F(21, 2)), 21)
        self.assertIsNone(terminal.start_abs)

    def test_absent_when_no_terminal_end_is_supplied(self):
        terminal = row1(master_lattice(), FitMode.G, master_rows(), piece(terminal_end=None, terminal_start=None)).terminal
        self.assertEqual(terminal.status, TerminalStatus.ABSENT)
        self.assertEqual(terminal.finish_abs, 20)
        self.assertIsNone(terminal.terminal_end)
        self.assertIsNone(terminal.n1)

    def test_coverage_is_not_occupancy(self):
        result = row1(master_lattice(), FitMode.G, master_rows(), piece())
        sounds = [sound for row in (ROW2, ROW3) for group in row.groups for sound in group]
        occupied = [column for column in result.columns
                    if any(sound.start < column.end and column.start < sound.end for sound in sounds)]
        self.assertLess(len(occupied), result.column_count)
        self.assertTrue(all(column.start >= 10 for column in result.columns[20:]))
        self.assertFalse(hasattr(result, "occupancy"))


class Precedence(unittest.TestCase):
    def setUp(self):
        self.rows = master_rows()
        self.lattice = Lattice(0, F(1, 2))

    def test_not_at_finish_wins_over_off_grid(self):
        terminal = row1(self.lattice, FitMode.G, self.rows,
                        piece(terminal_start=F(1, 4), terminal_end=F(53, 4))).terminal
        self.assertEqual(terminal.status, TerminalStatus.NOT_AT_FINISH)

    def test_off_grid_wins_over_an_inverted_or_exterior_end(self):
        terminal = row1(self.lattice, FitMode.G, self.rows, piece(terminal_end=F(1, 4))).terminal
        self.assertEqual(terminal.status, TerminalStatus.OFF_GRID)

    def test_invalid_span_wins_over_outside_the_piece(self):
        terminal = row1(self.lattice, FitMode.G, self.rows,
                        piece(finish=14, terminal_start=14, terminal_end=14)).terminal
        self.assertEqual(terminal.status, TerminalStatus.INVALID_SPAN)
        self.assertEqual((terminal.start_abs, terminal.end_abs), (28, 28))

    def test_outside_the_piece_wins_over_a_positive_count(self):
        terminal = row1(self.lattice, FitMode.G, self.rows, piece(terminal_end=14)).terminal
        self.assertEqual(terminal.status, TerminalStatus.OUTSIDE_PIECE)
        self.assertIsNone(terminal.n1)
        self.assertEqual(oracle_index(0, F(1, 2), 14) - oracle_index(0, F(1, 2), 10), 8)


class Coordinates(unittest.TestCase):
    def test_s1_shifted_piece_changes_absolute_indices_only(self):
        rows = (placed(shift(ROW2, 4), Phase.A), placed(shift(ROW3, 4), Phase.B))
        lattice = merge(fit(rows[0].row, FitMode.G).lattice, fit(rows[1].row, FitMode.G).lattice).m1
        self.assertEqual(lattice, Lattice(0, F(1, 2)))
        result = row1(lattice, FitMode.G, rows, Piece("S1", 4, 17, 14, 14, 17))
        groups = [item.abs_index for item in result.alignments if item.row_id == "row2" and item.kind == "group"]
        self.assertEqual(groups, [8, 12, 16])
        self.assertEqual([item.piece_index for item in result.alignments
                          if item.row_id == "row2" and item.kind == "group"], [0, 4, 8])
        self.assertEqual((result.start_abs, result.column_count, result.terminal.finish_abs, result.finish_piece),
                         (8, 26, 28, 20))
        self.assertEqual((result.terminal.start_abs, result.terminal.end_abs, result.terminal.n1), (28, 34, 6))

    def test_s2_negative_start(self):
        rows = (placed(shift(ROW2, -3), Phase.A), placed(shift(ROW3, -3), Phase.B))
        lattice = merge(fit(rows[0].row, FitMode.G).lattice, fit(rows[1].row, FitMode.G).lattice).m1
        self.assertEqual(lattice, Lattice(0, F(1, 2)))
        self.assertEqual(fit(rows[0].row, FitMode.G).lattice.offset, 1)
        result = row1(lattice, FitMode.G, rows, Piece("S2", -3, 10, 7, 7, 10))
        groups = [item.abs_index for item in result.alignments if item.row_id == "row2" and item.kind == "group"]
        self.assertEqual(groups, [-6, -2, 2])
        self.assertEqual([item.piece_index for item in result.alignments
                          if item.row_id == "row2" and item.kind == "group"], [0, 4, 8])
        self.assertEqual(result.columns[0].start, -3)
        self.assertEqual((result.start_abs, result.terminal.finish_abs, result.finish_piece, result.terminal.n1),
                         (-6, 14, 20, 6))
        self.assertEqual(result.column_count, 26)

    def test_rational_width_and_a_negative_coordinate(self):
        lattice = Lattice(F(1, 3), F(2, 3))
        start, end, finish = F(-5, 3), F(7, 3), F(1, 3)
        result = row1(lattice, FitMode.G, (), Piece("R", start, end, finish, finish, end))
        self.assertEqual(oracle_index(F(1, 3), F(2, 3), start), -3)
        self.assertEqual((result.start_abs, result.column_count, result.finish_piece, result.terminal.n1),
                         (-3, 6, 3, 3))
        self.assertEqual(result.columns[0].start, start)
        self.assertEqual(result.columns[-1].end, end)

    def test_a_refinement_keeps_the_boundaries_and_changes_the_count(self):
        result = row1(Lattice(0, F(1, 4)), FitMode.G, master_rows(), piece())
        self.assertEqual(result.column_count, 52)
        self.assertEqual(result.terminal.n1, 12)
        groups = [item.abs_index for item in result.alignments if item.row_id == "row2" and item.kind == "group"]
        self.assertEqual(groups, [0, 8, 16])


class Refusals(unittest.TestCase):
    def test_float_and_bool_are_unsupported(self):
        with self.assertRaises(UnsupportedInput):
            Piece("M", 0.5, 13)
        with self.assertRaises(UnsupportedInput):
            Piece("M", True, 13)
        with self.assertRaises(UnsupportedInput):
            Piece("M", Decimal("0.5"), 13)

    def test_a_span_endpoint_off_the_lattice_is_an_input_error(self):
        with self.assertRaises(ValueError) as caught:
            row1(Lattice(0, F(1, 2)), FitMode.G, master_rows(), piece(span_start=F(1, 4)))
        self.assertIn("piece span start", str(caught.exception))

    def test_a_required_group_boundary_off_the_lattice_is_an_input_error(self):
        with self.assertRaises(ValueError) as caught:
            row1(Lattice(0, 3), FitMode.G, master_rows(), Piece("M", 0, 12, 0, 0, 3))
        self.assertIn("required group boundary", str(caught.exception))

    def test_the_common_cycle_and_a_fitted_result_are_not_row_1(self):
        merged = merge(fit(ROW2, FitMode.G).lattice, fit(ROW3, FitMode.G).lattice)
        with self.assertRaises(TypeError):
            row1(merged.m2, FitMode.G, master_rows(), piece())
        with self.assertRaises(TypeError):
            row1(fit(ROW2, FitMode.G), FitMode.G, master_rows(), piece())
        with self.assertRaises(ValueError):
            row1(Lattice(4, 6), FitMode.G, master_rows(), piece())

    def test_default_finish_needs_one_phase_b_row(self):
        with self.assertRaises(ValueError) as caught:
            row1(master_lattice(), FitMode.G, (placed(ROW2, Phase.A),), Piece("M", 0, 13, None, None, 13))
        self.assertIn("phase-B", str(caught.exception))
        doubled = (placed(ROW3, Phase.B), PlacedRow(RowData("other", ROW3.groups), Phase.B))
        with self.assertRaises(ValueError):
            row1(master_lattice(), FitMode.G, doubled, Piece("M", 0, 13, None, None, 13))

    def test_an_explicit_finish_off_the_lattice_is_an_input_error(self):
        with self.assertRaises(ValueError) as caught:
            row1(master_lattice(), FitMode.G, master_rows(), piece(finish=F(1, 4), terminal_start=F(1, 4)))
        self.assertIn("finish", str(caught.exception))

    def test_given_mode_and_a_repeated_row_are_refused(self):
        with self.assertRaises(ValueError):
            row1(master_lattice(), FitMode.GIVEN, master_rows(), piece())
        with self.assertRaises(ValueError):
            row1(master_lattice(), FitMode.G, master_rows() + (placed(ROW2, Phase.A),), piece())


if __name__ == "__main__":
    unittest.main()
