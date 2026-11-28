"""Entry point of the PROJECT-01 1.1.0 executable (PyInstaller). It only calls the accepted CLI."""

import sys

from project01_ordered_units.cli import main

ARTIFACT_VERSION = "1.1.0"

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], artifact_version=ARTIFACT_VERSION))
