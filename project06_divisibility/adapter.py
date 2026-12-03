"""Name the sorter rejections that README §G.5.6(F) calls P06.E1.

The container's value check rejects an Integer value at or below zero before the mathematical
core is called. A repeated integer_id is a sorter duplicate or a sorter conflict, also before
the core. Those rejections keep the sorter's sentence, and this adapter adds the name P06.E1.

A Boolean and a float are refused by the codec, with different messages, and are not P06.E1.
A repeated pair_id uses the same sorter sentence and is not P06.E1: the named case is a
repeated integer id.
"""

_NONPOSITIVE = "POS needs an integer >= 1"


def _named(message, table, column, check):
    value = table == "Integer" and column == "value" and message == f"wrong-type: {_NONPOSITIVE}"
    repeated = table == "Integer" and check in ("duplicate", "conflict")
    if (value or repeated) and "(P06.E1)" not in message:
        return f"{message} (P06.E1)"
    return message


def annotate(check, table, column, reason):
    """A sorter rejection, with P06.E1 for a nonpositive integer value or a repeated integer id."""

    return _named(f"{check}: {reason}", table, column, check)


def annotate_schema(message, location):
    """The same naming when the codec reports a nonpositive integer value before SORT."""

    if not isinstance(location, str) or not location.endswith(".value") or "integers" not in location:
        return message
    return _named(message, "Integer", "value", "wrong-type")
