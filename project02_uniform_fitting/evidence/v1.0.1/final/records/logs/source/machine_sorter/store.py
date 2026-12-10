"""INFRA-03 stage S-6c/S-6d: the section store, S.OP.STORE and S.OP.LOAD (README §G.4.4.13).

Layout under the store's root:
    sections/<ruleset_id>/<bundle>/<instance_id>.json     one sealed section instance each
    ledger/<seq>.json                                     one ledger entry each (000001.json, …)
    ledger/.lock                                          present only while one writer appends

STORE (outputs) reuses INFRA-02 unchanged: the WriterContext comes from the expected
Invocation; the output's bytes must survive TAG -> SORT unchanged (normalization check,
BEFORE anything permanent is created); ``Runner.publish`` writes them to a unique temporary
name in the section folder with its full 23-column check; the temporary file's SHA-256 must
equal the sealed row's; ``os.link`` creates the final name (never overwriting); the final
file is read back; a ledger entry is appended. STORE (inputs) is ``store_request``: only from
an AssemblyPlan, it runs ASSEMBLE itself and stores exactly the request it produced, for the
plan's stage, with the fixture, edge or assembled writer it produced (round 2: N-3, N-5).

**One ledger writer at a time (SS-1):** a store first takes ``ledger/.lock`` (exclusive
creation) and keeps it until its entry is committed, so a busy ledger refuses a STORE before
any permanent file exists. Within one process, a thread lock serializes the writers of one
SectionStore. An existing lock is never broken automatically (``ledger-busy``).

**Entries (SS-2):** written to a unique temporary file, flushed, synced and read back, then
committed by ``os.link`` to ``<seq>.json``; the next ``seq`` follows the verified head. Each
entry holds the SHA-256 of the previous entry's bytes (hash chain).

**LOAD never writes.** It verifies the chain from entry 1 to the head, finds the section's
entry, compares the file's SHA-256 and size, and, if the caller supplies a trusted head
digest, compares the head with it; otherwise the result says ``chain-intact-unanchored``.
Without an independently trusted head, a chain cannot show that its final entries were not
removed (truncation).

Trust model: this detects ordinary errors and alteration. It does not stop a person or a
program with file access from changing or deleting files (§G.4.4.12 protection summary).
"""

import copy
import os
import pathlib
import tempfile
import threading
import uuid
from dataclasses import dataclass

from machine_exchange import (INTEGER, STRING, ExchangeError, Field, ListOf, Obj, ObjectSchema, Registry,
                              decode_document, dumps_canonical, encode_document, loads_strict, sha256_hex)
from machine_runner import PublicationRefused
from machine_runner.paths import check_relative_path, find_link

from .sorter import WriterContext, _writer_ok, sort
from .tagger import tag_bytes
from .values import check_scalar

LEDGER_SCHEMA, LEDGER_VERSION = "machine-sorter.ledger", "1.0.0"
UNANCHORED, ANCHORED = "chain-intact-unanchored", "anchored"
STATES = ("absent", "file-created", "accepted", "modified")   # "ledger-recorded" is never reported on its own:
# a recorded entry whose bytes verify IS accepted (SS-4), and one whose bytes do not is "modified".


def _opt(kind):
    return Field(kind, required=False)


LEDGER_REGISTRY = Registry(LEDGER_SCHEMA, LEDGER_VERSION, [
    ObjectSchema("SectionContributor", {
        "contributor_index": INTEGER, "kind": STRING, "fixture_document_sha256": _opt(STRING),
        "edge_id": _opt(STRING), "from_run": _opt(STRING), "to_stage": STRING}),
    ObjectSchema("SectionRecord", {
        "seq": INTEGER, "ruleset_id": STRING, "bundle": STRING, "instance_id": STRING, "ruleset_sha256": STRING,
        "writer_kind": STRING, "component": _opt(STRING), "command": _opt(STRING), "run_id": _opt(STRING),
        "fixture_document_sha256": _opt(STRING), "edge_id": _opt(STRING), "from_run": _opt(STRING),
        "to_stage": _opt(STRING), "machine_run": _opt(STRING), "contributors_sha256": _opt(STRING),
        "contributors": _opt(ListOf(Obj("SectionContributor"))), "path": STRING, "sha256": STRING,
        "size": INTEGER, "previous_entry_sha256": _opt(STRING)}),
])


class StoreRefused(Exception):
    """A STORE or LOAD was refused. ``code`` is one of the §G.4.4.13 rejection kinds."""

    def __init__(self, code, reason):
        super().__init__(f"{code}: {reason}")
        self.code = code
        self.reason = reason


class _Crash(BaseException):
    """Test-only: a simulated process death at a persistence boundary. It derives from
    BaseException, so the ordinary-error cleanup below does not run, exactly as after a kill."""


BOUNDARIES = ("before-temp", "temp-written", "final-linked", "temp-removed", "entry-temp-written",
              "entry-linked")


@dataclass(frozen=True)
class StoredSection:
    ruleset_id: str
    bundle: str
    instance_id: str
    path: str               # relative to the store root
    sha256: str
    seq: int
    entry_sha256: str       # the new ledger head


@dataclass(frozen=True)
class LoadedSection:
    ruleset_id: str
    bundle: str
    instance_id: str
    data: bytes             # exactly the stored, verified bytes
    sha256: str
    entry: dict             # the SectionRecord payload
    head_sha256: str
    anchor: str             # "anchored" or "chain-intact-unanchored"
    sources: str = None     # with verify_sources: "complete", or "fixture-identity-only" (V-2)

    @property
    def run_id(self):
        return self.entry.get("run_id")


def _fsync_write(path, data):
    with open(path, "xb") as fh:                       # exclusive: the name must not exist
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())


def _read(path):
    with open(path, "rb") as fh:
        return fh.read()


def contributor_rows(contributors, to_stage):
    """S.T.SectionContributor rows of an assembled writer, in its order."""
    rows = []
    for i, c in enumerate(contributors):
        row = {"type": "SectionContributor", "contributor_index": i, "kind": c.kind, "to_stage": to_stage}
        if c.kind == "fixture":
            row["fixture_document_sha256"] = c.fixture_document_sha256
        else:
            row.update(edge_id=c.edge_id, from_run=c.from_run)
        rows.append(row)
    return rows


def contributors_digest(rows):
    """The SHA-256 of the canonical contributor list (recomputed by LOAD, N-4)."""
    return sha256_hex(dumps_canonical([dict(r) for r in rows]))


# the metadata each writer kind must have in a ledger entry, and no other of these fields (N-4, N-5)
_ENTRY_FIELDS = {
    "invocation": ("component", "command", "run_id"),
    "fixture": ("fixture_document_sha256", "to_stage", "machine_run"),
    "edge": ("edge_id", "from_run", "to_stage", "machine_run"),
    "assembled": ("contributors", "contributors_sha256", "to_stage", "machine_run"),
}
_WRITER_FIELDS = ("component", "command", "run_id", "fixture_document_sha256", "edge_id", "from_run",
                  "to_stage", "machine_run", "contributors", "contributors_sha256")


def entry_problem(entry):
    """Why a ledger entry's metadata is inconsistent with its writer kind, or None."""
    kind = entry["writer_kind"]
    if kind not in _ENTRY_FIELDS:
        return f"unknown writer kind {kind!r}"
    present = sorted(f for f in _WRITER_FIELDS if f in entry)
    if present != sorted(_ENTRY_FIELDS[kind]):
        return f"a {kind} entry needs exactly {sorted(_ENTRY_FIELDS[kind])}, has {present}"
    if kind == "invocation" and entry["instance_id"] != entry["run_id"]:
        return "the instance of an output section is its run_id"
    if kind != "invocation" and not entry["instance_id"].startswith("in-"):
        return "the instance of an input section is in-<random>"
    if kind == "assembled":
        rows = entry["contributors"]
        if len(rows) < 2 or [r["contributor_index"] for r in rows] != list(range(len(rows))):
            return "an assembled entry needs two or more contributors, numbered from 0"
        for r in rows:
            need = ("fixture_document_sha256",) if r["kind"] == "fixture" else ("edge_id", "from_run")
            have = tuple(f for f in ("fixture_document_sha256", "edge_id", "from_run") if f in r)
            if r["kind"] not in ("fixture", "edge") or have != need or r["to_stage"] != entry["to_stage"]:
                return f"contributor {r['contributor_index']} is incomplete or inconsistent"
        if contributors_digest(rows) != entry["contributors_sha256"]:
            return "contributors_sha256 is not the digest of the recorded contributors"
    return None


class SectionStore:
    def __init__(self, root, *, crash_at=None):
        self.root = pathlib.Path(root)
        self.crash_at = crash_at                       # test-only fault injection (BOUNDARIES)
        self._thread_lock = threading.Lock()

    # ------------------------------------------------------------------ paths
    def _relative(self, ruleset_id, bundle, instance_id):
        rel = f"sections/{ruleset_id}/{bundle}/{instance_id}.json"
        check_relative_path(rel, "section path")
        return rel

    def _safe(self, rel):
        """root/rel, refusing any link or junction on the way (INFRA-02 rule)."""
        link = find_link(self.root, rel)
        if link is not None:
            raise StoreRefused("store-unsupported", f"the path passes through a link or junction at {link!r}")
        return self.root / rel

    def _at(self, boundary):
        if self.crash_at == boundary:
            raise _Crash(boundary)

    # ------------------------------------------------------------------ the ledger
    def _ledger_dir(self):
        return self.root / "ledger"

    def entries(self):
        """All committed entries, verified as a chain: [(payload, entry_sha256)]. Raises ledger-mismatch."""
        folder = self._ledger_dir()
        if not folder.exists():
            return []
        names = sorted(p.name for p in folder.iterdir() if p.name.endswith(".json") and not p.name.startswith("."))
        out, previous = [], None
        for expected_seq, name in enumerate(names, 1):
            if name != f"{expected_seq:06d}.json":
                raise StoreRefused("ledger-mismatch", f"ledger entry {name} breaks the sequence at {expected_seq}")
            data = _read(folder / name)
            try:
                entry = decode_document(data, LEDGER_REGISTRY, allowed={"SectionRecord"}, require_canonical=True).payload
            except ExchangeError as exc:
                raise StoreRefused("ledger-mismatch", f"ledger entry {name} is not a valid entry: {exc}") from None
            if entry["seq"] != expected_seq or entry.get("previous_entry_sha256") != previous:
                raise StoreRefused("ledger-mismatch", f"ledger entry {name} does not continue the chain")
            previous = sha256_hex(data)
            out.append((entry, previous))
        return out

    def head(self):
        """(seq, entry SHA-256) of the verified head, or (0, None) for an empty ledger."""
        entries = self.entries()
        return (entries[-1][0]["seq"], entries[-1][1]) if entries else (0, None)

    def _acquire(self):
        self._ledger_dir().mkdir(parents=True, exist_ok=True)
        try:
            fd = os.open(self._ledger_dir() / ".lock", os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            raise StoreRefused("ledger-busy", "ledger/.lock exists: another writer is appending, or a writer stopped "
                                              "without finishing; it is never removed automatically") from None
        os.close(fd)

    def _release(self):
        os.remove(self._ledger_dir() / ".lock")

    def _append(self, record):
        """Commit one entry (the lock is held). Returns (seq, entry SHA-256)."""
        seq, previous = self.head()
        payload = {"type": "SectionRecord", "seq": seq + 1, **record}
        if previous is not None:
            payload["previous_entry_sha256"] = previous
        data = encode_document(payload, LEDGER_REGISTRY, allowed={"SectionRecord"})
        temp = self._ledger_dir() / f".entry-{uuid.uuid4().hex}.tmp"
        _fsync_write(temp, data)
        if _read(temp) != data:
            raise StoreRefused("store-unsupported", "the ledger entry did not read back")
        self._at("entry-temp-written")
        final = self._ledger_dir() / f"{seq + 1:06d}.json"
        os.link(temp, final)
        self._at("entry-linked")
        os.remove(temp)
        return seq + 1, sha256_hex(data)

    # ------------------------------------------------------------------ STORE
    def _validated(self, approved, data, ruleset_id, writer):
        """The bytes are a canonical bundle document whose payload TAG -> SORT reproduces exactly (S.V2)."""
        view = approved.fresh()
        schema = view.schemas.get(ruleset_id)
        if schema is None:
            raise StoreRefused("unauthorized-writer", f"{ruleset_id or 'the document schema'} is not an approved rule set")
        try:
            doc = schema.decode(data, require_canonical=True)
        except ExchangeError as exc:
            raise StoreRefused("normalization-mismatch", f"not a canonical document of {ruleset_id}: {exc}") from None
        bundle = schema.bundles[doc.payload["type"]]
        if not _writer_ok(view, bundle, writer):
            raise StoreRefused("unauthorized-writer", f"the writer may not write {ruleset_id}/{bundle.name}")
        result = sort(approved, tag_bytes(approved, ruleset_id, doc.payload), writer)
        # S.V2 is payload-level: TAG -> SORT must reproduce the payload's canonical bytes exactly. The
        # envelope (provenance) is not regenerated by SORT; the STORED bytes stay exactly the verified ones.
        if not result.accepted or result.document != schema.encode(doc.payload):
            raise StoreRefused("normalization-mismatch", "TAG then SORT does not reproduce this payload exactly "
                               f"({len(result.rejections)} rejections); nothing is stored")
        return bundle.name

    def _create(self, rel, write_temp, data, record):
        """Under the ledger lock: temp -> link -> read back -> ledger entry."""
        with self._thread_lock:
            final = self._safe(rel)
            self._acquire()
            temp = None
            try:
                final.parent.mkdir(parents=True, exist_ok=True)
                self._at("before-temp")
                temp = final.parent / f".{uuid.uuid4().hex}.tmp"
                write_temp(temp)
                if _read(temp) != data:
                    raise StoreRefused("store-unsupported", "the written bytes did not read back")
                self._at("temp-written")
                try:
                    os.link(temp, final)
                except FileExistsError:            # the only guard: os.link never replaces an existing name
                    raise StoreRefused("section-exists", f"{rel} already exists; nothing is replaced") from None
                except OSError as exc:
                    raise StoreRefused("store-unsupported", f"no-overwrite creation is not available: {exc}") from None
                self._at("final-linked")
                os.remove(temp)
                temp = None
                self._at("temp-removed")
                if _read(final) != data:
                    raise StoreRefused("store-unsupported", "the stored section did not read back")
                seq, entry_sha = self._append({**record, "path": rel, "sha256": sha256_hex(data), "size": len(data)})
            except Exception:
                if temp is not None and temp.exists():
                    os.remove(temp)                    # the final file, if linked, is never deleted
                self._release()
                raise
            self._release()
            return seq, entry_sha

    @staticmethod
    def _ruleset_of(approved, data):
        """The approved rule set whose generated schema the document names (name and version), or None
        (then _validated refuses it: unauthorized-writer)."""
        try:
            obj = loads_strict(data)
            named = (obj["schema"], obj["schema_version"])
        except (ExchangeError, KeyError, TypeError):
            raise StoreRefused("normalization-mismatch", "not a document of any approved rule set") from None
        for rs, schema in approved.fresh().schemas.items():
            if schema.schema == named:
                return rs
        return None

    def store_output(self, approved, runner, result, expected):
        """S.OP.STORE for an output section: the run's verified output, published by INFRA-02 unchanged."""
        writer = WriterContext("invocation", approved.digest, component=expected.component, command=expected.command,
                               run_id=expected.run_id)
        data = result.output_bytes
        if data is None:
            raise StoreRefused("publication-refused", f"the run has no verified output (status {result.status})")
        ruleset_id = self._ruleset_of(approved, data)          # the section follows from the document itself;
        bundle = self._validated(approved, data, ruleset_id, writer)   # the writer from the Invocation (E-S13/14)
        rel = self._relative(ruleset_id, bundle, expected.run_id)

        def write_temp(temp):
            try:
                runner.publish(result, temp, expected=expected)        # INFRA-02's accepted check, unchanged
            except PublicationRefused as exc:
                raise StoreRefused("publication-refused", str(exc)) from None
            if sha256_hex(_read(temp)) != result.verified.row.output_sha256:
                raise StoreRefused("publication-refused", "the published bytes are not the sealed output")

        record = {"ruleset_id": ruleset_id, "bundle": bundle, "instance_id": expected.run_id,
                  "ruleset_sha256": approved.digest, "writer_kind": "invocation", "component": expected.component,
                  "command": expected.command, "run_id": expected.run_id}
        seq, entry_sha = self._create(rel, write_temp, data, record)
        return StoredSection(ruleset_id, bundle, expected.run_id, rel, sha256_hex(data), seq, entry_sha)

    def store_request(self, approved, plan, *, machine_run, trusted_head=None):
        """S.OP.STORE for an input section, from its AssemblyPlan only (N-3, N-5).

        STORE runs ASSEMBLE itself (which ROUTEs from verified sections and checks fixture bytes
        against their trusted digests), and stores exactly the request it produced, for exactly
        the plan's stage. There is no way to store arbitrary bytes, an output bundle, or a
        request under another stage as an input section."""
        from .router import assemble
        if check_scalar("ID", (), plan.to_stage) or check_scalar("ID", (), machine_run):
            raise StoreRefused("unauthorized-writer", "to_stage and machine_run must be IDs")
        schema = approved.fresh().schemas.get(plan.ruleset_id)
        spec = schema.bundles.get(plan.bundle) if schema else None
        if spec is None or spec.role != "input":
            raise StoreRefused("unauthorized-writer", f"{plan.ruleset_id}/{plan.bundle} is not an input section")
        assembly = assemble(approved, self, plan, trusted_head=trusted_head)
        if assembly.status != "sorted":
            raise StoreRefused("assembly-refused", f"{assembly.status}: {assembly.reason}")
        data, writer = assembly.document, assembly.writer
        instance = f"in-{uuid.uuid4().hex}"                         # unique across machine runs (SS-5)
        rel = self._relative(plan.ruleset_id, plan.bundle, instance)
        record = {"ruleset_id": plan.ruleset_id, "bundle": plan.bundle, "instance_id": instance,
                  "ruleset_sha256": approved.digest, "writer_kind": writer.kind, "to_stage": plan.to_stage,
                  "machine_run": machine_run}
        if writer.kind == "fixture":
            record["fixture_document_sha256"] = writer.fixture_document_sha256
        elif writer.kind == "edge":
            record.update(edge_id=writer.edge_id, from_run=writer.from_run)
        else:
            rows = contributor_rows(writer.contributors, plan.to_stage)
            record["contributors"] = rows
            record["contributors_sha256"] = contributors_digest(rows)
        seq, entry_sha = self._create(rel, lambda temp: _fsync_write(temp, data), data, record)
        return StoredSection(plan.ruleset_id, plan.bundle, instance, rel, sha256_hex(data), seq, entry_sha)

    # ------------------------------------------------------------------ LOAD
    def load(self, ruleset_id, bundle, instance_id, *, approved=None, trusted_head=None, verify_sources=False,
             fixtures=()):
        """S.OP.LOAD: the verified bytes of one accepted section. Never writes.

        The entry's metadata must fit its writer kind (N-4, N-5); with ``approved``, also the
        section's role. With ``verify_sources`` (an input section), every SourceRef of the
        request is checked against the store (X.V1 ... X.V4)."""
        entries = self.entries()                                     # (1) the chain, from entry 1 to the head
        rel = self._relative(ruleset_id, bundle, instance_id)
        found = [(e, s) for e, s in entries if (e["ruleset_id"], e["bundle"], e["instance_id"]) ==
                 (ruleset_id, bundle, instance_id)]
        if not found:                                                # (2) a ledger entry for the section
            raise StoreRefused("section-unrecorded", f"{rel} has no ledger entry; it is never used")
        entry = copy.deepcopy(found[0][0])
        if entry["path"] != rel:
            raise StoreRefused("ledger-mismatch", f"the entry names {entry['path']}, not {rel}")
        problem = entry_problem(entry)
        if problem:
            raise StoreRefused("ledger-mismatch", problem)
        path = self._safe(rel)
        if not path.is_file():
            raise StoreRefused("section-modified", f"{rel} is missing")
        data = _read(path)                                           # (3) SHA-256 and size
        if sha256_hex(data) != entry["sha256"] or len(data) != entry["size"]:
            raise StoreRefused("section-modified", f"{rel} differs from its ledger entry; it is not used")
        head = entries[-1][1]
        if trusted_head is not None and head != trusted_head:        # (4) the anchor
            raise StoreRefused("ledger-mismatch", "the ledger head is not the trusted head digest")
        if approved is not None:
            if entry["ruleset_sha256"] != approved.digest:
                raise StoreRefused("ruleset-not-approved", "the section was stored under other rules")
            schema = approved.fresh().schemas[ruleset_id]
            role = schema.bundles[bundle].role
            if (role == "output") != (entry["writer_kind"] == "invocation"):
                raise StoreRefused("ledger-mismatch", f"a {role} section recorded with a {entry['writer_kind']} writer")
            doc = schema.decode(data, require_canonical=True)
            if verify_sources:
                from .router import verify_sources as check_sources
                shas = [entry.get("fixture_document_sha256")] + [c.get("fixture_document_sha256")
                                                                 for c in entry.get("contributors", ())]
                report = check_sources(approved, self, ruleset_id, doc.payload, fixtures=fixtures,
                                       fixture_shas=tuple(s for s in shas if s), trusted_head=trusted_head)
                if report.problems:
                    raise StoreRefused("source-mismatch", "; ".join(f"{r} {i}: {why}" for r, i, why in report.problems))
                verified = "complete" if report.complete else "fixture-identity-only"
                return LoadedSection(ruleset_id, bundle, instance_id, data, entry["sha256"], entry, head,
                                     ANCHORED if trusted_head is not None else UNANCHORED, verified)
        return LoadedSection(ruleset_id, bundle, instance_id, data, entry["sha256"], entry, head,
                             ANCHORED if trusted_head is not None else UNANCHORED)

    def state(self, ruleset_id, bundle, instance_id):
        """SS-4: absent, file-created (no entry: never used), accepted (entry and bytes verify), or modified."""
        rel = self._relative(ruleset_id, bundle, instance_id)
        path = self.root / rel
        try:
            entries = self.entries()
        except StoreRefused:
            entries = None
        recorded = [e for e, _ in entries or [] if e["path"] == rel]
        if not path.exists():
            return "modified" if recorded else "absent"            # recorded, but the file is gone
        if not recorded:
            return "file-created"
        data = _read(path)
        return "accepted" if sha256_hex(data) == recorded[0]["sha256"] and len(data) == recorded[0]["size"] \
            else "modified"

    def leftovers(self):
        """Untrusted temporary files left by interrupted stores (listed, never used or deleted)."""
        return sorted(str(p.relative_to(self.root)).replace("\\", "/") for p in self.root.rglob("*.tmp"))

