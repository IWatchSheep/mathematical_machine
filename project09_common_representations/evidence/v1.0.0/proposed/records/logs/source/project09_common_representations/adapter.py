"""Name the sorter rejections that README §G.5.9(F) calls P09.E1.

A fixture whose chain or episode is absent, a union whose chain is absent, a
phase or graph row whose fixture is absent, and an arithmetic row whose integer
is absent, are foreign-key rejections. A repeated fixture, phase, count, census
row, class, or full property is a sorter duplicate or a sorter conflict. Those
rejections keep the sorter's sentence, and this adapter adds the name P09.E1.

A Boolean, a float, and any other rejection use the sorter's own sentence and are
not named P09.E1.
"""

_FOREIGN = {
    ("missing-reference", "FixtureReading"),
    ("missing-reference", "Union"),
    ("missing-reference", "Phase"),
    ("missing-reference", "Class"),
    ("missing-reference", "CoprimePair"),
    ("missing-reference", "FactorPair"),
    ("missing-reference", "SquareFactor"),
    ("missing-reference", "Edge"),
    ("missing-reference", "Goal"),
    ("missing-reference", "FullProperty"),
    ("missing-reference", "Sound"),
    ("missing-reference", "Row1"),
    ("missing-reference", "Journey"),
    ("missing-reference", "State"),
    ("missing-reference", "Outcome"),
}
_REPEATED = {
    ("duplicate", "FixtureReading"), ("conflict", "FixtureReading"),
    ("duplicate", "Phase"), ("conflict", "Phase"),
    ("duplicate", "Count"), ("conflict", "Count"),
    ("duplicate", "CensusRow"), ("conflict", "CensusRow"),
    ("duplicate", "Class"), ("conflict", "Class"),
    ("duplicate", "FullProperty"), ("conflict", "FullProperty"),
    ("duplicate", "CoprimePair"), ("conflict", "CoprimePair"),
    ("duplicate", "FactorPair"), ("conflict", "FactorPair"),
    ("duplicate", "SquareFactor"), ("conflict", "SquareFactor"),
}


def _named(message, table, check):
    if ((check, table) in _FOREIGN or (check, table) in _REPEATED) and "(P09.E1)" not in message:
        return f"{message} (P09.E1)"
    return message


def annotate(check, table, column, reason):
    """A sorter rejection, with P09.E1 for a broken citation or a repeated request key."""

    return _named(f"{check}: {reason}", table, check)


def annotate_schema(message, location):
    """Codec refusals keep their own sentences. The named cases are reported by SORT."""

    return message
