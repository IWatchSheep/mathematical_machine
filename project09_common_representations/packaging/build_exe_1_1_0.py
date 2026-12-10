"""Stage a PROJECT-09 1.1.0 onedir candidate. The accepted 1.0.0 scripts and dist tree are untouched.

    python project09_common_representations/packaging/build_exe_1_1_0.py --label <label>

Interface 0.3.0. Onedir only. Staging: build/stage/<label>/release/project09/v1.1.0/. Never dist/.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.candidate_packaging import SPECS, build  # noqa: E402


def main(argv=None):
    return build(SPECS["P09"], argv)


if __name__ == "__main__":
    sys.exit(main())
