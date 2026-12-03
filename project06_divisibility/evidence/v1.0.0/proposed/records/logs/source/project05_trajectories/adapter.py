"""Name the sorter rejections that README §G.5.5(F) calls P05.E1.

The container's value check rejects an empty composition, a part at or below zero, and a
factor at or below zero before the mathematical core is called. It uses the sorter's sentence.
Those three rejections keep that sentence, and this adapter adds the name P05.E1.

A composition whose sum is not n1 still reaches the core, which already names P05.E1.

The same sorter sentence, "POS needs an integer >= 1", is also used for a nonpositive n1 and
for a nonpositive census n. Those are not P05.E1. A Boolean and a float are refused by the
codec, with different messages, and are not P05.E1 either.
"""

_PART_OR_FACTOR = "POS needs an integer >= 1"
_EMPTY = "S.C.nonempty-list: the list must not be empty"


def _named(message, table, column):
    named = False
    if table == "Curve" and column == "composition":
        named = message in (f"constraint: {_EMPTY}", f"wrong-type: {_PART_OR_FACTOR}")
    elif table == "" and column == "factor":
        named = message == f"wrong-type: {_PART_OR_FACTOR}"
    if named and "(P05.E1)" not in message:
        return f"{message} (P05.E1)"
    return message


def annotate(check, table, column, reason):
    """A sorter rejection, with P05.E1 only for an empty composition, a part <= 0, or a factor <= 0."""

    return _named(f"{check}: {reason}", table, column)


def annotate_schema(message, location):
    """The same naming for the container value check that reports these before the core runs.

    The location's last segment is the column. A nonpositive n1 and a nonpositive census n use
    the part's sentence and are left unchanged.
    """

    if not isinstance(location, str) or "." not in location:
        return message
    column = location.rsplit(".", 1)[-1]
    table = "Curve" if column == "composition" else ""
    return _named(message, table, column)
