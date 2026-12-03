# PROJECT-10 interface

Stage 1 scheduling core. There is no `machine` command and no executable.
The core coordinates the nine accepted components. It does not recalculate
their results.

**Current status:** prepared for review. Not accepted. Not published.
PROJECT-10 has no artifact. The nine accepted executables were not rebuilt.

## Stage plan

`PlannedStage` is one planned stage: fixture, stage, component, and command.
`StageRequirement` is one carrying edge: the consumer stage, the producer
stage, the edge id, and `required` or `optional`.

`topological_order` places every producer before its consumer. Independent
stages are ordered by fixture id, then stage id. A cycle, a missing stage, a
duplicate key, a self-requirement, or any other mode is a broken plan. The
same edge id assigned to the same consumer from two producers is an ambiguous
EdgeCheck key and is rejected before any stage is invoked.

## Stage status

`completed` ran, its publication was accepted, and its output digest is 64
lowercase hexadecimal characters. `blocked` has a required input that is
mathematical non-existence. `not-run` has a requirement that was not-run,
routing-error, or failed, including an optional routing defect.
`routing-error` is a required contribution that failed to route, or a request
sort that failed, before any invocation. `failed` was prepared and executed,
then the execution status was not `ok`, publication was refused, or the
published digest was not a SHA-256. A `PublicationRefused` exception is
recorded as `failed`. It does not leave the scheduler.

`run_id` is present only for `completed` and `failed`. A blocked, not-run, or
routing-error stage is not invoked.

An optional blocked input is omitted. The stage note is `optional input
absent: blocked by <stage>`. An optional failed, routing-error, or not-run
input stops the consumer. A routing defect is not recorded as non-existence.

## Edge check

`EdgeCheck` is one routing attempt for one published producer run. `from_run`
is that run. `to_run` is set only after the consumer has been prepared, and
only for an edge whose outcome is `routed`.

OP.CHECK-EDGE is bound to `machine_sorter.route`. OP.BUILD-INPUT copies the
published identity with `machine_exchange.dumps_canonical` and records a
SourceRef. OP.RUN is bound to `machine_runner.Runner.prepare`, `execute`, and
`publish`. Stage 1 does not call `route` or `Runner`; the scheduling tests
supply the verdict and the run.

## Report

`MachineStatus` is `complete`, `complete-with-nonexistence`, or `incomplete`.
The report names assumptions A1 through A6 and the limitations. P10.V1
through P10.V5 check the report. A completed stage without a SHA-256 digest,
or two EdgeCheck rows with the same fixture, edge, and consumer, fails that
check. A failed check makes the report incomplete and exits 1. A broken plan
exits 1. A scheduled report of stage results, including failed stages, exits 0.

The `machine` command, the call manifest, and the executable are later work.
This interface does not claim §F.8 acceptance.
