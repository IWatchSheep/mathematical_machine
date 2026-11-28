# INFRA-02 — Interface: `machine_runner`

**Interface version:** 1.0.0 · **Manifest formats:** 1.0.0 · **Run record format:** 1.0.0
**Status:** accepted (ChatGPT, full approval); published with the Author's authorization. The `publish` contract can replace an existing destination (§4); permanent no-overwrite storage belongs to INFRA-03 (architecture §4.4.13).
**Role:** supporting infrastructure (README §F.2.6 E-A, E-B, E-C, E-E, E-F, E-G.1), not a mathematical project. **It contains no domain mathematics.** It uses `machine_exchange` 1.0.0 for every document. Python standard library only.

## 1. Two manifests, never self-referential

| Manifest | Lives | Holds | Authenticated by |
|---|---|---|---|
| **Call manifest** (`machine-runner.call-manifest` 1.0.0) | the coordinator's trusted configuration | for each **approved** artifact: `component`, `interface_version`, `artifact_version`, `manifest_path`, `artifact_path`, `manifest_sha256` | its own SHA-256, **supplied by the caller** from trusted configuration (for example a constant in accepted source), never stored inside it |
| **Artifact manifest** (`machine-runner.artifact-manifest` 1.0.0) | **beside** the artifact folder, never inside it (`dist/<c>/v<x>/manifest.json`) | `component`, versions, `entry`, `launcher` (`native` or `python`), `build` (source commit, recipe, Python version, packaging tool), `bundled` upstream components, and the `path`, `size` and `sha256` of **every** file in the folder | the `manifest_sha256` in the call manifest |

Both are canonical `machine_exchange` documents.

- `build_artifact_manifest(folder, *, component, interface_version, artifact_version, entry, launcher, build, bundled=(), verification=None) -> bytes` hashes every file now in `folder`.
- `parse_artifact_manifest(bytes) -> dict`.
- `build_call_manifest(coordinator, version, approved) -> bytes`.
- `load_call_manifest(path, expected_sha256) -> CallManifest`. **The digest is checked before the content is used.**
- `CallManifest.approved(component) -> ApprovedArtifact`. The runner never searches for a program by name.

**Paths** (`check_relative_path`, `resolve_inside`) are relative POSIX names. They are refused if absolute, if they contain `.`/`..` parts, empty parts, backslashes, drive letters or colons, `* ? " < > |`, control characters, leading or trailing spaces or a trailing dot, or Windows device names (`CON`, `NUL`, `COM1`…). The resolved target must stay inside its folder. Names differing only in case count as duplicates. `launcher="python"` (tests and source runs) starts the entry script with the runner's own interpreter, using `-B -E -s`, so no bytecode is written into the artifact.

## 2. Complete artifact verification — `verify_artifact(approved, artifacts_root) -> (findings, manifest)`

Checks, in order:
0. **The original manifest path and artifact path contain no symbolic link, Windows junction or other reparse point.** Each component below `artifacts_root` is examined with `lstat` before anything is resolved (`find_link`, `is_link_like`; review 8, R1).
1. the artifact-manifest digest;
2. that the manifest is valid and canonical;
3. that its component and versions equal the approved ones;
4. that the folder exists;
5. that every listed file is present with the listed size and SHA-256;
6. that no other file exists. Links, junctions and reparse points inside the folder are refused too.

**A folder or file that cannot be read is a finding (`read-error`), never a pass.** That covers `os.walk` errors, `stat` and hashing errors, and manifest read errors.

Finding kinds: `linked-path`, `manifest-digest-mismatch`, `manifest-missing`, `manifest-invalid`, `identity-mismatch`, `artifact-folder-missing`, `missing-file`, `modified-file`, `unexpected-file`, `unsafe-entry`, `read-error`. **Problems are returned, not raised.** Backup copies can be checked with the same function (E-A.4).

**Trust assumption:** `artifacts_root` itself is supplied by the trusted caller and may itself be a link; links are checked from there downwards.

## 3. Running — `Runner(call_manifest, artifacts_root, runs_root, timeout_seconds=60)`: `prepare` → `execute` (or `run`), see §4

**Timeouts** must be an `int` or `float` (not `bool`), finite and positive. That applies to the constructor and to each run. `timeout_seconds=None` means "use the runner's default"; **an explicit `0` is an error, never replaced by the default.**

1. Look up the approved artifact; if the component is not approved, raise `ManifestError` (a trusted-configuration problem).
2. **Verify the complete artifact.** Any finding means status `refused`, not executed.
3. **Validate the input** (canonical, against `input_registry`). If invalid: `refused`, not executed, with a CSV problem report.
4. **Fresh working directory** under `runs_root` (`tempfile.mkdtemp`). If it is not empty, the run is `refused`: nothing is executed and nothing in it is read. `input.json` is written there.
5. **Separate process:** `<entry> run --input <dir>/input.json --output <dir>/output.json`, with `cwd` set to the working directory, stdin closed, stdout and stderr captured (last 2,000 characters kept), and the timeout applied.
6. **Verify the artifact again.** If anything changed, the status is `artifact-changed` and the output is not trusted.
7. **Interpret the exit code** (README E-C). Outputs are read only if they are **regular files**, not folders, links or junctions:

| Exit | Status | What is read |
|---|---|---|
| 0 | `ok` only if `output.json` is a regular file holding a valid **canonical** document of `output_registry` **with provenance**, and the provenance names this component, interface version and artifact version and lists the SHA-256 of the supplied input. Otherwise `invalid-output` (runner-generated CSV problem report; the bytes are kept as `raw_output`, marked unverified) | the output |
| 2 | `input-rejected` | the error document (if valid); the program's `output.json.problems.csv` is kept as **`child_problems_csv`: the program's own evidence, not validated by the runner** |
| 1 | `internal-failure` | the error document (if valid) |
| other, or the program cannot start | `crash` | **nothing**; an output file, if present, is not read |
| killed after the timeout | `timeout` | nothing |

8. **Records:** `run_record.json` (a `machine-runner.run-record` document: status, exit code, milliseconds, input/output/manifest digests, the child CSV's digest, findings, failures, stdout/stderr tails) and `run_findings.csv` (`source,kind,path,detail`). That CSV marks any child CSV as not validated, and applies spreadsheet-formula neutralization. A runner-generated report is written as `runner.problems.csv`.

**Ordinary errors** inside the runner (for example filesystem errors) give status `runner-error`. If the run record cannot be written and verified, the status is `record-failed`. **Neither can ever be published.**

**`RunResult` is frozen** and holds **no `Invocation`**. Its fields are `status`, `run_id` (informational), `exit_code`, `milliseconds`, `workdir`, `findings` and `failures` (tuples), `output` (the `Document`), `verified` (a `VerifiedOutput`, present only for `ok`), `raw_output` (unverified bytes, evidence only), `error`, `problems_csv` (runner-generated), `child_problems_csv` (not validated), `stdout_tail` and `stderr_tail`. Two properties are derived: `ok` (status `ok` **and** an intact `VerifiedOutput`) and `output_bytes` (the verified bytes, or `None`).

**`VerifiedOutput`** (frozen) has `data` (the exact bytes that passed validation) and `row` (the sealed `ResultRow`). `intact()` requires a genuine row with status `ok`, exit code 0, verification and recording completed, and `SHA-256(data) == row.output_sha256`.

## 4. Rows and columns: the question, the answer, and publication (review 9, the Author's solution)

Every invocation is **one row** of a table, identified by a unique `run_id` (128 random bits). There are three linked tables (`rows.py`):

| Table | Made | Columns | Sealed |
|---|---|---|---|
| **Invocation** (the question) | by `prepare()`, **before** anything runs | `run_id`, `component`, `interface_version`, `artifact_version`, `command`, `call_manifest_sha256`, `artifact_manifest_sha256`, `input_sha256` | at once |
| **Result** (the answer) | by `execute()` | the same 8 columns plus `output_sha256`, `exit_code`, `status`, `verification_completed`, `recording_completed`, `record_sha256` | **only after** validation **and** the run record were both completed |
| **Publication check** | by `publish()` | one CSV row per comparison: `run_id,field,expected,actual,match,reason` | — (explanatory; the sealed rows decide) |

Rows are serialized with `machine_exchange`'s canonical form (schema `machine-runner.rows` 1.0.0), **never by joining strings with a delimiter**. They are authenticated with an HMAC-SHA256 under a per-process random key. The key and the seals never appear in any record or report.

**API**
- `Runner.prepare(component, input_bytes, *, command="run") -> Invocation`. The caller **keeps** this, as the independently held expected identity. `command` must match `[a-z][a-z0-9-]*`.
- `Runner.execute(invocation, input_bytes, *, input_registry, output_registry, timeout_seconds=None) -> RunResult`. It refuses (`RunnerError`) a forged invocation, one already executed (**an invocation runs at most once**), input bytes other than those prepared for, or an invocation from a different call manifest or artifact. On success the runner records the result row's seal in **its own ledger**.
- `Runner.run(...)` is `prepare` + `execute`, for runs that will not be published. **A `RunResult` never contains an `Invocation`,** so the expected identity cannot be taken from the result object.
- `Runner.publish(result, destination, *, expected) -> sha256` publishes only if **all 23 comparisons** match:
  - `expected_invocation`: a genuine, sealed `Invocation`;
  - `result_type`, `status`;
  - `result_row_seal`: the result row is genuine;
  - `runner_record`: this runner sealed this row;
  - the 8 invocation columns, expected against the result row;
  - `result_run_id`, `result_component`, `result_interface_version`, `result_artifact_version`: the result object agrees with its own sealed row;
  - `output_bytes_sha256`, `output_document_fingerprint`;
  - `row_status`, `row_exit_code`, `verification_completed`, `recording_completed`.

  The comparison CSV is written under `runs_root/publication_checks/`, for accepted **and** refused attempts. Any mismatch raises `PublicationRefused` (with `.report_path`) and leaves the destination untouched. A result must be published by the same `Runner` that executed it, because the ledger is per runner.

**What this prevents** (tested as a full matrix over three invocations of one component: A 5/7, B 1/9, C 5/7 again):
- a correct answer attached to the wrong question (A's request, B's answer);
- two runs with identical inputs and outputs being mixed up (A and C differ only in `run_id`, which is enough to refuse);
- whole-row substitution;
- single and multiple column alterations;
- forged seals;
- wrong bytes or status;
- a missing or forged expected invocation;
- a result sealed by another runner.

It protects against **ordinary programming errors**, not against malicious code inside the coordinator.

**Writing (review 8, R3):** a **unique** temporary file is created **exclusively** in the destination folder (`tempfile.mkstemp`), written, flushed and synced, read back and compared, then renamed over the destination. The destination is read back again afterwards. On an ordinary failure before the rename, the temporary file is removed and the destination keeps its previous bytes. A predictable name such as `accepted.json.tmp` is never used. If the destination is itself a link, the link is replaced by a regular file and its target is not written. *Atomicity and crash durability depend on the filesystem and operating system; a power loss can still lose data.*

## 5. Limits (stated, not hidden)

- **A separate process is not a security sandbox.** A program has the operating-system permissions of its account and can read or write other files the account can access. `Runner.publish` refuses failed results, but that does not stop a program from changing files itself.
- **Timeouts** kill the direct child process; processes it started itself may survive.
- **Time-of-check gap:** files can change between verification and execution. The second verification detects changes that are still present after the run, not a change that was made and then undone during it.
- **Exe tests:** the `native` launcher is implemented but has been tested here only through the `python` launcher, with small controlled programs. Real packaged exes come with PROJECT-01 1.1.0.
- **Links:** junction refusal is tested on Windows (here). Symbolic-link refusal is tested only where the account may create symbolic links; those tests are skipped on this Windows account and ran in ChatGPT's Linux review.

## 6. Commands (from the repository root)

```
python -m unittest discover -s machine_runner/tests -t . -v
python -m machine_runner.demo
python machine_runner/evidence/mutation_check.py
```
