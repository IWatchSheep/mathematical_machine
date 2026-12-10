"""Invocation rows and result rows (the Author's row-and-column solution, review 9).

Every invocation is one row of a table, identified by a unique run_id:

  Invocation table  (made and sealed BEFORE the program starts - the question)
      run_id, component, interface_version, artifact_version, command,
      call_manifest_sha256, artifact_manifest_sha256, input_sha256

  Result table      (sealed only AFTER verification and recording succeeded - the answer)
      the same eight columns, plus output_sha256, exit_code, status,
      verification_completed, recording_completed, record_sha256

  Publication check (compares an independently held Invocation with a result
      row, column by column; see Runner.publish)

Each row is serialized with machine_exchange's canonical form (never by
joining strings with a delimiter) and authenticated with an HMAC under a
per-process random key. The key never leaves this module and is never
written to any record or report. This protects against ordinary
programming errors (attaching an answer to the wrong question), not against
malicious code running inside the coordinator.
"""

import hashlib
import hmac
import secrets
from dataclasses import dataclass, fields

from machine_exchange import BOOLEAN, INTEGER, STRING, ObjectSchema, Registry, encode_document

_KEY = secrets.token_bytes(32)

INVOCATION_COLUMNS = ("run_id", "component", "interface_version", "artifact_version", "command",
                      "call_manifest_sha256", "artifact_manifest_sha256", "input_sha256")
RESULT_COLUMNS = INVOCATION_COLUMNS + ("output_sha256", "exit_code", "status",
                                       "verification_completed", "recording_completed",
                                       "record_sha256")

ROW_REGISTRY = Registry("machine-runner.rows", "1.0.0", [
    ObjectSchema("InvocationRow", {c: STRING for c in INVOCATION_COLUMNS}),
    ObjectSchema("ResultRow", {**{c: STRING for c in INVOCATION_COLUMNS},
                               "output_sha256": STRING, "exit_code": INTEGER, "status": STRING,
                               "verification_completed": BOOLEAN, "recording_completed": BOOLEAN,
                               "record_sha256": STRING}),
])


def new_run_id():
    """A fresh, unpredictable run identifier (128 random bits, hex)."""
    return secrets.token_hex(16)


def _canonical(type_name, values):
    return encode_document({"type": type_name, **values}, ROW_REGISTRY)


def _seal(type_name, values):
    return hmac.new(_KEY, _canonical(type_name, values), hashlib.sha256).hexdigest()


def _columns(row, names):
    return {name: getattr(row, name) for name in names}


def _check(row, type_name, names):
    try:
        expected = _seal(type_name, _columns(row, names))
    except Exception:  # wrong types in a forged row: cannot be a genuine row
        return False
    return isinstance(row.seal, str) and hmac.compare_digest(row.seal, expected)


@dataclass(frozen=True)
class Invocation:
    """One row of the invocation table: the question, sealed before execution."""

    run_id: str
    component: str
    interface_version: str
    artifact_version: str
    command: str
    call_manifest_sha256: str
    artifact_manifest_sha256: str
    input_sha256: str
    seal: str

    def columns(self):
        return _columns(self, INVOCATION_COLUMNS)

    def intact(self):
        return _check(self, "InvocationRow", INVOCATION_COLUMNS)


@dataclass(frozen=True)
class ResultRow:
    """One row of the result table: the answer, sealed after verification and recording."""

    run_id: str
    component: str
    interface_version: str
    artifact_version: str
    command: str
    call_manifest_sha256: str
    artifact_manifest_sha256: str
    input_sha256: str
    output_sha256: str
    exit_code: int
    status: str
    verification_completed: bool
    recording_completed: bool
    record_sha256: str
    seal: str

    def columns(self):
        return _columns(self, RESULT_COLUMNS)

    def intact(self):
        return _check(self, "ResultRow", RESULT_COLUMNS)


def seal_invocation(**columns):
    if set(columns) != set(INVOCATION_COLUMNS):
        raise ValueError("an invocation row needs exactly the invocation columns")
    return Invocation(**columns, seal=_seal("InvocationRow", columns))


def seal_result(invocation, **result_columns):
    values = {**invocation.columns(), **result_columns}
    if set(values) != set(RESULT_COLUMNS):
        raise ValueError("a result row needs exactly the result columns")
    return ResultRow(**values, seal=_seal("ResultRow", values))


assert [f.name for f in fields(Invocation)] == list(INVOCATION_COLUMNS) + ["seal"]
assert [f.name for f in fields(ResultRow)] == list(RESULT_COLUMNS) + ["seal"]
