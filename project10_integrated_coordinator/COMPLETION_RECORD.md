# PROJECT-10 completion record

**Status: STAGE 1 PREPARED FOR REVIEW.** The scheduling core is not accepted.
No command, container, or executable exists. The nine accepted components
were not modified. PROJECT-10 has not been published.

## 1. Scope of this stage

The core schedules a StagePlan and its StageRequirement rows. It applies the
required and optional rules, records EdgeCheck rows, and aggregates
MachineStatus. It contains no mathematics and it does not open the nine
executables.

A required mathematical non-existence blocks the consumer and does not invoke
it. An optional mathematical non-existence is omitted and the consumer can
run. A failed, routing-error, or not-run requirement stops the consumer.
Those defects are not rewritten as non-existence. Blocked, not-run, and
routing-error stages have no run id. `to_run` is written only after prepare,
and only on a routed edge.

An edge id that two producers would carry to the same consumer is a broken
plan. The scheduler rejects it before invocation. A stage is completed only
when its published digest is 64 lowercase hexadecimal characters. Any other
digest is a failed publication, and downstream stages are not routed. If
INFRA-02 raises `PublicationRefused`, that stage is failed, its dependants
are not-run, and the report is returned. If P10.V1 through P10.V5 then fail,
the report is incomplete and the exit code is 1.

OP.CHECK-EDGE names `machine_sorter.route`. OP.BUILD-INPUT uses
`machine_exchange.dumps_canonical`. OP.RUN names
`machine_runner.Runner.prepare`, `execute`, and `publish`. The Stage 1 tests
supply edge verdicts and a recording run. They do not call `route` or start
a process.

The DATA-edge catalogue names I-01 through I-21. The nine-component plan uses
every carrying edge except I-16, which is the report itself. P10.V1 through
P10.V5 are checked on every scheduled report.

## 2. What this stage does not claim

§F.8 is not satisfied.

1. PROJECT-01 through PROJECT-09 are accepted and published. PROJECT-10 is not.
1a. PROJECT-10 has no frozen executable. The master example has not been run
   end to end through a PROJECT-10 executable.
2. The `machine` command and its interface version are not accepted.
3. Checkpoints A through F have not been run as one machine.
4. §F.5.2 and §F.5.3 have not been reproduced by this scheduler. Each accepted
   component still owns its own expected values.
5. This review runs the fourteen suites on this computer. It is not the
   two-environment run of `run_all_checks.py`.
6. A scheduled report names assumptions A1 through A6 and the limitations.
   That does not accept the integrated machine.
7. The limitations say that no empirical conclusion about music, emotion, or
   stories is drawn.
8. The limitations say that no claim is made about the Riemann hypothesis.
9. The limitations say that completing the abstract machine is not completing
   an audio, visual, or storytelling system.

Still required after this review, and only with a later authorization: the
production container and `machine` command; calling the frozen sorter and
INFRA-02 against the accepted executables; the call manifest; native
acceptance of the master example and the negative fixtures; an executable
built from a committed source; permanent backups; and publication. None of
that is begun here.

## 3. Checks in this stage

`tests/test_core.py` has 24 tests. They cover a deterministic order, a
cycle, invalid requirements, an ambiguous edge assignment, the nine-component
plan, required and optional non-existence, a producer that never ran,
required and optional routing errors, an execution failure, a refused
publication, a `PublicationRefused` exception, a digest that is not a
lowercase SHA-256, a short digest, an internal verification failure, a request-sort
failure, a routing defect that is not hidden by non-existence, the copied
source identity, and the absence of `to_run` on stages that were not
prepared. One test checks the nine component cores and the frozen
infrastructure files against their trusted fingerprints. That check still
runs when Git metadata is absent.

The isolated tests do not accept the integrated machine.
