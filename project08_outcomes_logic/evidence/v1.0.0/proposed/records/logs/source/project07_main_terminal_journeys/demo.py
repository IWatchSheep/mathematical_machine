"""Master example M for PROJECT-07 Stage 1 (README §F.5.1, §G.7.2 F).

The graph, the path, and the terminal come from the accepted Row 1 of the
master fitting. This module checks the journey; it does not rebuild that Row 1.
"""

import sys

from project02_uniform_fitting import FitMode, fit
from project02_uniform_fitting.tests.test_core import ROW2, ROW3
from project03_subdivisions_cycles import merge
from project04_row1_boundaries import Phase, Piece, PlacedRow, row1

from .core import EpisodeStatus, JourneyStatus, journey

STATES = ("A", "A1", "M", "B1", "B2", "B3", "B")
EDGES = (
    ("A", "A1"), ("A1", "M"), ("M", "B1"), ("B1", "B2"),
    ("B2", "B3"), ("B3", "B"), ("B", "B3"),
)
GOALS = ("B",)
PATH = ("A", "A1", "M", "B1", "B2", "B3", "B")
COMPOSITION = (2, 2, 2)


def master_row1():
    """The accepted Row 1 whose group spans and terminal this journey reads."""

    rows = (PlacedRow(ROW2, Phase.A), PlacedRow(ROW3, Phase.B))
    piece = Piece("M", 0, 13, 10, 10, 13)
    merged = merge(fit(ROW2, FitMode.G).lattice, fit(ROW3, FitMode.G).lattice)
    return row1(merged.m1, FitMode.G, rows, piece)


def master_request():
    """The supplied request for path γ. Each step names one group span."""

    placed = master_row1()
    spans = placed.group_spans
    expected = (
        ("row2", 0, Phase.A, 0, 4),
        ("row2", 1, Phase.A, 4, 8),
        ("row3", 0, Phase.B, 8, 11),
        ("row3", 1, Phase.B, 11, 14),
        ("row3", 2, Phase.B, 14, 17),
        ("row3", 3, Phase.B, 17, 20),
    )
    found = tuple(
        (span.row_id, span.group_index, span.phase, span.start_abs, span.end_abs)
        for span in spans
    )
    if found != expected:
        raise RuntimeError("the accepted Row 1 group spans are not the master table")
    if placed.terminal.n1 != 6 or placed.terminal.finish_abs != 20:
        raise RuntimeError("the accepted terminal is not the master terminal")
    groups = tuple(
        (step, span.row_id, span.group_index) for step, span in enumerate(spans, start=1)
    )
    return spans, groups, placed.terminal


def main():
    spans, groups, terminal = master_request()
    result = journey(
        PATH, STATES, EDGES, GOALS, groups, spans,
        terminal=terminal, composition=COMPOSITION, journey_id="M",
    )
    episode = result.episode
    checks = (
        result.journey.status == JourneyStatus.MAIN,
        result.journey.first_arrival_index == 6,
        result.journey.last_index == 6,
        result.prefix == (),
        tuple(step.state for step in result.path) == PATH,
        episode is not None,
        episode.n2 == 8 and episode.n3 == 12 and episode.n1 == 6,
        episode.skeleton.cuts == (8, 20),
        tuple((step.level, step.knot_term, step.knot_abs) for step in episode.terminal_steps)
        == ((0, 0, 20), (1, 2, 22), (2, 4, 24), (3, 6, 26)),
        result.journey.episode_status == EpisodeStatus.PRODUCED,
    )
    if not all(checks):
        print("master example M did not meet M-F1 through M-F4", file=sys.stderr)
        return 1
    print("master example M: main journey, n2=8, n3=12, n1=6, skeleton cuts {8, 20}")
    print("terminal steps: (0, 0, 20), (1, 2, 22), (2, 4, 24), (3, 6, 26)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
