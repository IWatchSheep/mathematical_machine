"""PROJECT-01 — Ordered units and partitions.

Implements the unit chain [N] and its consecutive partitions exactly as in
the embedded study: 05 Definition 1.1, Bijection 2.1, Bijection 3.1,
Definition 3.2, Proposition 3.3, with the order convention of 05a P2
(cut sets ordered by inclusion; more cuts means finer).

Integers only. No floating point is used anywhere.
"""

from dataclasses import dataclass

__all__ = [
    "SegmentedChain",
    "validate_n",
    "validate_cuts",
    "validate_composition",
    "cuts_to_composition",
    "composition_to_cuts",
    "is_equal_partition",
    "equal_block_length",
    "equal_partition_cuts",
    "equal_partitions",
    "divisors",
    "refines",
    "join",
    "meet",
    "all_cut_sets",
    "count_partitions",
    "count_equal_partitions",
]

# Engineering decision E1: cut sets may be given as any of these containers.
# Strings, bytes, dicts, generators and other iterables are rejected so that
# malformed input is never silently reinterpreted.
_CUT_CONTAINERS = (list, tuple, set, frozenset)
# Engineering decision E2: a composition is ordered, so only sequences.
_COMPOSITION_CONTAINERS = (list, tuple)


def _is_int(value):
    """True for genuine integers. bool is excluded (engineering decision E3)."""
    return isinstance(value, int) and not isinstance(value, bool)


def validate_n(n):
    """Return n if it is a positive integer, otherwise raise.

    TypeError  -- n is not an int (bool, float, Fraction, str ... are refused,
                  even when numerically integral, e.g. 6.0).
    ValueError -- n <= 0.
    """
    if not _is_int(n):
        raise TypeError(f"N must be an int, got {type(n).__name__}")
    if n < 1:
        raise ValueError(f"N must be a positive integer, got {n}")
    return n


def validate_cuts(n, cuts):
    """Return the canonical cut set: a strictly increasing tuple.

    Rules:
      * container must be list, tuple, set or frozenset (TypeError otherwise);
      * every element must be an int, not bool (TypeError);
      * every element must lie in 1..N-1 (ValueError);
      * duplicates are refused (ValueError) -- engineering decision E4:
        a repeated cut means the input was not a set, so it is reported
        rather than silently merged;
      * order of elements is irrelevant (a cut set is a set).
    """
    validate_n(n)
    if not isinstance(cuts, _CUT_CONTAINERS):
        raise TypeError(
            f"cuts must be a list, tuple, set or frozenset, got {type(cuts).__name__}"
        )
    items = list(cuts)
    for k in items:
        if not _is_int(k):
            raise TypeError(f"cut positions must be ints, got {type(k).__name__}")
        if not 1 <= k <= n - 1:
            raise ValueError(f"cut {k} outside internal positions 1..{n - 1} for N={n}")
    canonical = tuple(sorted(set(items)))
    if len(canonical) != len(items):
        raise ValueError(f"duplicate cut positions in {items!r}")
    return canonical


def validate_composition(composition, n=None):
    """Return the composition as a tuple of positive ints, otherwise raise.

    Rules:
      * container must be list or tuple (TypeError otherwise);
      * must be non-empty (ValueError) -- the empty composition sums to 0,
        which is not a positive N;
      * every part must be an int, not bool (TypeError) and >= 1 (ValueError);
      * if n is given, the parts must sum to n (ValueError).
    """
    if not isinstance(composition, _COMPOSITION_CONTAINERS):
        raise TypeError(
            f"composition must be a list or tuple, got {type(composition).__name__}"
        )
    parts = tuple(composition)
    if not parts:
        raise ValueError("composition must have at least one part")
    for c in parts:
        if not _is_int(c):
            raise TypeError(f"composition parts must be ints, got {type(c).__name__}")
        if c < 1:
            raise ValueError(f"composition parts must be positive, got {c}")
    if n is not None:
        validate_n(n)
        if sum(parts) != n:
            raise ValueError(f"composition {parts} sums to {sum(parts)}, not N={n}")
    return parts


def cuts_to_composition(n, cuts):
    """Block lengths of [N] cut at K: differences of 0, sorted K, N (05 Bij. 2.1)."""
    k = validate_cuts(n, cuts)
    points = (0,) + k + (n,)
    return tuple(points[i + 1] - points[i] for i in range(len(points) - 1))


def composition_to_cuts(composition):
    """Cut set of a composition: its proper partial sums (05 Bij. 2.1).

    Returns (N, cuts) with N = sum of the parts.
    """
    parts = validate_composition(composition)
    cuts = []
    total = 0
    for c in parts[:-1]:
        total += c
        cuts.append(total)
    return total + parts[-1], tuple(cuts)


def divisors(n):
    """Positive divisors of N in increasing order (trial division)."""
    validate_n(n)
    return tuple(d for d in range(1, n + 1) if n % d == 0)


def equal_block_length(n, cuts):
    """Common block length d if every block has the same length, else None."""
    blocks = cuts_to_composition(n, cuts)
    first = blocks[0]
    return first if all(b == first for b in blocks) else None


def is_equal_partition(n, cuts):
    """True iff all blocks have the same length (a uniform partition).

    Unequal partitions are valid partitions; they are simply not uniform.
    """
    return equal_block_length(n, cuts) is not None


def equal_partition_cuts(n, d):
    """K_d = {d, 2d, ...} ∩ {1..N-1}; requires d | N (05 Bij. 3.1)."""
    validate_n(n)
    if not _is_int(d):
        raise TypeError(f"block length must be an int, got {type(d).__name__}")
    if d < 1 or n % d != 0:
        raise ValueError(f"block length {d} does not divide N={n}")
    return tuple(range(d, n, d))


def equal_partitions(n):
    """All equal partitions of [N], one per divisor d (ascending block length)."""
    return tuple(SegmentedChain(n, equal_partition_cuts(n, d)) for d in divisors(n))


def refines(n, finer_cuts, coarser_cuts):
    """(N, finer) refines (N, coarser) iff coarser ⊆ finer (05 Def. 3.2, 05a P2).

    Refinement is reflexive: every partition refines itself.
    """
    finer = set(validate_cuts(n, finer_cuts))
    coarser = set(validate_cuts(n, coarser_cuts))
    return coarser <= finer


def join(n, cuts_a, cuts_b):
    """Coarsest common refinement: K ∪ K' (05 Def. 3.2).

    Among all partitions; the result need not be uniform even when both
    inputs are (e.g. blocks 4 and 3 on [12] give [3,1,2,2,1,3]).
    """
    return tuple(sorted(set(validate_cuts(n, cuts_a)) | set(validate_cuts(n, cuts_b))))


def meet(n, cuts_a, cuts_b):
    """Finest common coarsening: K ∩ K' (05 Def. 3.2)."""
    return tuple(sorted(set(validate_cuts(n, cuts_a)) & set(validate_cuts(n, cuts_b))))


def all_cut_sets(n):
    """Every cut set of [N] (all subsets of 1..N-1), via bit masks."""
    validate_n(n)
    positions = range(1, n)
    for mask in range(1 << (n - 1)):
        yield tuple(k for k in positions if mask >> (k - 1) & 1)


def count_partitions(n):
    """2^(N-1), the number of consecutive partitions of [N] (05 Bij. 2.1)."""
    validate_n(n)
    return 1 << (n - 1)


def count_equal_partitions(n):
    """tau(N), the number of equal partitions of [N] (05 Bij. 3.1)."""
    return len(divisors(n))


@dataclass(frozen=True)
class SegmentedChain:
    """A segmented chain (N, K) with K stored canonically (sorted tuple).

    Construct with SegmentedChain(n, cuts) or SegmentedChain.from_composition(c).
    Instances are immutable and hashable; equality is equality of (N, K).
    """

    n: int
    cuts: tuple

    def __post_init__(self):
        object.__setattr__(self, "cuts", validate_cuts(self.n, self.cuts))

    @classmethod
    def from_composition(cls, composition):
        n, cuts = composition_to_cuts(composition)
        return cls(n, cuts)

    @property
    def composition(self):
        return cuts_to_composition(self.n, self.cuts)

    @property
    def block_count(self):
        return len(self.cuts) + 1

    def is_equal(self):
        return is_equal_partition(self.n, self.cuts)

    def block_length(self):
        """Common block length if equal, else None."""
        return equal_block_length(self.n, self.cuts)

    def _check_same_n(self, other):
        if not isinstance(other, SegmentedChain):
            raise TypeError(f"expected SegmentedChain, got {type(other).__name__}")
        if other.n != self.n:
            raise ValueError(f"chains have different N: {self.n} and {other.n}")

    def refines(self, other):
        """True iff self is at least as fine as other (other's cuts ⊆ self's)."""
        self._check_same_n(other)
        return refines(self.n, self.cuts, other.cuts)

    def join(self, other):
        self._check_same_n(other)
        return SegmentedChain(self.n, join(self.n, self.cuts, other.cuts))

    def meet(self, other):
        self._check_same_n(other)
        return SegmentedChain(self.n, meet(self.n, self.cuts, other.cuts))
