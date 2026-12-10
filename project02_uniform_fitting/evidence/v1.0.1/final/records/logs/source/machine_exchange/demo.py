"""Standalone demonstration of INFRA-01 machine_exchange.

Run from the repository root:  python -m machine_exchange.demo
"""

from fractions import Fraction

from machine_exchange import (
    RATIONAL,
    ExchangeError,
    ObjectSchema,
    Registry,
    decode_document,
    explain_rejection,
    encode_document,
    error_from_exception,
    make_provenance,
    problems_to_csv,
    sha256_hex,
)

# A demonstration-only schema. Real schemas belong to the components.
DEMO = Registry("demo.interval", "1.0.0", [
    ObjectSchema("Interval", {"start": RATIONAL, "end": RATIONAL}),
])


def main():
    print("INFRA-01 demonstration: exact exchange documents\n")

    payload = {"type": "Interval", "start": Fraction(4), "end": Fraction(13, 2)}
    prov = make_provenance("demo", "1.0.0", "source", [("input", sha256_hex(b"example input"))])
    data = encode_document(payload, DEMO, prov)
    print("canonical document bytes:")
    print(" ", data.decode("utf-8"))
    doc = decode_document(data, DEMO, require_provenance=True, require_canonical=True)
    print(f"\ndecoded payload: start={doc.payload['start']!r}, end={doc.payload['end']!r}")
    print(f"fingerprint = SHA-256 of the file bytes: {doc.fingerprint == sha256_hex(data)}")
    print(f"  {doc.fingerprint}\n")

    print("rejected inputs (each becomes a structured error, never a rounded value):")
    good = data.decode("utf-8")
    cases = {
        "a float": good.replace('"13/2"', "6.5"),
        "a non-canonical fraction": good.replace('"13/2"', '"26/4"'),
        "a zero denominator": good.replace('"13/2"', '"13/0"'),
        "a duplicate key": good.replace('"start":"4"', '"start":"4","start":"4"'),
        "an unknown field": good.replace('"start":"4"', '"start":"4","width":"1"'),
        "a wrong schema version": good.replace('"schema_version":"1.0.0"', '"schema_version":"2.0.0"'),
    }
    for name, text in cases.items():
        try:
            decode_document(text.encode("utf-8"), DEMO)
            print(f"  {name:26} ACCEPTED (unexpected)")
        except ExchangeError as exc:
            print(f"  {name:26} {type(exc).__name__:22} {exc.location}: {exc.message}")
    try:
        decode_document(cases["a float"].encode("utf-8"), DEMO)
    except ExchangeError as exc:
        print("\nerror document for the float case:")
        print(" ", error_from_exception(exc).decode("utf-8"))

    many = (good.replace('"13/2"', "6.5").replace('"start":"4"', '"start":"4","start":-0')
            .replace('"type":"Interval"', '"type":"Interval","w":NaN'))
    print("\nCSV problem report for a file with several problems")
    print("(first row: the parser's own rejection; then the other raw-JSON problems in file order):")
    print(problems_to_csv(explain_rejection(many.encode("utf-8"), DEMO)).decode("utf-8"))

    schema_bad = good.replace('"13/2"', '"26/4"')
    print("CSV problem report for a schema-level rejection (value placed at its position):")
    print(problems_to_csv(explain_rejection(schema_bad.encode("utf-8"), DEMO)).decode("utf-8"))


if __name__ == "__main__":
    main()
