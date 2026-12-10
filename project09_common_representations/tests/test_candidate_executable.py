"""PROJECT-09 1.1.0 candidate executable tests.

Skipped unless P09_CANDIDATE_EXE names a staged release folder. The accepted 1.0.0
tests remain in test_executable.py and still use P09_EXE_ARTIFACT. This module does
not start an executable while P09_CANDIDATE_EXE is unset.
"""

from tools.candidate_executable_tests import P09Behavior, P09Faults  # noqa: F401
