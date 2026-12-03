"""PROJECT-04 — Row 1 and boundary preservation (Stage C; README §F.3, §F.4, §G.5.4).

Stage 1 is the mathematical core only. It places one supplied lattice over a piece, keeps every
source coordinate, and classifies the terminal span. It does not fit rows, merge lattices, or
build a container.

The only conversion from a time to an integer is PROJECT-02's Lattice.index_of (P02.OP.INDEX).
Piece indices and terminal counts are differences of those integers (README §G.1.3). Nothing is
rounded. A required boundary that misses the lattice is an input error (P04.E1). A terminal that
does not exist is one of six returned statuses, decided in the order §G.5.4 states.
"""

import enum
from dataclasses import dataclass
from fractions import Fraction

from project02_uniform_fitting import FitMode, Lattice, OffGrid, RowData, boundaries, exact, group_spans

__all__ = [
    "Phase",
    "PlacedRow",
    "Piece",
    "TerminalStatus",
    "AlignmentStatus",
    "Column",
    "Alignment",
    "Row1GroupSpan",
    "Terminal",
    "Row1",
    "row1",
]


class Phase(enum.Enum):
    """Which episode phase a row belongs to. Supplied with the row; never inferred from its times."""

    A = "A"
    B = "B"


class TerminalStatus(enum.Enum):
    """P04.T.TerminalSpan.status, in the precedence §G.5.4 fixes."""

    VALID = "valid"
    ABSENT = "absent"
    NOT_AT_FINISH = "not-at-finish"
    OFF_GRID = "off-grid"
    INVALID_SPAN = "invalid-span"
    OUTSIDE_PIECE = "outside-piece"


class AlignmentStatus(enum.Enum):
    ALIGNED = "aligned"
    NON_ALIGNED = "non-aligned"


@dataclass(frozen=True)
class PlacedRow:
    """A PROJECT-02 row and the phase copied onto each of its Row 1 group spans."""

    row: RowData
    phase: Phase

    def __post_init__(self):
        if not isinstance(self.row, RowData):
            raise TypeError(f"a placed row needs a RowData, got {type(self.row).__name__}")
        if not isinstance(self.phase, Phase):
            raise TypeError(f"phase must be Phase.A or Phase.B, got {self.phase!r}")


@dataclass(frozen=True)
class Piece:
    """P04.T.Piece. Omitted finish, terminal start, and terminal end keep their specified defaults."""

    piece_id: str
    span_start: Fraction
    span_end: Fraction
    finish: Fraction = None
    terminal_start: Fraction = None
    terminal_end: Fraction = None

    def __post_init__(self):
        if not isinstance(self.piece_id, str) or not self.piece_id:
            raise ValueError("piece_id must be a non-empty string")
        object.__setattr__(self, "span_start", exact(self.span_start, "span start"))
        object.__setattr__(self, "span_end", exact(self.span_end, "span end"))
        if self.finish is not None:
            object.__setattr__(self, "finish", exact(self.finish, "finish"))
        if self.terminal_start is not None:
            object.__setattr__(self, "terminal_start", exact(self.terminal_start, "terminal start"))
        if self.terminal_end is not None:
            object.__setattr__(self, "terminal_end", exact(self.terminal_end, "terminal end"))


@dataclass(frozen=True)
class Column:
    """One Row 1 column. piece_index is local to the piece; abs_index is on the lattice."""

    piece_index: int
    abs_index: int
    start: Fraction
    end: Fraction


@dataclass(frozen=True)
class Alignment:
    """One source boundary. t is that coordinate, unaltered. Indices are present only when aligned."""

    row_id: str
    kind: str
    boundary_index: int
    t: Fraction
    required: bool
    status: AlignmentStatus
    abs_index: int = None
    piece_index: int = None


@dataclass(frozen=True)
class Row1GroupSpan:
    """P04.T.GroupSpan. The span times are copied from the row; the indices are Row 1 indices."""

    row_id: str
    group_index: int
    phase: Phase
    span_start: Fraction
    span_end: Fraction
    start_abs: int
    end_abs: int
    start_piece: int
    end_piece: int


@dataclass(frozen=True)
class Terminal:
    """One terminal classification. Fields that the status does not carry stay None."""

    status: TerminalStatus
    finish: Fraction
    finish_abs: int
    terminal_start: Fraction = None
    terminal_end: Fraction = None
    start_abs: int = None
    end_abs: int = None
    start_piece: int = None
    end_piece: int = None
    n1: int = None
    reason: str = None


@dataclass(frozen=True)
class Row1:
    """The lattice restricted to the piece, the alignments, the group spans, and the terminal."""

    row1_id: str
    piece_id: str
    fit_mode: FitMode
    lattice: Lattice
    span_start: Fraction
    span_end: Fraction
    start_abs: int
    column_count: int
    columns: tuple
    alignments: tuple
    group_spans: tuple
    terminal: Terminal

    @property
    def finish_piece(self):
        """Local piece index of the finish. It is not an absolute index."""

        return self.terminal.finish_abs - self.start_abs


def _on_lattice(lattice, t, what):
    """P04.E1 when t misses Λ₁. The integer, when it exists, comes only from index_of."""

    found = lattice.index_of(t)
    if isinstance(found, OffGrid):
        raise ValueError(f"P04.E1: {what} {t} is not on the Row 1 lattice")
    return found


def _finish_time(rows):
    chosen = [placed for placed in rows if placed.phase is Phase.B]
    if len(chosen) != 1:
        raise ValueError("P04.E1: finish was not supplied and there is not exactly one phase-B row")
    return group_spans(chosen[0].row)[-1].end


def _align(placed, mode, lattice, start_abs):
    """Required boundaries are the fit mode's set. The other set is reported and never required."""

    alignments = []
    for kind, points in (("group", boundaries(placed.row, FitMode.G)), ("sound", boundaries(placed.row, FitMode.S))):
        required = (mode is FitMode.G and kind == "group") or (mode is FitMode.S and kind == "sound")
        for boundary_index, t in enumerate(points):
            found = lattice.index_of(t)
            if isinstance(found, OffGrid):
                if required:
                    raise ValueError(
                        f"P04.E1: required {kind} boundary {t} of row {placed.row.row_id} "
                        "is not on the Row 1 lattice")
                alignments.append(Alignment(
                    placed.row.row_id, kind, boundary_index, t, False, AlignmentStatus.NON_ALIGNED))
            else:
                alignments.append(Alignment(
                    placed.row.row_id, kind, boundary_index, t, required, AlignmentStatus.ALIGNED,
                    found, found - start_abs))
    spans = []
    for span in group_spans(placed.row):
        start_abs_group = _on_lattice(lattice, span.start, f"group span start of row {placed.row.row_id}")
        end_abs_group = _on_lattice(lattice, span.end, f"group span end of row {placed.row.row_id}")
        spans.append(Row1GroupSpan(
            placed.row.row_id, span.group_index, placed.phase, span.start, span.end,
            start_abs_group, end_abs_group, start_abs_group - start_abs, end_abs_group - start_abs))
    return tuple(alignments), tuple(spans)


def _terminal(lattice, start_abs, span_start, span_end, finish, finish_abs, terminal_start, terminal_end):
    """The six statuses, in the only order §G.5.4 allows. A later status is not consulted earlier."""

    if terminal_end is None:
        return Terminal(TerminalStatus.ABSENT, finish, finish_abs, reason="no terminal end was supplied")
    t_s = finish if terminal_start is None else terminal_start
    if t_s != finish:
        return Terminal(TerminalStatus.NOT_AT_FINISH, finish, finish_abs, t_s, terminal_end,
                        reason="terminal start is not the finish")
    start_index = lattice.index_of(t_s)
    end_index = lattice.index_of(terminal_end)
    if isinstance(start_index, OffGrid) or isinstance(end_index, OffGrid):
        return Terminal(TerminalStatus.OFF_GRID, finish, finish_abs, t_s, terminal_end,
                        reason="a terminal endpoint is not on the Row 1 lattice")
    if terminal_end <= t_s:
        return Terminal(TerminalStatus.INVALID_SPAN, finish, finish_abs, t_s, terminal_end,
                        start_abs=start_index, end_abs=end_index,
                        reason="terminal end is not after its start")
    if t_s < span_start or terminal_end > span_end:
        return Terminal(TerminalStatus.OUTSIDE_PIECE, finish, finish_abs, t_s, terminal_end,
                        reason="the terminal does not lie inside the piece")
    return Terminal(
        TerminalStatus.VALID, finish, finish_abs, t_s, terminal_end,
        start_index, end_index, start_index - start_abs, end_index - start_abs, end_index - start_index)


def row1(lattice, mode, rows, piece):
    """OP.ROW1 and OP.TERMINAL for one fit mode. G and S are never mixed in the result.

    lattice is the supplied Row 1 lattice (M1, or a refinement of it). A merger cycle, a union,
    or a Fitted result is not a lattice and is refused. Confirming which merger lattice was
    supplied belongs to the stage 2 adapter; this function places the lattice it is given.
    """

    if not isinstance(lattice, Lattice):
        raise TypeError(f"Row 1 needs a Lattice, got {type(lattice).__name__}")
    if mode not in (FitMode.G, FitMode.S):
        raise ValueError(f"P04.E1: fit mode must be G or S, got {mode!r}")
    if not isinstance(rows, (tuple, list)):
        raise TypeError(f"rows must be a tuple of PlacedRow, got {type(rows).__name__}")
    placed = []
    seen = set()
    for item in rows:
        if not isinstance(item, PlacedRow):
            raise TypeError(f"rows must contain PlacedRow values, got {type(item).__name__}")
        if item.row.row_id in seen:
            raise ValueError(f"P04.E1: row id {item.row.row_id} is repeated")
        seen.add(item.row.row_id)
        placed.append(item)
    if not isinstance(piece, Piece):
        raise TypeError(f"piece must be a Piece, got {type(piece).__name__}")
    if not piece.span_start < piece.span_end:
        raise ValueError("P04.E1: piece span end must be after its start")

    start_abs = _on_lattice(lattice, piece.span_start, "piece span start")
    end_abs = _on_lattice(lattice, piece.span_end, "piece span end")
    columns = tuple(
        Column(i, start_abs + i, lattice.offset + (start_abs + i) * lattice.width,
               lattice.offset + (start_abs + i + 1) * lattice.width)
        for i in range(end_abs - start_abs))

    alignments, spans = [], []
    for item in placed:
        row_alignments, row_spans = _align(item, mode, lattice, start_abs)
        alignments.extend(row_alignments)
        spans.extend(row_spans)

    finish = piece.finish if piece.finish is not None else _finish_time(placed)
    finish_abs = _on_lattice(lattice, finish, "finish")
    terminal = _terminal(
        lattice, start_abs, piece.span_start, piece.span_end, finish, finish_abs,
        piece.terminal_start, piece.terminal_end)
    return Row1(
        f"{piece.piece_id}.{mode.value}", piece.piece_id, mode, lattice,
        piece.span_start, piece.span_end, start_abs, end_abs - start_abs, columns,
        tuple(alignments), tuple(spans), terminal)
