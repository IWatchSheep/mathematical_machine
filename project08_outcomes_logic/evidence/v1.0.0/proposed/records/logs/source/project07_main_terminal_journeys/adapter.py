"""Name the sorter rejections that README §G.5.7(F) calls P07.E1.

An unknown state is a foreign-key rejection on a path step, an edge, or a goal.
A step whose group is not among the supplied spans is a foreign-key rejection on
that step group. A repeated group span is a sorter duplicate or a sorter conflict.
Those rejections keep the sorter's sentence, and this adapter adds the name P07.E1.

A Boolean, a float, and a duplicate state id use the sorter's own sentence and are
not named P07.E1.
"""

_STATE_TABLES = ("PathStep", "Edge", "Goal")


def _named(message, table, check):
    unknown = table in _STATE_TABLES and check == "missing-reference"
    missing_group = table == "StepGroup" and check == "missing-reference"
    repeated_span = table == "GroupSpan" and check in ("duplicate", "conflict")
    if (unknown or missing_group or repeated_span) and "(P07.E1)" not in message:
        return f"{message} (P07.E1)"
    return message


def annotate(check, table, column, reason):
    """A sorter rejection, with P07.E1 for an unknown state or a phase-lookup defect."""

    return _named(f"{check}: {reason}", table, check)


def annotate_schema(message, location):
    """Codec refusals keep their own sentences. An unknown state is reported by SORT."""

    return message
