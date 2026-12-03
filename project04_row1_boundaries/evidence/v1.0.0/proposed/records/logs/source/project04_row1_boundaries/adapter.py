"""Stage 2 input adapter: the supplied lattice must be M1 or an M4 refinement.

M1 is the merger of the phase-A and phase-B fits of one mode (PROJECT-03). An M4 refinement is
Λ(φ, w/n) for a positive integer n: the same offset, reduced modulo the finer width (study Prop. 10.1).
A wider lattice, or a finer lattice whose offset is not that residue, is not that relationship.
A lattice offset is already required to be strictly less than its width, so a non-canonical name of
the same point set is refused before this comparison. The union and M2 are not lattices and are not
accepted here. The wire command and the sorter are not involved.
"""

from project02_uniform_fitting import Fitted, Lattice, Unconstrained
from project03_subdivisions_cycles import merge


def m1_from_fits(fitted_a, fitted_b):
    """The M1 lattice of two fits. Both must exist and use one mode."""

    _fitted(fitted_a, "fitted_a")
    _fitted(fitted_b, "fitted_b")
    if fitted_a.mode != fitted_b.mode:
        raise ValueError(
            f"the two fits use different modes ({fitted_a.mode.value} and {fitted_b.mode.value}); "
            "Row 1 takes one mode")
    return merge(fitted_a.lattice, fitted_b.lattice).m1


def refinement_index(supplied, m1):
    """n such that supplied is Λ(φ, w/n). n = 1 is M1 itself. Otherwise ValueError."""

    if not isinstance(supplied, Lattice) or not isinstance(m1, Lattice):
        raise TypeError("the refinement check needs two Lattice values")
    ratio = m1.width / supplied.width
    if ratio.denominator != 1 or ratio < 1:
        raise ValueError(
            f"the supplied lattice width {supplied.width} is not w/n for M1 width {m1.width}")
    expected = m1.offset % supplied.width
    if supplied.offset != expected:
        raise ValueError(
            f"the supplied offset {supplied.offset} is not the M1 offset {m1.offset} modulo {supplied.width}")
    return int(ratio)


def _fitted(value, what):
    if isinstance(value, Unconstrained):
        raise ValueError(f"{what} is unconstrained and has no lattice")
    if not isinstance(value, Fitted):
        raise TypeError(f"{what} must be a Fitted result, got {type(value).__name__}")
