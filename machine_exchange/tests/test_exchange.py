"""Tests for INFRA-01 machine_exchange.

Oracles are independent of the code under test: a string-handling fraction
classifier (the code uses regular expressions), hand-written canonical byte
strings, hand-built fraction strings from math.gcd, and hashlib directly.
"""

import hashlib
import itertools
import json
import random
import unittest
from fractions import Fraction
from math import gcd

from machine_exchange import (
    BOOLEAN,
    ERROR_REGISTRY,
    EXIT_INPUT,
    EXIT_INTERNAL,
    FORMAT,
    FORMAT_VERSION,
    INTEGER,
    RATIONAL,
    STRING,
    DuplicateKey,
    ExchangeError,
    Field,
    InvalidFraction,
    ListOf,
    MalformedJSON,
    NonCanonicalDocument,
    NonCanonicalFraction,
    NonCanonicalNumber,
    Obj,
    ObjectSchema,
    ProvenanceError,
    Registry,
    SchemaError,
    SchemaVersionError,
    UnsupportedNumber,
    decode_document,
    dumps_canonical,
    encode_document,
    encode_error,
    error_from_exception,
    exit_code_for,
    format_rational,
    is_sha256_hex,
    loads_strict,
    make_provenance,
    parse_rational,
    sha256_hex,
)

# A test-only schema (not domain mathematics).
TEST_REG = Registry("test.sample", "1.0.0", [
    ObjectSchema("Interval", {"start": RATIONAL, "end": RATIONAL}),
    ObjectSchema("Sample", {
        "count": INTEGER,
        "label": STRING,
        "flag": Field(BOOLEAN, required=False),
        "values": ListOf(RATIONAL),
        "parts": ListOf(Obj("Interval")),
    }),
])

H = "a" * 64  # a well-formed sha256 hex string


def sample(**over):
    base = {"type": "Sample", "count": 3, "label": "x",
            "values": [Fraction(3, 2), 0, Fraction(-5, 4)],
            "parts": [{"type": "Interval", "start": 0, "end": Fraction(1, 2)}]}
    base.update(over)
    return base


# ------------------------------------------------------------ fraction oracle

def oracle_fraction(s):
    """'ok' / 'invalid' / 'noncanonical', by plain string handling."""
    if s.count("/") > 1:
        return "invalid"
    num, slash, den = s.partition("/")
    neg = num.startswith("-")
    digits = num[1:] if neg else num
    if not digits or any(c not in "0123456789" for c in digits):
        return "invalid"
    if slash and (not den or any(c not in "0123456789" for c in den)):
        return "invalid"
    if slash and set(den) == {"0"}:
        return "invalid"  # zero denominator
    if len(digits) > 1 and digits[0] == "0":
        return "invalid"
    if slash and len(den) > 1 and den[0] == "0":
        return "invalid"
    n = int(digits) * (-1 if neg else 1)
    d = int(den) if slash else 1
    if neg and n == 0:
        return "noncanonical"
    if slash and (d == 1 or n == 0 or gcd(abs(n), d) != 1):
        return "noncanonical"
    return "ok"


def oracle_format(p, q):
    g = gcd(abs(p), q)
    n, d = p // g, q // g
    return str(n) if d == 1 else f"{n}/{d}"


class TestRationals(unittest.TestCase):
    def test_exhaustive_short_strings_against_oracle(self):
        alphabet = "-01246/"
        checked = 0
        for length in range(0, 6):
            for chars in itertools.product(alphabet, repeat=length):
                s = "".join(chars)
                expected = oracle_fraction(s)
                checked += 1
                with self.subTest(s=s):
                    if expected == "ok":
                        num, _, den = s.partition("/")
                        self.assertEqual(parse_rational(s), Fraction(int(num), int(den or 1)))
                    elif expected == "noncanonical":
                        self.assertRaises(NonCanonicalFraction, parse_rational, s)
                    else:
                        with self.assertRaises(InvalidFraction) as cm:
                            parse_rational(s)
                        self.assertIs(type(cm.exception), InvalidFraction)
        self.assertEqual(checked, sum(7 ** k for k in range(6)))

    def test_format_and_round_trip(self):
        for p in range(-30, 31):
            for q in range(1, 31):
                with self.subTest(p=p, q=q):
                    s = format_rational(Fraction(p, q))
                    self.assertEqual(s, oracle_format(p, q))
                    self.assertEqual(parse_rational(s), Fraction(p, q))
        self.assertEqual(format_rational(7), "7")
        self.assertEqual(format_rational(-7), "-7")

    def test_named_cases(self):
        good = {"0": Fraction(0), "7": Fraction(7), "-7": Fraction(-7), "3/2": Fraction(3, 2),
                "-5/4": Fraction(-5, 4), "1/1000000007": Fraction(1, 1000000007)}
        for s, v in good.items():
            self.assertEqual(parse_rational(s), v)
        for s in ("6/4", "3/1", "0/5", "-0", "-0/3", "-6/4"):
            self.assertRaises(NonCanonicalFraction, parse_rational, s)
        for s in ("3/0", "0/0", "-1/000"):
            with self.assertRaises(InvalidFraction) as cm:
                parse_rational(s)
            self.assertIn("zero denominator", cm.exception.message)
        for s in ("", " 3", "3 ", "+3", "1.5", "1e3", "3/-2", "03", "3//2", "/2", "3/",
                  "٣", "３", "0x10", "inf", "nan", "1_000"):
            with self.assertRaises(InvalidFraction) as cm:
                parse_rational(s)
            self.assertIs(type(cm.exception), InvalidFraction, s)

    def test_rational_type_errors(self):
        for bad in (3, Fraction(1, 2), None, True, ["1"]):
            self.assertRaises(SchemaError, parse_rational, bad)
        self.assertRaises(UnsupportedNumber, format_rational, 0.5)
        self.assertRaises(SchemaError, format_rational, True)
        self.assertRaises(SchemaError, format_rational, "1/2")

    def test_too_many_digits(self):
        self.assertRaises(InvalidFraction, parse_rational, "1" * 5000)


# ------------------------------------------------------------ strict JSON

class TestStrictJSON(unittest.TestCase):
    def test_accepts_plain_json(self):
        self.assertEqual(loads_strict(b'{"a":[1,"x",true,false,null]}'),
                         {"a": [1, "x", True, False, None]})
        self.assertEqual(loads_strict(b' { "a" : 1 } '), {"a": 1})

    def test_rejects_floats_nan_infinity(self):
        for text in (b"1.0", b"[1e3]", b'{"a":-0.0}', b"[1E-2]", b"[0.5]",
                     b"NaN", b"[Infinity]", b"[-Infinity]"):
            with self.subTest(text=text):
                self.assertRaises(UnsupportedNumber, loads_strict, text)

    def test_rejects_minus_zero_and_huge_integers(self):
        self.assertRaises(NonCanonicalNumber, loads_strict, b"[-0]")
        self.assertEqual(loads_strict(b"[0]"), [0])
        self.assertRaises(MalformedJSON, loads_strict, b"[" + b"9" * 5000 + b"]")

    def test_rejects_duplicate_keys_anywhere(self):
        for text in (b'{"a":1,"a":2}', b'{"x":{"b":1,"b":1}}', b'[{"k":1,"k":1}]'):
            with self.subTest(text=text):
                self.assertRaises(DuplicateKey, loads_strict, text)

    def test_rejects_bad_bytes_and_syntax(self):
        cases = [b"\xef\xbb\xbf{}", b"\xff\xfe", b'{"a":"\xc3"}', b"{", b"{}{}", b"{} x",
                 b"[1,]", b"{'a':1}", b"", b'"\\ud800"', b'{"\\udc00":1}']
        for text in cases:
            with self.subTest(text=text):
                self.assertRaises(MalformedJSON, loads_strict, text)
        self.assertRaises(MalformedJSON, loads_strict, b"[" * 100000 + b"]" * 100000)

    def test_valid_surrogate_pair_is_accepted(self):
        self.assertEqual(loads_strict(b'["\\ud83d\\ude00"]'), ["\U0001F600"])

    def test_requires_bytes(self):
        self.assertRaises(TypeError, loads_strict, "{}")


# ------------------------------------------------------------ canonical form

class TestCanonical(unittest.TestCase):
    def test_hand_written_canonical_bytes(self):
        value = {"b": [1, "é", True], "a": {"z": 0, "y": "q\"\\\n\t\x01"}, "A": False}
        expected = b'{"A":false,"a":{"y":"q\\"\\\\\\n\\t\\u0001","z":0},"b":[1,"\xc3\xa9",true]}'
        self.assertEqual(dumps_canonical(value), expected)

    def test_key_order_and_whitespace_do_not_matter(self):
        a = loads_strict(b'{ "b": 1, "a": [ 2, 3 ] }')
        b = loads_strict(b'{"a":[2,3],"b":1}')
        self.assertEqual(dumps_canonical(a), dumps_canonical(b))

    def test_refuses_unserializable(self):
        for bad in ({"a": 0.5}, {"a": Fraction(1, 2)}, {1: "x"}, {"a": (1, 2)}, {"a": {1, 2}},
                    {"a": "\ud800"}):
            with self.subTest(value=bad):
                self.assertRaises(ExchangeError, dumps_canonical, bad)

    def test_sha256(self):
        self.assertEqual(sha256_hex(b"abc"),
                         "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        self.assertTrue(is_sha256_hex(sha256_hex(b"")))
        for bad in ("A" * 64, "a" * 63, "g" * 64, None, 5):
            self.assertFalse(is_sha256_hex(bad))
        self.assertRaises(TypeError, sha256_hex, "abc")


# ------------------------------------------------------------ schemas

class TestSchema(unittest.TestCase):
    def test_round_trip_python_wire_python(self):
        wire = TEST_REG.to_wire(sample())
        self.assertEqual(wire["values"], ["3/2", "0", "-5/4"])
        self.assertEqual(wire["parts"][0]["end"], "1/2")
        back = TEST_REG.from_wire(wire)
        self.assertEqual(back["values"], [Fraction(3, 2), Fraction(0), Fraction(-5, 4)])
        self.assertIsInstance(back["values"][1], Fraction)

    def test_booleans_are_not_integers_and_vice_versa(self):
        self.assertRaises(SchemaError, TEST_REG.to_wire, sample(count=True))
        self.assertRaises(SchemaError, TEST_REG.from_wire, {**TEST_REG.to_wire(sample()), "count": False})
        self.assertRaises(SchemaError, TEST_REG.to_wire, sample(flag=1))
        self.assertEqual(TEST_REG.to_wire(sample(flag=False))["flag"], False)

    def test_wrong_kinds(self):
        good = TEST_REG.to_wire(sample())
        cases = {
            "count": [Fraction(3), 3.0, "3", None, [3]],
            "label": [1, None, True],
            "values": ["3/2", [1.5], [None], ["6/4"], {"a": 1}],
            "parts": [[{"type": "Sample"}], ["x"], [{"start": "0", "end": "1"}]],
        }
        for field, bads in cases.items():
            for bad in bads:
                with self.subTest(field=field, bad=bad):
                    self.assertRaises(ExchangeError, TEST_REG.from_wire, {**good, field: bad})
        self.assertRaises(UnsupportedNumber, TEST_REG.to_wire, sample(count=3.0))
        self.assertRaises(UnsupportedNumber, TEST_REG.to_wire, sample(values=[0.5]))

    def test_unknown_missing_and_untyped(self):
        good = TEST_REG.to_wire(sample())
        self.assertRaises(SchemaError, TEST_REG.from_wire, {**good, "extra": 1})
        missing = dict(good); del missing["label"]
        self.assertRaises(SchemaError, TEST_REG.from_wire, missing)
        untyped = dict(good); del untyped["type"]
        self.assertRaises(SchemaError, TEST_REG.from_wire, untyped)
        self.assertRaises(SchemaError, TEST_REG.from_wire, {**good, "type": "Nope"})
        self.assertRaises(SchemaError, TEST_REG.from_wire, good, {"Interval"})
        self.assertRaises(SchemaError, TEST_REG.from_wire, [good])
        no_flag = dict(good)
        self.assertNotIn("flag", TEST_REG.from_wire(no_flag))  # optional field may be absent

    def test_location_paths(self):
        bad = TEST_REG.to_wire(sample())
        bad["parts"][0]["end"] = "2/4"
        with self.assertRaises(NonCanonicalFraction) as cm:
            TEST_REG.from_wire(bad, location="$.payload")
        self.assertEqual(cm.exception.location, "$.payload.parts[0].end")

    def test_registry_construction_rules(self):
        self.assertRaises(ValueError, Registry, "x", "1.0", [])
        self.assertRaises(ValueError, Registry, "Bad Name", "1.0.0", [])
        self.assertRaises(ValueError, Registry, "x", "1.0.0", [ObjectSchema("Error", {})])
        self.assertRaises(ValueError, Registry, "x", "1.0.0",
                          [ObjectSchema("A", {}), ObjectSchema("A", {})])
        self.assertRaises(ValueError, ObjectSchema, "lower", {})
        self.assertRaises(ValueError, ObjectSchema, "A", {"type": INTEGER})
        self.assertRaises(ValueError, ObjectSchema, "A", {"Bad": INTEGER})
        fields = {"n": INTEGER}
        ObjectSchema("A", fields)
        self.assertIs(fields["n"], INTEGER)  # caller's dict is not modified

    def test_random_round_trips(self):
        rng = random.Random(20261127)
        for _ in range(300):
            vals = [Fraction(rng.randint(-50, 50), rng.randint(1, 50)) for _ in range(rng.randint(0, 6))]
            parts = [{"type": "Interval", "start": Fraction(rng.randint(-9, 9), rng.randint(1, 9)),
                      "end": rng.randint(-9, 9)} for _ in range(rng.randint(0, 3))]
            obj = sample(count=rng.randint(-10**30, 10**30), label=rng.choice(["", "é", "a\nb", "x"]),
                         values=vals, parts=parts)
            data = encode_document(obj, TEST_REG)
            doc = decode_document(data, TEST_REG, require_canonical=True)
            self.assertEqual(doc.payload["values"], vals)
            self.assertEqual([Fraction(p["end"]) for p in doc.payload["parts"]],
                             [Fraction(p["end"]) for p in parts])
            reordered = json.dumps(json.loads(data), sort_keys=False, indent=2,
                                   ensure_ascii=True).encode()
            self.assertEqual(decode_document(reordered, TEST_REG).fingerprint, doc.fingerprint)


# ------------------------------------------------------------ documents

class TestDocuments(unittest.TestCase):
    def test_hand_written_document_bytes_and_fingerprint(self):
        payload = {"type": "Interval", "start": 0, "end": Fraction(1, 2)}
        prov = make_provenance("project01", "1.1.0", "source", [("input", H)])
        data = encode_document(payload, TEST_REG, prov)
        expected = (
            b'{"format":"machine-exchange","format_version":"1.0.0",'
            b'"payload":{"end":"1/2","start":"0","type":"Interval"},'
            b'"provenance":{"inputs":[{"name":"input","sha256":"' + H.encode() + b'","type":"InputFile"}],'
            b'"producer":{"artifact_version":"source","component":"project01",'
            b'"interface_version":"1.1.0","type":"Producer"},"type":"Provenance"},'
            b'"schema":"test.sample","schema_version":"1.0.0","type":"Document"}'
        )
        self.assertEqual(data, expected)
        doc = decode_document(data, TEST_REG, require_provenance=True, require_canonical=True)
        self.assertEqual(doc.fingerprint, hashlib.sha256(expected).hexdigest())
        self.assertEqual(doc.payload["end"], Fraction(1, 2))
        self.assertEqual(doc.provenance["producer"]["component"], "project01")

    def _doc(self, **over):
        doc = json.loads(encode_document(sample(), TEST_REG))
        doc.update(over)
        return json.dumps(doc).encode()

    def test_envelope_checks(self):
        self.assertRaises(SchemaVersionError, decode_document, self._doc(format="other"), TEST_REG)
        self.assertRaises(SchemaVersionError, decode_document, self._doc(format_version="1.0.1"), TEST_REG)
        self.assertRaises(SchemaVersionError, decode_document, self._doc(schema="test.other"), TEST_REG)
        self.assertRaises(SchemaVersionError, decode_document, self._doc(schema_version="2.0.0"), TEST_REG)
        self.assertRaises(SchemaError, decode_document, self._doc(type="Other"), TEST_REG)
        self.assertRaises(SchemaError, decode_document, self._doc(extra=1), TEST_REG)
        doc = json.loads(self._doc()); del doc["payload"]
        self.assertRaises(SchemaError, decode_document, json.dumps(doc).encode(), TEST_REG)
        self.assertRaises(SchemaError, decode_document, b"[]", TEST_REG)
        self.assertRaises(TypeError, decode_document, self._doc(), "not a registry")
        self.assertEqual(json.loads(self._doc())["format"], FORMAT)

    def test_canonical_requirement(self):
        pretty = self._doc()  # json.dumps default spacing is not canonical
        decode_document(pretty, TEST_REG)
        self.assertRaises(NonCanonicalDocument, decode_document, pretty, TEST_REG, require_canonical=True)

    def test_provenance_rules(self):
        self.assertRaises(ProvenanceError, decode_document, self._doc(), TEST_REG, require_provenance=True)
        bads = [
            ("", "1.0.0", "source", []), ("p", "1.0", "source", []), ("p", "1.0.0", "latest", []),
            ("p", "1.0.0", "1.0.0", [("a", "A" * 64)]), ("p", "1.0.0", "1.0.0", [("a", H), ("a", H)]),
            ("p", "1.0.0", "1.0.0", [("", H)]),
        ]
        for args in bads:
            with self.subTest(args=args):
                self.assertRaises(ProvenanceError, make_provenance, *args)
        self.assertRaises(SchemaError, make_provenance, "p", 1, "source")
        prov = make_provenance("p", "1.0.0", "2.3.4", [("a", H), ("b", "0" * 64)])
        doc = decode_document(encode_document(sample(), TEST_REG, prov), TEST_REG, require_provenance=True)
        self.assertEqual([i["name"] for i in doc.provenance["inputs"]], ["a", "b"])
        tampered = json.loads(encode_document(sample(), TEST_REG, prov))
        tampered["provenance"]["inputs"][0]["sha256"] = "xyz"
        self.assertRaises(ProvenanceError, decode_document, json.dumps(tampered).encode(), TEST_REG)

    def test_error_documents_and_exit_codes(self):
        try:
            parse_rational("6/4", "$.payload.width")
        except ExchangeError as exc:
            err = error_from_exception(exc)
            self.assertEqual(exit_code_for(exc), EXIT_INPUT)
        payload = decode_document(err, ERROR_REGISTRY).payload
        self.assertEqual(payload, {"type": "Error", "category": "InputError", "kind": "rational",
                                   "message": "'6/4' is not in lowest terms", "location": "$.payload.width"})
        unsupported = decode_document(error_from_exception(UnsupportedNumber("float")), ERROR_REGISTRY)
        self.assertEqual(unsupported.payload["category"], "UnsupportedInput")
        internal = decode_document(error_from_exception(KeyError("k")), ERROR_REGISTRY)
        self.assertEqual(internal.payload["category"], "InternalError")
        self.assertEqual(exit_code_for(KeyError("k")), EXIT_INTERNAL)
        self.assertRaises(ValueError, encode_error, "Oops", "m")
        self.assertEqual(FORMAT_VERSION, "1.0.0")


if __name__ == "__main__":
    unittest.main()
