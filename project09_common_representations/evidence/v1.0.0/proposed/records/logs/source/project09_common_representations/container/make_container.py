"""Write (or verify) the PROJECT-09 production container from its two transcriptions.

    python -m project09_common_representations.container.make_container

A file that exists is never overwritten. S.OP.CHECK must pass. The printed SHA-256 values are the
trusted digests in cli.py.
"""

import pathlib
import sys

from machine_exchange import sha256_hex
from machine_sorter import check_rules, encode_reference, encode_rules, read_reference, read_rules

from . import reference_source, rules_source

HERE = pathlib.Path(__file__).resolve().parent
RULES_FILE, REFERENCE_FILE = "project09_rules.json", "project09_reference.json"


def documents():
    return encode_rules(rules_source.build()), encode_reference(reference_source.build())


def main():
    rules, reference = documents()
    report = check_rules(read_rules(rules, require_canonical=True).payload,
                         read_reference(reference, require_canonical=True).payload)
    if not report.passed:
        sys.exit(f"S.OP.CHECK fails: {[(f.check, f.code) for f in report.findings]}")
    for name, data in ((RULES_FILE, rules), (REFERENCE_FILE, reference)):
        path = HERE / name
        if path.exists():
            if path.read_bytes() != data:
                sys.exit(f"{name} exists with different bytes; it is never overwritten")
            print(f"{name}: unchanged")
        else:
            with open(path, "xb") as fh:
                fh.write(data)
            print(f"{name}: written")
        print(f"  SHA-256 {sha256_hex(data)} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
