"""Master examples for PROJECT-08 Stage 1 (README §F.5.2 Stage G, §G.5.8).

The journey is the accepted PROJECT-07 master journey. The polygon is the
PROJECT-05 polygon of its terminal composition. The valence is supplied.
"""

import sys

from project07_main_terminal_journeys import journey
from project07_main_terminal_journeys.demo import (
    COMPOSITION,
    EDGES,
    GOALS,
    PATH,
    STATES,
    master_request,
)

from .core import (
    CatalogueItem,
    Complement,
    Evaluation,
    ImplicationRequest,
    OutcomeName,
    catalogue,
    outcome,
)


def master_journey(path=PATH, composition=COMPOSITION, terminal=None, journey_id="M",
                    groups=None):
    """One PROJECT-07 journey on the master graph. The terminal is the accepted Row 1."""

    spans, accepted_groups, accepted = master_request()
    return journey(
        path, STATES, EDGES, GOALS,
        accepted_groups if groups is None else groups, spans,
        terminal=accepted if terminal is None else terminal,
        composition=composition, journey_id=journey_id,
    )


def catalogue_c():
    """Fixture C. E5 is absent. Each item carries one side of each pair."""

    rows = []
    variants = (
        ("E1", "success", "affine"),
        ("E2", "success", "non-affine"),
        ("E3", "disappointment", "affine"),
        ("E4", "disappointment", "non-affine"),
    )
    for item_id, valence, shape in variants:
        rows.append(CatalogueItem(item_id, "completed"))
        rows.append(CatalogueItem(item_id, valence))
        rows.append(CatalogueItem(item_id, shape))
    pairs = (
        Complement("completed", "incomplete"),
        Complement("success", "disappointment"),
        Complement("affine", "non-affine"),
    )
    requests = (
        ImplicationRequest("success-implies-affine", ("success",), ("affine",)),
        ImplicationRequest("affine-implies-success", ("affine",), ("success",)),
        ImplicationRequest("incomplete-implies-success", ("incomplete",), ("success",)),
    )
    return catalogue(rows, pairs, requests)


def main():
    result = master_journey()
    found = outcome(result, valence="success", reference_c=2, composition=COMPOSITION)
    shared = catalogue_c()
    checks = (
        found.evaluation == Evaluation.EVALUATED.value,
        found.outcome == OutcomeName.SUCCESS.value,
        found.shape == "affine",
        found.training_match is True,
        found.composition == COMPOSITION,
        found.curve_id == "terminal",
        tuple(row.attribute for row in shared.shared) == ("completed",),
        shared.implications[0].valid is False and shared.implications[0].counterexample == "E2",
        shared.implications[1].valid is False and shared.implications[1].counterexample == "E3",
        shared.implications[2].valid is True and shared.implications[2].vacuous is True,
    )
    if not all(checks):
        print("master examples M-G1 and M-G5 did not meet the stage checks", file=sys.stderr)
        return 1
    print("M-G1: evaluated success, polygon affine, training match c*=2, curve (2, 2, 2)")
    print("M-G5: I(C) = {completed}; success⇒affine fails at E2; incomplete⇒success is vacuous")
    return 0


if __name__ == "__main__":
    sys.exit(main())
