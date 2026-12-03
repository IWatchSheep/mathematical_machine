"""PROJECT-06 demonstration: fixture M and the stage E checks.

    python -m project06_divisibility.demo

The printed rows are the result of this run. The arguments for every positive
integer are in PROOFS.md. This script does not prove them.
"""

from project02_uniform_fitting import FitMode, fit
from project02_uniform_fitting.tests.test_core import ROW2, ROW3
from project03_subdivisions_cycles import CommonCycle, merge
from project04_row1_boundaries import Phase, Piece, PlacedRow, row1
from project05_trajectories import Representation, trajectory
from project06_divisibility import Role, arithmetic, counting, verify_affine_census


def main():
    rows = (PlacedRow(ROW2, Phase.A), PlacedRow(ROW3, Phase.B))
    piece = Piece("M", 0, 13, 10, 10, 13)
    merged = merge(fit(ROW2, FitMode.G).lattice, fit(ROW3, FitMode.G).lattice)
    terminal = row1(merged.m1, FitMode.G, rows, piece).terminal
    if merged.row_units.units_a != 4 or merged.row_units.units_b != 3:
        raise SystemExit("fixture M row units were not 4 and 3")
    if not isinstance(merged.m2, CommonCycle) or merged.m2.length_units != 12:
        raise SystemExit("fixture M cycle length was not 12")
    if terminal.n1 != 6:
        raise SystemExit("fixture M terminal count was not 6")
    result = arithmetic(
        (
            ("n1", terminal.n1, Role.TERMINAL_COUNT),
            ("ell", merged.m2.length_units, Role.CYCLE_COUNT),
            ("m", merged.row_units.units_a, Role.ROW_UNITS),
            ("n", merged.row_units.units_b, Role.ROW_UNITS),
        ),
        pairs=(("row-pair", "m", "n"),),
    )
    for item in result.classes:
        print(
            f"{item.integer_id} {result.counting_of(item.integer_id).value}: "
            f"{item.classification}, tau {item.tau}, omega {item.omega}, "
            f"B {item.B}, squarefree {item.squarefree}"
        )
    twelve = result.counting_of("ell")
    terms = " + ".join(f"B({term.argument})={term.B}" for term in twelve.square_terms)
    print(f"  12 = {terms}")
    check = result.pair_checks[0]
    print(f"  pair (4, 3): coprime {check.coprime}, product {check.product}, listed {check.is_coprime_pair_of_product}")
    agreement = verify_affine_census(terminal.n1)
    print(f"  census of {agreement.value}: affine {agreement.affine_census}, tau {agreement.tau}")
    prime = counting(5)
    curved = trajectory((3, 2), n1=5)
    print(
        f"  N=5 is {prime.classification} with tau {prime.tau}; "
        f"(3, 2) is {curved.shape(Representation.POLYGON).classification.value}"
    )


if __name__ == "__main__":
    main()
