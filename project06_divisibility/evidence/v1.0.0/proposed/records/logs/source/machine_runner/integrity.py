"""Complete artifact integrity checking (stage 2).

verify_artifact(approved, artifacts_root) checks, in this order:
  0. the ORIGINAL manifest path and artifact path contain no symbolic link,
     junction or other reparse point (checked before resolving; review 8, R1);
  1. the artifact manifest's bytes hash to the digest in the call manifest;
  2. the artifact manifest is a valid, canonical document;
  3. its component, interface version and artifact version equal the approved ones;
  4. the artifact folder exists;
  5. every listed file exists with the listed size and SHA-256  (missing / modified);
  6. no other file or link exists in the folder                  (unexpected);
  and any folder or file that cannot be read is a finding, never a pass.

It returns (findings, manifest): a list of Finding (empty = intact) and the
parsed artifact manifest, or None when it could not be read and trusted.
Problems are returned, not raised, so they can be recorded and reported.

Trust assumption: artifacts_root itself is supplied by the trusted caller;
links are checked from there downwards.
"""

from dataclasses import dataclass

from machine_exchange import sha256_hex

from .errors import ArtifactReadError, ManifestError
from .manifest import list_artifact_files, parse_artifact_manifest, sha256_file
from .paths import check_relative_path, find_link, resolve_inside

MANIFEST_DIGEST_MISMATCH = "manifest-digest-mismatch"
MANIFEST_MISSING = "manifest-missing"
MANIFEST_INVALID = "manifest-invalid"
IDENTITY_MISMATCH = "identity-mismatch"
FOLDER_MISSING = "artifact-folder-missing"
MISSING_FILE = "missing-file"
MODIFIED_FILE = "modified-file"
UNEXPECTED_FILE = "unexpected-file"
UNSAFE_ENTRY = "unsafe-entry"
LINKED_PATH = "linked-path"
READ_ERROR = "read-error"


@dataclass(frozen=True)
class Finding:
    kind: str
    path: str
    detail: str


def _os_detail(exc):
    return getattr(exc, "strerror", None) or str(exc)


def verify_artifact(approved, artifacts_root):
    """(findings, manifest_or_None) for the approved artifact under artifacts_root."""
    for what in ("manifest_path", "artifact_path"):
        relative = getattr(approved, what)
        try:
            check_relative_path(relative, what)
            link = find_link(artifacts_root, relative)
        except ManifestError as exc:
            return [Finding(UNSAFE_ENTRY, safe(relative), str(exc))], None
        except OSError as exc:
            return [Finding(READ_ERROR, safe(relative), f"cannot examine path: {_os_detail(exc)}")], None
        if link is not None:
            return [Finding(LINKED_PATH, link, f"{what} passes through a link or junction; refused")], None
    try:
        manifest_file = resolve_inside(artifacts_root, approved.manifest_path, "manifest_path")
        folder = resolve_inside(artifacts_root, approved.artifact_path, "artifact_path")
    except ManifestError as exc:
        return [Finding(UNSAFE_ENTRY, "", str(exc))], None

    try:
        data = manifest_file.read_bytes()
    except FileNotFoundError:
        return [Finding(MANIFEST_MISSING, approved.manifest_path, "the artifact manifest does not exist")], None
    except OSError as exc:
        return [Finding(READ_ERROR, approved.manifest_path, f"cannot read: {_os_detail(exc)}")], None
    actual = sha256_hex(data)
    if actual != approved.manifest_sha256:
        return [Finding(MANIFEST_DIGEST_MISMATCH, approved.manifest_path,
                        f"digest {actual} is not the approved {approved.manifest_sha256}")], None
    try:
        manifest = parse_artifact_manifest(data)
    except ManifestError as exc:
        return [Finding(MANIFEST_INVALID, approved.manifest_path, str(exc))], None

    findings = []
    for field in ("component", "interface_version", "artifact_version"):
        if manifest[field] != getattr(approved, field):
            findings.append(Finding(IDENTITY_MISMATCH, approved.manifest_path,
                                    f"{field} is {manifest[field]!r}, approved {getattr(approved, field)!r}"))

    if not folder.is_dir():
        findings.append(Finding(FOLDER_MISSING, approved.artifact_path, "artifact folder does not exist"))
        return findings, manifest

    try:
        present = list_artifact_files(folder)
    except ArtifactReadError as exc:
        findings.append(Finding(READ_ERROR, approved.artifact_path, str(exc)))
        return findings, manifest
    except ManifestError as exc:
        findings.append(Finding(UNSAFE_ENTRY, approved.artifact_path, str(exc)))
        return findings, manifest
    except OSError as exc:
        findings.append(Finding(READ_ERROR, approved.artifact_path, f"cannot list: {_os_detail(exc)}"))
        return findings, manifest
    present_set = set(present)
    listed = {f["path"]: f for f in manifest["files"]}

    for path, entry in sorted(listed.items()):
        if path not in present_set:
            findings.append(Finding(MISSING_FILE, path, "listed in the manifest but not present"))
            continue
        full = folder / path
        try:
            size = full.stat().st_size
            if size != entry["size"]:
                findings.append(Finding(MODIFIED_FILE, path, f"size {size}, manifest says {entry['size']}"))
                continue
            digest = sha256_file(full)
        except OSError as exc:  # never a silent pass
            findings.append(Finding(READ_ERROR, path, f"cannot read: {_os_detail(exc)}"))
            continue
        if digest != entry["sha256"]:
            findings.append(Finding(MODIFIED_FILE, path, f"sha256 {digest} differs from the manifest"))
    for path in present:
        if path not in listed:
            findings.append(Finding(UNEXPECTED_FILE, path, "present but not listed in the manifest"))
    return findings, manifest


def safe(text):
    from machine_exchange import safe_text
    return safe_text(text) if isinstance(text, str) else repr(text)
