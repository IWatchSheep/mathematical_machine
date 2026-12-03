"""Per-value rules of README §G.1.2 (types) and §G.4.4.2 (the S.C constraint catalogue).

Used by the generated schemas (S-3) and by SORT step 5 (S-4), so there is one
definition of what a valid value is. These are rules about ONE value; rules that
involve other columns or rows (keys, foreign keys, conditions, relations,
cardinality) belong to SORT steps 7-10, and mathematical invariants to each
executable.
"""

import re
from dataclasses import dataclass
from fractions import Fraction

INTEGER_TYPES = ("NAT", "POS", "INT")
RATIONAL_TYPES = ("RAT", "TIME", "WIDTH", "HEIGHT")
TEXT_TYPES = ("ID", "RUN", "SHA", "VER", "ENUM", "TEXT")

_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", re.ASCII)
_RUN = re.compile(r"[0-9a-f]{32}", re.ASCII)
_SHA = re.compile(r"[0-9a-f]{64}", re.ASCII)
_VER = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", re.ASCII)


@dataclass(frozen=True)
class ValueRule:
    """What one value of a column (or scalar field) must be."""
    column_type: str
    list_item_type: str = None
    enum_values: tuple = ()
    constraints: tuple = ()
    unit: str = "—"


def kind_of(column_type):
    """The tagged-record value field that carries a value of this type."""
    if column_type in INTEGER_TYPES:
        return "int"
    if column_type in RATIONAL_TYPES:
        return "rat"
    if column_type == "BOOL":
        return "bool"
    if column_type in TEXT_TYPES:
        return "text"
    if column_type == "LIST":
        return "list"
    return "key_value"                                 # KEY: a list of KeyPart rows (never the record's own key)


def _bad(code, reason):
    return code, reason


def check_scalar(column_type, enum_values, value):
    """(code, reason) if value is not a valid scalar of column_type, else None."""
    kind = kind_of(column_type)
    if kind == "int":
        if not isinstance(value, int) or isinstance(value, bool):
            return _bad("wrong-type", f"{column_type} needs an integer")
        if column_type == "NAT" and value < 0:
            return _bad("wrong-type", "NAT needs an integer >= 0")
        if column_type == "POS" and value < 1:
            return _bad("wrong-type", "POS needs an integer >= 1")
        return None
    if kind == "rat":
        if not isinstance(value, Fraction):
            return _bad("wrong-type", f"{column_type} needs an exact rational")
        if column_type == "WIDTH" and value <= 0:
            return _bad("wrong-type", "WIDTH needs a rational > 0")
        if column_type == "HEIGHT" and not 0 <= value <= 1:
            return _bad("wrong-type", "HEIGHT needs a rational in [0, 1]")
        return None
    if kind == "bool":
        return None if isinstance(value, bool) else _bad("wrong-type", "BOOL needs true or false")
    if not isinstance(value, str):
        return _bad("wrong-type", f"{column_type} needs a string")
    if column_type == "ID" and not _ID.fullmatch(value):
        return _bad("wrong-type", "an ID is [A-Za-z0-9][A-Za-z0-9_.-]*, at most 64 characters")
    if column_type == "RUN" and not _RUN.fullmatch(value):
        return _bad("wrong-type", "a RUN is 32 lowercase hex characters")
    if column_type == "SHA" and not _SHA.fullmatch(value):
        return _bad("wrong-type", "a SHA is 64 lowercase hex characters")
    if column_type == "VER" and not _VER.fullmatch(value):
        return _bad("wrong-type", "a VER is X.Y.Z")
    if column_type == "ENUM" and value not in enum_values:
        return _bad("bad-enum", f"not one of {list(enum_values)}")
    return None


def check_keypart(part):
    """(code, reason) if part is not a KeyPart (§G.1.4): an ID column and exactly one of int, rat, text."""
    if check_scalar("ID", (), part.get("column")):
        return _bad("wrong-type", "a KeyPart column is an ID")
    present = [k for k in ("int", "rat", "text") if k in part]
    if len(present) != 1:
        return _bad("wrong-type", "a KeyPart has exactly one of int, rat, text")
    kind = present[0]
    value = part[kind]
    ok = {"int": isinstance(value, int) and not isinstance(value, bool), "rat": isinstance(value, Fraction),
          "text": isinstance(value, str)}[kind]
    return None if ok else _bad("wrong-type", f"a KeyPart {kind} has the wrong kind of value")


def check_value(rule, value):
    """(code, reason) if value breaks rule (type, item type, ENUM, S.C constraints), else None."""
    if rule.column_type == "LIST":
        if not isinstance(value, list):
            return _bad("wrong-type", "LIST needs a list")
        for item in value:
            problem = check_scalar(rule.list_item_type, rule.enum_values, item)
            if problem:
                return problem
    elif rule.column_type == "KEY":
        if not isinstance(value, list) or not all(isinstance(p, dict) for p in value):
            return _bad("wrong-type", "KEY needs a list of KeyPart rows")
        for part in value:
            problem = check_keypart(part)
            if problem:
                return problem
    else:
        problem = check_scalar(rule.column_type, rule.enum_values, value)
        if problem:
            return problem
    for con in rule.constraints:
        if con == "S.C.nonneg" and value < 0:
            return _bad("constraint", "S.C.nonneg: the value must be >= 0")
        if con == "S.C.nonzero" and value == 0:
            return _bad("constraint", "S.C.nonzero: the value must not be 0")
        if con == "S.C.unit-interval" and not 0 <= value <= 1:
            return _bad("constraint", "S.C.unit-interval: the value must be in [0, 1]")
        if con == "S.C.nonempty-list" and not value:
            return _bad("constraint", "S.C.nonempty-list: the list must not be empty")
        if con == "S.C.strictly-increasing" and any(a >= b for a, b in zip(value, value[1:])):
            return _bad("constraint", "S.C.strictly-increasing: each item must be greater than the one before")
        if con == "S.C.unique-elements" and len(set(value)) != len(value):
            return _bad("constraint", "S.C.unique-elements: items must not repeat")
    return None
