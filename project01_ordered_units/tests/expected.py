"""PROJECT-01 1.1.0 acceptance examples: requests and their independently stated expected results.

Every expected value below was worked out by hand from the definitions (README §G.5.1 D; 05 Def. 1.1,
Bij. 2.1, Bij. 3.1, Def. 3.2), not produced by running the program:

- X-DESC  [6] cut at {2, 4}: blocks 2, 2, 2 starting at 0, 2, 4; equal, block length 2.
- X-DESC-C  the composition (3, 1, 2): n = 6, cuts = partial sums {3, 4}; blocks start at 0, 3, 4; not equal.
          (A describe request has exactly one input form, E8; so these are two requests.)
- X-DESC-UNSORTED  chains written z then a (P01-R1): z = [4] cut at {1, 3}: blocks 1, 2, 1 at 0, 1, 3, not
          equal; a = [4] uncut: one block 4, equal. The result is in key order: a before z.
- X-EQ    [6]: divisors 1, 2, 3, 6, so K_1 = {1..5}, K_2 = {2, 4}, K_3 = {3}, K_6 = {} (chain ids d<d>).
- X-EQ-D  [6] with d = 3: only K_3 = {3}.
- X-REF   [6], a = {2, 4}, b = {2}, c = {3}:
          p (a, b): b ⊆ a, a ⊄ b  -> a refines b, b does not refine a;
          q (a, c): neither inclusion;  r (a, a): both (refinement is reflexive).
- X-JM    [12], x = {4, 8} (blocks of 4), y = {3, 6, 9} (blocks of 3), z = {4}:
          p (x, y): join = {3, 4, 6, 8, 9} (composition 3, 1, 2, 2, 1, 3: not uniform, 06 §8), meet = {};
          q (x, z): join = {4, 8} = x, meet = {4} = z.
- X-CNT   n = 6: 2^5 = 32 partitions, tau(6) = |{1, 2, 3, 6}| = 4. n = 1: 1 and 1. n = 12: 2^11 = 2048,
          tau(12) = |{1, 2, 3, 4, 6, 12}| = 6.

Rows are written in canonical order (by key, as text), which is the order the program must produce.
"""

SCHEMA = ("project01.io", "1.0.0")


def chain(cid, n, cuts):
    return {"type": "Chain", "chain_id": cid, "n": n, "cuts": list(cuts)}


def block(cid, index, start, length):
    return {"type": "Block", "chain_id": cid, "block_index": index, "start": start, "length": length}


def props(cid, count, composition, length=None):
    row = {"type": "ChainProperties", "chain_id": cid, "block_count": count, "is_equal": length is not None,
           "composition": list(composition)}
    if length is not None:
        row["block_length"] = length
    return row


def pair(pid, a, b):
    return {"type": "ChainPair", "pair_id": pid, "a_chain_id": a, "b_chain_id": b}


CASES = {
    "X-DESC": ("describe",
               {"type": "DescribeRequest", "chains": [chain("a", 6, [2, 4])]},
               {"type": "DescribeResult", "chains": [chain("a", 6, [2, 4])],
                "blocks": [block("a", 0, 0, 2), block("a", 1, 2, 2), block("a", 2, 4, 2)],
                "properties": [props("a", 3, [2, 2, 2], 2)]}),
    "X-DESC-C": ("describe",
                 {"type": "DescribeRequest",
                  "compositions": [{"type": "Composition", "chain_id": "b", "parts": [3, 1, 2]}]},
                 {"type": "DescribeResult", "chains": [chain("b", 6, [3, 4])],
                  "blocks": [block("b", 0, 0, 3), block("b", 1, 3, 1), block("b", 2, 4, 2)],
                  "properties": [props("b", 3, [3, 1, 2])]}),
    "X-DESC-UNSORTED": ("describe",
                        {"type": "DescribeRequest", "chains": [chain("z", 4, [1, 3]), chain("a", 4, [])]},
                        {"type": "DescribeResult", "chains": [chain("a", 4, []), chain("z", 4, [1, 3])],
                         "blocks": [block("a", 0, 0, 4), block("z", 0, 0, 1), block("z", 1, 1, 2),
                                    block("z", 2, 3, 1)],
                         "properties": [props("a", 1, [4], 4), props("z", 3, [1, 2, 1])]}),
    "X-EQ": ("equal-partitions",
             {"type": "EqualPartitionsRequest", "n": 6},
             {"type": "EqualPartitionsResult",
              "chains": [chain("d1", 6, [1, 2, 3, 4, 5]), chain("d2", 6, [2, 4]), chain("d3", 6, [3]),
                         chain("d6", 6, [])],
              "blocks": [block("d1", i, i, 1) for i in range(6)]
              + [block("d2", 0, 0, 2), block("d2", 1, 2, 2), block("d2", 2, 4, 2),
                 block("d3", 0, 0, 3), block("d3", 1, 3, 3), block("d6", 0, 0, 6)],
              "properties": [props("d1", 6, [1] * 6, 1), props("d2", 3, [2, 2, 2], 2), props("d3", 2, [3, 3], 3),
                             props("d6", 1, [6], 6)]}),
    "X-EQ-D": ("equal-partitions",
               {"type": "EqualPartitionsRequest", "n": 6, "d": 3},
               {"type": "EqualPartitionsResult", "chains": [chain("d3", 6, [3])],
                "blocks": [block("d3", 0, 0, 3), block("d3", 1, 3, 3)], "properties": [props("d3", 2, [3, 3], 3)]}),
    "X-REF": ("refine",
              {"type": "RefineRequest", "chains": [chain("a", 6, [2, 4]), chain("b", 6, [2]), chain("c", 6, [3])],
               "pairs": [pair("p", "a", "b"), pair("q", "a", "c"), pair("r", "a", "a")]},
              {"type": "RefineResult", "refinements": [
                  {"type": "Refinement", "pair_id": "p", "a_refines_b": True, "b_refines_a": False},
                  {"type": "Refinement", "pair_id": "q", "a_refines_b": False, "b_refines_a": False},
                  {"type": "Refinement", "pair_id": "r", "a_refines_b": True, "b_refines_a": True}]}),
    "X-JM": ("join-meet",
             {"type": "JoinMeetRequest", "chains": [chain("x", 12, [4, 8]), chain("y", 12, [3, 6, 9]),
                                                    chain("z", 12, [4])],
              "pairs": [pair("p", "x", "y"), pair("q", "x", "z")]},
             {"type": "JoinMeetResult",
              "chains": [chain("p.join", 12, [3, 4, 6, 8, 9]), chain("p.meet", 12, []),
                         chain("q.join", 12, [4, 8]), chain("q.meet", 12, [4]),
                         chain("x", 12, [4, 8]), chain("y", 12, [3, 6, 9]), chain("z", 12, [4])],
              "joinmeet": [{"type": "JoinMeet", "pair_id": "p", "join_id": "p.join", "meet_id": "p.meet"},
                           {"type": "JoinMeet", "pair_id": "q", "join_id": "q.join", "meet_id": "q.meet"}]}),
    "X-CNT": ("count", {"type": "CountRequest", "n": 6},
              {"type": "CountResult", "counts": [{"type": "Count", "n": 6, "partitions": 32, "equal_partitions": 4}]}),
    "X-CNT-1": ("count", {"type": "CountRequest", "n": 1},
                {"type": "CountResult", "counts": [{"type": "Count", "n": 1, "partitions": 1, "equal_partitions": 1}]}),
    "X-CNT-12": ("count", {"type": "CountRequest", "n": 12},
                 {"type": "CountResult",
                  "counts": [{"type": "Count", "n": 12, "partitions": 2048, "equal_partitions": 6}]}),
}

# Refused requests (P01.E1 and P01.E2): (command, request payload or raw bytes, exit code,
# error category, error kind, error location, reason). Each was decided from §G.5.1 F by hand.
_W = {"type": "Chain", "chain_id": "a", "n": 6}
REFUSALS = {
    # P01.E1, category E (checked by the program, not expressible in the rule language)
    "E1-cut-out-of-range": ("describe", {"type": "DescribeRequest", "chains": [dict(_W, cuts=[2, 6])]},
                            2, "InputError", "schema", "$.payload.chains[0].cuts", "cut 6 > n - 1"),
    "E1-cut-zero": ("describe", {"type": "DescribeRequest", "chains": [dict(_W, cuts=[0, 2])]},
                    2, "InputError", "schema", "$.payload.chains[0].cuts", "cut 0 < 1"),
    "E1-d-not-divisor": ("equal-partitions", {"type": "EqualPartitionsRequest", "n": 6, "d": 4},
                         2, "InputError", "schema", "$.payload.d", "4 does not divide 6"),
    "E1-pair-different-n": ("refine", {"type": "RefineRequest",
                                       "chains": [dict(_W, cuts=[2]), {"type": "Chain", "chain_id": "b", "n": 7,
                                                                       "cuts": [2]}],
                                       "pairs": [pair("p", "a", "b")]},
                            2, "InputError", "schema", "$.payload.pairs[0]", "n 6 and 7"),
    "E1-describe-empty": ("describe", {"type": "DescribeRequest"},
                          2, "InputError", "schema", "$.payload", "no chains and no compositions"),
    "E1-describe-both": ("describe", {"type": "DescribeRequest", "chains": [dict(_W, cuts=[])],
                                      "compositions": [{"type": "Composition", "chain_id": "b", "parts": [6]}]},
                         2, "InputError", "schema", "$.payload", "E8: exactly one input form"),
    # P01-R1: rows not in key order; the location is the row's ORIGINAL position in the request
    "R1-chain-first": ("describe", {"type": "DescribeRequest", "chains": [
        {"type": "Chain", "chain_id": "z", "n": 3, "cuts": [3]}, {"type": "Chain", "chain_id": "a", "n": 3, "cuts": [1]}]},
        2, "InputError", "schema", "$.payload.chains[0].cuts", "z (written first) has cut 3 > 2"),
    "R1-chain-second": ("describe", {"type": "DescribeRequest", "chains": [
        {"type": "Chain", "chain_id": "z", "n": 3, "cuts": [1]}, {"type": "Chain", "chain_id": "a", "n": 3, "cuts": [3]}]},
        2, "InputError", "schema", "$.payload.chains[1].cuts", "a (written second, sorted first) has cut 3 > 2"),
    "R1-chain-n": ("describe", {"type": "DescribeRequest", "chains": [
        {"type": "Chain", "chain_id": "z", "n": 10001, "cuts": []}, {"type": "Chain", "chain_id": "a", "n": 3, "cuts": []}]},
        2, "UnsupportedInput", "schema", "$.payload.chains[0].n", "z (written first) has n > 10000"),
    "R1-composition": ("describe", {"type": "DescribeRequest", "compositions": [
        {"type": "Composition", "chain_id": "z", "parts": [5000, 5001]},
        {"type": "Composition", "chain_id": "a", "parts": [1]}]},
        2, "UnsupportedInput", "schema", "$.payload.compositions[0].parts", "z (written first) sums to 10001"),
    "R1-pair": ("refine", {"type": "RefineRequest",
                           "chains": [dict(_W, cuts=[]), {"type": "Chain", "chain_id": "b", "n": 7, "cuts": []},
                                      dict(_W, chain_id="c", cuts=[])],
                           "pairs": [pair("q", "a", "b"), pair("p", "a", "c")]},
                2, "InputError", "schema", "$.payload.pairs[0]", "q (written first) pairs n 6 and 7"),
    "R1-generated-id": ("join-meet", {"type": "JoinMeetRequest",
                                      "chains": [dict(_W, cuts=[2]), dict(_W, chain_id="q.join", cuts=[3])],
                                      "pairs": [pair("q", "a", "a"), pair("p", "a", "a")]},
                        2, "InputError", "schema", "$.payload.pairs[0].pair_id", "q (written first): q.join is taken"),
    "E1-generated-id-taken": ("join-meet", {"type": "JoinMeetRequest",
                                            "chains": [dict(_W, cuts=[2]), dict(_W, chain_id="p.join", cuts=[3])],
                                            "pairs": [pair("p", "a", "a")]},
                              2, "InputError", "schema", "$.payload.pairs[0].pair_id", "p.join already used"),
    "E1-wrong-bundle": ("count", {"type": "DescribeRequest", "chains": [dict(_W, cuts=[])]},
                        2, "InputError", "schema", "$.payload.type", "count needs a CountRequest"),
    # P01.E1, checked by the generated schema (INFRA-03 GENERATE) or SORT
    "E1-n-zero": ("count", {"type": "CountRequest", "n": 0}, 2, "InputError", "schema", "$.payload.n", "POS"),
    "E1-n-negative": ("describe", {"type": "DescribeRequest", "chains": [dict(_W, n=-3, cuts=[])]},
                      2, "InputError", "schema", "$.payload.chains[0].n", "POS"),
    "E1-duplicate-cut": ("describe", {"type": "DescribeRequest", "chains": [dict(_W, cuts=[2, 2])]},
                         2, "InputError", "schema", "$.payload.chains[0].cuts", "S.C.strictly-increasing"),
    "E1-unsorted-cuts": ("describe", {"type": "DescribeRequest", "chains": [dict(_W, cuts=[4, 2])]},
                         2, "InputError", "schema", "$.payload.chains[0].cuts", "S.C.strictly-increasing"),
    "E1-empty-composition": ("describe", {"type": "DescribeRequest",
                                          "compositions": [{"type": "Composition", "chain_id": "c", "parts": []}]},
                             2, "InputError", "schema", "$.payload.compositions[0].parts", "S.C.nonempty-list"),
    "E1-zero-part": ("describe", {"type": "DescribeRequest",
                                  "compositions": [{"type": "Composition", "chain_id": "c", "parts": [3, 0]}]},
                     2, "InputError", "schema", "$.payload.compositions[0].parts", "POS items"),
    "E1-duplicate-chain-id": ("describe", {"type": "DescribeRequest", "chains": [dict(_W, cuts=[]),
                                                                                  dict(_W, cuts=[3])]},
                              2, "InputError", "schema", "$.payload", "SORT duplicate key"),
    "E1-missing-chain": ("refine", {"type": "RefineRequest", "chains": [dict(_W, cuts=[])],
                                    "pairs": [pair("p", "a", "zz")]},
                         2, "InputError", "schema", "$.payload", "SORT missing-reference"),
    "E1-empty-pairs": ("refine", {"type": "RefineRequest", "chains": [dict(_W, cuts=[])], "pairs": []},
                       2, "InputError", "schema", "$.payload", "SORT cardinality (min_rows 1)"),
    "E1-bad-id": ("describe", {"type": "DescribeRequest", "chains": [dict(_W, chain_id="-a", cuts=[])]},
                  2, "InputError", "schema", "$.payload.chains[0].chain_id", "ID format"),
    # E7: size limit (engineering decision)
    "E7-n-too-large": ("count", {"type": "CountRequest", "n": 10001},
                       2, "UnsupportedInput", "schema", "$.payload.n", "n > 10000"),
    "E7-composition-too-long": ("describe", {"type": "DescribeRequest", "compositions": [
        {"type": "Composition", "chain_id": "c", "parts": [5000, 5001]}]},
        2, "UnsupportedInput", "schema", "$.payload.compositions[0].parts", "sum 10001 > 10000"),
}

# P01.E2: INFRA-01 refusals of the document itself, as raw bytes (prefix + payload text + suffix).
_HEAD = b'{"type":"Document","format":"machine-exchange","format_version":"1.0.0","schema":"project01.io",' \
        b'"schema_version":"1.0.0","payload":'
RAW_REFUSALS = {
    "E2-float": (b'{"type":"CountRequest","n":6.0}', "UnsupportedInput", "float", "$.payload.n"),
    "E2-bool-for-int": (b'{"type":"CountRequest","n":true}', "InputError", "schema", "$.payload.n"),
    "E2-string-for-int": (b'{"type":"CountRequest","n":"6"}', "InputError", "schema", "$.payload.n"),
    "E2-duplicate-key": (b'{"type":"CountRequest","n":6,"n":7}', "InputError", "duplicate-key", "$.payload.n"),
    "E2-nan": (b'{"type":"CountRequest","n":NaN}', "UnsupportedInput", "nan-or-infinity", "$.payload.n"),
    "E2-unknown-field": (b'{"type":"CountRequest","n":6,"m":1}', "InputError", "schema", "$.payload"),  # INFRA-01 locates an unknown field at its object
    "E2-null": (b'{"type":"CountRequest","n":null}', "InputError", "schema", "$.payload.n"),
    "E2-syntax": (b'{"type":"CountRequest","n":6', "InputError", "syntax", "$"),
}


def raw(payload_text, *, schema_version=b"1.0.0", tail=b"}"):
    return _HEAD.replace(b'"schema_version":"1.0.0"', b'"schema_version":"' + schema_version + b'"') \
        + payload_text + tail
