"""PROJECT-07 — Main and terminal journeys (README §C, §F.3 Stage F, §G.5.7).

Stage 1 is the mathematical core only. A supplied path is checked against the
supplied edges. Its first arrival in the goal set decides the journey. The
phase of each step is copied from the GroupSpan named by that step's StepGroup.
The core does not infer a phase from a time, and it does not replace the
supplied path with its main-journey prefix.

The episode skeleton is a PROJECT-01 chain. The terminal knots are a PROJECT-05
trajectory, placed so that they start at the finish. The arguments are in
PROOFS.md.
"""

from dataclasses import dataclass

from project01_ordered_units import SegmentedChain
from project04_row1_boundaries import Phase, Terminal, TerminalStatus
from project05_trajectories import trajectory

__all__ = [
    "InputError",
    "JourneyStatus",
    "EpisodeStatus",
    "PathStep",
    "StepGroup",
    "PhaseRow",
    "Journey",
    "Prefix",
    "TerminalStep",
    "Episode",
    "JourneyResult",
    "journey",
]


class InputError(ValueError):
    """P07.E1. The request is not a journey on the supplied graph."""


class JourneyStatus:
    """P07.T.Journey.status."""

    MAIN = "main-journey"
    NOT_FIRST = "not-first-arrival"
    NOT_ARRIVED = "not-arrived"


class EpisodeStatus:
    """P07.T.Journey.episode_status. Produced is the only status that carries episode rows."""

    PRODUCED = "produced"
    JOURNEY_NOT_MAIN = "journey-not-main"
    NOT_ARRIVED = "not-arrived"
    TERMINAL_NOT_VALID = "terminal-not-valid"
    NO_TERMINAL = "no-terminal-supplied"


@dataclass(frozen=True)
class PathStep:
    """P07.T.PathStep. step_index counts states from the start of the supplied path."""

    step_index: int
    state: str


@dataclass(frozen=True)
class StepGroup:
    """P07.T.StepGroup. step counts edges from 1. The group is named, not inferred."""

    step: int
    row_id: str
    group_index: int


@dataclass(frozen=True)
class PhaseRow:
    """P07.T.Phase. phase, start_abs, and end_abs are copied from the looked-up GroupSpan."""

    step: int
    phase: Phase
    start_abs: int
    end_abs: int


@dataclass(frozen=True)
class Journey:
    """P07.T.Journey. first_arrival_index is absent exactly when the path never meets a goal."""

    journey_id: str
    status: str
    first_arrival_index: int
    last_index: int
    episode_status: str


@dataclass(frozen=True)
class Prefix:
    """P07.T.Prefix. One state of the main journey contained in a longer path."""

    step_index: int
    state: str


@dataclass(frozen=True)
class TerminalStep:
    """P07.T.TerminalStep. knot_term is C_level. knot_abs is finish_abs + C_level."""

    level: int
    knot_term: int
    knot_abs: int


@dataclass(frozen=True)
class Episode:
    """P07.T.Episode. The skeleton is the PROJECT-01 chain of (n2, n3, n1)."""

    episode_id: str
    journey_id: str
    n2: int
    n3: int
    n1: int
    skeleton: SegmentedChain
    terminal_steps: tuple


@dataclass(frozen=True)
class JourneyResult:
    """The supplied path is kept in full. prefix is present only for not-first-arrival."""

    journey: Journey
    path: tuple
    prefix: tuple
    phases: tuple
    episode: Episode
    states: tuple
    edges: tuple
    goals: tuple


def _fail(message):
    raise InputError(f"P07.E1: {message}")


def _text(value, what):
    if not isinstance(value, str) or not value:
        _fail(f"{what} must be a non-empty string")
    return value


def _index(value, what):
    if isinstance(value, bool) or not isinstance(value, int):
        _fail(f"{what} must be an integer")
    return value


def _unique(items, what):
    seen = set()
    for item in items:
        if item in seen:
            _fail(f"duplicate {what} {item}")
        seen.add(item)


def _states(states):
    if isinstance(states, (str, bytes)) or not isinstance(states, (list, tuple)):
        _fail("states must be a list of state names")
    names = tuple(_text(state, "a state") for state in states)
    if not names:
        _fail("the graph has no states")
    _unique(names, "state")
    return names


def _edges(edges, known):
    if isinstance(edges, (str, bytes)) or not isinstance(edges, (list, tuple)):
        _fail("edges must be a list of pairs")
    rows = []
    for edge in edges:
        if not isinstance(edge, (list, tuple)) or len(edge) != 2:
            _fail("an edge must be a pair of states")
        pair = (_text(edge[0], "an edge state"), _text(edge[1], "an edge state"))
        for state in pair:
            if state not in known:
                _fail(f"unknown state {state}")
        rows.append(pair)
    _unique(rows, "edge")
    return tuple(rows)


def _goals(goals, known):
    if isinstance(goals, (str, bytes)) or not isinstance(goals, (list, tuple)):
        _fail("goals must be a list of states")
    names = tuple(_text(goal, "a goal") for goal in goals)
    for goal in names:
        if goal not in known:
            _fail(f"unknown state {goal}")
    _unique(names, "goal")
    return names


def _path(path, known):
    if isinstance(path, (str, bytes)) or not isinstance(path, (list, tuple)):
        _fail("the path must be a list of states")
    names = tuple(_text(state, "a path state") for state in path)
    if not names:
        _fail("the path is empty")
    for state in names:
        if state not in known:
            _fail(f"unknown state {state}")
    return names


def _check_edges(path, edges):
    """P07.V1. A missing edge is malformed input, not a journey result."""

    known = set(edges)
    for left, right in zip(path, path[1:]):
        if (left, right) not in known:
            _fail(f"edge {left}→{right} does not exist")


def _step_groups(groups, step_count):
    if isinstance(groups, (str, bytes)) or not isinstance(groups, (list, tuple)):
        _fail("step groups must be a list")
    rows = []
    for group in groups:
        if isinstance(group, StepGroup):
            step, row_id, group_index = group.step, group.row_id, group.group_index
        elif isinstance(group, (list, tuple)) and len(group) == 3:
            step, row_id, group_index = group
        else:
            _fail("a step group must name a step, a row, and a group index")
        step = _index(step, "a step")
        row_id = _text(row_id, "a row id")
        group_index = _index(group_index, "a group index")
        if group_index < 0:
            _fail(f"group index {group_index} is negative")
        rows.append(StepGroup(step, row_id, group_index))
    steps = [row.step for row in rows]
    _unique(steps, "step")
    expected = list(range(1, step_count + 1))
    if sorted(steps) != expected:
        missing = [step for step in expected if step not in steps]
        if missing:
            _fail(f"step {missing[0]} has no phase")
        _fail("a step group does not belong to this path")
    return tuple(sorted(rows, key=lambda row: row.step))


def _spans(group_spans):
    if isinstance(group_spans, (str, bytes)) or not isinstance(group_spans, (list, tuple)):
        _fail("group spans must be a list")
    found = {}
    for span in group_spans:
        row_id = _text(getattr(span, "row_id", None), "a group span row")
        group_index = _index(getattr(span, "group_index", None), "a group span index")
        if group_index < 0:
            _fail(f"group index {group_index} is negative")
        key = (row_id, group_index)
        if key in found:
            _fail(f"duplicate phase lookup for {row_id} group {group_index}")
        phase = getattr(span, "phase", None)
        if not isinstance(phase, Phase):
            _fail("a group span phase must be the PROJECT-04 phase A or B")
        start_abs = _index(getattr(span, "start_abs", None), "a group span start")
        end_abs = _index(getattr(span, "end_abs", None), "a group span end")
        if end_abs <= start_abs:
            _fail(f"group span {row_id} group {group_index} does not advance")
        found[key] = (phase, start_abs, end_abs)
    return found


def _phases(groups, spans):
    """OP.PHASES. The phase is the GroupSpan's phase. The times are not consulted."""

    rows = []
    for group in groups:
        key = (group.row_id, group.group_index)
        if key not in spans:
            _fail(f"no GroupSpan for {group.row_id} group {group.group_index}")
        phase, start_abs, end_abs = spans[key]
        rows.append(PhaseRow(group.step, phase, start_abs, end_abs))
    return tuple(rows)


def _order(phases):
    """P07.V3. Both phases occur, A then B, and successive ranges meet."""

    if not phases:
        return
    seen_b = False
    saw_a = False
    for row in phases:
        if row.phase is Phase.A:
            saw_a = True
            if seen_b:
                _fail("phases are not all A followed by all B")
        elif row.phase is Phase.B:
            seen_b = True
        else:
            _fail("a group span phase must be the PROJECT-04 phase A or B")
    if not saw_a or not seen_b:
        _fail("phases are not all A followed by all B")
    for left, right in zip(phases, phases[1:]):
        if right.start_abs != left.end_abs:
            if left.phase is Phase.A and right.phase is Phase.B:
                _fail("phase B does not start where phase A ends")
            _fail("step ranges are not contiguous")


def _arrival(path, goals):
    last_index = len(path) - 1
    first = next((index for index, state in enumerate(path) if state in goals), None)
    full = tuple(PathStep(index, state) for index, state in enumerate(path))
    if first is None:
        return JourneyStatus.NOT_ARRIVED, None, last_index, full, ()
    if first == last_index:
        return JourneyStatus.MAIN, first, last_index, full, ()
    prefix = tuple(Prefix(index, path[index]) for index in range(first + 1))
    return JourneyStatus.NOT_FIRST, first, last_index, full, prefix


def _phase_length(phases, phase):
    chosen = [row for row in phases if row.phase is phase]
    return chosen[-1].end_abs - chosen[0].start_abs


def _episode(journey_id, phases, terminal, composition):
    """OP.EPISODE. Produced only for a main journey whose terminal starts at the finish."""

    if terminal is None:
        return EpisodeStatus.NO_TERMINAL, None
    if not isinstance(terminal, Terminal):
        _fail("the terminal must be a PROJECT-04 terminal span")
    if terminal.status is not TerminalStatus.VALID:
        return EpisodeStatus.TERMINAL_NOT_VALID, None
    if phases and _phase_end(phases, Phase.B) != terminal.finish_abs:
        return EpisodeStatus.TERMINAL_NOT_VALID, None
    if terminal.start_abs != terminal.finish_abs:
        return EpisodeStatus.TERMINAL_NOT_VALID, None
    if not phases:
        return EpisodeStatus.TERMINAL_NOT_VALID, None
    if composition is None:
        _fail("the terminal composition was not supplied")
    if isinstance(terminal.n1, bool) or not isinstance(terminal.n1, int) or terminal.n1 < 1:
        _fail("a valid terminal has no positive column count")
    try:
        knots = trajectory(composition, n1=terminal.n1).knots
    except (ValueError, TypeError) as exc:
        _fail(str(exc))
    n2 = _phase_length(phases, Phase.A)
    n3 = _phase_length(phases, Phase.B)
    if n2 < 1 or n3 < 1:
        _fail("phase A and phase B must each occupy a positive Row 1 length")
    skeleton = SegmentedChain.from_composition((n2, n3, terminal.n1))
    steps = tuple(
        TerminalStep(knot.j, knot.column, terminal.finish_abs + knot.column) for knot in knots
    )
    episode = Episode("episode", journey_id, n2, n3, terminal.n1, skeleton, steps)
    return EpisodeStatus.PRODUCED, episode


def _phase_end(phases, phase):
    chosen = [row for row in phases if row.phase is phase]
    if not chosen:
        return None
    return chosen[-1].end_abs


def journey(path, states, edges, goals, step_groups, group_spans, terminal=None,
            composition=None, journey_id="journey"):
    """Classify one supplied path and, when the conditions hold, build its episode.

    The returned path is the supplied path. A prefix is added only when a goal
    occurs before the last state, and that prefix does not replace the path.
    """

    journey_id = _text(journey_id, "a journey id")
    state_rows = _states(states)
    known = set(state_rows)
    edge_rows = _edges(edges, known)
    goal_rows = _goals(goals, known)
    path_states = _path(path, known)
    _check_edges(path_states, edge_rows)
    groups = _step_groups(step_groups, len(path_states) - 1)
    phases = _phases(groups, _spans(group_spans))
    _order(phases)
    status, first, last_index, full_path, prefix = _arrival(path_states, set(goal_rows))
    if status == JourneyStatus.MAIN:
        episode_status, episode = _episode(journey_id, phases, terminal, composition)
    elif status == JourneyStatus.NOT_FIRST:
        episode_status, episode = EpisodeStatus.JOURNEY_NOT_MAIN, None
    else:
        episode_status, episode = EpisodeStatus.NOT_ARRIVED, None
    record = Journey(journey_id, status, first, last_index, episode_status)
    return JourneyResult(record, full_path, prefix, phases, episode, state_rows, edge_rows, goal_rows)
