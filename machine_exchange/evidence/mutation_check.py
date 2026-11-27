"""Negative control: the exhaustive fraction oracle must detect deliberate bugs.

Each mutant replaces parse_rational with a subtly broken version; the oracle
comparison over all strings of length <= 5 must find mismatches for every
mutant, and none for the real parser.

Run from the repository root:  python machine_exchange/evidence/mutation_check.py
"""

import itertools
import sys
from fractions import Fraction
from math import gcd

sys.path.insert(0, ".")
from machine_exchange import codec  # noqa: E402
from machine_exchange.errors import InvalidFraction, NonCanonicalFraction  # noqa: E402
from machine_exchange.tests.test_exchange import oracle_fraction  # noqa: E402


def outcome(parse, s):
    try:
        parse(s)
        return "ok"
    except NonCanonicalFraction:
        return "noncanonical"
    except InvalidFraction:
        return "invalid"


def mismatches(parse):
    n = 0
    for length in range(6):
        for chars in itertools.product("-01246/", repeat=length):
            s = "".join(chars)
            if outcome(parse, s) != oracle_fraction(s):
                n += 1
    return n


def mutant_accepts_unreduced(s):  # forgets the lowest-terms check
    if s == "6/4" or (codec._FRACTION.fullmatch(s) and "/" in s and gcd(*map(int, s.replace("-", "").split("/"))) > 1):
        num, den = s.split("/")
        return Fraction(int(num), int(den))
    return codec.parse_rational(s)


def mutant_accepts_minus_zero(s):  # forgets "-0"
    if s == "-0":
        return Fraction(0)
    return codec.parse_rational(s)


def mutant_allows_leading_zeros(s):  # accepts "01"
    if len(s) >= 2 and s[0] == "0" and s[1:].isdigit():
        return Fraction(int(s))
    return codec.parse_rational(s)


if __name__ == "__main__":
    real = mismatches(codec.parse_rational)
    print(f"real parser: {real} mismatches (expected 0)")
    ok = real == 0
    for name, fn in [("accepts unreduced fractions", mutant_accepts_unreduced),
                     ("accepts -0", mutant_accepts_minus_zero),
                     ("accepts leading zeros", mutant_allows_leading_zeros)]:
        m = mismatches(fn)
        print(f"mutant '{name}': {m} mismatches (expected > 0)")
        ok = ok and m > 0
    # D4 (review 4): the parser-order replay must be detectable by the real-parser oracle.
    import random
    from machine_exchange import locate
    from machine_exchange.tests.test_review4 import oracle_first

    def file_order_first(data):  # the old, wrong rule: first problem in file order
        problems = locate.diagnose_json(data)
        return problems[0] if problems else None

    rng = random.Random(7)
    docs = []
    for i in range(200):
        k = rng.randint(0, 9)
        docs.append(f'{{"a":1,"a":2,"b":{{"x":{k},"x":1}}}}' if i % 2 else
                    f'{{"p":{{"q":1,"q":2}},"r":{k}.5}}')

    def wrong(first_fn):
        n = 0
        for text in docs:
            exp = oracle_first(text)
            got = first_fn(text.encode())
            if exp != (got.kind, got.token):
                n += 1
        return n

    real_d4 = wrong(locate.parser_first)
    mutant_d4 = wrong(file_order_first)
    print(f"D4 parser-order replay: {real_d4} mismatches with the real parser (expected 0)")
    print(f"mutant 'first problem in file order': {mutant_d4} mismatches (expected > 0)")
    ok = ok and real_d4 == 0 and mutant_d4 > 0
    print("MUTATION CHECK:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)
