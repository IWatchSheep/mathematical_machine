"""One permanent sorter, many plug-in containers (the Author's proposal; ChatGPT's acceptance demonstration).

The same unchanged sorter code (its fingerprint is taken before and after) is used with every
container in container_fixtures.CONTAINERS. For each container:
- it is approved (trusted digest + S.OP.CHECK against its reference) and its schemas generated;
- a valid payload of each listed rule set survives TAG -> SORT exactly (S.V2);
- a broken payload is rejected with exactly the expected checks, and nothing is produced;
- random valid payloads of every bundle are accepted by its generated schema (S.V8).
Invalid containers must be refused (NotApproved); a valid container offered under the wrong
digest must be refused too.
"""

import random
import unittest

from machine_exchange import sha256_hex
from machine_sorter import encode_reference, encode_rules
from machine_sorter.sorter import NotApproved, approve_rules, sort
from machine_sorter.tagger import normalize, tag_bytes
from machine_sorter.tests import container_fixtures as cf
from machine_sorter.tests import sort_fixtures as sf
from machine_sorter.tests.test_container_boundary import sorter_fingerprint
from machine_sorter.tests.test_generator import random_payload
from machine_sorter.tests.test_tagger import writer_for

BEFORE = None


def setUpModule():
    global BEFORE
    BEFORE = sorter_fingerprint()


class OneSorterManyContainers(unittest.TestCase):
    def test_every_container_on_the_same_sorter(self):
        rnd = random.Random(20261128)
        for name, approved_project, build, cases in cf.CONTAINERS:
            with self.subTest(name):
                approved = sf.approve(*build())
                for ruleset, valid, broken, expected in cases:
                    schema = approved.schemas[ruleset]
                    writer = writer_for(approved, schema, valid["type"])
                    result = sort(approved, tag_bytes(approved, ruleset, valid), writer)
                    self.assertTrue(result.accepted, [(r.check, r.reason) for r in result.rejections])
                    self.assertEqual(result.payload, normalize(schema, valid))
                    bad = sort(approved, tag_bytes(approved, ruleset, broken), writer)
                    self.assertEqual(bad.checks(), expected, [(r.check, r.reason) for r in bad.rejections])
                    self.assertIsNone(bad.payload)
                for ruleset, schema in approved.schemas.items():
                    for bundle in schema.bundles:
                        p = random_payload(schema, bundle, rnd)
                        self.assertEqual(schema.decode(schema.encode(p)).payload, p)
        self.assertEqual(sorter_fingerprint(), BEFORE)

    def test_containers_are_substantially_different(self):
        shapes = set()
        for name, _, build, _ in cf.CONTAINERS:
            rules, _ = build()
            shapes.add(tuple(sorted((t["ruleset_id"], t["table"], tuple(t["key_columns"])) for t in rules["tables"])))
        self.assertEqual(len(shapes), len({b for _, _, b, _ in cf.CONTAINERS}))

    def test_invalid_containers_are_refused(self):
        for name, rules, ref in cf.invalid_containers():
            with self.subTest(name):
                with self.assertRaises(NotApproved):
                    sf.approve(rules, ref)
        self.assertEqual(sorter_fingerprint(), BEFORE)

    def test_a_valid_container_under_the_wrong_digest_is_refused(self):
        rules, ref = cf.library()
        rb, fb = encode_rules(rules), encode_reference(ref)
        other_rb = encode_rules(cf.measure()[0])
        with self.assertRaises(NotApproved):
            approve_rules(rb, fb, trusted_digest=sha256_hex(other_rb), trusted_reference_digest=sha256_hex(fb))


def tearDownModule():
    assert sorter_fingerprint() == BEFORE, "the sorter's code changed while containers were being used"


if __name__ == "__main__":
    unittest.main()
