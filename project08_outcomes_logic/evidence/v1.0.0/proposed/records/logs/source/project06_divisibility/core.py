"""PROJECT-06 — Divisibility and counting identities (README §C, §F.3 Stage E, §G.5.6).

Stage 1 is the mathematical core only. One positive integer is analysed in full,
whatever role it is given. A pair of those integers is checked for coprimality.
The core does not build a container, and it does not evaluate a zeta identity.

The divisor list and the equal-partition count are PROJECT-01's. The affine
census comparison calls PROJECT-05 and is a separate exact check for one integer.
The arguments that hold for every positive integer are in PROOFS.md. A passing
test on a finite range is not that argument.
"""

import math
from dataclasses import dataclass

from project01_ordered_units import count_equal_partitions, divisors

__all__ = [
    "InputError",
    "Role",
    "NumberClass",
    "Integer",
    "PairRequest",
    "Divisor",
    "PrimePower",
    "ClassRow",
    "FactorPair",
    "CoprimePair",
    "SquareFactor",
    "SquareTerm",
    "AffineStructure",
    "PairCheck",
    "Counting",
    "Arithmetic",
    "CensusAgreement",
    "counting",
    "arithmetic",
    "verify_affine_census",
]


class InputError(ValueError):
    """P06.E1. The request is not a positive-integer arithmetic request."""


class Role:
    """Why this integer was supplied. The analysis does not depend on the role."""

    TERMINAL_COUNT = "terminal-count"
    CYCLE_COUNT = "cycle-count"
    ROW_UNITS = "row-units"
    OTHER = "other"
    _ALL = (TERMINAL_COUNT, CYCLE_COUNT, ROW_UNITS, OTHER)


class NumberClass:
    """P06.T.Class. The unit is neither prime nor composite."""

    UNIT = "unit"
    PRIME = "prime"
    COMPOSITE = "composite"


@dataclass(frozen=True)
class Integer:
    """P06.T.Integer. value is a positive integer."""

    integer_id: str
    value: int
    role: str


@dataclass(frozen=True)
class PairRequest:
    """One ordered pair of integer ids."""

    pair_id: str
    m_id: str
    n_id: str


@dataclass(frozen=True)
class Divisor:
    """P06.T.Divisor. d is a positive divisor."""

    integer_id: str
    d: int


@dataclass(frozen=True)
class PrimePower:
    """P06.T.PrimePower. exponent is the exact power of p dividing the value."""

    integer_id: str
    p: int
    exponent: int


@dataclass(frozen=True)
class ClassRow:
    """P06.T.Class. B is 2^omega. squarefree is exact, not a density."""

    integer_id: str
    classification: str
    tau: int
    omega: int
    B: int
    squarefree: bool


@dataclass(frozen=True)
class FactorPair:
    """P06.T.FactorPair. a * b equals the value."""

    integer_id: str
    a: int
    b: int


@dataclass(frozen=True)
class CoprimePair:
    """P06.T.CoprimePair. a * b equals the value and gcd(a, b) = 1."""

    integer_id: str
    a: int
    b: int


@dataclass(frozen=True)
class SquareFactor:
    """P06.T.SquareFactor. d * d * u * v equals the value and gcd(u, v) = 1."""

    integer_id: str
    d: int
    u: int
    v: int


@dataclass(frozen=True)
class SquareTerm:
    """One term of A(N) = sum over d^2 | N of B(N / d^2)."""

    d: int
    argument: int
    B: int


@dataclass(frozen=True)
class AffineStructure:
    """P06.T.AffineStructure. J * c equals the value."""

    integer_id: str
    J: int
    c: int


@dataclass(frozen=True)
class PairCheck:
    """P06.T.PairCheck.

    product_integer_id and is_coprime_pair_of_product are filled only when
    exactly one supplied integer has this product and the role cycle-count.
    """

    pair_id: str
    m_id: str
    n_id: str
    coprime: bool
    product: int
    product_integer_id: str
    is_coprime_pair_of_product: bool


@dataclass(frozen=True)
class Counting:
    """The complete arithmetic of one positive integer."""

    value: int
    divisors: tuple
    prime_powers: tuple
    classification: str
    tau: int
    omega: int
    B: int
    squarefree: bool
    factor_pairs: tuple
    coprime_pairs: tuple
    square_factors: tuple
    square_terms: tuple
    affine_structures: tuple


@dataclass(frozen=True)
class Arithmetic:
    """Every supplied integer, analysed in full, and every requested pair check."""

    integers: tuple
    divisors: tuple
    prime_powers: tuple
    classes: tuple
    factor_pairs: tuple
    coprime_pairs: tuple
    square_factors: tuple
    affine_structures: tuple
    pair_checks: tuple

    def counting_of(self, integer_id):
        """The rows of one supplied integer, without the id column."""
        owner = next(item for item in self.integers if item.integer_id == integer_id)
        return Counting(
            owner.value,
            tuple(row.d for row in self.divisors if row.integer_id == integer_id),
            tuple((row.p, row.exponent) for row in self.prime_powers if row.integer_id == integer_id),
            next(row.classification for row in self.classes if row.integer_id == integer_id),
            next(row.tau for row in self.classes if row.integer_id == integer_id),
            next(row.omega for row in self.classes if row.integer_id == integer_id),
            next(row.B for row in self.classes if row.integer_id == integer_id),
            next(row.squarefree for row in self.classes if row.integer_id == integer_id),
            tuple((row.a, row.b) for row in self.factor_pairs if row.integer_id == integer_id),
            tuple((row.a, row.b) for row in self.coprime_pairs if row.integer_id == integer_id),
            tuple((row.d, row.u, row.v) for row in self.square_factors if row.integer_id == integer_id),
            counting(owner.value).square_terms,
            tuple((row.J, row.c) for row in self.affine_structures if row.integer_id == integer_id),
        )


@dataclass(frozen=True)
class CensusAgreement:
    """PROJECT-05's affine polygon count beside tau(N), for this one integer."""

    value: int
    tau: int
    affine_census: int
    agrees: bool


def _positive_int(value, what):
    if isinstance(value, bool) or not isinstance(value, int):
        raise InputError(f"P06.E1: {what} must be an int, got {type(value).__name__}")
    if value < 1:
        raise InputError(f"P06.E1: {what} must be a positive integer, got {value}")
    return value


def _identifier(value, what):
    if not isinstance(value, str) or value == "":
        raise InputError(f"P06.E1: {what} must be a non-empty string")
    return value


def _role(value):
    if value not in Role._ALL:
        raise InputError(f"P06.E1: role must be one of {', '.join(Role._ALL)}")
    return value


def _rows(items, what):
    if isinstance(items, (str, bytes)) or not isinstance(items, (list, tuple)):
        raise InputError(f"P06.E1: {what} must be a list or tuple, got {type(items).__name__}")
    return items


def _factor(n):
    """Prime powers by trial division. The empty product is N = 1."""
    factors = []
    rest = n
    prime = 2
    while prime * prime <= rest:
        exponent = 0
        while rest % prime == 0:
            rest //= prime
            exponent += 1
        if exponent:
            factors.append((prime, exponent))
        prime = 3 if prime == 2 else prime + 2
    if rest > 1:
        factors.append((rest, 1))
    return tuple(factors)


def _divisors_from_factors(factors):
    values = [1]
    for prime, exponent in factors:
        extended = []
        for value in values:
            power = 1
            for _ in range(exponent + 1):
                extended.append(value * power)
                power *= prime
        values = extended
    return tuple(sorted(values))


def _square_divisors_from_factors(factors):
    values = [1]
    for prime, exponent in factors:
        extended = []
        limit = exponent // 2
        for value in values:
            power = 1
            for _ in range(limit + 1):
                extended.append(value * power)
                power *= prime
        values = extended
    return tuple(sorted(values))


def _square_divisors_by_trial(n):
    found = []
    d = 1
    while d * d <= n:
        if n % (d * d) == 0:
            found.append(d)
        d += 1
    return tuple(found)


def _b_value(n):
    """2^omega(N), from the prime factorization of this one integer."""
    return 1 << len(_factor(_positive_int(n, "value")))


def counting(n):
    """Divisors, class, pairs, square factors, and affine structures of one integer."""
    n = _positive_int(n, "value")
    factors = _factor(n)
    generated = _divisors_from_factors(factors)
    listed = divisors(n)
    if generated != listed:
        raise RuntimeError("trial divisors and the prime factorization disagree")
    tau = count_equal_partitions(n)
    if tau != len(listed):
        raise RuntimeError("PROJECT-01 equal-partition count disagrees with the divisor list")
    omega = len(factors)
    big_b = 1 << omega
    pairs = tuple((d, n // d) for d in listed)
    coprime = tuple((a, b) for a, b in pairs if math.gcd(a, b) == 1)
    if len(coprime) != big_b:
        raise RuntimeError("coprime-pair count disagrees with 2^omega")
    squares = []
    for a, b in pairs:
        d = math.gcd(a, b)
        u, v = a // d, b // d
        if d * d * u * v != n or math.gcd(u, v) != 1:
            raise RuntimeError("square-factor map failed")
        squares.append((d, u, v))
    if len({(d, u) for d, u, v in squares}) != len(squares):
        raise RuntimeError("square-factor key (d, u) is not unique")
    by_exponents = _square_divisors_from_factors(factors)
    by_trial = _square_divisors_by_trial(n)
    if by_exponents != by_trial:
        raise RuntimeError("square divisors from exponents and from trial disagree")
    terms = tuple(SquareTerm(d, n // (d * d), _b_value(n // (d * d))) for d in by_trial)
    if sum(term.B for term in terms) != tau or len(squares) != tau:
        raise RuntimeError("square-factor identity disagrees with tau")
    squarefree = all(exponent == 1 for _, exponent in factors) if factors else True
    if squarefree != (big_b == tau):
        raise RuntimeError("squarefree disagrees with B = tau")
    if n == 1:
        classification = NumberClass.UNIT
    elif tau == 2:
        classification = NumberClass.PRIME
        if factors != ((n, 1),):
            raise RuntimeError("a prime factorization is not one first power")
    else:
        classification = NumberClass.COMPOSITE
    return Counting(
        n,
        listed,
        factors,
        classification,
        tau,
        omega,
        big_b,
        squarefree,
        pairs,
        coprime,
        tuple(squares),
        terms,
        pairs,
    )


def _integer_row(item):
    if isinstance(item, Integer):
        return Integer(_identifier(item.integer_id, "integer_id"), _positive_int(item.value, "value"), _role(item.role))
    if isinstance(item, (list, tuple)) and len(item) == 3 and not isinstance(item[0], (list, tuple)):
        return Integer(_identifier(item[0], "integer_id"), _positive_int(item[1], "value"), _role(item[2]))
    raise InputError("P06.E1: an integer row is (integer_id, value, role)")


def _pair_row(item):
    if isinstance(item, PairRequest):
        return PairRequest(_identifier(item.pair_id, "pair_id"), _identifier(item.m_id, "m_id"), _identifier(item.n_id, "n_id"))
    if isinstance(item, (list, tuple)) and len(item) == 3:
        return PairRequest(_identifier(item[0], "pair_id"), _identifier(item[1], "m_id"), _identifier(item[2], "n_id"))
    raise InputError("P06.E1: a pair is (pair_id, m_id, n_id)")


def arithmetic(integers, pairs=()):
    """OP.ARITHMETIC for every supplied integer, then each pair check."""
    rows = _rows(integers, "integers")
    if not rows:
        raise InputError("P06.E1: at least one positive integer is required")
    parsed = tuple(_integer_row(item) for item in rows)
    seen = set()
    for item in parsed:
        if item.integer_id in seen:
            raise InputError(f"P06.E1: duplicate integer_id {item.integer_id}")
        seen.add(item.integer_id)
    pair_rows = tuple(_pair_row(item) for item in _rows(pairs, "pairs"))
    seen_pairs = set()
    for item in pair_rows:
        if item.pair_id in seen_pairs:
            raise InputError(f"P06.E1: duplicate pair_id {item.pair_id}")
        seen_pairs.add(item.pair_id)
        if item.m_id not in seen:
            raise InputError(f"P06.E1: pair {item.pair_id} names unknown integer_id {item.m_id}")
        if item.n_id not in seen:
            raise InputError(f"P06.E1: pair {item.pair_id} names unknown integer_id {item.n_id}")
    by_id = {item.integer_id: counting(item.value) for item in parsed}
    divisors_out, powers, classes = [], [], []
    factor_out, coprime_out, squares, affine = [], [], [], []
    coprime_lookup = {}
    for item in parsed:
        report = by_id[item.integer_id]
        divisors_out.extend(Divisor(item.integer_id, d) for d in report.divisors)
        powers.extend(PrimePower(item.integer_id, prime, exponent) for prime, exponent in report.prime_powers)
        classes.append(ClassRow(item.integer_id, report.classification, report.tau, report.omega, report.B, report.squarefree))
        factor_out.extend(FactorPair(item.integer_id, a, b) for a, b in report.factor_pairs)
        coprime_out.extend(CoprimePair(item.integer_id, a, b) for a, b in report.coprime_pairs)
        squares.extend(SquareFactor(item.integer_id, d, u, v) for d, u, v in report.square_factors)
        affine.extend(AffineStructure(item.integer_id, j, c) for j, c in report.affine_structures)
        coprime_lookup[item.integer_id] = set(report.coprime_pairs)
    checks = []
    for item in pair_rows:
        left, right = by_id[item.m_id], by_id[item.n_id]
        product = left.value * right.value
        coprime = math.gcd(left.value, right.value) == 1
        matches = [owner for owner in parsed if owner.role == Role.CYCLE_COUNT and owner.value == product]
        if len(matches) == 1:
            product_id = matches[0].integer_id
            listed = (left.value, right.value) in coprime_lookup[product_id]
            if listed != coprime:
                raise RuntimeError("P06.V5: coprime pair listing disagrees with the pair check")
            is_pair = listed
        else:
            product_id = None
            is_pair = None
        checks.append(PairCheck(item.pair_id, item.m_id, item.n_id, coprime, product, product_id, is_pair))
    return Arithmetic(
        parsed,
        tuple(divisors_out),
        tuple(powers),
        tuple(classes),
        tuple(factor_out),
        tuple(coprime_out),
        tuple(squares),
        tuple(affine),
        tuple(checks),
    )


def verify_affine_census(n):
    """P06.V6 for this integer: affine polygon structures and tau(N) are equal counts.

    PROJECT-05 enumerates every composition. Agreement here is exact for this N.
    It is the census case of the argument in PROOFS.md, not a substitute for it.
    """
    from project05_trajectories import ShapeClass, census

    report = counting(n)
    rows = census(report.value)
    affine = next(row.count for row in rows if row.classification is ShapeClass.AFFINE)
    return CensusAgreement(report.value, report.tau, affine, report.tau == affine)
