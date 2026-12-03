"""PROJECT-08 stage 1: outcomes and catalogue logic.

Journey classification, episode existence, polygon shape, the supplied
valence, and the training match stay separate facts. The polygon class comes
from PROJECT-05. The journey and the episode come from PROJECT-07. This module
does not infer success or disappointment from a shape.
"""

import enum
from dataclasses import dataclass

from project05_trajectories import Representation, trajectory
from project07_main_terminal_journeys import (
    EpisodeStatus,
    JourneyResult,
    JourneyStatus,
)


class InputError(ValueError):
    """The supplied request cannot be evaluated. The message names P08.E1."""


class Evaluation(enum.Enum):
    EVALUATED = "evaluated"
    NOT_EVALUATED = "not-evaluated"


class OutcomeName(enum.Enum):
    INCOMPLETE = "incomplete"
    SUCCESS = "success"
    DISAPPOINTMENT = "disappointment"


VALENCES = frozenset({OutcomeName.SUCCESS.value, OutcomeName.DISAPPOINTMENT.value})


@dataclass(frozen=True)
class Valuation:
    """P08.T.Valuation. The valence is supplied. It is never inferred."""

    episode_ref: str
    valence: str = None
    reference_c: int = None


@dataclass(frozen=True)
class Outcome:
    """One evaluation. A conditional field is None exactly when its condition fails."""

    evaluation: str
    outcome: str
    shape: str
    training_match: bool
    reason: str
    curve_id: str
    composition: tuple


@dataclass(frozen=True)
class CatalogueItem:
    """One attribute of one catalogue item. The pair is the primary key."""

    item_id: str
    attribute: str


@dataclass(frozen=True)
class Complement:
    """One complementary pair. An item carries exactly one of the two names."""

    attribute: str
    complement: str


@dataclass(frozen=True)
class ImplicationRequest:
    """A premise and a conclusion. Each is a list of attribute names."""

    implication_id: str
    premise: tuple
    conclusion: tuple


@dataclass(frozen=True)
class Shared:
    """One attribute in the intersection I(C)."""

    attribute: str


@dataclass(frozen=True)
class Implication:
    """P08.V3. A vacuous implication is valid and has no counterexample."""

    implication_id: str
    valid: bool
    vacuous: bool
    counterexample: str


@dataclass(frozen=True)
class CatalogueResult:
    """The shared attributes and one row for each requested implication."""

    shared: tuple
    implications: tuple


@dataclass(frozen=True)
class TrainingRelation:
    """The training match, the polygon class, and whether the duration binds them.

    `matches` is the definition: every part equals c*. `affine` is the
    PROJECT-05 polygon class. `duration_binds` is n1 = J × c*. The proof that
    this equality makes the two agree is in PROOFS.md. This record only
    reports the three facts.
    """

    composition: tuple
    reference_c: int
    n1: int
    part_count: int
    matches: bool
    affine: bool
    duration_binds: bool


def _fail(detail):
    raise InputError(f"P08.E1: {detail}")


def _positive(value, name):
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        _fail(f"{name} must be a positive integer")
    return value


def _composition(value):
    if isinstance(value, (str, bytes)) or not isinstance(value, tuple):
        _fail("the terminal composition must be a tuple of positive integers")
    if not value:
        _fail("the terminal composition must be a tuple of positive integers")
    return tuple(_positive(part, "a composition part") for part in value)


def _text(value, name):
    if not isinstance(value, str) or value == "":
        _fail(f"{name} must be a non-empty string")
    return value


def training_relation(composition, reference_c):
    """Report the match, the polygon, and the duration condition. Do not infer one from another."""

    parts = _composition(composition)
    reference = _positive(reference_c, "c*")
    found = trajectory(parts, n1=sum(parts))
    polygon = found.shape(Representation.POLYGON)
    return TrainingRelation(
        composition=parts,
        reference_c=reference,
        n1=sum(parts),
        part_count=len(parts),
        matches=all(part == reference for part in parts),
        affine=polygon.classification.value == "affine",
        duration_binds=sum(parts) == len(parts) * reference,
    )


def _terminal_curve(episode, composition, curve_id):
    """The curve is the episode's terminal, or the request is refused.

    The composition's PROJECT-05 knots must be the knot columns already on the
    episode. A later SourceRef names this same curve_id and this composition.
    """

    parts = _composition(composition)
    name = _text(curve_id, "curve_id")
    try:
        found = trajectory(parts, n1=episode.n1, curve_id=name)
    except (TypeError, ValueError) as caught:
        _fail(f"the supplied curve is not the episode terminal ({caught})")
    knots = tuple(knot.column for knot in found.knots)
    episode_knots = tuple(step.knot_term for step in episode.terminal_steps)
    if knots != episode_knots or found.curve.n1 != episode.n1:
        _fail("the supplied curve is not the episode terminal")
    polygon = found.shape(Representation.POLYGON)
    return found.curve, polygon.classification.value


def outcome(journey_result, valence=None, reference_c=None, composition=None,
            curve_id="terminal"):
    """Evaluate one PROJECT-07 journey. The valence is used only when it is supplied."""

    if not isinstance(journey_result, JourneyResult):
        _fail("the journey must be a PROJECT-07 journey result")
    status = journey_result.journey.status
    if valence is not None:
        if valence not in VALENCES:
            _fail("valence must be success or disappointment")
        if status is not JourneyStatus.MAIN:
            _fail("a valence was supplied for a journey that is not a main journey")
    if reference_c is not None:
        reference_c = _positive(reference_c, "c*")

    if status is JourneyStatus.NOT_FIRST:
        if reference_c is not None or composition is not None:
            _fail("a training match was requested without a terminal curve")
        return Outcome(
            Evaluation.NOT_EVALUATED.value, None, None, None,
            "the journey is not-first-arrival", None, None,
        )
    if status is JourneyStatus.NOT_ARRIVED:
        if reference_c is not None or composition is not None:
            _fail("a training match was requested without a terminal curve")
        return Outcome(
            Evaluation.EVALUATED.value, OutcomeName.INCOMPLETE.value,
            None, None, None, None, None,
        )
    if status is not JourneyStatus.MAIN:
        _fail("the journey status is not a PROJECT-07 classification")
    if valence is None:
        _fail("an outcome was requested without a supplied valence")

    produced = journey_result.journey.episode_status is EpisodeStatus.PRODUCED
    episode = journey_result.episode
    if produced != (episode is not None):
        _fail("the episode does not agree with the journey classification")
    if reference_c is not None and not produced:
        _fail("a training match was requested without a terminal curve")
    if not produced:
        if composition is not None:
            _fail("a terminal curve was supplied for a journey with no episode")
        return Outcome(Evaluation.EVALUATED.value, valence, None, None, None, None, None)
    if composition is None:
        _fail("a completed episode has no terminal curve")

    curve, shape = _terminal_curve(episode, composition, curve_id)
    matched = None
    if reference_c is not None:
        matched = all(part == reference_c for part in curve.composition)
    return Outcome(
        Evaluation.EVALUATED.value, valence, shape, matched, None,
        curve.curve_id, curve.composition,
    )


def catalogue(items, complements, implications):
    """I(C), complement pairs, and one validity row for each implication."""

    rows = tuple(items)
    pairs = tuple(complements)
    requests = tuple(implications)
    if not rows:
        _fail("the catalogue has no items")
    attributes = {}
    order = []
    appearance = []
    for row in rows:
        if not isinstance(row, CatalogueItem):
            _fail("a catalogue row must be a CatalogueItem")
        item_id = _text(row.item_id, "item_id")
        attribute = _text(row.attribute, "attribute")
        if item_id not in attributes:
            attributes[item_id] = set()
            order.append(item_id)
        if attribute in attributes[item_id]:
            _fail(f"item {item_id} repeats attribute {attribute}")
        attributes[item_id].add(attribute)
        if attribute not in appearance:
            appearance.append(attribute)

    seen_pairs = set()
    for pair in pairs:
        if not isinstance(pair, Complement):
            _fail("a complement must be a Complement")
        left = _text(pair.attribute, "attribute")
        right = _text(pair.complement, "complement")
        if left == right:
            _fail("a complement pair must name two attributes")
        key = frozenset((left, right))
        if key in seen_pairs:
            _fail(f"complement pair {left}/{right} is repeated")
        seen_pairs.add(key)
        for item_id in order:
            held = attributes[item_id]
            if (left in held) == (right in held):
                _fail(f"item {item_id} does not carry exactly one of {left}/{right}")

    shared_names = set.intersection(*(attributes[item_id] for item_id in order))
    shared = tuple(Shared(name) for name in appearance if name in shared_names)

    findings = []
    seen_ids = set()
    for request in requests:
        if not isinstance(request, ImplicationRequest):
            _fail("an implication must be an ImplicationRequest")
        implication_id = _text(request.implication_id, "implication_id")
        if implication_id in seen_ids:
            _fail(f"implication {implication_id} is repeated")
        seen_ids.add(implication_id)
        premise = tuple(_text(name, "a premise attribute") for name in request.premise)
        conclusion = tuple(_text(name, "a conclusion attribute") for name in request.conclusion)
        holders = []
        counterexample = None
        for item_id in order:
            held = attributes[item_id]
            if all(name in held for name in premise):
                holders.append(item_id)
                if counterexample is None and not all(name in held for name in conclusion):
                    counterexample = item_id
        vacuous = not holders
        valid = counterexample is None
        findings.append(Implication(
            implication_id, valid, vacuous, None if valid else counterexample,
        ))
    return CatalogueResult(shared, tuple(findings))
