"""PROJECT-10 Stage 1 scheduling core.

The nine accepted components keep their own calculations. This module decides
which stages may run, in what order, and how a published result, a missing
optional input, a routing defect, an execution failure or a refused
publication becomes a stage status. It does not launch an executable.
"""

from dataclasses import dataclass, replace

from machine_exchange.codec import dumps_canonical, is_sha256_hex, sha256_hex
from machine_runner.runner import OK, STATUSES, PublicationRefused, Runner
from machine_sorter.router import route

# Names the accepted operations. Stage 1 does not call route or Runner.
_BOUND = (Runner.prepare, Runner.execute, Runner.publish, route, dumps_canonical, is_sha256_hex, PublicationRefused)

OPERATIONS = (
    ("OP.SCHEDULE", "topological order of StagePlan"),
    ("OP.CHECK-EDGE", "machine_sorter.route"),
    ("OP.BUILD-INPUT", "machine_exchange.dumps_canonical"),
    ("OP.RUN", "machine_runner.Runner.prepare, execute, publish"),
)

ASSUMPTIONS = (
    ("A1", "G-fit is primary"),
    ("A2", "Row 1 = M1 (or an M4 refinement)"),
    ("A3", "Rows meet: Row 2 then Row 3"),
    ("A4", "Finish line t* = b3, terminal starts there"),
    ("A5", "Height model H2: polygon and staircase both computed"),
    ("A6", "Outcome and valence are supplied, never inferred"),
)

LIMITATIONS = (
    "No empirical conclusion about music, emotion or stories is drawn.",
    "No claim is made about the Riemann hypothesis.",
    "Completing the abstract machine is not completing an audio, visual or storytelling system.",
    "This Stage 1 report is a scheduling result. It is not an end-to-end run of the nine executables.",
)

EDGE_CHECKS = ("X.V1", "X.V2", "X.V3", "X.V4", "version", "units", "assumptions")
_DEFECTS = ("not-run", "routing-error", "failed")
_SCHEDULES = ("completed", "blocked", "not-run", "routing-error", "failed")


class PlanError(Exception):
    """The trusted plan or a supplied verdict is broken. Exit 1. Nothing is scheduled."""


@dataclass(frozen=True)
class PlannedStage:
    fixture_id: str
    stage_id: str
    component: str
    command: str


@dataclass(frozen=True)
class StageRequirement:
    fixture_id: str
    stage_id: str
    requires_stage: str
    edge_id: str
    mode: str


@dataclass(frozen=True)
class DataEdge:
    edge_id: str
    producer: str
    consumer: str
    precondition: str


@dataclass(frozen=True)
class EdgeVerdict:
    outcome: str
    reason: str = ""
    failed_checks: tuple = ()


@dataclass(frozen=True)
class InvocationReport:
    publication: str
    intact: bool
    output_sha256: str
    non_existence: bool = False


@dataclass(frozen=True)
class StageRecord:
    fixture_id: str
    stage_id: str
    schedule: str
    run_id: str = ""
    execution: str = ""
    publication: str = ""
    blocked_by: str = ""
    reason: str = ""
    notes: tuple = ()
    invoked: bool = False
    output_sha256: str = ""
    intact: bool = False
    non_existence: bool = False


@dataclass(frozen=True)
class EdgeCheckItem:
    check: str
    passed: bool
    detail: str


@dataclass(frozen=True)
class EdgeCheck:
    fixture_id: str
    edge_id: str
    to_stage: str
    from_run: str
    outcome: str
    to_run: str = ""
    reason: str = ""
    checks: tuple = ()


@dataclass(frozen=True)
class SourceRef:
    role: str
    origin: str
    source_run: str
    source_document_sha256: str
    source_table: str
    source_key_text: str


@dataclass(frozen=True)
class InputPlan:
    fixture_id: str
    stage_id: str
    included: tuple
    omitted: tuple


@dataclass(frozen=True)
class MachineStatus:
    status: str
    completed: int
    blocked: int
    not_run: int
    routing_error: int
    failed: int


@dataclass(frozen=True)
class MachineReport:
    stages: tuple
    edges: tuple
    status: MachineStatus
    assumptions: tuple
    limitations: tuple
    exit_code: int
    inputs: tuple
    verification: tuple


DATA_EDGES = (
    DataEdge("I-01", "P02", "P03", "Fit status = fitted"),
    DataEdge("I-02", "P02", "P03", "Fit status = fitted; a different row"),
    DataEdge("I-03", "P03", "P04", "the P03 run's SourceRefs are I-01 and I-02"),
    DataEdge("I-04", "P02", "P04", "the same P02 run as I-01 and I-02"),
    DataEdge("I-05", "P04", "P05", "status = valid; otherwise the P05 stage is blocked"),
    DataEdge("I-06", "P04", "P07", "the same P04 run"),
    DataEdge("I-07", "P05", "P07", "the curve's terminal_span SourceRef is the I-06 row"),
    DataEdge("I-08", "P03", "P06", "row-units always; cycle-count only if M2 exists"),
    DataEdge("I-09", "P04", "P06", "status = valid; otherwise the field is absent"),
    DataEdge("I-10", "P05", "P08", "the same curve as I-07"),
    DataEdge("I-11", "P07", "P08", "the same fixture"),
    DataEdge("I-12", "P03", "P09", "M2 exists; otherwise the field is absent"),
    DataEdge("I-13", "P05", "P09", "n equal"),
    DataEdge("I-14", "P06", "P09", "n equal"),
    DataEdge("I-15", "P07", "P09", "the same fixture"),
    DataEdge("I-16", "P01-P09", "P10", "every stage is reported"),
    DataEdge("I-17", "P08", "P09", "the same fixture"),
    DataEdge("I-18", "P02", "P09", "the same fixture"),
    DataEdge("I-19", "P07", "P09", "the same fixture"),
    DataEdge("I-20", "P01", "P09", "n equal"),
    DataEdge("I-21", "P04", "P09", "the same fixture"),
)


def nine_component_plan(fixture_id="M"):
    """The nine accepted components and the DATA edges that carry their rows.

    I-16 is the report itself, so it is not a requirement between two stages.
    """
    stages = (
        PlannedStage(fixture_id, "p01", "P01", "count"),
        PlannedStage(fixture_id, "p02", "P02", "fit-rows"),
        PlannedStage(fixture_id, "p03", "P03", "merge"),
        PlannedStage(fixture_id, "p04", "P04", "row1"),
        PlannedStage(fixture_id, "p05", "P05", "trajectory"),
        PlannedStage(fixture_id, "p06", "P06", "arithmetic"),
        PlannedStage(fixture_id, "p07", "P07", "journey"),
        PlannedStage(fixture_id, "p08", "P08", "outcome"),
        PlannedStage(fixture_id, "p09", "P09", "project"),
    )
    pairs = (
        ("p03", "p02", "I-01", "required"),
        ("p03", "p02", "I-02", "required"),
        ("p04", "p03", "I-03", "required"),
        ("p04", "p02", "I-04", "required"),
        ("p05", "p04", "I-05", "required"),
        ("p06", "p03", "I-08", "required"),
        ("p06", "p04", "I-09", "optional"),
        ("p07", "p04", "I-06", "required"),
        ("p07", "p05", "I-07", "optional"),
        ("p08", "p05", "I-10", "optional"),
        ("p08", "p07", "I-11", "required"),
        ("p09", "p03", "I-12", "optional"),
        ("p09", "p05", "I-13", "optional"),
        ("p09", "p06", "I-14", "optional"),
        ("p09", "p07", "I-15", "required"),
        ("p09", "p08", "I-17", "required"),
        ("p09", "p02", "I-18", "optional"),
        ("p09", "p07", "I-19", "required"),
        ("p09", "p01", "I-20", "optional"),
        ("p09", "p04", "I-21", "required"),
    )
    requirements = tuple(
        StageRequirement(fixture_id, stage, producer, edge, mode)
        for stage, producer, edge, mode in pairs
    )
    return stages, requirements


class RecordingRun:
    """A Stage 1 stand-in for OP.RUN. It records calls and does not start a process."""

    def __init__(self, responses=None):
        self.responses = dict(responses or {})
        self.calls = []

    def prepare(self, stage, included):
        self.calls.append(("prepare", stage.stage_id, tuple(included)))
        return "run-" + stage.stage_id

    def execute(self, run_id):
        self.calls.append(("execute", run_id))
        return self._response(run_id)[0]

    def publish(self, run_id):
        self.calls.append(("publish", run_id))
        _execution, publication, intact, non_existence, output_sha256 = self._response(run_id)
        return InvocationReport(publication, intact, output_sha256, non_existence)

    def _response(self, run_id):
        stage_id = run_id.split("-", 1)[1]
        return self.responses.get(stage_id, (OK, "accepted", True, False, "a" * 64))


def topological_order(stages, requirements):
    """Deterministic order: a stage follows the stages it requires. Ties use the stage id."""
    seen = _validate(stages, requirements)
    waiting = {key: set() for key in seen}
    after = {key: set() for key in seen}
    for req in requirements:
        consumer = (req.fixture_id, req.stage_id)
        producer = (req.fixture_id, req.requires_stage)
        waiting[consumer].add(producer)
        after[producer].add(consumer)
    ready = sorted(key for key, needed in waiting.items() if not needed)
    order = []
    while ready:
        current = ready.pop(0)
        order.append(current)
        for nxt in sorted(after[current]):
            waiting[nxt].discard(current)
            if not waiting[nxt] and nxt not in order and nxt not in ready:
                ready.append(nxt)
        ready.sort()
    if len(order) != len(seen):
        left = sorted(set(seen) - set(order))
        names = ", ".join(f"{fixture}/{stage}" for fixture, stage in left)
        raise PlanError(f"dependency cycle involves {names}")
    return tuple(order)


def coordinate(stages, requirements, run, edge_verdict=None, request_sort=None):
    """Schedule one plan. A stage that is blocked, not-run or routing-error is not invoked."""
    order = topological_order(stages, requirements)
    by_key = {(stage.fixture_id, stage.stage_id): stage for stage in stages}
    reqs_of = {}
    for req in requirements:
        reqs_of.setdefault((req.fixture_id, req.stage_id), []).append(req)
    for key in reqs_of:
        reqs_of[key] = tuple(sorted(reqs_of[key], key=lambda item: (item.requires_stage, item.edge_id)))
    if edge_verdict is None:
        edge_verdict = lambda *_args: EdgeVerdict("routed")
    if request_sort is None:
        request_sort = lambda _stage: ""

    records = {}
    edges = []
    inputs = []
    for fixture_id, stage_id in order:
        stage = by_key[(fixture_id, stage_id)]
        sort_reason = request_sort(stage)
        if sort_reason:
            records[(fixture_id, stage_id)] = _stage(
                stage, "routing-error", reason=str(sort_reason))
            continue
        classified, new_edges = _classify(
            stage, reqs_of.get((fixture_id, stage_id), ()), records, edge_verdict)
        edges.extend(new_edges)
        decision = _decide(classified)
        if decision[0] != "run":
            schedule, blocked_by, reason, notes = decision[1:]
            records[(fixture_id, stage_id)] = _stage(
                stage, schedule, blocked_by=blocked_by, reason=reason, notes=notes)
            continue
        included, notes, omitted = decision[1:]
        plan = _build_input(stage, included, records, omitted)
        inputs.append(plan)
        run_id = run.prepare(stage, tuple(req.edge_id for req in included))
        if not run_id:
            raise PlanError("OP.RUN prepare did not return a run id")
        edges = _stamp_to_run(edges, fixture_id, stage_id, run_id, {req.edge_id for req in included})
        execution = run.execute(run_id)
        if execution not in STATUSES:
            raise PlanError(f"OP.RUN returned an unknown execution status {execution!r}")
        if execution != OK:
            records[(fixture_id, stage_id)] = _stage(
                stage, "failed", run_id=run_id, execution=execution,
                reason=f"execution {execution}", notes=notes, invoked=True)
            continue
        try:
            published = run.publish(run_id)
        except PublicationRefused:
            records[(fixture_id, stage_id)] = _stage(
                stage, "failed", run_id=run_id, execution=execution,
                publication="refused", reason="publication refused",
                notes=notes, invoked=True)
            continue
        if (published.publication == "accepted" and published.intact
                and is_sha256_hex(published.output_sha256)):
            records[(fixture_id, stage_id)] = _stage(
                stage, "completed", run_id=run_id, execution=execution,
                publication="accepted", notes=notes, invoked=True,
                output_sha256=published.output_sha256, intact=True,
                non_existence=published.non_existence)
            continue
        if published.publication != "accepted":
            reason = "publication refused"
        elif not published.intact:
            reason = "published result is not intact"
        else:
            reason = "published identity is not a SHA-256 digest"
        records[(fixture_id, stage_id)] = _stage(
            stage, "failed", run_id=run_id, execution=execution, publication="refused",
            reason=reason, notes=notes, invoked=True)

    stage_rows = tuple(records[key] for key in order)
    report = MachineReport(
        stage_rows, tuple(edges), _aggregate(stage_rows), ASSUMPTIONS, LIMITATIONS,
        0, tuple(inputs), ())
    return apply_verification(report, requirements)


def run_machine(stages, requirements, run, edge_verdict=None, request_sort=None):
    """Exit 0 with a scheduled report. Exit 1 when the plan or an internal check is broken."""
    try:
        return coordinate(stages, requirements, run, edge_verdict, request_sort)
    except PlanError as exc:
        return MachineReport(
            (), (), MachineStatus("incomplete", 0, 0, 0, 0, 0), ASSUMPTIONS,
            LIMITATIONS + (str(exc),), 1, (), ())


def apply_verification(report, requirements):
    """Attach P10.V1 through P10.V5. A failed check is not a successful complete report."""
    verification = verify_report(report, requirements)
    if all(passed for _name, passed, _detail in verification):
        return replace(report, verification=verification)
    return replace(
        report,
        status=replace(report.status, status="incomplete"),
        exit_code=1,
        limitations=report.limitations + ("internal verification failed",),
        verification=verification,
    )


def verify_report(report, requirements):
    """P10.V1 through P10.V5. A failure here is a scheduling defect, not a component result."""
    problems = {name: [] for name in ("P10.V1", "P10.V2", "P10.V3", "P10.V4", "P10.V5")}
    seen_edge = set()
    by_consumer = {}
    for edge in report.edges:
        identity = (edge.fixture_id, edge.edge_id, edge.to_stage)
        if identity in seen_edge:
            problems["P10.V2"].append(
                f"duplicate EdgeCheck {edge.fixture_id}/{edge.edge_id}/{edge.to_stage}")
        seen_edge.add(identity)
        by_consumer.setdefault((edge.fixture_id, edge.to_stage), []).append(edge)
    reqs_of = {}
    for req in requirements:
        reqs_of.setdefault((req.fixture_id, req.stage_id), []).append(req)
    invoked_runs = {}
    for stage in report.stages:
        if stage.schedule not in _SCHEDULES:
            problems["P10.V1"].append(f"{stage.stage_id} has an unknown schedule")
        if stage.invoked:
            invoked_runs[(stage.fixture_id, stage.stage_id, stage.run_id)] = stage
        if stage.schedule == "completed":
            if not stage.run_id or stage.execution != OK or stage.publication != "accepted" or not stage.intact:
                problems["P10.V1"].append(f"{stage.stage_id} completed without an intact published result")
            if not is_sha256_hex(stage.output_sha256):
                problems["P10.V1"].append(f"{stage.stage_id} completed without a SHA-256 output digest")
        if stage.schedule == "blocked":
            if stage.run_id or stage.invoked or stage.schedule == "failed":
                problems["P10.V3"].append(f"{stage.stage_id} treated non-existence as a run or a failure")
            if "mathematical non-existence" not in stage.reason:
                problems["P10.V3"].append(f"{stage.stage_id} blocked without naming non-existence")
        if stage.schedule in ("blocked", "not-run", "routing-error") and stage.run_id:
            problems["P10.V4"].append(f"{stage.stage_id} has a run id")
        if not stage.invoked:
            continue
        checks = {edge.edge_id: edge for edge in by_consumer.get((stage.fixture_id, stage.stage_id), ())}
        for req in reqs_of.get((stage.fixture_id, stage.stage_id), ()):
            check = checks.get(req.edge_id)
            if check is None:
                if req.mode == "required":
                    problems["P10.V2"].append(f"{stage.stage_id} ran without {req.edge_id}")
                continue
            if check.outcome == "routed":
                if check.to_run != stage.run_id:
                    problems["P10.V2"].append(f"{req.edge_id} was not bound to the prepared run")
            elif check.outcome == "blocked" and req.mode == "optional":
                if check.to_run:
                    problems["P10.V4"].append(f"{req.edge_id} has a consumer run although it was blocked")
            else:
                problems["P10.V2"].append(f"{stage.stage_id} ran after {req.edge_id} {check.outcome}")
    for edge in report.edges:
        if not edge.to_run:
            continue
        identity = (edge.fixture_id, edge.to_stage, edge.to_run)
        if edge.outcome != "routed" or identity not in invoked_runs:
            problems["P10.V4"].append(f"{edge.edge_id} has to_run before its consumer was prepared")
    if report.assumptions != ASSUMPTIONS:
        problems["P10.V5"].append("the report does not name assumptions A1 through A6")
    for sentence in LIMITATIONS[:3]:
        if sentence not in report.limitations:
            problems["P10.V5"].append("a required limitation is missing")
    if not report.limitations:
        problems["P10.V5"].append("the report lists no limitations")
    return tuple((name, not items, "; ".join(items)) for name, items in problems.items())


def _validate(stages, requirements):
    if not stages:
        raise PlanError("the stage plan is empty")
    seen = {}
    for stage in stages:
        if not all((stage.fixture_id, stage.stage_id, stage.component, stage.command)):
            raise PlanError("a planned stage is missing an identity")
        key = (stage.fixture_id, stage.stage_id)
        if key in seen:
            raise PlanError(f"duplicate planned stage {stage.fixture_id}/{stage.stage_id}")
        seen[key] = stage
    seen_req = set()
    edge_assignment = {}
    for req in requirements:
        if req.mode not in ("required", "optional"):
            raise PlanError(f"invalid requirement mode {req.mode!r}")
        if not req.edge_id:
            raise PlanError("a requirement is missing its edge")
        identity = (req.fixture_id, req.stage_id, req.requires_stage, req.edge_id)
        if identity in seen_req:
            raise PlanError(f"duplicate requirement {req.fixture_id}/{req.stage_id}/{req.edge_id}")
        seen_req.add(identity)
        assignment = (req.fixture_id, req.edge_id, req.stage_id)
        prior = edge_assignment.get(assignment)
        if prior is not None and prior != req.requires_stage:
            raise PlanError(
                f"ambiguous edge {req.edge_id} assigned to {req.fixture_id}/{req.stage_id}")
        edge_assignment[assignment] = req.requires_stage
        consumer = (req.fixture_id, req.stage_id)
        producer = (req.fixture_id, req.requires_stage)
        if consumer not in seen or producer not in seen:
            missing = consumer if consumer not in seen else producer
            raise PlanError(f"requirement names an unknown stage {missing[0]}/{missing[1]}")
        if consumer == producer:
            raise PlanError(f"stage {req.stage_id} requires itself")
    return seen


def _check_verdict(verdict):
    if verdict.outcome not in ("routed", "blocked", "routing-error"):
        raise PlanError(f"unknown edge outcome {verdict.outcome!r}")
    failed = tuple(verdict.failed_checks)
    if verdict.outcome == "routed" and failed:
        raise PlanError("a routed edge failed a check")
    if verdict.outcome == "blocked" and failed:
        raise PlanError("a blocked edge is a routing defect")
    if verdict.outcome == "routing-error" and not failed:
        raise PlanError("a routing-error edge names no failed check")
    unknown = [name for name in failed if name not in EDGE_CHECKS]
    if unknown:
        raise PlanError(f"unknown edge check {unknown[0]}")


def _items(verdict):
    failed = set(verdict.failed_checks)
    return tuple(
        EdgeCheckItem(name, name not in failed, verdict.reason if name in failed else "")
        for name in EDGE_CHECKS
    )


def _classify(stage, requirements, records, edge_verdict):
    classified = []
    edges = []
    for req in requirements:
        producer = records[(stage.fixture_id, req.requires_stage)]
        if producer.schedule != "completed":
            classified.append((req, producer, None))
            continue
        if not producer.run_id:
            raise PlanError(f"{producer.stage_id} completed without a run id")
        verdict = edge_verdict(stage.fixture_id, req.edge_id, stage.stage_id, producer.run_id)
        _check_verdict(verdict)
        edges.append(EdgeCheck(
            stage.fixture_id, req.edge_id, stage.stage_id, producer.run_id,
            verdict.outcome, "", verdict.reason, _items(verdict)))
        classified.append((req, producer, verdict))
    return classified, edges


def _decide(classified):
    defects = []
    required_routes = []
    required_blocks = []
    optional_blocks = []
    included = []
    for req, producer, verdict in classified:
        if producer.schedule in _DEFECTS:
            defects.append(req)
        elif producer.schedule == "blocked":
            (required_blocks if req.mode == "required" else optional_blocks).append(req)
        elif verdict.outcome == "routing-error":
            (defects if req.mode == "optional" else required_routes).append(req)
        elif verdict.outcome == "blocked":
            (required_blocks if req.mode == "required" else optional_blocks).append(req)
        elif verdict.outcome == "routed":
            included.append(req)
        else:
            raise PlanError(f"unclassified requirement {req.edge_id}")
    if defects:
        req = defects[0]
        return ("stop", "not-run", req.requires_stage,
                f"requirement {req.requires_stage} stops {req.stage_id}", ())
    if required_routes:
        req = required_routes[0]
        return ("stop", "routing-error", "",
                f"required contribution failed to route: {req.edge_id}", ())
    if required_blocks:
        req = required_blocks[0]
        return (
            "stop", "blocked", req.requires_stage,
            f"required input is mathematical non-existence: {req.edge_id} blocked by {req.requires_stage}",
            (),
        )
    notes = tuple(
        f"optional input absent: blocked by {req.requires_stage}" for req in optional_blocks
    )
    return ("run", included, notes, tuple(req.edge_id for req in optional_blocks))


def _build_input(stage, included, records, omitted):
    refs = []
    for req in included:
        producer = records[(stage.fixture_id, req.requires_stage)]
        payload = {
            "edge_id": req.edge_id,
            "from_run": producer.run_id,
            "output_sha256": producer.output_sha256,
        }
        raw = dumps_canonical(payload)
        refs.append(SourceRef(
            req.edge_id, "upstream", producer.run_id, sha256_hex(raw), req.edge_id, producer.run_id))
    return InputPlan(stage.fixture_id, stage.stage_id, tuple(refs), tuple(omitted))


def _stamp_to_run(edges, fixture_id, stage_id, run_id, included):
    stamped = []
    for edge in edges:
        if (edge.fixture_id == fixture_id and edge.to_stage == stage_id
                and edge.outcome == "routed" and edge.edge_id in included):
            stamped.append(replace(edge, to_run=run_id))
        else:
            stamped.append(edge)
    return stamped


def _stage(stage, schedule, **kwargs):
    return StageRecord(stage.fixture_id, stage.stage_id, schedule, **kwargs)


def _aggregate(stages):
    counts = {name: 0 for name in _SCHEDULES}
    for stage in stages:
        counts[stage.schedule] += 1
    absent = any(
        note.startswith("optional input absent:") for stage in stages for note in stage.notes
    )
    if counts["not-run"] or counts["routing-error"] or counts["failed"]:
        status = "incomplete"
    elif counts["blocked"] or absent:
        status = "complete-with-nonexistence"
    else:
        status = "complete"
    return MachineStatus(
        status, counts["completed"], counts["blocked"], counts["not-run"],
        counts["routing-error"], counts["failed"])
