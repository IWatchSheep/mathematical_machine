"""Entry point of the PROJECT-02 1.0.1 executable. It calls the candidate CLI."""

import sys

from project02_uniform_fitting.cli_1_0_1 import main

ARTIFACT_VERSION = "1.0.1"

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], artifact_version=ARTIFACT_VERSION))
