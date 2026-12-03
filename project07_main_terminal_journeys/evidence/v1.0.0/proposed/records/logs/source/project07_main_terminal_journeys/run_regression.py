"""Run the regression suites that must stay green while PROJECT-07 is developed.

Usage: python -m project07_main_terminal_journeys.run_regression
"""

import subprocess
import sys

SUITES = (
    "machine_exchange",
    "machine_runner",
    "machine_sorter",
    "project01_ordered_units",
    "project02_uniform_fitting",
    "project03_subdivisions_cycles",
    "project04_row1_boundaries",
    "project05_trajectories",
    "project06_divisibility",
    "project07_main_terminal_journeys",
    "tools",
)


def main():
    failures = 0
    for suite in SUITES:
        print(f"=== {suite} ===", flush=True)
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", suite, "-v"],
            check=False,
        )
        if result.returncode != 0:
            failures += 1
    if failures:
        print(f"{failures} suite(s) failed", flush=True)
        return 1
    print(f"all {len(SUITES)} suites passed", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
