"""INFRA-02 machine_runner: verified, isolated execution of approved artifacts.

Supporting infrastructure (README §F.2.6 E-A, E-B, E-C, E-E, E-F, E-G.1).
Contains no domain mathematics. Uses machine_exchange for every document.
Public interface: see INTERFACE.md.
"""

__version__ = "1.0.0"

from .errors import ArtifactReadError, ManifestError, RunnerError  # noqa: F401
from .integrity import (  # noqa: F401
    FOLDER_MISSING,
    IDENTITY_MISMATCH,
    LINKED_PATH,
    MANIFEST_DIGEST_MISMATCH,
    MANIFEST_INVALID,
    MANIFEST_MISSING,
    MISSING_FILE,
    MODIFIED_FILE,
    READ_ERROR,
    UNEXPECTED_FILE,
    UNSAFE_ENTRY,
    Finding,
    verify_artifact,
)
from .manifest import (  # noqa: F401
    ARTIFACT_REGISTRY,
    CALL_REGISTRY,
    LAUNCHERS,
    ApprovedArtifact,
    CallManifest,
    build_artifact_manifest,
    build_call_manifest,
    list_artifact_files,
    load_call_manifest,
    parse_artifact_manifest,
)
from .paths import check_relative_path, find_link, is_link_like, resolve_inside  # noqa: F401
from .runner import (  # noqa: F401
    ARTIFACT_CHANGED,
    CRASH,
    INPUT_REJECTED,
    INTERNAL_FAILURE,
    INVALID_OUTPUT,
    OK,
    RECORD_FAILED,
    REFUSED,
    RUNNER_ERROR,
    RUN_REGISTRY,
    STATUSES,
    TIMEOUT,
    Runner,
    PublicationRefused,
    RunResult,
    VerifiedOutput,
)
from .rows import INVOCATION_COLUMNS, RESULT_COLUMNS, ROW_REGISTRY, Invocation, ResultRow  # noqa: F401
