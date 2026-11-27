# INFRA-01 — Interface: `machine_exchange`

**Interface version:** 1.0.0 · **Format version:** 1.0.0 (`machine-exchange`)
**Status:** accepted (ChatGPT, full approval after round-3 review, 2026-11-27); published with the Author's authorization.
**Role:** supporting infrastructure (README §F.2.6 E-D, E-G.1), not a mathematical project. **It contains no domain mathematics:** components register their own object types. Python standard library only.

## 1. Exact numbers

| Python | Wire (JSON) | Rule |
|---|---|---|
| `int` | JSON integer | `bool` is never an integer. `-0` is refused (`NonCanonicalNumber`). Integers beyond Python's digit limit (4300 digits) are refused |
| `fractions.Fraction` | JSON **string** | canonical rational syntax below |
| `float`, `NaN`, `Infinity` | — | always refused (`UnsupportedNumber`, category `UnsupportedInput`) |

**Accepted rational syntax** (ASCII only): `-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?`

**Canonical** additionally means: lowest terms; a written denominator is greater than 1; zero is written `"0"`; there is no `"-0"`.

| Example | Result |
|---|---|
| `"0"`, `"7"`, `"-7"`, `"3/2"`, `"-5/4"` | accepted |
| `"6/4"`, `"3/1"`, `"0/5"`, `"-0"`, `"-0/3"` | `NonCanonicalFraction` |
| `"3/0"`, `"0/0"` | `InvalidFraction` (zero denominator) |
| `"+3"`, `" 3"`, `"1.5"`, `"3/-2"`, `"03"`, `"1/05"`, `""`, `"٣"` | `InvalidFraction` |
| a JSON number where a rational is expected | `SchemaError` (rationals are always strings) |

`parse_rational(text, location="$") -> Fraction`; `format_rational(int | Fraction) -> str`, which always produces the canonical form.

## 2. Strict JSON reading — `loads_strict(data: bytes)`

Input must be UTF-8 bytes. Refused (`MalformedJSON` unless stated): non-bytes input (`TypeError`); invalid UTF-8; a byte order mark; syntax errors and trailing data; lone surrogates (in keys or values); excessive nesting; duplicate keys anywhere (`DuplicateKey`); floats, `NaN`, `Infinity`, `-Infinity` (`UnsupportedNumber`); `-0` (`NonCanonicalNumber`).

**Every refusal says where it is, when that can be known.** Floats, NaN/Infinity, `-0`, over-long integers and duplicate keys carry the JSON path in `.location`, and `.line`/`.column` (also in `.message`), from the problem locator (§2a). Syntax errors carry line and column. Lone surrogates carry their path.

## 2a. Problem reports (locator and CSV)

The locator **only explains** rejections. It never decides whether input is accepted; that stays with `loads_strict` and `decode_document`. If the locator fails or cannot confirm a position, the original error is kept, with its position unknown.

| Function | Scope |
|---|---|
| `explain_rejection(data, registry=None, *, allowed, require_provenance, require_canonical)` | Runs the real check (`loads_strict`, or `decode_document` when `registry` is given). Accepted input gives `[]`. **A rejected input always gives a non-empty report:** row 1 is the original rejection, of any kind, including schema and rational-value errors and internal failures. It is followed by the other raw-JSON problems in file order. It is designed not to raise for bytes input (designed for ordinary diagnostic failures; no function can promise this under hardware failure, resource exhaustion or operating-system termination) |
| `diagnose_json(data)` | **Raw-JSON problems only**, in file order: invalid UTF-8, BOM, lone surrogates, floats, NaN/Infinity, `-0`, over-long integers, duplicate keys. It stops at the first syntax error, which it reports with "nothing after this point was checked". **It does not claim to find every possible error in an arbitrary file;** schema problems need `explain_rejection` |
| `parser_first(data)` | The occurrence at which Python's `json` parser stops. **Policy (D4):** the parser's order of events is replayed. A number is rejected when it is read; duplicate keys are checked when their object *closes*. So in `{"a":1,"a":2,"b":{"x":1,"x":2}}` the parser stops at `$.b.x`, not at the earlier `$.a`. `loads_strict` reports exactly that occurrence, and it uses the located position only if the kind and the token or key match the parser's error |

**Occurrences (review 5):** the rejection row is matched to **one exact occurrence** (same kind, path and token, and the same line and column when known). Only that occurrence is removed from the additional rows, so separate occurrences, such as a key repeated three times, are all reported. If exactly one occurrence matches, its position fills the rejection row; if several match, the position stays unknown and every row is kept. Lone-surrogate errors name the member path and say whether the key or the value contains it.

**Problem kinds:** `encoding`, `syntax`, `lone-surrogate`, `float`, `nan-or-infinity`, `minus-zero`, `number-too-large`, `duplicate-key`, `rational`, `schema`, `version`, `provenance`, `non-canonical-document`, `internal`. Every `ExchangeError` has a `.kind`.

**Coordinates (D1):** `line` and `column` are 1-based and count **characters of the decoded input including a leading BOM** (the BOM is line 1, column 1). `offset` is the 0-based character offset in that text. For invalid UTF-8, `offset` is the byte offset and line and column are unknown. **Unknown positions are `None`, written `unknown` in CSV, never invented.** A root-level (`$`) error concerns the whole document, so its position is unknown. A schema or value error is placed at the first character of the value its path names.

**Safe text (D3):** text taken from the input is made safe once, when the error or problem is created. Each lone surrogate is written as its escape (U+D800 becomes `\ud800`, one backslash), so error documents and CSV reports can always be written as UTF-8. `error_from_exception` is designed not to raise: if an error cannot be described, it returns a fixed internal-error document (designed for ordinary diagnostic failures; no function can promise this under hardware failure, resource exhaustion or operating-system termination).

**CSV report:** `problems_to_csv(problems)` writes a UTF-8 CSV table with header `role,kind,line,column,path,text,message`. `role` is `rejection` or `additional`. Cells starting with `=`, `+`, `-`, `@`, tab or CR get an apostrophe prefix, which reduces spreadsheet-formula risk in common programs but **is not a guarantee for every spreadsheet application**. The CSV is an explanatory report; **the exact JSON documents remain the authoritative exchange format.**

**For component CLIs (INFRA-02 and PROJECT-01 1.1.0):** when an input is refused with exit code 2, the CLI also writes `<output>.problems.csv` from `explain_rejection`, so schema-level rejections produce a useful row as well.

## 3. Canonical serialization and fingerprints

`dumps_canonical(value) -> bytes`: UTF-8, keys sorted by Unicode code point, separators `,` and `:` with no spaces, non-ASCII characters written directly, no trailing newline. String escaping is exactly that of Python's `json` module: `"`, `\` and control characters below U+0020 are escaped (`\n \r \t \b \f`, otherwise `\u00xx` with lowercase hex); nothing else is escaped. Only `dict` (with `str` keys), `list`, `str`, `int` and `bool` can be serialized.

`sha256_hex(bytes)` gives the lowercase hex digest, and `is_sha256_hex(text)` checks that format. **Documents are written in canonical form, so the SHA-256 of an output file equals its document fingerprint.**

## 4. Schemas — tagged objects

```python
from machine_exchange import Registry, ObjectSchema, Field, ListOf, Obj, INTEGER, RATIONAL, STRING, BOOLEAN
REG = Registry("project02.io", "1.0.0", [
    ObjectSchema("Lattice", {"offset": RATIONAL, "width": RATIONAL}),
    ObjectSchema("Example", {"n": INTEGER, "note": Field(STRING, required=False),
                             "items": ListOf(Obj("Lattice"))}),
])
```

- **Kinds:** `INTEGER`, `RATIONAL`, `STRING`, `BOOLEAN`, `ListOf(kind)`, `Obj(*type_names)` (a nested tagged object; any registered type if no names are given).
- **Every object** has a `"type"` field naming a registered type. Unknown types, unknown fields, missing required fields and wrong kinds raise `SchemaError`. **JSON `null` is never accepted**; an optional field is simply absent.
- **Python form** is the same dict, with rational fields as `Fraction`. Lists decode to `list`; on encoding, a `tuple` is also accepted. `int` is accepted for a rational field on encoding and decodes as `Fraction`.
- **Names:** schema names `[a-z][a-z0-9_.-]*`; type names `[A-Z][A-Za-z0-9]*`; field names `[a-z][a-z0-9_]*`, never `type`. Versions are `X.Y.Z`. The types `Document`, `Provenance`, `Producer`, `InputFile` and `Error` are reserved.
- `Registry.to_wire(value, allowed=None)` / `from_wire(value, allowed=None)` validate and convert; `allowed` restricts the top-level type.

## 5. Documents

```
{"type":"Document","format":"machine-exchange","format_version":"1.0.0",
 "schema":"<registry name>","schema_version":"<X.Y.Z>",
 "payload":{<tagged object>}, "provenance":{...}}      # provenance optional unless required
```

- `encode_document(payload, registry, provenance=None, *, allowed=None) -> bytes` (canonical).
- `decode_document(data, registry, *, allowed=None, require_provenance=False, require_canonical=False) -> Document(schema, schema_version, payload, provenance, fingerprint)`.
- **Versions must match exactly:** `format`, `format_version`, `schema` and `schema_version` (`SchemaVersionError`). Compatibility between versions is not inferred.
- `require_canonical=True` refuses bytes that are not exactly the canonical form (`NonCanonicalDocument`). Exes should use it when reading another exe's output.

**Provenance** — `make_provenance(component, interface_version, artifact_version, inputs=[(name, sha256_hex), ...])`:
- `component` is non-empty;
- `interface_version` is `X.Y.Z`;
- `artifact_version` is `X.Y.Z`, or `"source"` when run from the package rather than a frozen exe;
- input names are non-empty and unique, and each `sha256` is 64 lowercase hex characters.

Violations raise `ProvenanceError`.

## 6. Errors and exit codes

Exception hierarchy (all `ValueError`): `ExchangeError` → `MalformedJSON`, `DuplicateKey`, `UnsupportedNumber`, `NonCanonicalNumber`, `InvalidFraction` → `NonCanonicalFraction`, `SchemaError` → `SchemaVersionError`, `ProvenanceError`, `NonCanonicalDocument`. Each has `.category`, `.message` and `.location` (a JSON path such as `$.payload.parts[0].end`; for parse-time problems the message also gives line and column).

| Category | Meaning |
|---|---|
| `InputError` | malformed input |
| `UnsupportedInput` | floats, NaN, Infinity: possibly inexact values |
| `InternalError` | a failure inside the producing program |

`encode_error(category, message, location, provenance=None, *, kind, line=None, column=None)` and `error_from_exception(exc)` produce an error document (schema `machine-exchange.error` 1.0.0) with fields `category`, `kind`, `message`, `location`, and `line`/`column` when known. A non-`ExchangeError` exception becomes `InternalError` / `internal`. `error_from_exception` is designed not to raise (designed for ordinary diagnostic failures; no function can promise this under hardware failure, resource exhaustion or operating-system termination).

Exit codes (README §F.2.6 E-C): `EXIT_OK = 0`, `EXIT_INTERNAL = 1`, `EXIT_INPUT = 2`. `exit_code_for(exc)` maps an exception to `EXIT_INPUT` or `EXIT_INTERNAL`. **A CLI must treat a failure to encode its own output as internal (exit code 1),** since it is the producer's fault even though `encode_document` raises an `ExchangeError` subclass.

## 7. Commands (from the repository root)

```
python -m unittest discover -s machine_exchange/tests -t . -v      (59 tests)
python -m machine_exchange.demo
python machine_exchange/evidence/mutation_check.py
```
