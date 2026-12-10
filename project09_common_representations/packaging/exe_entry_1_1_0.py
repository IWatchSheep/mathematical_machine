"""Entry point of the PROJECT-09 1.1.0 executable. It calls the candidate CLI."""

import sys

from project09_common_representations.cli_1_1_0 import main

ARTIFACT_VERSION = "1.1.0"

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], artifact_version=ARTIFACT_VERSION))
