"""PROJECT-10 packaging gate. This file does not build an executable.

The Author approved PROJECT-10 artifact version 1.0.0 (AUTHOR-P10-NATIVE-PACKAGING-2026-12-10-01).
That decision is recorded here as ARTIFACT_VERSION. The build still waits until the nine native
component manifests exist. A source launcher is not a substitute for those executables.
The accepted executables for PROJECT-01, PROJECT-03, PROJECT-05 and PROJECT-06 stay in place.
PROJECT-02 1.0.1, PROJECT-04 1.0.1, PROJECT-07 1.0.1, PROJECT-08 1.0.1 and PROJECT-09 1.1.0
have packaging entries and no built artifact yet. PyInstaller is not started.
"""

import sys


ARTIFACT_VERSION = "1.0.0"
AUTHOR_DECISION = "The Author approved PROJECT-10 artifact version 1.0.0."


class Refused(SystemExit):
    pass


def main(argv=None):
    raise Refused("refused: PROJECT-10 artifact version 1.0.0 is recorded and is not built "
                  "until the nine native component manifests are available")


if __name__ == "__main__":
    raise SystemExit(main())
