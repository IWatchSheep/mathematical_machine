"""PROJECT-02 stage 2: requests and independently stated expected results for the CLI.

Every expected value is taken from README tables, not from the program:
- X-FIT-M: §G.7.2 A (fixture M, modes G and S): boundaries, width, offset, native indices, multiples; gaps are
  multiple x width (arithmetic here). Groups: §F.5.1 (each the span of its two sounds).
- X-SKEL-M: M-A4: row2 (1, 1) on [2], row3 (1, 1, 1, 1) on [4], all group blocks.
- X-SKEL-GAP: §G.5.2 C: groups [0, 2] and [4, 6], width 2 -> (1, 1, 1) on [3]: group, gap, group.
- X-SKEL-AR18: AR-18: [0, 2], [3, 5] -> width 1, (2, 1, 2).
- X-SET: N-2 (empty and singleton: unconstrained, "fewer than 2 boundary points"); 06 §3 {1/2, 7/2, 13/2} ->
  width 3, offset 1/2, natives 0, 1, 2, multiples 1, 1; {-5/2, -1, 1/2} -> width 3/2, offset 1/2
  (-5/2 mod 3/2), natives -2, -1, 0 (negative coordinates).
Rows are in canonical key order (text order of keys), the order the program must produce.
"""

from fractions import Fraction as F

ROWS_M = [{"type": "Row", "row_id": "row2", "phase": "A"}, {"type": "Row", "row_id": "row3", "phase": "B"}]
_SOUNDS = [("row2", 0, 0, 0, F(3, 2)), ("row2", 0, 1, F(3, 2), 2), ("row2", 1, 0, 2, F(7, 2)),
           ("row2", 1, 1, F(7, 2), 4), ("row3", 0, 0, 4, 5), ("row3", 0, 1, 5, F(11, 2)),
           ("row3", 1, 0, F(11, 2), F(13, 2)), ("row3", 1, 1, F(13, 2), 7), ("row3", 2, 0, 7, 8),
           ("row3", 2, 1, 8, F(17, 2)), ("row3", 3, 0, F(17, 2), F(19, 2)), ("row3", 3, 1, F(19, 2), 10)]


def sound(r, g, i, a, b, **extra):
    return {"type": "Sound", "row_id": r, "group_index": g, "sound_index": i, "start": F(a), "end": F(b), **extra}


SOUNDS_M = [sound(*s) for s in _SOUNDS]
GROUPS_M = [("row2", 0, 0, 2), ("row2", 1, 2, 4), ("row3", 0, 4, F(11, 2)), ("row3", 1, F(11, 2), 7),
            ("row3", 2, 7, F(17, 2)), ("row3", 3, F(17, 2), 10)]

# §G.7.2 A: set_id: (B, width, offset, native, multiples)
TABLE_A = {
    "row2.G": ((0, 2, 4), F(2), F(0), (0, 1, 2), (1, 1)),
    "row2.S": ((0, F(3, 2), 2, F(7, 2), 4), F(1, 2), F(0), (0, 3, 4, 7, 8), (3, 1, 3, 1)),
    "row3.G": ((4, F(11, 2), 7, F(17, 2), 10), F(3, 2), F(1), (2, 3, 4, 5, 6), (1, 1, 1, 1)),
    "row3.S": ((4, 5, F(11, 2), F(13, 2), 7, 8, F(17, 2), F(19, 2), 10), F(1, 2), F(0),
               (8, 10, 11, 13, 14, 16, 17, 19, 20), (2, 1, 2, 1, 2, 1, 2, 1)),
}


def set_rows(set_id, mode, points, width=None, offset=None, native=(), multiples=(), row_id=None):
    """The result rows of one boundary set from stated values (gap = multiple x width)."""
    fit = {"type": "Fit", "set_id": set_id, "mode": mode}
    if row_id:
        fit["row_id"] = row_id
    out = {"boundaries": [{"type": "Boundary", "set_id": set_id, "boundary_index": i, "t": F(p)}
                          for i, p in enumerate(points)], "lattices": [], "memberships": [], "gaps": []}
    if width is None:
        fit.update(status="unconstrained", reason="fewer than 2 boundary points")
    else:
        fit.update(status="fitted", lattice_id=set_id)
        out["lattices"] = [{"type": "Lattice", "lattice_id": set_id, "width": width, "offset": offset}]
        out["memberships"] = [{"type": "Membership", "set_id": set_id, "boundary_index": i, "native_index": k}
                              for i, k in enumerate(native)]
        out["gaps"] = [{"type": "Gap", "set_id": set_id, "gap_index": i, "gap": m * width, "multiple": m}
                       for i, m in enumerate(multiples)]
    out["fits"] = [fit]
    return out


def merged(*parts, **base):
    out = dict(base)
    for part in parts:
        for k, rows in part.items():
            out.setdefault(k, []).extend(rows)
    return out


def fit_m(modes=("G", "S")):
    parts = [set_rows(sid, sid[-1], b, w, o, n, m, row_id=sid[:4]) for sid, (b, w, o, n, m) in sorted(TABLE_A.items())
             if sid[-1] in modes]
    return merged(*parts, type="FitRowsResult", rows=list(ROWS_M), sounds=list(SOUNDS_M),
                  groups=[{"type": "Group", "row_id": r, "group_index": g, "span_start": F(a), "span_end": F(b)}
                          for r, g, a, b in GROUPS_M])


def _skeleton(row_id, n, cuts, blocks):
    return {"skeletons": [{"type": "GroupSkeleton", "row_id": row_id, "chain_id": f"{row_id}.skeleton"}],
            "chains": [{"type": "Chain", "chain_id": f"{row_id}.skeleton", "n": n, "cuts": list(cuts)}],
            "blocks": [dict({"type": "SkeletonBlock", "row_id": row_id, "block_index": i, "kind": k, "length": ln},
                            **({"group_index": g} if k == "group" else {})) for i, (k, g, ln) in enumerate(blocks)]}


CASES = {
    "X-FIT-M": ("fit-rows", {"type": "FitRowsRequest", "rows": ROWS_M, "sounds": SOUNDS_M, "modes": ["G", "S"]},
                fit_m()),
    "X-FIT-M-G": ("fit-rows", {"type": "FitRowsRequest", "rows": ROWS_M, "sounds": SOUNDS_M, "modes": ["G"]},
                  fit_m(("G",))),
    "X-SKEL-M": ("skeleton", {"type": "SkeletonRequest", "rows": ROWS_M, "sounds": SOUNDS_M},
                 merged(_skeleton("row2", 2, [1], [("group", 0, 1), ("group", 1, 1)]),
                        _skeleton("row3", 4, [1, 2, 3], [("group", g, 1) for g in range(4)]), type="SkeletonResult")),
    "X-SKEL-GAP": ("skeleton", {"type": "SkeletonRequest", "rows": [{"type": "Row", "row_id": "r", "phase": "A"}],
                                "sounds": [sound("r", 0, 0, 0, 2), sound("r", 1, 0, 4, 6)]},
                   merged(_skeleton("r", 3, [1, 2], [("group", 0, 1), ("gap", None, 1), ("group", 1, 1)]),
                          type="SkeletonResult")),
    "X-SKEL-AR18": ("skeleton", {"type": "SkeletonRequest", "rows": [{"type": "Row", "row_id": "r", "phase": "B"}],
                                 "sounds": [sound("r", 0, 0, 0, 2), sound("r", 1, 0, 3, 5)]},
                    merged(_skeleton("r", 5, [2, 3], [("group", 0, 2), ("gap", None, 1), ("group", 1, 2)]),
                           type="SkeletonResult")),
    "X-SET": ("fit-set", {"type": "FitSetRequest", "sets": [
        {"type": "BoundarySet", "set_id": "empty", "mode": "given", "points": []},
        {"type": "BoundarySet", "set_id": "single", "mode": "G", "points": [F(7, 3)]},
        {"type": "BoundarySet", "set_id": "origins", "mode": "given", "points": [F(1, 2), F(7, 2), F(13, 2)]},
        {"type": "BoundarySet", "set_id": "negative", "mode": "S", "points": [F(-5, 2), F(-1), F(1, 2)]}]},
        merged(set_rows("empty", "given", ()),
               set_rows("negative", "S", (F(-5, 2), -1, F(1, 2)), F(3, 2), F(1, 2), (-2, -1, 0), (1, 1)),
               set_rows("origins", "given", (F(1, 2), F(7, 2), F(13, 2)), F(3), F(1, 2), (0, 1, 2), (1, 1)),
               set_rows("single", "G", (F(7, 3),)), type="FitSetResult")),
}

# X-FIT-ORDER (mutation run 1): row ids "a" and "a-b". Rows sort a < a-b, but their set ids sort
# a-b.G < a.G ("-" is before "." in text order), so the result must be re-ordered by key.
# a: one sound [0, 1] -> B {0, 1}, width 1, offset 0, natives 0, 1, multiple 1.
# a-b: one sound [0, 2] -> B {0, 2}, width 2, offset 0, natives 0, 1, multiple 1.
CASES["X-FIT-ORDER"] = (
    "fit-rows",
    {"type": "FitRowsRequest", "rows": [{"type": "Row", "row_id": "a-b", "phase": "B"},
                                        {"type": "Row", "row_id": "a", "phase": "A"}],
     "sounds": [sound("a-b", 0, 0, 0, 2), sound("a", 0, 0, 0, 1)], "modes": ["G"]},
    merged(set_rows("a-b.G", "G", (0, 2), F(2), F(0), (0, 1), (1,), row_id="a-b"),
           set_rows("a.G", "G", (0, 1), F(1), F(0), (0, 1), (1,), row_id="a"),
           type="FitRowsResult",
           rows=[{"type": "Row", "row_id": "a", "phase": "A"}, {"type": "Row", "row_id": "a-b", "phase": "B"}],
           sounds=[sound("a", 0, 0, 0, 1), sound("a-b", 0, 0, 0, 2)],
           groups=[{"type": "Group", "row_id": "a", "group_index": 0, "span_start": F(0), "span_end": F(1)},
                   {"type": "Group", "row_id": "a-b", "group_index": 0, "span_start": F(0), "span_end": F(2)}]))

# A row of fixture M with an attribute on one sound: copied unchanged into the result (I-04, I-18).
ATTRIBUTE_SOUNDS = [dict(s, attribute="bell") if (s["row_id"], s["group_index"], s["sound_index"]) == ("row3", 2, 1)
                    else s for s in SOUNDS_M]


def _w(r="r", phase="A"):
    return {"type": "Row", "row_id": r, "phase": phase}


# Refusals: (command, request payload, exit, category, kind, location, why). Locations are the ORIGINAL
# positions of the offending rows as written in each request.
REFUSALS = {
    # P02.E1, checked by the program (category E)
    "E1-row-without-sounds": ("fit-rows", {"type": "FitRowsRequest", "rows": [_w("z"), _w("a", "B")],
                                           "sounds": [sound("a", 0, 0, 0, 1)], "modes": ["G"]},
                              2, "InputError", "schema", "$.payload.rows[0]", "row z (written first) has no sounds"),
    "E1-group-index-gap": ("fit-rows", {"type": "FitRowsRequest", "rows": [_w()],
                                        "sounds": [sound("r", 2, 0, 4, 6), sound("r", 0, 0, 0, 2)], "modes": ["G"]},
                           2, "InputError", "schema", "$.payload.sounds[0].group_index", "group indices 0, 2 miss 1"),
    "E1-group-index-gap-two": ("fit-rows", {"type": "FitRowsRequest", "rows": [_w()],
                                            "sounds": [sound("r", 3, 0, 6, 8), sound("r", 0, 0, 0, 2),
                                                       sound("r", 2, 0, 4, 6)], "modes": ["G"]},
                               2, "InputError", "schema", "$.payload.sounds[0].group_index",
                               "indices 0, 2, 3 miss 1: two sounds skip it; the first as written is [0] (mutation run 1)"),
    "E1-sound-index-gap": ("skeleton", {"type": "SkeletonRequest", "rows": [_w()],
                                        "sounds": [sound("r", 0, 0, 0, 1), sound("r", 0, 3, 1, 2)]},
                           2, "InputError", "schema", "$.payload.sounds[1].sound_index", "sound indices 0, 3 miss 1"),
    "E1-overlapping-groups": ("fit-rows", {"type": "FitRowsRequest", "rows": [_w("z"), _w("a", "B")],
                                           "sounds": [sound("a", 0, 0, 0, 1), sound("z", 0, 0, 0, 2),
                                                      sound("z", 1, 0, 1, 3)], "modes": ["S"]},
                              2, "InputError", "schema", "$.payload.rows[0]", "row z's groups [0,2], [1,3] overlap"),
    "E1-phase-not-unique": ("skeleton", {"type": "SkeletonRequest", "rows": [_w("z", "A"), _w("a", "A")],
                                         "sounds": [sound("a", 0, 0, 0, 1), sound("z", 0, 0, 0, 1)]},
                            2, "InputError", "schema", "$.payload.rows[1].phase",
                            "phase A twice; row a written second"),
    "E1-modes-empty": ("fit-rows", {"type": "FitRowsRequest", "rows": [_w()], "sounds": [sound("r", 0, 0, 0, 1)],
                                    "modes": []}, 2, "InputError", "schema", "$.payload.modes", "no mode"),
    "E1-modes-repeated": ("fit-rows", {"type": "FitRowsRequest", "rows": [_w()], "sounds": [sound("r", 0, 0, 0, 1)],
                                       "modes": ["G", "G"]}, 2, "InputError", "schema", "$.payload.modes", "G twice"),
    "E1-id-too-long": ("fit-rows", {"type": "FitRowsRequest", "rows": [_w("r" * 63)],
                                    "sounds": [sound("r" * 63, 0, 0, 0, 1)], "modes": ["G"]},
                       2, "InputError", "schema", "$.payload.rows[0].row_id", "r...r.G has 65 characters"),
    "E1-wrong-bundle": ("fit-set", {"type": "SkeletonRequest", "rows": [_w()], "sounds": [sound("r", 0, 0, 0, 1)]},
                        2, "InputError", "schema", "$.payload.type", "fit-set needs a FitSetRequest"),
    # P02.E1 through SORT (located at the original row)
    "E1-end-not-after-start": ("fit-rows", {"type": "FitRowsRequest", "rows": [_w()],
                                            "sounds": [sound("r", 1, 0, 3, 4), sound("r", 0, 0, 2, 2)],
                                            "modes": ["G"]},
                               2, "InputError", "schema", "$.payload.sounds[1].end", "relation start < end"),
    "E1-repeated-sound-key": ("fit-rows", {"type": "FitRowsRequest", "rows": [_w()],
                                           "sounds": [sound("r", 0, 0, 0, 1), sound("r", 0, 0, 1, 2)],
                                           "modes": ["G"]},
                              2, "InputError", "schema", "$.payload.sounds[0].start",
                              "duplicate key (r, 0, 0): the FIRST row with that key, at the conflicting cell"),
    "E1-sound-of-unknown-row": ("skeleton", {"type": "SkeletonRequest", "rows": [_w()],
                                             "sounds": [sound("r", 0, 0, 0, 1), sound("x", 0, 0, 0, 1)]},
                                2, "InputError", "schema", "$.payload.sounds[1].row_id",
                                "missing-reference to Row x"),
    "E1-no-rows": ("fit-rows", {"type": "FitRowsRequest", "rows": [], "sounds": [], "modes": ["G"]},
                   2, "InputError", "schema", "$.payload", "cardinality: min_rows 1"),
    # P02.E2 (schema-level list constraint) and the explicit wire mode
    "E2-points-descending": ("fit-set", {"type": "FitSetRequest", "sets": [
        {"type": "BoundarySet", "set_id": "a", "mode": "given", "points": [0, 1]},
        {"type": "BoundarySet", "set_id": "b", "mode": "given", "points": [2, 1]}]},
        2, "InputError", "schema", "$.payload.sets[1].points", "S.C.strictly-increasing"),
    "E2-points-repeated": ("fit-set", {"type": "FitSetRequest", "sets": [
        {"type": "BoundarySet", "set_id": "a", "mode": "given", "points": [0, 1, 1]}]},
        2, "InputError", "schema", "$.payload.sets[0].points", "S.C.strictly-increasing"),
    "E2-mode-bad-value": ("fit-set", {"type": "FitSetRequest", "sets": [
        {"type": "BoundarySet", "set_id": "a", "mode": "H", "points": [0, 1]}]},
        2, "InputError", "schema", "$.payload.sets[0].mode", "ENUM(G, S, given)"),
}

# Raw refusals of the document (P02.E3, a missing wire mode, unknown fields): payload text, category, kind, location
RAW_REFUSALS = {
    "E3-float": (b'{"type":"FitSetRequest","sets":[{"type":"BoundarySet","set_id":"a","mode":"given","points":[0.5]}]}',
                 "UnsupportedInput", "float", "$.payload.sets[0].points[0]"),
    "E3-float-in-sound": (b'{"type":"FitRowsRequest","modes":["G"],"rows":[{"type":"Row","row_id":"r","phase":"A"}],'
                          b'"sounds":[{"type":"Sound","row_id":"r","group_index":0,"sound_index":0,"start":"0",'
                          b'"end":1.5}]}', "UnsupportedInput", "float", "$.payload.sounds[0].end"),
    "mode-missing": (b'{"type":"FitSetRequest","sets":[{"type":"BoundarySet","set_id":"a","points":["0","1"]}]}',
                     "InputError", "schema", "$.payload.sets[0]"),
    "modes-missing": (b'{"type":"FitRowsRequest","rows":[{"type":"Row","row_id":"r","phase":"A"}],'
                      b'"sounds":[{"type":"Sound","row_id":"r","group_index":0,"sound_index":0,"start":"0","end":"1"}]}',
                      "InputError", "schema", "$.payload"),
    "rational-as-number": (b'{"type":"FitSetRequest","sets":[{"type":"BoundarySet","set_id":"a","mode":"given",'
                           b'"points":[0,1]}]}', "InputError", "schema", "$.payload.sets[0].points[0]"),
}

_HEAD = (b'{"type":"Document","format":"machine-exchange","format_version":"1.0.0","schema":"project02.io",'
         b'"schema_version":"1.0.0","payload":')


def raw(payload_text):
    return _HEAD + payload_text + b"}"
