"""Stage 2 input adapter: two PROJECT-02 Fitted results become the lattices merge accepts.

The mathematical core accepts only Lattice values. A Fitted result carries its lattice, and an
Unconstrained result has none. This adapter reads that field and requires one fitting mode.
Mixing G and S is refused. The wire command and the sorter are not involved here.
"""

from project02_uniform_fitting import Fitted, Unconstrained


def lattices_from_fitted(fitted_a, fitted_b):
    """The two lattices, after checking that both fits exist and use the same mode."""

    _fitted(fitted_a, "fitted_a")
    _fitted(fitted_b, "fitted_b")
    if fitted_a.mode != fitted_b.mode:
        raise ValueError(
            f"the two fits use different modes ({fitted_a.mode.value} and {fitted_b.mode.value}); "
            "a merger takes one mode")
    return fitted_a.lattice, fitted_b.lattice


def _fitted(value, what):
    if isinstance(value, Unconstrained):
        raise ValueError(f"{what} is unconstrained and has no lattice")
    if not isinstance(value, Fitted):
        raise TypeError(f"{what} must be a Fitted result, got {type(value).__name__}")
