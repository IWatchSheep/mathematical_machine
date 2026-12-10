"""PROJECT-02 1.0.1 candidate executable tests.

Skipped unless P02_CANDIDATE_EXE names a staged release folder. The accepted 1.0.0
tests remain in test_runner_store.py and still use P02_EXE_ARTIFACT. This module does
not start an executable while P02_CANDIDATE_EXE is unset.
"""

from tools.candidate_executable_tests import P02Behavior, P02Faults  # noqa: F401
