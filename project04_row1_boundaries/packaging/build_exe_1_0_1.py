"""Stage a PROJECT-04 1.0.1 onedir candidate. The accepted 1.0.0 scripts and dist tree are untouched.

    python project04_row1_boundaries/packaging/build_exe_1_0_1.py --label <label>

Interface 0.3.0. Onedir only. Staging: build/stage/<label>/release/project04/v1.0.1/. Never dist/.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.candidate_packaging import SPECS, build  # noqa: E402


def main(argv=None):
    return build(SPECS["P04"], argv)


if __name__ == "__main__":
    sys.exit(main())
