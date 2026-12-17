"""Checkpoint A: published stage A values, G versus S, skeletons, N-2 and N-3."""

import unittest
from fractions import Fraction

from project02_uniform_fitting import (UNCONSTRAINED_REASON, FitMode, Interval, RowData, Unconstrained,
                                       UnsupportedInput, boundaries, fit, fit_set, gaps, native_indices, skeleton,
                                       width_ratio)

from master_example.checkpoint_a_fixture import (CE31, FITS, N2_POINTS, N2_REASON, N3_FLOAT, RATIOS, SKELETONS, SOUNDS)


def _fraction(text):
    return Fraction(text)


def _row(row_id):
    groups = {}
    for recorded_row, group_index, sound_index, start, end in SOUNDS:
        if recorded_row == row_id:
            groups.setdefault(group_index, []).append((sound_index, Interval(_fraction(start), _fraction(end))))
    ordered = tuple(tuple(interval for _, interval in sorted(groups[index])) for index in sorted(groups))
    return RowData(row_id, ordered)


def _ce31_row():
    groups = tuple(tuple(Interval(_fraction(start), _fraction(end)) for start, end in group) for group in CE31["groups"])
    return RowData("r", groups)


class CheckpointA(unittest.TestCase):
    def test_m_a1_through_m_a3(self):
        rows = {"row2": _row("row2"), "row3": _row("row3")}
        for item in FITS:
            row_id, mode_name = item["set_id"].split(".")
            mode = FitMode[mode_name]
            row = rows[row_id]
            fitted = fit(row, mode)
            points = boundaries(row, mode)
            with self.subTest(item["set_id"]):
                self.assertEqual(fitted.set_id, item["set_id"])
                self.assertEqual(points, tuple(_fraction(value) for value in item["boundaries"]))
                self.assertEqual(fitted.lattice.width, _fraction(item["width"]))
                self.assertEqual(fitted.lattice.offset, _fraction(item["offset"]))
                self.assertEqual(tuple(str(multiple) for _, multiple in gaps(points, fitted.lattice)), item["multiples"])
                if item["native"] is not None:
                    self.assertEqual(native_indices(points, fitted.lattice), tuple(int(value) for value in item["native"]))

    def test_g_versus_s_ratios(self):
        for row_id, ratio in RATIOS:
            row = _row(row_id)
            self.assertEqual(width_ratio(fit(row, FitMode.G), fit(row, FitMode.S)), int(ratio))

    def test_ce31_g_and_s_differ(self):
        row = _ce31_row()
        self.assertEqual(fit(row, FitMode.G).lattice.width, _fraction(CE31["width_g"]))
        self.assertEqual(fit(row, FitMode.S).lattice.width, _fraction(CE31["width_s"]))
        self.assertEqual(width_ratio(fit(row, FitMode.G), fit(row, FitMode.S)), int(CE31["ratio"]))

    def test_m_a4_skeletons(self):
        for row_id, composition, count in SKELETONS:
            result = skeleton(_row(row_id))
            expected = tuple(int(part) for part in composition)
            self.assertEqual(result.chain.composition, expected)
            self.assertEqual(result.chain.n, int(count))
            self.assertEqual([block.kind for block in result.blocks], ["group"] * len(expected))

    def test_n2_empty_and_singleton(self):
        self.assertEqual(UNCONSTRAINED_REASON, N2_REASON)
        for points in N2_POINTS:
            with self.subTest(points=points):
                result = fit_set("s", tuple(_fraction(point) for point in points))
                self.assertIsInstance(result, Unconstrained)
                self.assertEqual(result.reason, N2_REASON)

    def test_n3_float_coordinate(self):
        with self.assertRaises(UnsupportedInput):
            Interval(N3_FLOAT, 1)
        with self.assertRaises(UnsupportedInput):
            fit_set("s", (0, N3_FLOAT))


if __name__ == "__main__":
    unittest.main()
