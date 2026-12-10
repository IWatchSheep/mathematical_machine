"""PROJECT-04 1.0.1 candidate executable tests.

Skipped unless P04_CANDIDATE_EXE names a staged release folder. The accepted 1.0.0
tests remain in test_executable.py and still use P04_EXE_ARTIFACT. This module does
not start an executable while P04_CANDIDATE_EXE is unset.
"""

from tools.candidate_executable_tests import P04Behavior, P04Faults  # noqa: F401
