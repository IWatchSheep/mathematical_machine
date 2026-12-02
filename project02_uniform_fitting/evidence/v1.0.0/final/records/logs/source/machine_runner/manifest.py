"""Artifact manifests and the call manifest (stage 1).

Two levels, never self-referential (README §F.2.6 E-A.4, E-E):

  call manifest      (trusted configuration of the coordinator)
      lists each APPROVED artifact: component, versions, the paths of its
      artifact manifest and artifact folder, and the SHA-256 of the
      artifact manifest's bytes. Its own SHA-256 is supplied by the caller
      from trusted configuration, never stored inside it.

  artifact manifest  (beside the artifact folder, not inside it)
      describes one artifact: component, versions, entry point, build
      facts, bundled upstream components, and the size and SHA-256 of
      EVERY file in the artifact folder.

Both are machine_exchange documents (exact, canonical, versioned).
"""

import hashlib
import os
import pathlib
from dataclasses import dataclass

from machine_exchange import (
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
    is_semver,
    is_sha256_hex,
    sha256_hex,
)

from .errors import ArtifactReadError, ManifestError
from .paths import check_relative_path, is_link_like

MANIFEST_VERSION = "1.0.0"
LAUNCHERS = ("native", "python")  # "python": run the entry script with the runner's interpreter (tests, source runs)

ARTIFACT_REGISTRY = Registry("machine-runner.artifact-manifest", MANIFEST_VERSION, [
    ObjectSchema("ArtifactManifest", {
        "component": STRING,
        "interface_version": STRING,
        "artifact_version": STRING,
        "entry": STRING,
        "launcher": STRING,
        "build": Obj("BuildInfo"),
        "bundled": ListOf(Obj("BundledComponent")),
        "files": ListOf(Obj("ArtifactFile")),
        "verification": Field(STRING, required=False),
    }),
    ObjectSchema("BuildInfo", {"source_commit": STRING, "recipe": STRING,
                               "python_version": STRING, "packaging_tool": STRING}),
    ObjectSchema("BundledComponent", {"component": STRING, "version": STRING}),
    ObjectSchema("ArtifactFile", {"path": STRING, "size": INTEGER, "sha256": STRING}),
])

CALL_REGISTRY = Registry("machine-runner.call-manifest", MANIFEST_VERSION, [
    ObjectSchema("CallManifest", {
        "coordinator": STRING,
        "version": STRING,
        "artifacts": ListOf(Obj("ApprovedArtifact")),
    }),
    ObjectSchema("ApprovedArtifact", {
        "component": STRING,
        "interface_version": STRING,
        "artifact_version": STRING,
        "manifest_path": STRING,
        "artifact_path": STRING,
        "manifest_sha256": STRING,
    }),
])


@dataclass(frozen=True)
class ApprovedArtifact:
    component: str
    interface_version: str
    artifact_version: str
    manifest_path: str   # relative to the artifacts root
    artifact_path: str   # relative to the artifacts root
    manifest_sha256: str


@dataclass(frozen=True)
class CallManifest:
    coordinator: str
    version: str
    artifacts: tuple      # of ApprovedArtifact
    fingerprint: str      # SHA-256 of the call manifest bytes

    def approved(self, component):
        """The single approved artifact for component; ManifestError if none."""
        for a in self.artifacts:
            if a.component == component:
                return a
        raise ManifestError(f"component {component!r} is not in the call manifest")


def _check_versions(obj, where):
    for field in ("interface_version", "artifact_version"):
        if not is_semver(obj[field]):
            raise ManifestError(f"{where}: {field} must be X.Y.Z, got {obj[field]!r}")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def list_artifact_files(folder):
    """Sorted relative POSIX paths of every regular file under folder.

    Raises ManifestError on symbolic links or other non-regular entries,
    which a manifest cannot describe safely.
    """
    folder = pathlib.Path(folder)
    found = []
    errors = []
    for dirpath, dirnames, filenames in os.walk(folder, followlinks=False, onerror=errors.append):
        for name in dirnames + filenames:
            p = pathlib.Path(dirpath) / name
            if is_link_like(p) or (name in filenames and not p.is_file()):
                raise ManifestError(f"{p.relative_to(folder).as_posix()!r} is not a regular file or folder"
                                    " (links, junctions and other reparse points are refused)")
        for name in filenames:
            found.append((pathlib.Path(dirpath) / name).relative_to(folder).as_posix())
    if errors:  # an unreadable folder is never treated as verified
        exc = errors[0]
        raise ArtifactReadError(f"cannot read folder {getattr(exc, 'filename', '?')!r}: "
                                f"{getattr(exc, 'strerror', None) or exc}")
    return sorted(found)


def build_artifact_manifest(folder, *, component, interface_version, artifact_version, entry,
                            launcher, build, bundled=(), verification=None):
    """Canonical artifact-manifest bytes describing every file now in folder.

    build: dict with source_commit, recipe, python_version, packaging_tool.
    bundled: iterable of (component, version).
    """
    if launcher not in LAUNCHERS:
        raise ManifestError(f"launcher must be one of {LAUNCHERS}")
    check_relative_path(entry, "entry")
    files = []
    for rel in list_artifact_files(folder):
        check_relative_path(rel, "artifact file")
        full = pathlib.Path(folder) / rel
        files.append({"type": "ArtifactFile", "path": rel, "size": full.stat().st_size,
                      "sha256": sha256_file(full)})
    if entry not in {f["path"] for f in files}:
        raise ManifestError(f"entry {entry!r} is not a file in the artifact")
    payload = {
        "type": "ArtifactManifest", "component": component,
        "interface_version": interface_version, "artifact_version": artifact_version,
        "entry": entry, "launcher": launcher,
        "build": {"type": "BuildInfo", **build},
        "bundled": [{"type": "BundledComponent", "component": c, "version": v} for c, v in bundled],
        "files": files,
    }
    if verification is not None:
        payload["verification"] = verification
    _check_versions(payload, "artifact manifest")
    return encode_document(payload, ARTIFACT_REGISTRY)


def parse_artifact_manifest(data):
    """Validate artifact-manifest bytes; return the payload dict. ManifestError if invalid."""
    try:
        doc = decode_document(data, ARTIFACT_REGISTRY, require_canonical=True)
    except ExchangeError as exc:
        raise ManifestError(f"artifact manifest is invalid: {exc}") from None
    m = doc.payload
    _check_versions(m, "artifact manifest")
    if m["launcher"] not in LAUNCHERS:
        raise ManifestError(f"artifact manifest: unknown launcher {m['launcher']!r}")
    check_relative_path(m["entry"], "entry")
    seen = set()
    for f in m["files"]:
        check_relative_path(f["path"], "artifact file")
        if not is_sha256_hex(f["sha256"]) or f["size"] < 0:
            raise ManifestError(f"artifact manifest: bad size or sha256 for {f['path']!r}")
        key = f["path"].casefold()  # Windows: names differing only in case are the same file
        if key in seen:
            raise ManifestError(f"artifact manifest lists {f['path']!r} twice")
        seen.add(key)
    if m["entry"] not in {f["path"] for f in m["files"]}:
        raise ManifestError("artifact manifest: entry is not one of the listed files")
    return m


def build_call_manifest(coordinator, version, approved):
    """Canonical call-manifest bytes. approved: iterable of ApprovedArtifact."""
    payload = {"type": "CallManifest", "coordinator": coordinator, "version": version,
               "artifacts": [{"type": "ApprovedArtifact", **a.__dict__} for a in approved]}
    _validate_call(payload)
    return encode_document(payload, CALL_REGISTRY)


def _validate_call(payload):
    if not is_semver(payload["version"]):
        raise ManifestError("call manifest version must be X.Y.Z")
    components = set()
    for a in payload["artifacts"]:
        _check_versions(a, f"call manifest entry {a['component']!r}")
        check_relative_path(a["manifest_path"], "manifest_path")
        check_relative_path(a["artifact_path"], "artifact_path")
        if not is_sha256_hex(a["manifest_sha256"]):
            raise ManifestError(f"call manifest entry {a['component']!r}: bad manifest_sha256")
        if a["component"] in components:
            raise ManifestError(f"call manifest approves {a['component']!r} twice")
        components.add(a["component"])


def load_call_manifest(path, expected_sha256):
    """Read the call manifest and check it against the trusted digest FIRST.

    expected_sha256 comes from the coordinator's trusted configuration (for
    example a constant in its accepted source). Any mismatch raises
    ManifestError before the content is used.
    """
    if not is_sha256_hex(expected_sha256):
        raise ManifestError("expected_sha256 must be 64 lowercase hex characters")
    data = pathlib.Path(path).read_bytes()
    actual = sha256_hex(data)
    if actual != expected_sha256:
        raise ManifestError(f"call manifest digest {actual} does not match the trusted {expected_sha256}")
    try:
        doc = decode_document(data, CALL_REGISTRY, require_canonical=True)
    except ExchangeError as exc:
        raise ManifestError(f"call manifest is invalid: {exc}") from None
    _validate_call(doc.payload)
    artifacts = tuple(ApprovedArtifact(**{k: v for k, v in a.items() if k != "type"})
                      for a in doc.payload["artifacts"])
    return CallManifest(doc.payload["coordinator"], doc.payload["version"], artifacts, actual)
