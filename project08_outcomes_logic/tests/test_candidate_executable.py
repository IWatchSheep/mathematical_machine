"""PROJECT-08 1.0.1 candidate executable tests.

Skipped unless P08_CANDIDATE_EXE names a staged release folder. The accepted 1.0.0
tests remain in test_executable.py and still use P08_EXE_ARTIFACT. This module does
not start an executable while P08_CANDIDATE_EXE is unset.
"""

from tools.candidate_executable_tests import P08Behavior, P08Faults  # noqa: F401
