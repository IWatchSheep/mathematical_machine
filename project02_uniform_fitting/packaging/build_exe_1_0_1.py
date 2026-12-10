"""Stage a PROJECT-02 1.0.1 onedir candidate. The accepted 1.0.0 scripts and dist tree are untouched.

    python project02_uniform_fitting/packaging/build_exe_1_0_1.py --label <label>

Onedir only. Staging: build/stage/<label>/release/project02/v1.0.1/. Never dist/.
A final build reads the candidate files from one committed revision and refuses a revision
that lacks them. A working-tree snapshot is not an authorized final build.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.candidate_packaging import SPECS, build  # noqa: E402


def main(argv=None):
    return build(SPECS["P02"], argv)


if __name__ == "__main__":
    sys.exit(main())
