"""Separate-process execution of approved artifacts (stages 3-7).

Runner.run(component, input_bytes, input_registry=..., output_registry=...):

  1. look up the approved artifact in the trusted call manifest;
  2. verify the complete artifact (stage 2) - refuse to run on any finding;
  3. validate the input document - refuse to run invalid input;
  4. create a FRESH working directory; refuse if it is not empty, so a
     stale output can never be read (stage 4);
  5. run the entry in a separate process with a timeout (stages 3, 5);
  6. verify the artifact again - a run that changed its own artifact fails;
  7. interpret the exit code (README §F.2.6 E-C) and validate the output's
     file type, schema, exactness and provenance with machine_exchange (stage 6);
  8. write a run record (JSON document) and a findings CSV into the working
     directory, through unique temporary files (stage 7).

Rows and columns (review 9, the Author's solution; see rows.py): prepare()
makes and seals an INVOCATION row (the question) before anything runs, and the
caller keeps it. execute() runs it once; a successful run's RESULT row (the
same columns plus the answer's) is sealed only after verification AND
recording succeeded, and the runner keeps that seal in its own ledger.
publish(result, destination, expected=invocation) compares the two rows
column by column, writes the comparison to a CSV, and writes the output
(through a uniquely created temporary file, R3) only if every column, both
seals, the runner's ledger and the output bytes agree. So a correct answer
can never be attached to the wrong question. This protects against ordinary
programming errors, not against malicious code inside the coordinator.

Limits: a separate process is not a security sandbox; a program has the
operating-system permissions of its account. On timeout the direct child
is killed; processes it started itself may survive. Files can change
between verification and execution; the second verification detects
changes that persist after the run.
"""

import csv
import hmac
import io
import math
import os
import pathlib
import re
import stat
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field

from machine_exchange import (
    ERROR_REGISTRY,
    EXIT_INPUT,
    EXIT_INTERNAL,
    EXIT_OK,
    INTEGER,
    STRING,
    ExchangeError,
    Field,
    ListOf,
    Obj,
    ObjectSchema,
    Registry,
    decode_document,
    encode_document,
    explain_rejection,
    problems_to_csv,
    safe_text,
    sha256_hex,
)

from .errors import RunnerError
from .integrity import Finding, verify_artifact
from .paths import is_link_like, resolve_inside
from .rows import INVOCATION_COLUMNS, Invocation, ResultRow, new_run_id, seal_invocation, seal_result

OK = "ok"
REFUSED = "refused"                    # not executed: artifact, input or working folder failed checks
INPUT_REJECTED = "input-rejected"      # exit 2
INTERNAL_FAILURE = "internal-failure"  # exit 1
CRASH = "crash"                        # any other exit code, or the program could not start
TIMEOUT = "timeout"
INVALID_OUTPUT = "invalid-output"      # exit 0 but output missing, not a regular file, malformed or wrong provenance
ARTIFACT_CHANGED = "artifact-changed"  # the artifact differed after the run
RUNNER_ERROR = "runner-error"          # an ordinary error inside the runner (e.g. a filesystem error)
RECORD_FAILED = "record-failed"        # the run record could not be written and verified
STATUSES = (OK, REFUSED, INPUT_REJECTED, INTERNAL_FAILURE, CRASH, TIMEOUT, INVALID_OUTPUT,
            ARTIFACT_CHANGED, RUNNER_ERROR, RECORD_FAILED)

INPUT_NAME = "input.json"
OUTPUT_NAME = "output.json"
PROBLEMS_SUFFIX = ".problems.csv"
RUNNER_PROBLEMS_NAME = "runner" + PROBLEMS_SUFFIX
RECORD_NAME = "run_record.json"
FINDINGS_NAME = "run_findings.csv"
TAIL = 2000

PUBLICATION_CHECKS_DIR = "publication_checks"
_COMMAND = re.compile(r"[a-z][a-z0-9-]*")

RUN_REGISTRY = Registry("machine-runner.run-record", "1.0.0", [
    ObjectSchema("RunRecord", {
        "run_id": STRING, "command": STRING,
        "component": STRING, "interface_version": STRING, "artifact_version": STRING,
        "status": STRING, "exit_code": Field(INTEGER, required=False),
        "milliseconds": INTEGER, "input_sha256": STRING,
        "output_sha256": Field(STRING, required=False),
        "child_problems_csv_sha256": Field(STRING, required=False),
        "call_manifest_sha256": STRING, "artifact_manifest_sha256": STRING,
        "findings": ListOf(Obj("RunFinding")), "failures": ListOf(STRING),
        "stdout_tail": STRING, "stderr_tail": STRING,
    }),
    ObjectSchema("RunFinding", {"kind": STRING, "path": STRING, "detail": STRING}),
])


class PublicationRefused(RunnerError):
    """Publication refused; report_path names the CSV with every column comparison."""

    def __init__(self, message, report_path):
        super().__init__(message)
        self.report_path = report_path


@dataclass(frozen=True)
class VerifiedOutput:
    """The exact output bytes that passed validation, bound to their complete result row."""

    data: bytes
    row: ResultRow

    @property
    def sha256(self):
        return self.row.output_sha256 if isinstance(self.row, ResultRow) else None

    def intact(self):
        """The bytes still hash to the sealed row's output_sha256, and the row is a genuine,
        completed, successful row sealed by this process."""
        row = self.row
        return (isinstance(self.data, bytes) and isinstance(row, ResultRow) and row.intact()
                and row.status == OK and row.exit_code == EXIT_OK
                and row.verification_completed is True and row.recording_completed is True
                and sha256_hex(self.data) == row.output_sha256)


@dataclass(frozen=True)
class RunResult:
    status: str
    component: str
    interface_version: str
    artifact_version: str
    workdir: pathlib.Path
    run_id: str = ""                    # the invocation's run identifier (informational)
    exit_code: object = None            # int, or None if not started / timed out
    milliseconds: int = 0
    findings: tuple = ()                # Finding: artifact integrity problems
    failures: tuple = ()                # str: everything else that went wrong
    output: object = None               # machine_exchange.Document of the verified output
    verified: object = None             # VerifiedOutput, only for status ok
    raw_output: object = None           # bytes read but NOT verified (evidence for invalid outputs)
    error: object = None                # error-document payload (exit 1 or 2), when valid
    problems_csv: object = None         # bytes: CSV report generated by the runner (validated)
    child_problems_csv: object = None   # bytes: CSV written by the program itself, NOT validated
    stdout_tail: str = ""
    stderr_tail: str = ""

    @property
    def ok(self):
        return (self.status == OK and isinstance(self.verified, VerifiedOutput)
                and self.verified.intact())

    @property
    def output_bytes(self):
        """The verified output bytes, or None."""
        return self.verified.data if isinstance(self.verified, VerifiedOutput) else None


@dataclass
class _State:
    """Mutable working state of one run; frozen into a RunResult at the end."""

    status: str
    component: str
    interface_version: str
    artifact_version: str
    workdir: pathlib.Path
    run_id: str = ""
    exit_code: object = None
    milliseconds: int = 0
    findings: list = field(default_factory=list)
    failures: list = field(default_factory=list)
    output: object = None
    verified: object = None
    raw_output: object = None
    error: object = None
    problems_csv: object = None
    child_problems_csv: object = None
    stdout_tail: str = ""
    stderr_tail: str = ""
    pending_data: object = None   # validated output bytes, waiting for recording before sealing

    def freeze(self):
        values = {k: v for k, v in self.__dict__.items() if k != "pending_data"}
        values["findings"] = tuple(self.findings)
        values["failures"] = tuple(self.failures)
        if self.status != OK or not isinstance(self.verified, VerifiedOutput):
            values["verified"] = None   # only a successful, sealed run carries a verified output
            values["output"] = None
            if self.status == OK:       # defensive: success without a sealed row is not success
                values["status"] = RECORD_FAILED
        return RunResult(**values)


def _atomic_write(path, data):
    """Write data to path through a uniquely, exclusively created temporary file.

    The temporary file is made in the destination folder (so the rename stays
    on one filesystem), flushed and synced, read back and compared, then
    renamed over the destination. On an ordinary failure before the rename,
    the temporary file is removed and the destination is unchanged. After the
    rename the destination is read back. Atomicity and durability depend on
    the filesystem and operating system; a power loss can still lose data.
    """
    path = pathlib.Path(path)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    tmp = pathlib.Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        if tmp.read_bytes() != data:
            raise RunnerError(f"temporary file for {path.name} did not read back correctly")
        os.replace(tmp, path)
    except BaseException:
        try:
            tmp.unlink()
        except FileNotFoundError:
            pass
        raise
    if path.read_bytes() != data:
        raise RunnerError(f"verification after replacing {path.name} failed")


def _is_regular_file(path):
    """A regular file that is not a link, junction or other reparse point."""
    try:
        st = os.lstat(path)
    except FileNotFoundError:
        return False
    return stat.S_ISREG(st.st_mode) and not is_link_like(path)


def _check_timeout(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise RunnerError(f"timeout must be a number of seconds, got {type(value).__name__}")
    if not math.isfinite(value) or value <= 0:
        raise RunnerError(f"timeout must be a positive, finite number of seconds, got {value!r}")
    return value


def _tail(data):
    text = data.decode("utf-8", errors="replace") if data else ""
    return safe_text(text[-TAIL:])


def _findings_csv(state):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["source", "kind", "path", "detail"])
    cell = lambda v: "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v
    for f in state.findings:
        w.writerow(["artifact", cell(f.kind), cell(safe_text(f.path)), cell(safe_text(f.detail))])
    for msg in state.failures:
        w.writerow(["run", "failure", "", cell(safe_text(msg))])
    if state.child_problems_csv is not None:
        w.writerow(["program", "child-problems-csv", OUTPUT_NAME + PROBLEMS_SUFFIX,
                    "written by the program itself; kept as evidence, NOT validated by the runner"])
    return buf.getvalue().encode("utf-8")


class Runner:
    def __init__(self, call_manifest, artifacts_root, runs_root, timeout_seconds=60):
        self.call = call_manifest
        self.artifacts_root = pathlib.Path(artifacts_root)
        self.runs_root = pathlib.Path(runs_root)
        self.timeout = _check_timeout(timeout_seconds)
        self._executed = set()   # run_ids already executed (an invocation runs at most once)
        self._ledger = {}        # run_id -> seal of the result row this runner sealed (trusted record)

    # -------------------------------------------------------------- invocation table

    def prepare(self, component, input_bytes, *, command="run"):
        """Create and seal the invocation row (the question) BEFORE anything runs.

        The caller keeps the returned Invocation and later passes it to
        publish() as the independently held expected identity.
        """
        if not isinstance(command, str) or not _COMMAND.fullmatch(command):
            raise RunnerError(f"command must match [a-z][a-z0-9-]*, got {command!r}")
        approved = self.call.approved(component)  # ManifestError: not approved (trusted-config problem)
        return seal_invocation(
            run_id=new_run_id(), component=approved.component,
            interface_version=approved.interface_version, artifact_version=approved.artifact_version,
            command=command, call_manifest_sha256=self.call.fingerprint,
            artifact_manifest_sha256=approved.manifest_sha256,
            input_sha256=sha256_hex(bytes(input_bytes)))

    def execute(self, invocation, input_bytes, *, input_registry, output_registry, timeout_seconds=None):
        """Run a prepared invocation once. Returns a frozen RunResult (which holds no Invocation)."""
        timeout = self.timeout if timeout_seconds is None else _check_timeout(timeout_seconds)
        if not isinstance(invocation, Invocation) or not invocation.intact():
            raise RunnerError("execute() needs a genuine Invocation from prepare()")
        if invocation.run_id in self._executed:
            raise RunnerError(f"invocation {invocation.run_id} has already been executed")
        input_bytes = bytes(input_bytes)
        if sha256_hex(input_bytes) != invocation.input_sha256:
            raise RunnerError("the input bytes are not the ones this invocation was prepared for")
        if invocation.call_manifest_sha256 != self.call.fingerprint:
            raise RunnerError("the invocation was prepared under a different call manifest")
        approved = self.call.approved(invocation.component)
        if (approved.interface_version, approved.artifact_version, approved.manifest_sha256) != (
                invocation.interface_version, invocation.artifact_version,
                invocation.artifact_manifest_sha256):
            raise RunnerError("the invocation does not match the approved artifact")
        self._executed.add(invocation.run_id)

        self.runs_root.mkdir(parents=True, exist_ok=True)
        workdir = pathlib.Path(tempfile.mkdtemp(prefix=f"{invocation.component}-", dir=self.runs_root))
        state = _State(REFUSED, invocation.component, invocation.interface_version,
                       invocation.artifact_version, workdir, run_id=invocation.run_id)
        start = time.monotonic_ns()
        try:
            self._run(state, approved, input_bytes, input_registry, output_registry,
                      invocation.command, timeout)
        except Exception as exc:  # ordinary errors become a recorded, unpublishable status
            state.status = RUNNER_ERROR
            state.pending_data = None
            state.failures.append(f"runner error: {type(exc).__name__}: {safe_text(exc)}")
        state.milliseconds = (time.monotonic_ns() - start) // 1_000_000
        try:
            record_sha256 = self._record(state, approved, invocation)
        except Exception as exc:
            state.status = RECORD_FAILED
            state.pending_data = None
            state.failures.append(f"the run record could not be written and verified: "
                                  f"{type(exc).__name__}: {safe_text(exc)}")
        else:
            if state.status == OK and state.pending_data is not None:
                # result table: sealed only now, after verification AND recording succeeded
                row = seal_result(invocation, output_sha256=sha256_hex(state.pending_data),
                                  exit_code=EXIT_OK, status=OK, verification_completed=True,
                                  recording_completed=True, record_sha256=record_sha256)
                state.verified = VerifiedOutput(state.pending_data, row)
                self._ledger[invocation.run_id] = row.seal
        return state.freeze()

    def run(self, component, input_bytes, *, input_registry, output_registry, command="run",
            timeout_seconds=None):
        """prepare() + execute(). To publish, use prepare()/execute() and keep the Invocation."""
        invocation = self.prepare(component, input_bytes, command=command)
        return self.execute(invocation, input_bytes, input_registry=input_registry,
                            output_registry=output_registry, timeout_seconds=timeout_seconds)

    # -------------------------------------------------------------- stages

    def _run(self, state, approved, input_bytes, input_registry, output_registry, command, timeout):
        findings, manifest = verify_artifact(approved, self.artifacts_root)
        if findings:
            state.findings = findings
            state.failures.append("artifact verification failed before the run; not executed")
            return
        try:
            decode_document(input_bytes, input_registry, require_canonical=True)
        except ExchangeError as exc:
            state.failures.append(f"input document is invalid; not executed: {exc}")
            state.problems_csv = problems_to_csv(
                explain_rejection(input_bytes, input_registry, require_canonical=True))
            return

        input_path = state.workdir / INPUT_NAME
        output_path = state.workdir / OUTPUT_NAME
        existing = sorted(p.name for p in state.workdir.iterdir())
        if existing:  # a fresh directory is empty; anything here is stale and is never read
            state.failures.append(f"the working directory was not empty before the run "
                                  f"({', '.join(existing)}); not executed, nothing read")
            return
        _atomic_write(input_path, input_bytes)

        folder = resolve_inside(self.artifacts_root, approved.artifact_path, "artifact_path")
        entry = resolve_inside(folder, manifest["entry"], "entry")
        args = [command, "--input", str(input_path), "--output", str(output_path)]
        if manifest["launcher"] == "python":
            cmd = [sys.executable, "-B", "-E", "-s", str(entry)] + args
        else:
            cmd = [str(entry)] + args
        try:
            proc = subprocess.run(cmd, cwd=state.workdir, stdin=subprocess.DEVNULL,
                                  capture_output=True, timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            state.status = TIMEOUT
            state.stdout_tail, state.stderr_tail = _tail(exc.stdout), _tail(exc.stderr)
            state.failures.append(f"timed out after {timeout} s; the process was killed; output not trusted")
            self._verify_after(state, approved)
            return
        except OSError as exc:
            state.status = CRASH
            state.failures.append(f"the program could not be started: {exc.strerror or exc}")
            return
        state.exit_code = proc.returncode
        state.stdout_tail, state.stderr_tail = _tail(proc.stdout), _tail(proc.stderr)

        if self._verify_after(state, approved):
            return
        self._interpret(state, approved, input_bytes, output_registry, output_path)

    def _verify_after(self, state, approved):
        """True (and status ARTIFACT_CHANGED) if the artifact changed during the run."""
        after, _ = verify_artifact(approved, self.artifacts_root)
        if after:
            state.findings = after
            state.status = ARTIFACT_CHANGED
            state.failures.append("the artifact changed during the run; output not trusted")
            return True
        return False

    def _interpret(self, state, approved, input_bytes, output_registry, output_path):
        code = state.exit_code
        exists = os.path.lexists(output_path)
        regular = _is_regular_file(output_path)
        if code == EXIT_OK:
            if not exists:
                state.status = INVALID_OUTPUT
                state.failures.append("exit code 0 but no output file was written")
                return
            if not regular:
                state.status = INVALID_OUTPUT
                state.failures.append("the output is not a regular file (a folder, link or junction); not read")
                return
            data = output_path.read_bytes()
            try:
                doc = decode_document(data, output_registry, require_provenance=True,
                                      require_canonical=True)
            except ExchangeError as exc:
                state.status = INVALID_OUTPUT
                state.raw_output = data
                state.failures.append(f"output document is invalid: {exc}")
                state.problems_csv = problems_to_csv(explain_rejection(
                    data, output_registry, require_provenance=True, require_canonical=True))
                return
            problems = self._provenance_problems(doc.provenance, approved, input_bytes)
            if problems:
                state.status = INVALID_OUTPUT
                state.raw_output = data
                state.failures.extend(problems)
                return
            state.output = doc
            state.pending_data = data   # sealed into a result row only after recording succeeds
            state.status = OK
            return
        if code in (EXIT_INPUT, EXIT_INTERNAL):
            state.status = INPUT_REJECTED if code == EXIT_INPUT else INTERNAL_FAILURE
            if regular:
                try:
                    state.error = decode_document(output_path.read_bytes(), ERROR_REGISTRY).payload
                except ExchangeError as exc:
                    state.failures.append(f"the error document is invalid: {exc}")
            elif exists:
                state.failures.append("the error output is not a regular file; not read")
            else:
                state.failures.append(f"exit code {code} but no error document was written")
            child_csv = output_path.with_name(OUTPUT_NAME + PROBLEMS_SUFFIX)
            if _is_regular_file(child_csv):
                state.child_problems_csv = child_csv.read_bytes()
            return
        state.status = CRASH
        state.failures.append(f"abnormal exit code {code}; any output is not trusted"
                              + (" (an output file is present and was not read)" if exists else ""))

    @staticmethod
    def _provenance_problems(prov, approved, input_bytes):
        problems = []
        producer = prov["producer"]
        for key, want in (("component", approved.component),
                          ("interface_version", approved.interface_version),
                          ("artifact_version", approved.artifact_version)):
            if producer[key] != want:
                problems.append(f"provenance {key} is {producer[key]!r}, expected {want!r}")
        digest = sha256_hex(input_bytes)
        if digest not in {i["sha256"] for i in prov["inputs"]}:
            problems.append("provenance does not list the SHA-256 of the input that was supplied")
        return problems

    def _record(self, state, approved, invocation):
        """Write the run record and findings CSV; return the record's SHA-256."""
        if state.status not in STATUSES:
            raise RunnerError(f"unknown status {state.status!r}")
        record = {
            "type": "RunRecord", "run_id": invocation.run_id, "command": invocation.command,
            "component": state.component,
            "interface_version": state.interface_version,
            "artifact_version": state.artifact_version, "status": state.status,
            "milliseconds": state.milliseconds, "input_sha256": invocation.input_sha256,
            "call_manifest_sha256": invocation.call_manifest_sha256,
            "artifact_manifest_sha256": invocation.artifact_manifest_sha256,
            "findings": [{"type": "RunFinding", "kind": f.kind, "path": safe_text(f.path),
                          "detail": safe_text(f.detail)} for f in state.findings],
            "failures": [safe_text(m) for m in state.failures],
            "stdout_tail": state.stdout_tail, "stderr_tail": state.stderr_tail,
        }
        if isinstance(state.exit_code, int):
            record["exit_code"] = state.exit_code
        if state.pending_data is not None:
            record["output_sha256"] = sha256_hex(state.pending_data)
        if state.child_problems_csv is not None:
            record["child_problems_csv_sha256"] = sha256_hex(state.child_problems_csv)
        record_bytes = encode_document(record, RUN_REGISTRY)
        _atomic_write(state.workdir / RECORD_NAME, record_bytes)
        _atomic_write(state.workdir / FINDINGS_NAME, _findings_csv(state))
        if state.problems_csv is not None:
            _atomic_write(state.workdir / RUNNER_PROBLEMS_NAME, state.problems_csv)
        return sha256_hex(record_bytes)

    # -------------------------------------------------------------- publication check

    def publish(self, result, destination, *, expected):
        """Publish a result only if its row matches the independently held invocation.

        expected must be the Invocation returned by prepare() and kept by the
        caller. Every required column is compared and the comparison is written
        to a CSV (run_id,field,expected,actual,match,reason) under
        runs_root/publication_checks/, for accepted and refused attempts alike.
        Any mismatch raises PublicationRefused (destination untouched).
        Returns the SHA-256 written. The CSV explains; the sealed rows decide.
        """
        checks = self._publication_checks(result, expected)
        run_id = getattr(expected, "run_id", None) if isinstance(expected, Invocation) else None
        report = self._write_publication_report(run_id, checks)
        failed = [c[0] for c in checks if not c[3]]
        if failed:
            raise PublicationRefused(f"publication refused; mismatched or invalid: {', '.join(failed)}",
                                     report)
        data = result.verified.data
        _atomic_write(destination, data)
        return sha256_hex(data)

    def _publication_checks(self, result, expected):
        """List of (field, expected, actual, match, reason), one per required comparison."""
        checks = []

        def add(name, want, got, reason):
            match = want is not None and want == got
            checks.append((name, want, got, match, "" if match else reason))

        inv_ok = isinstance(expected, Invocation) and expected.intact()
        add("expected_invocation", "genuine sealed invocation",
            "genuine sealed invocation" if inv_ok else ("missing" if expected is None else "not genuine"),
            "publish() needs the Invocation returned by prepare()")
        is_result = isinstance(result, RunResult)
        add("result_type", "RunResult", type(result).__name__, "not a RunResult")
        add("status", OK, getattr(result, "status", None) if is_result else None, "the run did not succeed")
        verified = result.verified if is_result else None
        row = verified.row if isinstance(verified, VerifiedOutput) else None
        row_ok = isinstance(row, ResultRow) and row.intact()
        add("result_row_seal", "valid", "valid" if row_ok else ("missing" if row is None else "invalid"),
            "the result row is missing or was not sealed by this process")
        ledger = self._ledger.get(row.run_id) if row_ok else None
        recorded = row_ok and ledger is not None and hmac.compare_digest(ledger, row.seal)
        add("runner_record", "row sealed by this runner",
            "row sealed by this runner" if recorded else "not in this runner's record",
            "this runner did not seal this result row")
        for column in INVOCATION_COLUMNS:
            add(column, getattr(expected, column, None), getattr(row, column, None),
                f"{column} differs: the answer belongs to a different invocation")
        for column in ("run_id", "component", "interface_version", "artifact_version"):
            add(f"result_{column}", getattr(row, column, None),
                getattr(result, column, None) if is_result else None,
                f"the result object's {column} differs from its sealed row")
        data = verified.data if isinstance(verified, VerifiedOutput) else None
        add("output_bytes_sha256", getattr(row, "output_sha256", None),
            sha256_hex(data) if isinstance(data, bytes) else None, "the output bytes are not the sealed ones")
        doc = result.output if is_result else None
        add("output_document_fingerprint", getattr(row, "output_sha256", None),
            getattr(doc, "fingerprint", None), "the output document is not the sealed one")
        add("row_status", OK, getattr(row, "status", None), "the sealed row is not a success")
        add("row_exit_code", str(EXIT_OK), str(getattr(row, "exit_code", None)), "the sealed exit code is not 0")
        add("verification_completed", "true", str(getattr(row, "verification_completed", None)).lower(),
            "verification did not complete")
        add("recording_completed", "true", str(getattr(row, "recording_completed", None)).lower(),
            "recording did not complete")
        return checks

    def _write_publication_report(self, run_id, checks):
        folder = self.runs_root / PUBLICATION_CHECKS_DIR
        folder.mkdir(parents=True, exist_ok=True)
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(["run_id", "field", "expected", "actual", "match", "reason"])
        cell = lambda v: (lambda t: "'" + t if t[:1] in ("=", "+", "-", "@", "\t", "\r") else t)(
            "missing" if v is None else safe_text(v))
        for name, want, got, match, reason in checks:
            w.writerow([cell(run_id), name, cell(want), cell(got), "yes" if match else "no", cell(reason)])
        path = folder / f"{run_id or 'unknown'}-{time.time_ns()}.csv"
        _atomic_write(path, buf.getvalue().encode("utf-8"))
        return path


__all__ = ["Runner", "RunResult", "VerifiedOutput", "PublicationRefused", "Invocation", "ResultRow",
           "RUN_REGISTRY", "STATUSES",
           "OK", "REFUSED", "INPUT_REJECTED", "INTERNAL_FAILURE", "CRASH", "TIMEOUT",
           "INVALID_OUTPUT", "ARTIFACT_CHANGED", "RUNNER_ERROR", "RECORD_FAILED", "Finding"]
