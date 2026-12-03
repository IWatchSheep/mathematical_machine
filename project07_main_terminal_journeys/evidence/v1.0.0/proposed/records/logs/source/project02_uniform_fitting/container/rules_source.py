"""The PROJECT-02 production rule document `project02.io` 1.0.0, transcribed from README §G.5.2 (rule language 1.1.0).

Written as rule rows built in code. The approved architecture reference is transcribed SEPARATELY, as literal
rows, in reference_source.py, so that S.OP.CHECK compares two independent transcriptions (as for PROJECT-01).

Transcription readings (each also listed in COMPLETION_RECORD stage 2; *I guess* where §G.5.2 is not explicit):
- R-1  OFFSET (§G.1.2) is not a rule-language type: `Lattice.offset` is RAT, unit u, constraint S.C.nonneg, and
       the relation offset < width (CONTAINER.md CR-01: "OFFSET as a relation").
- R-2  `Fit.row_id` is "C: from fit-rows": there is no same-row controller column, so it is OPTIONAL (CR-08); the
       CLI writes it exactly for fit-rows. Its FK to Row is optional.
- R-3  P02.V1 (end > start) is the relation Sound.start < Sound.end; Group.span_start < span_end likewise.
- R-4  P02.E2 (strictly increasing points) is the list constraint S.C.strictly-increasing on BoundarySet.points.
- R-5  `Gap.gap` (> 0) is RAT with S.C.nonneg and S.C.nonzero.
- R-6  *I guess* FKs implied but not written in §G.5.2: Group.row_id -> Row; Boundary.set_id -> Fit;
       Fit.lattice_id -> Lattice (optional); Gap.set_id -> Fit; SkeletonBlock.row_id -> GroupSkeleton.
- R-7  *I guess* bundle fields not listed in §G.5.2's command table but needed by its own tables: SkeletonResult
       gains `blocks` (SkeletonBlock: P02.V8 verifies blocks), and FitSetResult gains `boundaries` (Membership
       has an FK to Boundary).
- R-8  In FitSetResult, `lattices`, `memberships`, `gaps` and `boundaries` are required but may be empty
       (min_rows 0): every set may be unconstrained, and an unconstrained set has no lattice or memberships.
- R-9  P01's Chain (§G.5.2 "chains: P01 Chain") is the table `Chain`, architecture id P01.T.Chain, as in P01.
- R-10 `modes` is a required scalar LIST of ENUM(G, S), unit —. Its non-emptiness and the absence of repeats are
       checked by the CLI (a scalar field carries no constraints in rule language 1.1.0).
"""

RULESET, COMPONENT, VERSION = "project02.io", "P02", "1.0.0"
U, NONE = "u", "—"


def _base(type_name, **cols):
    return {"type": type_name, "ruleset_id": RULESET, "version": VERSION, **cols}


def build():
    p = {"type": "RuleDocument", "rulesets": [], "commands": [], "tables": [], "columns": [], "foreign_keys": [],
         "conditions": [], "relations": [], "field_conditions": [], "bundles": [], "sections": [],
         "section_writers": [], "edges": [], "edge_steps": [], "edge_maps": []}
    p["rulesets"].append({"type": "RuleSet", "ruleset_id": RULESET, "version": VERSION, "schema": RULESET,
                          "schema_version": VERSION})

    def table(name, arch, statement, key, columns):
        p["tables"].append(_base("TableRule", table=name, architecture_id=arch, row_statement=statement,
                                 key_columns=list(key), producers=["fixture", COMPONENT], consumers=[COMPONENT]))
        for pos, (col, ctype, unit, *rest) in enumerate(columns):
            opts = rest[0] if rest else {}
            row = _base("ColumnRule", table=name, column=col, rule_id=f"P02.R.{name}.{col}", position=pos,
                        column_type=ctype, unit=unit, presence=opts.get("presence", "required"), is_key=col in key,
                        constraints=list(opts.get("constraints", ())))
            if "item" in opts:
                row["list_item_type"] = opts["item"]
            if "enum" in opts:
                row["enum_values"] = list(opts["enum"])
            p["columns"].append(row)

    def fk(fk_id, tab, cols, target, tcols, presence="required"):
        p["foreign_keys"].append(_base("ForeignKeyRule", fk_id=fk_id, table=tab, columns=list(cols),
                                       target_table=target, target_columns=list(tcols), presence=presence,
                                       scope="same-bundle"))

    def condition(tab, col, when, values):
        p["conditions"].append(_base("ConditionRule", table=tab, column=col, when_column=when,
                                     when_values=list(values)))

    def relation(tab, rid, left, op, right):
        p["relations"].append(_base("RelationRule", table=tab, relation_id=rid, left=left, op=op, right=right))

    def tfield(bundle, field, tab, min_rows=1):
        p["bundles"].append(_base("BundleRule", bundle=bundle, field=field, field_kind="table", table=tab,
                                  presence="required", min_rows=min_rows))

    def command(name, request, result, operations):
        p["commands"].append(_base("Command", command=name, component=COMPONENT, request_bundle=request,
                                   result_bundle=result))
        for bundle, role in ((request, "input"), (result, "output")):
            p["sections"].append(_base("SectionRule", bundle=bundle, owner=COMPONENT, operations=list(operations),
                                       role=role, command=name))
        p["section_writers"].append(_base("SectionWriter", bundle=request, writer_id="fixture", kind="fixture"))
        p["section_writers"].append(_base("SectionWriter", bundle=result, writer_id=f"{COMPONENT}.{name}",
                                          kind="job", component=COMPONENT, command=name))

    # A. Objects
    table("Row", "P02.T.Row", "one row = one temporary row", ["row_id"], [
        ("row_id", "ID", NONE), ("phase", "ENUM", NONE, {"enum": ["A", "B"]})])
    table("Sound", "P02.T.Sound", "one row = one sound of one group of one row",
          ["row_id", "group_index", "sound_index"], [
              ("row_id", "ID", NONE), ("group_index", "NAT", NONE), ("sound_index", "NAT", NONE),
              ("start", "TIME", U), ("end", "TIME", U), ("attribute", "TEXT", NONE, {"presence": "optional"})])
    table("BoundarySet", "P02.T.BoundarySet", "one row = one directly given boundary set (request)", ["set_id"], [
        ("set_id", "ID", NONE), ("mode", "ENUM", NONE, {"enum": ["G", "S", "given"]}),
        ("points", "LIST", U, {"item": "TIME", "constraints": ["S.C.strictly-increasing"]})])
    table("Group", "P02.T.Group", "one row = the span of one group (derived)", ["row_id", "group_index"], [
        ("row_id", "ID", NONE), ("group_index", "NAT", NONE), ("span_start", "TIME", U), ("span_end", "TIME", U)])
    table("Boundary", "P02.T.Boundary", "one row = one point of one boundary set (derived)",
          ["set_id", "boundary_index"], [("set_id", "ID", NONE), ("boundary_index", "NAT", NONE), ("t", "TIME", U)])
    # B. Properties
    table("Fit", "P02.T.Fit", "one row = the fit of one boundary set", ["set_id"], [
        ("set_id", "ID", NONE), ("row_id", "ID", NONE, {"presence": "optional"}),
        ("mode", "ENUM", NONE, {"enum": ["G", "S", "given"]}),
        ("status", "ENUM", NONE, {"enum": ["fitted", "unconstrained"]}),
        ("lattice_id", "ID", NONE, {"presence": "conditional"}), ("reason", "TEXT", NONE, {"presence": "conditional"})])
    table("Lattice", "P02.T.Lattice", "one row = one coarsest uniform lattice", ["lattice_id"], [
        ("lattice_id", "ID", NONE), ("width", "WIDTH", U), ("offset", "RAT", U, {"constraints": ["S.C.nonneg"]})])
    # C. Relationships
    table("Membership", "P02.T.Membership", "one row = the native index of one boundary point",
          ["set_id", "boundary_index"], [("set_id", "ID", NONE), ("boundary_index", "NAT", NONE),
                                         ("native_index", "INT", "nat(L)")])
    table("Gap", "P02.T.Gap", "one row = one gap between consecutive boundary points", ["set_id", "gap_index"], [
        ("set_id", "ID", NONE), ("gap_index", "NAT", NONE),
        ("gap", "RAT", U, {"constraints": ["S.C.nonneg", "S.C.nonzero"]}), ("multiple", "POS", "cols(L)")])
    table("GroupSkeleton", "P02.T.GroupSkeleton", "one row = the group skeleton of one row", ["row_id"], [
        ("row_id", "ID", NONE), ("chain_id", "ID", NONE)])
    table("SkeletonBlock", "P02.T.SkeletonBlock", "one row = one group or gap block of one skeleton",
          ["row_id", "block_index"], [
              ("row_id", "ID", NONE), ("block_index", "NAT", NONE), ("kind", "ENUM", NONE, {"enum": ["group", "gap"]}),
              ("group_index", "NAT", NONE, {"presence": "conditional"}), ("length", "POS", "cols(L)")])
    table("Chain", "P01.T.Chain", "one row = one segmented chain (PROJECT-01)", ["chain_id"], [
        ("chain_id", "ID", NONE), ("n", "POS", "unit(n)"),
        ("cuts", "LIST", "unit(n)", {"item": "NAT", "constraints": ["S.C.strictly-increasing"]})])

    fk("P02.F.Sound.row", "Sound", ["row_id"], "Row", ["row_id"])
    fk("P02.F.Group.row", "Group", ["row_id"], "Row", ["row_id"])                                     # R-6
    fk("P02.F.Boundary.set", "Boundary", ["set_id"], "Fit", ["set_id"])                               # R-6
    fk("P02.F.Fit.row", "Fit", ["row_id"], "Row", ["row_id"], presence="optional")                    # R-2
    fk("P02.F.Fit.lattice", "Fit", ["lattice_id"], "Lattice", ["lattice_id"], presence="optional")    # R-6
    fk("P02.F.Membership.boundary", "Membership", ["set_id", "boundary_index"], "Boundary",
       ["set_id", "boundary_index"])
    fk("P02.F.Gap.set", "Gap", ["set_id"], "Fit", ["set_id"])                                         # R-6
    fk("P02.F.GroupSkeleton.chain", "GroupSkeleton", ["chain_id"], "Chain", ["chain_id"])
    fk("P02.F.SkeletonBlock.skeleton", "SkeletonBlock", ["row_id"], "GroupSkeleton", ["row_id"])      # R-6

    condition("Fit", "lattice_id", "status", ["fitted"])
    condition("Fit", "reason", "status", ["unconstrained"])
    condition("SkeletonBlock", "group_index", "kind", ["group"])

    relation("Sound", "P02.RL.Sound.order", "start", "lt", "end")                                     # R-3
    relation("Group", "P02.RL.Group.order", "span_start", "lt", "span_end")
    relation("Lattice", "P02.RL.Lattice.offset", "offset", "lt", "width")                             # R-1

    # bundles
    tfield("FitRowsRequest", "rows", "Row")
    tfield("FitRowsRequest", "sounds", "Sound")
    p["bundles"].append(_base("BundleRule", bundle="FitRowsRequest", field="modes", field_kind="scalar",
                              scalar_type="LIST", scalar_list_item_type="ENUM", scalar_enum_values=["G", "S"],
                              scalar_unit=NONE, presence="required"))                                 # R-10
    for field, tab in (("rows", "Row"), ("sounds", "Sound"), ("groups", "Group"), ("boundaries", "Boundary"),
                       ("fits", "Fit"), ("lattices", "Lattice"), ("memberships", "Membership"), ("gaps", "Gap")):
        tfield("FitRowsResult", field, tab)
    tfield("FitSetRequest", "sets", "BoundarySet")
    tfield("FitSetResult", "fits", "Fit")
    for field, tab in (("boundaries", "Boundary"), ("lattices", "Lattice"), ("memberships", "Membership"),
                       ("gaps", "Gap")):
        tfield("FitSetResult", field, tab, min_rows=0)                                                 # R-7, R-8
    tfield("SkeletonRequest", "rows", "Row")
    tfield("SkeletonRequest", "sounds", "Sound")
    tfield("SkeletonResult", "skeletons", "GroupSkeleton")
    tfield("SkeletonResult", "chains", "Chain")
    tfield("SkeletonResult", "blocks", "SkeletonBlock")                                                # R-7

    command("fit-rows", "FitRowsRequest", "FitRowsResult", ["P02.OP.BOUNDARIES", "P02.OP.FIT"])
    command("fit-set", "FitSetRequest", "FitSetResult", ["P02.OP.FIT"])
    command("skeleton", "SkeletonRequest", "SkeletonResult", ["P02.OP.BOUNDARIES", "P02.OP.FIT", "P02.OP.SKELETON"])
    return p
