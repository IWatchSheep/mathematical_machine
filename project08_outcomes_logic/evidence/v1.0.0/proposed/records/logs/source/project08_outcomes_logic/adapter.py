"""Name the sorter rejections that README §G.5.8(F) calls P08.E1.

A shape whose curve is not in the request, and an episode whose journey is not
in the request, are foreign-key rejections. A repeated catalogue item, complement,
or implication is a sorter duplicate or a sorter conflict. Those rejections keep
the sorter's sentence, and this adapter adds the name P08.E1.

A Boolean, a float, and any other rejection use the sorter's own sentence and are
not named P08.E1.
"""

_FOREIGN = {("missing-reference", "Shape"), ("missing-reference", "Episode")}
_REPEATED = {
    ("duplicate", "CatalogueItem"), ("conflict", "CatalogueItem"),
    ("duplicate", "Complement"), ("conflict", "Complement"),
    ("duplicate", "ImplicationRequest"), ("conflict", "ImplicationRequest"),
}


def _named(message, table, check):
    if ((check, table) in _FOREIGN or (check, table) in _REPEATED) and "(P08.E1)" not in message:
        return f"{message} (P08.E1)"
    return message


def annotate(check, table, column, reason):
    """A sorter rejection, with P08.E1 for a broken curve, episode, or catalogue key."""

    return _named(f"{check}: {reason}", table, check)


def annotate_schema(message, location):
    """Codec refusals keep their own sentences. The named cases are reported by SORT."""

    return message
