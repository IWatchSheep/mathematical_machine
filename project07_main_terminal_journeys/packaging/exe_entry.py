"""Entry point of the PROJECT-07 1.0.0 executable (PyInstaller). It only calls the accepted CLI."""

import sys

from project07_main_terminal_journeys.cli import main

ARTIFACT_VERSION = "1.0.0"

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], artifact_version=ARTIFACT_VERSION))
