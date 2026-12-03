"""Errors raised by machine_runner for problems in its trusted configuration.

Problems with an artifact or a run are NOT exceptions: they are returned as
findings and run results, so they can be recorded. Exceptions are reserved
for a broken trusted configuration or for programming errors.
"""


class RunnerError(Exception):
    """Base class for machine_runner exceptions."""


class ManifestError(RunnerError):
    """A manifest is malformed, unsafe, or does not match its trusted digest."""


class ArtifactReadError(ManifestError):
    """A folder or file of an artifact could not be read (it is never treated as verified)."""
