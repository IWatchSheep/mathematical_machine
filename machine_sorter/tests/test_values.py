"""The per-value rules (README §G.1.2 types, §G.4.4.2 the S.C catalogue), case by case.

Each row: (column type, list item type, ENUM values, constraints, value, expected code or None).
The expected codes are written from the README, independently of values.py.
"""

import unittest
from fractions import Fraction as F

from machine_sorter.values import ValueRule, check_value

CASES = [
    # integers
    ("NAT", None, (), (), 0, None), ("NAT", None, (), (), -1, "wrong-type"), ("NAT", None, (), (), "0", "wrong-type"),
    ("NAT", None, (), (), True, "wrong-type"), ("POS", None, (), (), 1, None), ("POS", None, (), (), 0, "wrong-type"),
    ("INT", None, (), (), -5, None), ("INT", None, (), (), F(1), "wrong-type"), ("INT", None, (), (), "x", "wrong-type"),
    # rationals
    ("RAT", None, (), (), F(-3, 2), None), ("RAT", None, (), (), 1, "wrong-type"), ("RAT", None, (), (), "1/2", "wrong-type"),
    ("TIME", None, (), (), F(0), None), ("WIDTH", None, (), (), F(1, 3), None), ("WIDTH", None, (), (), F(0), "wrong-type"),
    ("WIDTH", None, (), (), F(-1), "wrong-type"), ("HEIGHT", None, (), (), F(0), None), ("HEIGHT", None, (), (), F(1), None),
    ("HEIGHT", None, (), (), F(3, 2), "wrong-type"), ("HEIGHT", None, (), (), F(-1, 2), "wrong-type"),
    # booleans
    ("BOOL", None, (), (), False, None), ("BOOL", None, (), (), 0, "wrong-type"), ("BOOL", None, (), (), "true", "wrong-type"),
    # strings
    ("ID", None, (), (), "row2.G", None), ("ID", None, (), (), "has space", "wrong-type"),
    ("ID", None, (), (), "x" * 65, "wrong-type"), ("ID", None, (), (), 7, "wrong-type"),
    ("RUN", None, (), (), "0" * 32, None), ("RUN", None, (), (), "0" * 31, "wrong-type"),
    ("RUN", None, (), (), "A" * 32, "wrong-type"), ("SHA", None, (), (), "f" * 64, None),
    ("SHA", None, (), (), "F" * 64, "wrong-type"), ("VER", None, (), (), "1.0.0", None),
    ("VER", None, (), (), "1.0", "wrong-type"), ("VER", None, (), (), "01.0.0", "wrong-type"),
    ("TEXT", None, (), (), "", None), ("TEXT", None, (), (), 1, "wrong-type"),
    ("ENUM", None, ("G", "S"), (), "G", None), ("ENUM", None, ("G", "S"), (), "given", "bad-enum"),
    ("ENUM", None, ("G", "S"), (), 1, "wrong-type"),
    # lists and keys
    ("LIST", "NAT", (), (), [], None), ("LIST", "NAT", (), (), [1, 2], None), ("LIST", "NAT", (), (), (1, 2), "wrong-type"),
    ("LIST", "NAT", (), (), [1, -1], "wrong-type"), ("LIST", "ENUM", ("G", "S"), (), ["S", "G"], None),
    ("LIST", "ENUM", ("G", "S"), (), ["X"], "bad-enum"), ("LIST", "TIME", (), (), [F(1), 2], "wrong-type"),
    ("KEY", None, (), (), [{"column": "a", "text": "x"}], None), ("KEY", None, (), (), "a", "wrong-type"),
    ("KEY", None, (), (), ["a"], "wrong-type"),
    # the S.C catalogue
    ("RAT", None, (), ("S.C.nonneg",), F(0), None), ("RAT", None, (), ("S.C.nonneg",), F(-1, 9), "constraint"),
    ("INT", None, (), ("S.C.nonzero",), 3, None), ("INT", None, (), ("S.C.nonzero",), 0, "constraint"),
    ("RAT", None, (), ("S.C.unit-interval",), F(1, 2), None), ("RAT", None, (), ("S.C.unit-interval",), F(2), "constraint"),
    ("RAT", None, (), ("S.C.unit-interval",), F(-1), "constraint"),
    ("LIST", "POS", (), ("S.C.nonempty-list",), [1], None), ("LIST", "POS", (), ("S.C.nonempty-list",), [], "constraint"),
    ("LIST", "NAT", (), ("S.C.strictly-increasing",), [1, 3], None),
    ("LIST", "NAT", (), ("S.C.strictly-increasing",), [2, 2], "constraint"),
    ("LIST", "NAT", (), ("S.C.strictly-increasing",), [3, 1], "constraint"),
    ("LIST", "ID", (), ("S.C.unique-elements",), ["a", "b"], None),
    ("LIST", "ID", (), ("S.C.unique-elements",), ["a", "a"], "constraint"),
]


class ValueRules(unittest.TestCase):
    def test_each_case(self):
        for ctype, item, enum, constraints, value, expected in CASES:
            with self.subTest(type=ctype, item=item, constraints=constraints, value=value):
                found = check_value(ValueRule(ctype, item, enum, constraints), value)
                self.assertEqual(found[0] if found else None, expected)

    def test_each_type_has_a_refused_case(self):
        refused = {c[0] for c in CASES if c[5] == "wrong-type"}
        self.assertEqual(refused, {"NAT", "POS", "INT", "RAT", "WIDTH", "HEIGHT", "BOOL", "ID", "RUN", "SHA", "VER",
                                   "TEXT", "ENUM", "LIST", "KEY"})


if __name__ == "__main__":
    unittest.main()
