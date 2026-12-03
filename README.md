# Mathematical Machine

**Status: approved active specification (agreed by the Author, ChatGPT and Claude, 2026-11-27).** Each further implementation stage, and every commit or push, still requires the Author's explicit authorization. Section G (the row-and-column architecture) is the approved baseline for all remaining work.

This repository develops small, independently finished mathematical projects and then combines their verified components. It is separate from the stopped Music Project. Its reference is [the published mathematical study](https://github.com/IWatchSheep/music/tree/9a514bd102e96cff7be01a06b848f616cc34263a/mathematical_language) at `9a514bd102e96cff7be01a06b848f616cc34263a`. The previous machine checkpoint is `38301ae5b5306dbe073f68839bf7c73c7ad1b44f`. Neither reference repository nor its local changes may be modified by this project.

## A. How to use this README

This single document contains the active specification, the original README and all eleven mathematical study documents. Read the active plan first, then the final mathematical summary, then the original statements and detailed proofs as needed. Historical passages are preserved as reference, **not active instructions**. The old 24 jobs are not reopened. Later original clarifications (especially Statements 23 and 28–30) govern earlier wording; the mathematical correction notes and final summary govern their base documents. New engineering choices must be explicitly identified and cannot change a theorem or the Author's source statements. Resolve documented questions from this README. Where alternatives remain, compare them, label conjectural interpretations “I guess”, and do not demand a new Author explanation merely to choose a candidate. Report genuine blockers rather than silently guessing.

## B. Active scope and working rules

- Initial inputs are abstract finite mathematical objects, not recordings or generated stories. No AI training, audio ingestion, automated storytelling or full GUI is in the initial scope. No claim of a new result on the Riemann hypothesis.
- Build one small project at a time. Each must be independently usable, have a documented interface and exact acceptance conditions, and finish before a dependent project begins. Reuse completed components rather than copying their implementations.
- Proposed implementation language: Python, with integers and exact rational arithmetic for finite commensurable coordinates. Unsupported real-valued or approximate input must be explicitly distinguished from mathematically impossible fits. A floating-point approximation is not proof of exact equality. No external dependency is assumed initially.
- Separate definitions, conditional theorems, engineering decisions, analogies and untested empirical hypotheses. A passing test is not validation of music or narrative meaning. Preserve source data and report limitations.
- Each component gets its own directory, small independent demonstration, tests, interface description and completion record. No large interface is required to finish a component. Integration consumes documented interfaces and does not rewrite completed components without an explicit reviewed change.
- Verify with independent expected results, counterexamples, small exhaustive cases where feasible, and regression tests. Record interpreter/environment, commands, results and failures. A previously reported runtime reliability issue means unexplained crashes or inconsistent numerical results block acceptance; use independent checks and a known-reliable environment when necessary. Do not infer hardware root cause from a single failure.
- **Permanent independent review rule.** Every new independent review archive, including documentation-only revisions, must receive archive-integrity verification and complete independent regression testing. Record the actual environment, commands, passes, failures, skips and incomplete checks. Independently verify the relevant mathematics, and compare results between reviewers. Required verification that is incomplete blocks final acceptance.
- Before accepting a component, review the actual source and evidence, not merely its author's report. Preserve accepted checkpoints, keep failed evidence, and never stage unrelated changes. The Author explicitly authorizes every commit and push. Keep local identity configured with the GitHub noreply address, and exclude private paths, virtual environments, ZIPs and credentials from publication.
- **Mathematical Fallback and Return Method** (proposed by the Author, permanent). When an engineering problem cannot be resolved confidently, do not keep changing code in the hope of stumbling on the right mathematics. Instead:
  1. Stop modifying the affected implementation.
  2. Preserve the last verified working version.
  3. Record the precise problem and any reproducible failures.
  4. Remove unnecessary implementation details.
  5. Express the problem using mathematical definitions, equations, relations or other appropriate abstract objects.
  6. Investigate it through examples, proofs and counterexamples.
  7. Distinguish established mathematical results from conjectures.
  8. Obtain independent mathematical review.
  9. Translate the mathematical answer into a precise engineering specification.
  10. Return to the literal implementation.
  11. Independently verify that the implementation satisfies the mathematical specification.
  12. Preserve the mathematical investigation as part of the component's documentation.

  If the mathematical investigation does not resolve the problem, preserve it as unresolved rather than forcing a solution. This method supplements, rather than replaces, ordinary debugging and hardware reliability investigation.

## C. Proposed small-project roadmap

**PROJECT-01, PROJECT-02, PROJECT-03, PROJECT-04, PROJECT-05, PROJECT-06, PROJECT-07, PROJECT-08, and PROJECT-09 are accepted and published.** PROJECT-03's publication commit is `7c20667b8b69d644f817a9ac45f4b2ea555969ed` (completion record §12). PROJECT-04's publication commit is `47bdb9fd2160455141330e720f58debefccdc775` (completion record §10). PROJECT-05's publication commit is `9ff243f9614d5affa33a11f7cde505b9ed144f02` (completion record §10). PROJECT-06's publication commit is `1e9965d58d377218d33ccd6e437506be2f38d09d` (completion record §11). PROJECT-07's publication commit is `5fc4ce7e67d99dd4fa45fe330d5939ef1a9cd02a` (completion record §9). PROJECT-08's publication commit is `d48ddb3e790cca64badd071fc7af748dc8aae522` (completion record §9). PROJECT-09's publication commit is `8971a7d33c1a05a1b6215637c89717300e45e4e7` (completion record §9). PROJECT-10 Stage 1, the scheduling core, is accepted and committed as `d6c342b2a9528860dc15f06a482fbf8c1c3ad9a6`. Stage 2, the production machine, is prepared for review. It is not committed, not packaged as an executable, and not §F.8 acceptance. The source references name sections of the embedded final mathematical summary (06) and detailed study documents (02–05 plus their corrections). Dependencies refer to projects in this new repository, not historical jobs.

### PROJECT-01 — Ordered units and partitions

- **Source:** 06 §§1,8; 05 §§2–3.
- **Dependencies:** None.
- **Inputs:** Positive integer N; internal cut set K; alternatively a positive composition of N.
- **Outputs:** Ordered consecutive block lengths, inverse cut set, equal-partition classification, refinement relation.
- **Invariants:** Cuts lie in 1..N−1; lengths positive and sum to N; inverse maps round-trip; 2^(N−1) partitions and τ(N) equal partitions.
- **Counterexamples / edge cases:** N=1 has one partition; reject zero/negative N, out-of-range cuts, malformed compositions. Unequal blocks are valid, not uniform.
- **Verification:** Enumerate all cut subsets for N=1..8 and compare against an independent composition enumeration. Verify every equal partition against divisibility.
- **Scope / limitations:** No sounds or story meanings. Provide an independent finite example and reusable interface.
- **Completion gate:** documented interface, standalone demonstration, all specified independent checks and regressions pass, limitations recorded, source and evidence reviewed, Author accepts the component.

### PROJECT-02 — Independent uniform column fitting

- **Source:** 06 §3; 02 Props. 2–4; 02a.
- **Dependencies:** 01 for finite unit representation only.
- **Inputs:** Finite rational group or sound boundary sets, explicit fitting mode.
- **Outputs:** Exact coarsest width and canonical lattice representative, or a distinct unconstrained/unsupported result.
- **Invariants:** All selected boundaries belong to the lattice; any other fitting width divides the coarsest in integer multiples. G-fit and S-fit remain separate.
- **Counterexamples / edge cases:** Empty/singleton sets have no greatest width; arbitrary incommensurable reals may not fit; declared loop period need not be intrinsic fundamental period.
- **Verification:** Use independent integer scaling and enumeration of common divisors; test translated and rational inputs, distinct group/sound cases.
- **Scope / limitations:** Rational exact fitting only initially; no inference of meaningful rhythm or approximate fit.
- **Completion gate:** documented interface, standalone demonstration, all specified independent checks and regressions pass, limitations recorded, source and evidence reviewed, Author accepts the component.

### PROJECT-03 — Common subdivisions and cycles

- **Source:** 06 §§3,8; 02 Props. 7–10; 05 Prop. 6.1.
- **Dependencies:** 01, 02.
- **Inputs:** Two native widths and offsets; bounded interval if displaying partitions.
- **Outputs:** M1 coarsest uniform refinement; M2 shortest shared-boundary cycle when it exists; boundary union as distinct comparison.
- **Invariants:** M1 contains both lattices; M2 requires phase compatibility; common-origin product identity; union need not be uniform.
- **Counterexamples / edge cases:** 4 and 3: union [3,1,2,2,1,3], M1=1, M2=12; offset 1/2: refinement 1/2 but no shared boundary.
- **Verification:** Enumerate small rational lattices and compare membership, common boundaries and maximal fitting width independently.
- **Scope / limitations:** No general acoustic merger; incommensurate input outside rational implementation.
- **Completion gate:** documented interface, standalone demonstration, all specified independent checks and regressions pass, limitations recorded, source and evidence reviewed, Author accepts the component.

### PROJECT-04 — Row 1 and boundary preservation

- **Source:** 06 §3; 02 Def. 14, Prop. 11; 02a K4–K5.
- **Dependencies:** 02, 03.
- **Inputs:** Native row structures, finite coverage interval, designated finish and optional terminal span.
- **Outputs:** Constant Row 1 lattice, coverage, preserved native boundaries and conditional terminal count.
- **Invariants:** Uniform width; no alteration of source coordinates; coverage distinct from occupancy; terminal count only for compatible positive span.
- **Counterexamples / edge cases:** Gaps may contain no sound; off-grid terminal endpoint must not be rounded or silently accepted.
- **Verification:** Check every source boundary against exact lattice membership; independently calculate span/width and test invalid spans.
- **Scope / limitations:** Finish-line alignment follows only under the chosen model; no musical identity inferred.
- **Completion gate:** documented interface, standalone demonstration, all specified independent checks and regressions pass, limitations recorded, source and evidence reviewed, Author accepts the component.

### PROJECT-05 — Polygon and staircase trajectories

- **Source:** 06 §4; 02 Props. 12–18; 02a; 03a L1.
- **Dependencies:** 01, 04.
- **Inputs:** Positive transition counts c_j, optional explicit height samples and reference grid.
- **Outputs:** Normalized knots, polygon and staircase boundary samples, affine/convex/concave/mixed classifications.
- **Invariants:** Equal c_j iff affine polygon; staircase samples affine iff each c_j=1; distinguish interpolation and sampling.
- **Counterexamples / edge cases:** (3,2,1) convex polygon; (1,2,3) concave; (1,2,1) mixed; refining (1,1) to (2,2) changes staircase sample affinity.
- **Verification:** Independent rational slopes and second differences, exhaustive small compositions; verify normalization and consistent scaling.
- **Scope / limitations:** No pitch/emotion mapping; two samples cannot determine underlying curvature.
- **Completion gate:** documented interface, standalone demonstration, all specified independent checks and regressions pass, limitations recorded, source and evidence reviewed, Author accepts the component.

### PROJECT-06 — Divisibility and counting identities

- **Source:** 06 §§5–6; 03, 03a; 04a M11.
- **Dependencies:** 01, 05.
- **Inputs:** Positive integer N, optional pair of positive integer widths.
- **Outputs:** Divisors, prime classification, factor pairs, coprime pairs, square-factor decomposition and counts.
- **Invariants:** A=τ(N), B=2^ω(N), B≤A, equality iff squarefree; A(N)=sum over d²|N of B(N/d²).
- **Counterexamples / edge cases:** 1 neither prime nor composite; 12: A=6, B=4; prime total does not force affinity.
- **Verification:** Independent trial divisors and direct ordered-pair enumeration for bounded N; check decomposition and shape counts.
- **Scope / limitations:** No numerical zeta-zero solver or RH claim. Infinite identities are mathematical reference, not established by finite tests.
- **Completion gate:** documented interface, standalone demonstration, all specified independent checks and regressions pass, limitations recorded, source and evidence reviewed, Author accepts the component.

### PROJECT-07 — Main and terminal journeys

- **Source:** 06 §7; 04, 04a.
- **Dependencies:** 01, 04, 05.
- **Inputs:** Finite directed graph, supplied state path, goal set, optional separate terminal trajectory.
- **Outputs:** First-arrival status, validated path, separate terminal journey and episode representation.
- **Invariants:** Every edge valid; no earlier goal occurrence in a first-arrival path; terminal starts at designated finish when applicable; incomplete distinct from completed.
- **Counterexamples / edge cases:** Final state in goal does not guarantee first arrival; incompatible paths cannot concatenate; first-arrival paths not generally closed under composition.
- **Verification:** Hand-constructed finite graphs, enumerate small paths and compare first goal index; validate episode boundary conditions independently.
- **Scope / limitations:** No path generation or story meaning required; sequential skeleton only under stated assumptions.
- **Completion gate:** documented interface, standalone demonstration, all specified independent checks and regressions pass, limitations recorded, source and evidence reviewed, Author accepts the component.

### PROJECT-08 — Goals, outcomes and catalogue logic

- **Source:** 06 §7; 04a M4–M6; 05 §11, 05a P5.
- **Dependencies:** 05, 07.
- **Inputs:** Validated episode, explicitly supplied outcome or reference schedule; finite catalogue of attribute sets.
- **Outputs:** Separate arrival, valence, shape and training match; shared properties and tested implications.
- **Invariants:** Outcome defined on completed episodes; all four completed outcome/shape combinations admissible; training match implies affine, converse only with fixed duration; catalogue validity is not universal truth.
- **Counterexamples / edge cases:** (3,3,3) affine but not training match for c*=2; vacuous implications; missing versus explicitly negative attributes.
- **Verification:** Truth tables, independent set operations, all four completed combinations and incomplete case; compare implications against each catalogue item.
- **Scope / limitations:** No automatic emotion inference, generated stories or learning system.
- **Completion gate:** documented interface, standalone demonstration, all specified independent checks and regressions pass, limitations recorded, source and evidence reviewed, Author accepts the component.

### PROJECT-09 — Common mathematical representations

- **Source:** 06 §§8–9; 05, 05a.
- **Dependencies:** 01–08.
- **Inputs:** Finite ordered units tagged with musical, arithmetic or journey interpretation and explicit metadata.
- **Outputs:** Structural projections, reversible cut/composition mappings, correspondence checks and information-loss report.
- **Invariants:** Preserve N, order, lengths and equality; distinguish bijections on skeletons from many-to-one projections of full objects.
- **Counterexamples / edge cases:** Different sounds, heights or story states can project to identical partitions; terminal N need not equal cycle length.
- **Verification:** Round-trip finite skeletons and compare independent project outputs; exhibit noninjective full-object projections.
- **Scope / limitations:** No equivalence of complete music and storytelling; no reconstruction of forgotten meaning.
- **Completion gate:** documented interface, standalone demonstration, all specified independent checks and regressions pass, limitations recorded, source and evidence reviewed, Author accepts the component.

### PROJECT-10 — Integration of verified components

- **Source:** 06 §§3–10,13–16; all corrected study documents.
- **Dependencies:** 01–09 accepted.
- **Inputs:** Small explicit abstract fixtures with known row boundaries, terminal distributions, arithmetic and journey metadata.
- **Outputs:** End-to-end inspectable mathematical result using component interfaces, including assumptions and limitations.
- **Invariants:** All component contracts still hold; input provenance retained; no unsupported inference of empirical hypotheses.
- **Counterexamples / edge cases:** Include the 4/3 merger, offset failure, prime total with non-affine ending, staircase refinement and outcome/shape independence.
- **Verification:** Independent expected results derived by hand, integration assertions, complete component regression suite and reproducible acceptance record.
- **Scope / limitations:** Integration finishes the abstract mathematical model only. Real-world audio, narrative meaning and any further engineering require a separate approved scope.
- **Completion gate:** documented interface, standalone demonstration, all specified independent checks and regressions pass, limitations recorded, source and evidence reviewed, Author accepts the component.

## D. Completion record (one per small project)

Record project ID; source theorem and assumptions; approved interface; implemented files; test cases and independent oracle; environment and exact commands; expected and actual results; failures and corrections; unresolved limitations; dependency versions; review decision; and authorized commit ID. A test pass is not a proof of an untested original hypothesis. No project is complete just because its code exists.

## E. First step

PROJECT-01 is complete as version 1.0.0 (the core). Its version 1.1.0 (CLI and executable) is **fully accepted and frozen** (ChatGPT's final independent acceptance, 2026-11-28). The next steps are in §F.0. The original source remains read-only. The following embedded documents are historical reference text; internal paths, old commands and historical approval instructions are not instructions to execute in this repository. Original relative links may refer to the source repository, not local files here. The embedded study is included in full so its cross-references can be resolved by searching the document titles and section numbers below.

## F. Integration master plan

**Status: agreed** by the Author, ChatGPT and Claude (2026-11-27), after three review rounds. This section is the authority for how the ten projects combine into one machine; no separate planning document competes with it. Section C still defines each project. Within this section, `§F.x` refers to its own subsections, and references such as `06 §3` refer to the embedded study (section G).

### F.0 Agreed implementation sequence

1. Publish PROJECT-01 1.0.0. **Done** (commit `5a4fe40`).
2. Consolidate this plan into the README. **Done** (commit `015185d`).
3. Build and independently verify the shared infrastructure, `machine_exchange/` and `machine_runner/` (§F.2.6 E-G.1). **Done:** INFRA-01 (commit `adada2c`) and INFRA-02 (commit `a46656a`).
3a. Agree the complete row-and-column architecture (section G). **Done:** revision 9 approved.
3b. Build INFRA-03, the universal sorter and section store, in stages S-1 … S-7 (§G.4.4.11), with independent reviews after S-2, S-5 and S-7. **Done:** all seven stages accepted and the sorter frozen (2026-11-28, §G.4.4.14), published in commit `c35056c`.
4. Add PROJECT-01's CLI (using INFRA-03) and executable as version 1.1.0, with `core.py` and its accepted tests unchanged, and the frozen sorter unchanged (its fingerprint recorded before and after). **Done:** source fully approved by ChatGPT after four review rounds and published in commit `62f7292`; `core.py`, its 29 tests, INFRA-01, INFRA-02 and the sorter (`e24a99c1…5dd7`) unchanged, before and after.
5. Test both packaging forms (onedir and onefile) on PROJECT-01 (§F.2.6 E-G.3). **Done:** **onedir** accepted. The onefile build was six times slower, ran as two processes, and on a runner timeout its child process survived and left its temporary folder.
6. Freeze, verify and back up the selected accepted artifact (§F.2.6 E-A). **Done:** built from the committed blobs of `62f7292` (PyInstaller 6.22.3, CPython 3.15.2, hash-pinned build environment) and preserved in `dist/project01/v1.1.0/`. Its artifact manifest `e0436267d18a65c08d91924d8b5219e74323520669220dbc4e0eb15023bb5427` and its evidence-records index `e5b42e216c46bb73ed148ea770332d6101663e150a8da03a0546107aba17113a` are the **trusted fingerprints** (ChatGPT's evidence approval). Two independent backups (a local folder outside the repository, and an external USB drive) each verified against both at that acceptance, and a restore test from the external copy passed. That is the historical backup acceptance. After this computer was reformatted the local PROJECT-01 folder was absent; it has since been recovered from the verified external backup, and the recovered local copy verifies against the same two fingerprints. The accepted executable was not rebuilt. **Preservation procedure:** `project01_ordered_units/packaging/backup_artifact.py` (`index`, `backup`, `verify`); details in PROJECT-01's COMPLETION_RECORD §16 and §24–§26.
7. Demonstrate safe process execution and rejection of altered artifacts (§F.2.6 E-E, E-F). **Done** on the final executable, its `dist` copy and its restored copy: INFRA-02 runs, STORE/LOAD of the real results, and refusal of altered, missing and unexpected files and of altered sections. These are Claude's native Windows runs; ChatGPT verified the source on Linux. The executable has not been run on a second Windows computer.
**PROJECT-01 1.1.0: FULL ACCEPTANCE** (ChatGPT, 2026-11-28). The accepted executable must not be rebuilt or overwritten. Known limits: native Windows execution was performed by Claude, not independently; portability to a second Windows computer is unverified; on Windows a clone must lie in a folder whose path is shorter than about 107 characters (the longest repository path is 152); the executable and the backup mechanisms are not security sandboxes.
8. Only then proceed to PROJECT-02, and so on through PROJECT-10 and final acceptance (§F.8). **PROJECT-02 1.0.0 is accepted and published** (technical acceptance, ChatGPT, 2026-12-02, completion record §14; publication commit `6ce4845ca44002ee6d00d231d13ab3ce54bca9a6`, completion record §15). Native Windows execution and the physical backups were checked on this computer; portability to a second Windows computer has not been established. **PROJECT-03 1.0.0 is accepted and published** (technical acceptance, ChatGPT, 2026-12-02, completion record §11; publication commit `7c20667b8b69d644f817a9ac45f4b2ea555969ed`, completion record §12). The executable was not rebuilt. Native Windows execution and the physical backups were checked on this computer; portability to a second Windows computer has not been established. **PROJECT-04 version 1.0.0 is accepted and published** (technical acceptance, ChatGPT, 2026-12-02, completion record §9; publication commit `47bdb9fd2160455141330e720f58debefccdc775`, completion record §10). The executable was not rebuilt. Native Windows execution and the physical backups were checked on this computer; portability to a second Windows computer has not been established. **PROJECT-05 version 1.0.0 is accepted and published** (technical acceptance, ChatGPT, 2026-12-02, completion record §9; publication commit `9ff243f9614d5affa33a11f7cde505b9ed144f02`, completion record §10). The executable was not rebuilt. Native Windows execution and the physical backups were checked on this computer; portability to a second Windows computer has not been established. **PROJECT-06 version 1.0.0 is accepted and published** (technical acceptance, ChatGPT, 2026-12-02, completion record §10; publication commit `1e9965d58d377218d33ccd6e437506be2f38d09d`, completion record §11). The executable was not rebuilt. Native Windows execution and the physical backups were checked on this computer; portability to a second Windows computer has not been established. **PROJECT-07 version 1.0.0 is accepted and published** (technical acceptance, ChatGPT, 2026-12-03, completion record §8; publication commit `5fc4ce7e67d99dd4fa45fe330d5939ef1a9cd02a`, completion record §9). The executable was not rebuilt. Native Windows execution and the physical backups were checked on this computer; portability to a second Windows computer has not been established. **PROJECT-08 version 1.0.0 is accepted and published** (technical acceptance, ChatGPT, 2026-12-03, completion record §8; publication commit `d48ddb3e790cca64badd071fc7af748dc8aae522`, completion record §9). The executable was not rebuilt. Native Windows execution and the physical backups were checked on this computer; portability to a second Windows computer has not been established. **PROJECT-09 version 1.0.0 is accepted and published** (technical acceptance, ChatGPT, 2026-12-03, completion record §8; publication commit `8971a7d33c1a05a1b6215637c89717300e45e4e7`, completion record §9). The executable was not rebuilt. Native Windows execution and the physical backups were checked on this computer; portability to a second Windows computer has not been established. PROJECT-10 Stage 1, the scheduling core, is accepted and committed as `d6c342b2a9528860dc15f06a482fbf8c1c3ad9a6`. Stage 2, the production machine, is prepared for review. It is not committed, not packaged as an executable, and not §F.8 acceptance.

There are still ten mathematical projects. The infrastructure is supporting engineering, not an additional project. Phase 2 (§F.10) is outside the authorized scope.

### F.1 Architecture and dependency graph

#### F.1.1 Dependency graph (from README §C, verified)

| Project | Depends on (README) | Dependency depth |
|---|---|---|
| 01 Ordered units and partitions | — | 0 |
| 02 Independent uniform column fitting | 01 | 1 |
| 03 Common subdivisions and cycles | 01, 02 | 2 |
| 04 Row 1 and boundary preservation | 02, 03 | 3 |
| 05 Polygon and staircase trajectories | 01, 04 | 4 |
| 06 Divisibility and counting identities | 01; **03, 04 (data, AR-9)**; 05 (verification only, AR-9) | 5 |
| 07 Main and terminal journeys | 01, 04, 05 | 5 |
| 08 Goals, outcomes and catalogue logic | 05, 07 | 6 |
| 09 Common mathematical representations | 01–08 | 7 |
| 10 Integration | 01–09 accepted | 8 |

```mermaid
graph LR
  P01[01 Units & partitions] --> P02[02 Fitting]
  P01 --> P03[03 Subdivisions & cycles]
  P02 --> P03
  P02 --> P04[04 Row 1]
  P03 --> P04
  P01 --> P05[05 Trajectories]
  P04 --> P05
  P01 --> P06[06 Divisibility]
  P05 -.->|verify only| P06
  P03 --> P06
  P04 --> P06
  P01 --> P07[07 Journeys]
  P04 --> P07
  P05 --> P07
  P05 --> P08[08 Outcomes & logic]
  P07 --> P08
  P01 & P02 & P03 & P04 & P05 & P06 & P07 & P08 --> P09[09 Common language]
  P09 --> P10[10 Integration]
```

The graph has no cycles, and the numbering is a valid build order. 06 and 07 do not depend on each other and could be built in either order.

#### F.1.2 Conceptual groups (correction to ChatGPT's proposal)

ChatGPT's Layer 2 holds 02, 03 and **06**, but 06 depends on 05, and 05 depends on 04. The groups below are **themes with an internal order**, not strict layers. Within a group, members are built in number order and may use earlier members (02 → 03 → 04). Across groups, a group uses only earlier groups. The dependency graph in §F.1.1 remains the authority.

| Group | Theme | Projects (internal order) | Study part |
|---|---|---|---|
| 1 | Foundation: units, cuts, blocks | 01 | IV §§1–3 |
| 2 | Column structure: fit → merge → Row 1 | 02 → 03 → 04 | I |
| 3 | Terminal shape | 05 | I §4 |
| 4 | Arithmetic and journeys (independent of each other) | 06, 07 | II, III |
| 5 | Outcomes and catalogue logic | 08 | III |
| 6 | Common language and information loss | 09 | IV |
| 7 | Integrated machine | 10 | all |

*Note on 06's dependency on 05:* 06's core (divisors, coprime pairs, square factors) needs only 01 and integers. It depends on 05 only to cross-check that "affine polygon structures on N ↔ divisors of N" and that a prime total does not force affinity. The roadmap is kept as is; this note just explains why the dependency exists.

#### F.1.3 Data flow through the machine

```mermaid
graph TD
  R2["Row 2 data (Group A)<br/>groups, sounds: rational times"] --> F2["02 fit (G-fit primary)<br/>g₂, φ₂"]
  R3["Row 3 data (Group B)"] --> F3["02 fit<br/>g₃, φ₃"]
  F2 --> M["03 merge<br/>M1: w₁ · M2: cycle · union on one cycle"]
  F3 --> M
  M --> R1["04 Row 1<br/>Λ₁, column indices of every source boundary,<br/>finish index, terminal span N₁"]
  R2 --> R1
  R3 --> R1
  R1 --> T["05 terminal shape<br/>composition c of N₁ → polygon / staircase samples, classes"]
  T --> NT["06 arithmetic<br/>τ, ω, B, primes, coprime pairs, square factors<br/>of N₁ and ℓ (kept separate)"]
  M -->|"m′, n′, ℓ (integers in Row 1 units)"| NT
  G["Supplied story graph, path, goal set"] --> J["07 journeys<br/>γ first arrival, η terminal, episode skeleton"]
  R1 --> J
  T --> J
  J --> O["08 outcomes & logic<br/>arrival, supplied β, shape, training match, catalogue"]
  T --> O
  V["Supplied valence β, reference c*, catalogue"] --> O
  F2 & M & R1 & T & NT & J & O --> P["09 projections onto the unit chain<br/>+ information-loss report"]
  P --> X["10 integrated report with provenance"]
```

---

### F.2 Shared conventions (apply to every component)

#### F.2.1 Quantities are never confused just because they are numbers

| Quantity | Symbol | Python type | Measured in | Owner |
|---|---|---|---|---|
| time coordinate | t, t*, t_b, T | `Fraction` | abstract time unit *u* (unspecified; no milliseconds assumed) | 02 |
| width | g_r, w₁, lcm | `Fraction` > 0 | u | 02, 03 |
| lattice offset | φ | `Fraction`, canonical 0 ≤ φ < w | u | 02 |
| lattice index | k | `int` (any sign) | columns of a *named* lattice | 02 |
| chain cut / position | K, k | `int` 1..N−1 | units of a chain [N] | 01 |
| row-unit counts | m′, n′, n₂, n₃ | `int` ≥ 1 | Row 1 columns | 03, 04 |
| common cycle count | ℓ | `int` ≥ 1 | Row 1 columns | 03 |
| terminal count | N₁ | `int` ≥ 1 | Row 1 columns | 04 |
| transitions | J, c_j | `int` ≥ 1 | transitions; columns per transition | 05 |
| height | y | `Fraction` in [0,1] | normalized level | 05 |
| level | j | `int` 0..J | levels | 05, 07 |
| story state | s | `str` label (never a number) | — | 07 |
| step index | i | `int` ≥ 0 | steps of a path | 07 |
| valence, outcome, shape | β, outcome, class | `enum` | — | 08, 05 |
| catalogue attribute | φ | `str` | — | 08 |

**Rule Q1.** Across component boundaries, numbers travel inside named fields of frozen dataclasses (for example `TerminalSpan.n1`, `CommonCycle.length_units`), never as bare positional numbers where two meanings are possible.
**Rule Q2.** N₁ and ℓ are never compared or substituted unless a stated assumption says so (06 §5: "does not assume that a piece's N₁ equals its ℓ").

#### F.2.2 Exact arithmetic and rational-to-integer conversion

- Only `int` and `fractions.Fraction` are accepted as coordinates. `float`, `Decimal`, strings and `bool` raise `UnsupportedInput`, a `TypeError` subclass defined once in 02. *A float is unsupported, not impossible:* it might stand for an irrational value, and the machine cannot tell.
- **Conversion happens in exactly one place: `Lattice.index_of(t)` in PROJECT-02.** It computes q = (t − φ)/w exactly. If q has denominator 1, it returns `int(q)`; otherwise it returns `OffGrid(t, lattice)`. **It never rounds.**
- Chain positions for PROJECT-01 are differences of lattice indices: position = `index_of(t) − index_of(base)`. **PROJECT-01 receives only `int`s; its strict interface is not changed.**
- Because every input is rational, an exact fit always exists for a row with at least two boundary points (02 Cor. 2.1). "No exact fit" for irrational gaps (1 and √2) cannot be represented as input; it is documented as a limitation, not tested as a runtime case.

#### F.2.3 Two kinds of "no": errors versus mathematical results

| Kind | Examples | Representation |
|---|---|---|
| **Malformed or unsupported input** (a programming or data error) | wrong type, float, N ≤ 0, cut out of range, duplicate cut, path through a missing edge | exception: `TypeError` / `UnsupportedInput` / `ValueError`, as PROJECT-01 already does |
| **Well-formed input whose mathematical answer is "does not exist"** | unconstrained fit (0 or 1 point), no common cycle (phase incompatible), off-grid terminal endpoint, terminal span ≤ 0, no first arrival, valence undefined for an incomplete episode | **returned result value**: a frozen dataclass with a `reason`, such as `Unconstrained`, `NoCommonCycle`, `OffGrid`, `InvalidSpan`, `NotArrived`. Never `None`, never a silent default |

#### F.2.4 Provenance

- Components are **pure functions**. They do not alter their inputs, and outputs that come from source data keep the original `Fraction` coordinates alongside any indices (04 invariant: "no alteration of source coordinates").
- Every fixture has a fixture ID. PROJECT-10 records a **provenance log** for every call: step, component, interface version, function, input references and output. Components themselves carry no logging or global state.

#### F.2.5 Package layout, reuse and versions

```
README.md
project01_ordered_units/          (exists)
project02_uniform_fitting/
project03_subdivisions_cycles/
project04_row1/
project05_trajectories/
project06_divisibility/
project07_journeys/
project08_outcomes_logic/
project09_common_language/
project10_integration/
machine_exchange/                 infrastructure, no mathematics: exact JSON codec, schemas, fingerprints (§F.2.6 E-G)
machine_runner/                   infrastructure, no mathematics: manifest check, process isolation (§F.2.6 E-G)
master_example/                   fixtures (data only) + checkpoint tests; no mathematics
run_all_checks.py                 added at checkpoint A: every suite + every checkpoint test
build/                            exe staging (git-ignored, disposable)
dist/                             accepted exes, dist/projectNN/vX.Y.Z/ (git-ignored, backed up, §F.2.6)
```

- Each component is a package with the same files as PROJECT-01: `core.py`, `demo.py`, `tests/`, `INTERFACE.md`, `COMPLETION_RECORD.md`, `evidence/`.
- **Reuse by import, never by copy.** For example, 03, 04 and 07 import `Lattice` from 02 and `SegmentedChain` from 01.
- **Versions:** each `INTERFACE.md` header carries an interface version. Acceptance gives 1.0.0. A change that breaks compatibility raises the major number and needs a reviewed change record; downstream interfaces state which versions they require. PROJECT-01 becomes 1.0.0 by a documentation-only header line in its publication commit, with no code change.
- **Changing an accepted component:** document the reason, have it independently reviewed, update the version, and rerun that component's suite *and* the suites of every component that depends on it, plus all passed checkpoint tests.

#### F.2.6 One separate executable per project (Author's decision; safeguards agreed with ChatGPT)

**Goal:** accepted work is preserved, changes are detectable, and failures are contained as far as possible. Size is not a concern. *Honest limit (ChatGPT):* separate programs do not make breakage impossible. New code could still overwrite files or supply incompatible data, and operating-system or hardware failures can still happen. The safeguards below exist to stop, detect and contain those cases.

**E-A · Frozen artifacts**
1. Each project ships the Python package (development and source tests) **and** a standalone executable built from an accepted source checkpoint. The exe bundles its own Python and frozen copies of the upstream packages it imports. *Source is reused by import, never copied; only the packaging bundles it.*
2. Layout. New builds go to a staging directory and are moved into `dist/` only on acceptance:
   ```
   build/                                   staging, disposable
   dist/project01/v1.1.0/project01_v1.1.0/  accepted exe (folder build, see E-G)
   dist/project01/v1.1.0/manifest.json
   dist/project02/v1.0.0/…
   ```
3. An accepted version directory is **never overwritten**. A reviewed change produces a new version directory beside the old one. Consumers keep using the old version until a deliberate, verified upgrade.
4. `manifest.json` records: component, interface version, artifact version, source commit, build recipe (exact command), Python version, packaging-tool version, bundled upstream components and their versions, the SHA-256 of every file in the build, and the verification results.
5. **Backup (mandatory).** An exe is **fully accepted only after** two copies have been made and each verified against its artifact manifest: one in a local archive outside the repository and outside `build/`/`dist/`, and one off this computer (for example an external drive). The Author chooses both locations; private paths are not written into the repository. A GitHub Release is never assumed to be private, and its visibility is checked before anything is uploaded. *A hash detects a damaged exe but cannot restore it.*
5a. **A rebuilt exe is a new candidate artifact,** even from unchanged source, until its own identity and acceptance are established (E-G.2).
6. Exes and their folders are **not committed to git** (`build/` and `dist/` go in `.gitignore`). Manifests are recorded in the completion records.

**E-B · Process isolation**
1. PROJECT-10 runs every component as a separate process, each invocation in a **fresh working directory** with its own input and output files.
2. Output is written to a temporary name and renamed when complete (atomic where the filesystem allows). The coordinator **never reads an output file that existed before the run started**, so stale results cannot be accepted.
3. Each output is validated (schema, exactness, provenance) **before** it is passed to another component.
4. Timeouts, abnormal exit codes, and missing or malformed outputs are recorded in the `MachineReport` as reliability failures.

**E-C · Exit codes**

| Code | Meaning |
|---|---|
| 0 | a successfully computed result, including defined mathematical "does not exist" results (`Unconstrained`, `NoCommonCycle`, …) and valid counterexamples |
| 2 | malformed or unsupported input that the program could report; an error object is written |
| 1 | a handled internal failure; an error object is written if possible |
| anything else, or killed / timed out | native crash or operating-system termination: a reliability failure. **No output file is required or trusted** |

**E-D · Exact exchange format**
1. Versioned JSON schemas, part of each component's `INTERFACE.md`.
2. Integers are JSON integers, and fractions are strings in lowest terms (`"3/2"`, `"-5/4"`, `"0"`).
3. **Rejected:** JSON floats, `NaN`, `Infinity`, malformed fractions, zero denominators, non-canonical fractions (`"6/4"`), duplicate object keys, unknown fields, wrong field types, and `true`/`false` where an integer is expected.
4. Every object is tagged: `{"type": "Lattice", "offset": "0", "width": "1/2"}`.
5. Every output records the producing component, interface and artifact versions, and the SHA-256 of each input file.
6. **Canonical serialization** for fingerprints: UTF-8, sorted keys, no insignificant whitespace, fractions as above. Fingerprints are computed on that form only.

**E-E · Manifest protection**
1. PROJECT-10 holds a **call manifest** listing, for each approved artifact, its exact path and artifact version and the SHA-256 digest of its artifact manifest. It never searches for an exe by name.
2. **The complete artifact is verified, not just the `.exe`.** In a folder build, a bundled library or DLL could change while the `.exe` stays the same. Before every execution, the runner checks the whole artifact folder against its artifact manifest (E-A.4) and refuses to run on any **missing, modified or unexpected file**, a **wrong artifact version**, or a **manifest whose digest does not match** the one in the call manifest.
3. The call manifest is itself part of PROJECT-10's trusted, versioned configuration. Changing it is a reviewed change.
4. Backup copies are verified against the same artifact manifest.
5. Both the mathematical interface version and the artifact version are recorded.
6. *Limit:* a separate process is **not a security sandbox**, and it does not remove hardware or filesystem failures.
7. The manifests distinguish components that PROJECT-10 **calls as processes** from upstream packages **bundled inside** an exe. There are no unrecorded substitutions.

**E-F · Verification**
1. Source packages and the actual packaged exes are tested **separately**. An exe is accepted only when its exe acceptance tests pass on the master-example and negative fixtures and match the independently calculated expected results.
2. Fault tests: wrong hash, missing exe, incompatible schema version, malformed output, a stale output file present, timeout, and abnormal termination.
3. ChatGPT's Linux runs verify the *source*. They do not verify a Windows exe. Windows exe verification is done here and disclosed as such; independent Windows verification is used when available, and its absence is stated.

**E-G · Additions proposed by Claude and approved** (see §F.9.2)
1. **One shared infrastructure package instead of ten copies.** Every CLI needs the same strict JSON reading (floats, duplicate keys, fractions), the same canonical serialization and the same error objects. PROJECT-10 and every checkpoint test need the same safe exe runner (manifest, fresh directory, stale-output guard, timeouts). Writing these ten times would be copying, and the copies could drift apart. Proposal: a small infrastructure package, `machine_exchange/` (codec, schemas, canonical form, fingerprints) and `machine_runner/` (manifest check and process isolation). It **contains no mathematics** and is **not an eleventh project**; the ten-project roadmap is unchanged. It gets its own tests, interface, version and completion record, and it is accepted **before** PROJECT-01 1.1.0. Each exe bundles a frozen copy of the version it was built with.
2. **Exe builds are not byte-reproducible.** I guess PyInstaller output will differ between two builds of the same source (timestamps, build paths). So an accepted exe cannot be re-verified by rebuilding and comparing hashes: **the accepted binary itself is the artifact.** That makes the backup (E-A.5) essential rather than optional. Verification means the recorded hash plus the exe acceptance tests.
3. **Folder builds rather than single-file builds.** I guess a single-file exe unpacks itself into a temporary folder on every run. That is slower, depends on the temp directory, and is more often flagged by antivirus. A folder build (`--onedir`) runs in place, and every file in it is hashed in the manifest. Both should be tried on PROJECT-01 1.1.0 and the choice recorded.

**Packaging tool (E-14).** PyInstaller, as a **build-time dependency only**, in a separate build environment with a pinned version, **approved by the Author** (2026-11-27). ChatGPT reports that the PyInstaller 6.22.3 documentation lists Python 3.8–3.15. I have not verified this myself; it will be checked when PyInstaller is installed. Documented support is not a guarantee for this exact interpreter, so the first build on PROJECT-01 is the real test. Antivirus or other protections are never disabled to make a build pass.

**PROJECT-01 first.** Publish PROJECT-01 1.0.0 as accepted. Then build the infrastructure package, then add `cli.py` and the exe to PROJECT-01 as reviewed interface 1.1.0, with `core.py` and its accepted tests unchanged. That proves the whole pattern on the smallest component before PROJECT-02: package, freeze, back up, test the exe, invoke it from another program, and refuse a tampered copy.

---

### F.3 Component contracts

For every component, "acceptance examples" refers to the master-example IDs in §F.5 and §F.6, in addition to its own exhaustive tests as in README §C.

#### PROJECT-01 — Ordered units and partitions (core accepted, version 1.0.0; CLI and executable 1.1.0, §G.5.1)
- **Role:** the common skeleton that every reading is projected onto. **Source:** 05 §§1–3, 05a P2.
- **In → out:** `int` N and cut sets, or compositions → `SegmentedChain`, block lengths, equal-partition test, refinement, join and meet, counts.
- **Consumers:** 02 (group skeletons), 03 (union on one cycle), 05 (composition c), 06 (equal partitions), 07 (episode skeleton), 09 (all projections).
- **Invariant:** receives only `int`. Its interface is frozen at 1.0.0.

#### PROJECT-02 — Independent uniform column fitting
- **Role:** Stage A (Statements 16, 28, 29). Each temporary row gets its own coarsest uniform columns. **Source:** 06 §3; 02 Props. 1–4; 02a K1.
- **Inputs:** `RowData(row_id, groups, sounds)`, where groups and sounds are tuples of `Interval(start, end)` with rational endpoints and start < end. There is also a **required** `FitMode` (`G_FIT` or `S_FIT`), with no default. *Engineering decision:* the minimal row representation lives here because 02 is the first component to need it, and 04 reuses it.
- **Outputs:** `boundaries(row, mode)` (sorted tuple). `fit(...)` returns either `Fitted(row_id, mode, lattice=Lattice(φ, g))` or `Unconstrained(row_id, mode, reason)` (for 0 or 1 boundary point). `Lattice` provides `contains(t)` and `index_of(t)` returning `int | OffGrid`. `UnsupportedInput` is also defined here.
- **Invariants:** every boundary lies on the lattice. Any other fitting width is g/n for an integer n. g^G is an integer multiple of g^S, and the two modes are never mixed.
- **Acceptance:** M-A1 to M-A4, N-2, N-3.

#### PROJECT-03 — Common subdivisions and cycles
- **Role:** Stage B, the merger (Statements 18, 28–30). **Source:** 06 §§3, 8; 02 Props. 7–10; 05 Prop. 6.1.
- **Inputs:** two `Fitted` results (or two `Lattice`s), plus an optional interval start `a` for displaying partitions.
- **Outputs:**
  - `M1 = Lattice(φ₁, w₁)` with **w₁ = gcd(g₂, g₃, φ₂ − φ₃)**. For rational inputs M1 always exists; F2 commensurability is automatic.
  - `CommonPeriod(lcm(g₂, g₃))`: the common period of the two *lattices as width systems*. It always exists for rational widths, and it is **not** a claim that they share lines.
  - `M2 = CommonCycle(base, period=lcm, length_units=ℓ)` (the actual *intersection* of the lattices) or `NoCommonCycle(reason)`. It exists **iff** φ₂ − φ₃ ∈ g₂ℤ + g₃ℤ = gcd(g₂, g₃)ℤ (02 Prop. 8).
  - `RowUnitCounts(m′, n′)`: the integers g_r/w₁.
  - `union_on_cycle(a)`: a `SegmentedChain` on [ℓ] through 01. It requires M2 to exist and `a` to be a shared line.
- **Invariants:**
  - always, **even for incompatible phases:** M1 contains both lattices, and the width-only identity gcd(g₂, g₃) · lcm(g₂, g₃) = g₂g₃ holds. Only the **M1-specific** forms below need compatible phases.
  - **only when phases are compatible (M2 exists):** w₁ = gcd(g₂, g₃), so w₁ · lcm = g₂g₃; gcd(m′, n′) = 1; ℓ = lcm/w₁ = m′n′.
  - **when phases are incompatible:** w₁ is a proper divisor of gcd(g₂, g₃), and m′, n′ are generally not coprime. N-1 gives w₁ = 1/4, m′ = 8, n′ = 6. The **M1-specific** product identity (w₁ · lcm = g₂g₃) and the coprimality result (gcd(m′, n′) = 1, ℓ = m′n′) are not reported. The width-only identity gcd(g₂, g₃) · lcm(g₂, g₃) = g₂g₃ remains valid and is reported.
  - The union is reported as **not uniform** in general and is never offered as Row 1.
- **Acceptance:** M-B1 to M-B5, the common-origin component fixture M-0, N-1.

#### PROJECT-04 — Row 1 and boundary preservation
- **Role:** Stage C. Row 1 receives the merged columns and covers the piece; the terminal count is measured here. **Source:** 06 §3; 02 Def. 14, Prop. 11; 02a K4–K5.
- **Inputs:** the M1 lattice (an M4 refinement is also allowed; the union and M2 are refused), the `RowData` of rows 2 and 3, piece span [0, T], finish line t* (default under the model: b₃, the end of Row 3's last group), and an optional terminal end t_b.
- **Outputs:** `Row1(lattice, span, column_count, fit_mode, required_indices{row_id: …}, sound_alignment{row_id: …}, finish_index)`, with the source coordinates kept. `TerminalSpan(start_index, end_index, n1)`, or `OffGrid` / `InvalidSpan(reason)` / `NotAtFinish`.
- **Boundary preservation (Statement 8; 02a K1):**
  - **Required boundaries** are those of the fit mode used: group boundaries under G-fit, sound boundaries under S-fit. Each must have an exact integer Row 1 index; otherwise the input is inconsistent with the lattice it was fitted to, which is a reported error.
  - **Under G-fit, sound boundaries are not required.** Each one keeps its exact coordinate and is reported as either `Aligned(index)` or `NonAligned(t)`. It is never rounded, dropped, or treated as a Row 1 cut.
  - G-fit and S-fit are separate models and are never mixed in one `Row1`.
- **Invariants:** source coordinates are never altered. Coverage is not occupancy. N₁ = (t_b − t*)/w₁ is a positive integer, or no N₁ is produced.
- **Engineering decision (to agree):** piece endpoints 0 and T must lie on Λ₁. Otherwise a partial edge column would need its own definition.
- **Acceptance:** M-C1 to M-C4, N-4, N-5.

#### PROJECT-05 — Polygon and staircase trajectories
- **Role:** Stage D, the shape of the terminal low-to-high ending (Statements 4, 5, 13, 30). **Source:** 06 §4; 02 Props. 12–18; 02a K6/K6a; 03a L1.
- **Inputs:** a composition c of N₁ (as a `SegmentedChain` on [N₁] from 01, or a tuple). H₁ explicit height samples are optional.
- **Outputs:** knots (C_j, j/J). Polygon samples and staircase samples are each `Fraction` tuples at k = 0..N₁. A `Shape` class per representation, from {AFFINE, CONVEX, CONCAVE, MIXED}. These classes are exclusive: CONVEX here means convex and not affine.
- **Invariants:** polygon affine ⇔ all c_j equal. Staircase samples affine ⇔ all c_j = 1. Refinement keeps the polygon class but not the staircase class (F1).
- **Acceptance:** M-D1 to M-D7.

#### PROJECT-06 — Divisibility and counting identities
- **Role:** Part II arithmetic of N₁ and of the row pair. **Source:** 06 §§5–6; 03, 03a; 04a M11.
- **Inputs:** **positive integers only**: N₁ from 04, and m′, n′, ℓ from 03. *Correction to ChatGPT's table:* 06 never receives rational widths or "width ratios". Coprimality depends on the unit (03 Prop. 7.2; 03a L5), so it is evaluated only on integer counts in Row 1 units.
- **Outputs:** divisors, τ, ω, unit/prime/composite class, factor pairs, coprime ordered pairs, B = 2^ω, the square-factor decomposition, squarefree test, and the cross-check with 05 (affine structures ↔ divisors).
- **Invariants:** B ≤ A, with equality ⇔ squarefree. A(N) = Σ_{d²|N} B(N/d²). N = 1 is neither prime nor composite. Infinite ζ identities are reference material, not runtime claims.
- **Acceptance:** M-E1 to M-E4, N-8.

#### PROJECT-07 — Main and terminal journeys
- **Role:** Part III. The journey from Point A to Point B, and the terminal gesture (Statements 20–23). **Source:** 06 §7; 04, 04a M1–M3; 05a P4, P7.
- **Inputs:** `StoryGraph(states, edges)` with `str` states, a supplied path, a goal set, and an explicit **phase assignment**: which steps belong to phase A (Row 2) and which to phase B (Row 3), and which Row 1 index range each step occupies (from 04). There is also the terminal composition c (from 05) and the finish index (from 04).
- **Outputs** for a valid supplied path (every edge exists):
  - `MainJourney(path, first_arrival_index)` if the first goal state is the last state;
  - `NotFirstArrival(first_arrival_index, last_index)` if the path reaches the goal earlier and continues. The path is valid but is not a main journey. Its prefix up to the first arrival is reported, and it is never silently truncated;
  - `NotArrived` if no state is in the goal set (an incomplete journey).

  A path through a missing edge is malformed input (an error). `TerminalJourney(levels 0..J, knot_indices)` starting at the finish index. `Episode(γ, η, skeleton)`, where the skeleton is `SegmentedChain(n₂ + n₃ + N₁, {n₂, n₂ + n₃})` built with 01.
- **Invariants:** every edge is valid. No goal state occurs before the last state of γ. η starts exactly at the finish index. An incomplete journey has no η.
- **Acceptance:** M-F1 to M-F4, N-6, N-7.

#### PROJECT-08 — Goals, outcomes and catalogue logic
- **Role:** Part III outcomes and Statement 31 logic. **Source:** 06 §7; 04a M4–M6; 05 §11; 05a P5.
- **Inputs:** an `Episode` (from 07) or `NotArrived`; a **supplied** valence β; an optional reference transition length c*; a catalogue of items with attribute sets.
- **Outputs:** `Outcome` ∈ {INCOMPLETE, SUCCESS, DISAPPOINTMENT}; the terminal shape (from 05); training match (all c_j = c*); shared properties I(C); validity of the implication X ⇒ Y.
- **Invariants:** β is **never inferred from shape**, and a missing β is an error, not a default. Supplying β for an incomplete episode is an error. All four combinations of completed outcome and shape are admissible. Training match ⇒ affine, but not conversely. A valid catalogue implication is not a universal truth.
- **Acceptance:** M-G1 to M-G5, N-9, N-10.

#### PROJECT-09 — Common mathematical representations
- **Role:** Part IV. Every reading is projected onto the unit chain, and the losses are reported. **Source:** 06 §§8–9; 05, 05a.
- **Inputs:** outputs of 01–08 for a fixture.
- **Outputs:** `Projection(reading, chain)` for each reading (Row 1 columns, arithmetic sum, story steps), skeleton round trips, correspondence checks (05 Bijections 2.1, 3.1, 4.1, 6.2, 7.1), and an `InformationLossReport(preserved, forgotten)`.
- **Invariants:** N, order, block lengths and equality are preserved. Skeleton bijections are kept distinct from many-to-one projections of full objects. At least one non-injectivity witness is shown.
- **Acceptance:** M-H1 to M-H4.

#### PROJECT-10 — Integration
- **Role:** coordinates the verified components by running their frozen exes (§F.2.6) and passing files between them. **It contains no mathematics of its own** and does not wrap or reimplement the components' logic.
- **Inputs:** a fixture: rows, span, finish, terminal end, composition, story data, β, c*, catalogue.
- **Outputs:** `MachineReport` with the result of every stage, every "does not exist" result, the assumptions in force (G-fit, M1 as Row 1, t* = b₃, H₂ model), the limitations, and the provenance log.
- **Acceptance:** the complete master example, all negative examples, and every earlier checkpoint test.

---

### F.4 Modelling assumptions the machine makes explicit

These are the study's *chosen definitions* (06 §10; 05 §17), named in every `MachineReport`:

| # | Assumption | Source | Alternative kept |
|---|---|---|---|
| A1 | G-fit is primary | 02 F4.4; 02a K1 | S-fit available, never mixed |
| A2 | Row 1 = M1 (or an M4 refinement) | 02 Prop. 10.1, Remark 10.2 | M2 reported alongside, not as Row 1 (Finding 10.3) |
| A3 | Rows meet: Row 2 then Row 3 | Statement 23; 04 Remark 3.2; 05a P7 | overlapping rows: merger only, no episode skeleton |
| A4 | Finish line t* = b₃, terminal starts there | 02 Prop. 11; 02a K5 (conditional) | — |
| A5 | Height model H₂: polygon and staircase both computed | 02a K6/K6a; open problem 3 | H₁ explicit samples optional |
| A6 | Outcome and valence are supplied, never inferred | 04a M4 | — |

---

### F.5 The master example

Every value below was calculated independently by hand and then checked with a separate scratch script using exact `Fraction` arithmetic. That script is not part of the machine. The time unit u is abstract.

#### F.5.1 Fixture M (main)

| Item | Value |
|---|---|
| Piece span | [0, 13] |
| Row 2, Group A (phase A) | groups [0,2], [2,4]; sounds [0, 3/2], [3/2, 2], [2, 7/2], [7/2, 4] *(corrected, AR-1: each group is the span of its sounds, 02 Prop 1)* |
| Row 3, Group B (phase B) | groups [4, 11/2], [11/2, 7], [7, 17/2], [17/2, 10]; sounds [4, 5], [5, 11/2], [11/2, 13/2], [13/2, 7], [7, 8], [8, 17/2], [17/2, 19/2], [19/2, 10] *(corrected, AR-1)* |
| Finish line | t* = b₃ = 10 |
| Terminal end | t_b = 13 |
| Terminal composition | c = (2, 2, 2) |
| Story graph | states A, A1, M, B1, B2, B3, B; edges A→A1→M→B1→B2→B3→B and B→B3 |
| Main path, goal | γ = (A, A1, M, B1, B2, B3, B); goal {B} |
| Phase assignment and Row 1 index range of every step | phase A: step 1 A→A1 [0, 4], step 2 A1→M [4, 8]; phase B: step 3 M→B1 [8, 11], step 4 B1→B2 [11, 14], step 5 B2→B3 [14, 17], step 6 B3→B [17, 20] |
| Supplied | β = SUCCESS; c* = 2 |

**Catalogue fixture C (for M-G5)**, attribute universe {completed, incomplete, success, disappointment, affine, non-affine}. Each item has exactly one of each complementary pair (05a P5):

| Item | Terminal c | Attributes |
|---|---|---|
| E1 | (2,2,2) | completed, success, affine |
| E2 | (3,2,1) | completed, success, non-affine |
| E3 | (2,2,2) | completed, disappointment, affine |
| E4 | (3,2,1) | completed, disappointment, non-affine |

E5, the incomplete episode, is **not** in C. It is a separate fixture: path (A, A1, M, B1), no terminal, no β.

**Sound-alignment variant M′:** fixture M with Row 2's group 0 sounds changed to [0, 5/4], [5/4, 2] (AR-1 form). G-fit, M1 and Row 1 are unchanged, because sounds are not required under G-fit. Under S-fit the Row 2 width would change.

#### F.5.2 Expected results

**Stage A: fitting (02)**
| ID | Check | Expected |
|---|---|---|
| M-A1 | G-boundaries of Row 2 / Row 3 | {0, 2, 4} / {4, 11/2, 7, 17/2, 10} |
| M-A2 | G-fit | Row 2: g₂ = 2, φ₂ = 0. Row 3: g₃ = 3/2, φ₃ = 1 (4 mod 3/2) |
| M-A3 | S-fit | g₂^S = 1/2, g₃^S = 1/2. g^G/g^S = 4 and 3 (integers, as required) |
| M-A4 | Group skeletons in their own units (01) | Row 2: (1, 1) on [2]. Row 3: (1, 1, 1, 1) on [4] |

**Stage B: merger (03)**
| ID | Check | Expected |
|---|---|---|
| M-B1 | M1 | w₁ = gcd(2, 3/2, −1) = 1/2; Λ₁ = Λ(0, 1/2) |
| M-B2 | Row-unit counts | m′ = 4, n′ = 3, coprime |
| M-B3 | M2 | lines meet at 4 + 6ℤ; lcm = 6; ℓ = 12 = m′n′; shared lines in the piece: 4 and 10 |
| M-B4 | Product identity (phases compatible, so it applies) | w₁ · lcm = 1/2 · 6 = 3 = g₂g₃ |
| M-B5 | Union over the cycle [4, 10] (01) | (3, 1, 2, 2, 1, 3), **not uniform**; meet = (12) |
| M-0 | Component fixture, common origin | 4Z and 3Z: w₁ = 1, lcm = 12, union (3, 1, 2, 2, 1, 3), identical in Row 1 units |

**Stage C: Row 1 (04)**
| ID | Check | Expected |
|---|---|---|
| M-C1 | Row 1 columns covering [0, 13] | 26 |
| M-C2 | Required (group) boundary indices | Row 2 {0, 4, 8}; Row 3 {8, 11, 14, 17, 20}; source coordinates unchanged |
| M-C2s | Sound boundaries under G-fit | all `Aligned`: Row 2 {0, 3, 4, 7, 8}; Row 3 {8, 10, 11, 13, 14, 16, 17, 19, 20} (corrected with the AR-1 fixture). In this fixture alignment happens because g^S = w₁; it is not required |
| M-C5 | Variant M′ | Row 2 sound end 5/4 → `NonAligned(5/4)`, since 5/4 ÷ 1/2 = 5/2. Not rounded, not a cut; Row 1 still has 26 columns |
| M-C3 | Finish index | t* = 10 → 20 (a shared M2 line, which is a property of this constructed fixture and *not* evidence for Statement 21) |
| M-C4 | Terminal span | [20, 26], N₁ = 6 |

**Stage D: terminal shape (05)**
| ID | Composition of 6 | Polygon samples (k = 0..6) | Polygon | Staircase |
|---|---|---|---|---|
| M-D1 | (2,2,2) | 0, 1/6, 1/3, 1/2, 2/3, 5/6, 1 | AFFINE | samples 0, 0, 1/3, 1/3, 2/3, 2/3, 1: MIXED |
| M-D2 | (1,1,1,1,1,1) | — | AFFINE | AFFINE (only all-ones) |
| M-D3 | (3,2,1) | 0, 1/9, 2/9, 1/3, 1/2, 2/3, 1 | CONVEX | MIXED |
| M-D4 | (1,2,3) | 0, 1/3, 1/2, 2/3, 7/9, 8/9, 1 | CONCAVE | MIXED |
| M-D5 | (2,1,3) | 0, 1/6, 1/3, 2/3, 7/9, 8/9, 1 | MIXED | MIXED |
| M-D6 | Refining w₁ → 1/4: (2,2,2) → (4,4,4); (1,…,1) → (2,…,2) | — | stays AFFINE | AFFINE → MIXED (F1) |
| M-D7 | All 32 compositions of 6 | — | 4 affine, 7 convex-only, 7 concave-only, 14 mixed (convex incl. affine = p(6) = 11) | — |

**Stage E: arithmetic (06)**
| ID | Check | Expected |
|---|---|---|
| M-E1 | N₁ = 6 | divisors 1, 2, 3, 6; τ = 4; composite; ω = 2; B = 4 = A, squarefree |
| M-E2 | Affine structures on 6 ↔ divisors (with 05) | (J, c) = (1,6), (2,3), (3,2), (6,1) |
| M-E3 | ℓ = 12 (kept separate from N₁) | τ = 6; B = 4: (1,12), (3,4), (4,3), (12,1); not squarefree; A = B(12) + B(3) = 4 + 2 = 6 |
| M-E4 | Row pair | (m′, n′) = (4, 3) is one of the four coprime pairs of 12 |

**Stage F: journeys (07)**
| ID | Check | Expected |
|---|---|---|
| M-F1 | γ | valid; first arrival at step 6 (state B) |
| M-F2 | Phase durations | phase A [0, 4]: n₂ = 8 Row 1 units; phase B [4, 10]: n₃ = 12; contributions add 4 + 6 = 10 = t* (time), 8 + 12 = 20 (units). The "1 + 1 = 2" of two phases is an analogy only |
| M-F3 | η | levels 0→1→2→3, knots at Row 1 indices 20, 22, 24, 26 |
| M-F4 | Episode skeleton (01) | `SegmentedChain(26, {8, 20})` → (8, 12, 6) |

**Stage G: outcomes and logic (08)**
| ID | Check | Expected |
|---|---|---|
| M-G1 | Fixture M | outcome SUCCESS (supplied); polygon AFFINE; training match with c* = 2: **yes** (N₁ = 6 = 3 · 2) |
| M-G2 | Four completed variants: E1 (2,2,2)+SUCCESS, E2 (3,2,1)+SUCCESS, E3 (2,2,2)+DISAPPOINTMENT, E4 (3,2,1)+DISAPPOINTMENT | all admissible (04a M4) |
| M-G3 | E5: path stops at B1 | outcome INCOMPLETE; no η; β undefined |
| M-G4 | (1,1,1,1,1,1), c* = 2 | affine, **not** a training match |
| M-G5 | Catalogue fixture C (§F.5.1) | I(C) = {completed}. "success ⇒ affine" invalid (E2). "affine ⇒ success" invalid (E3). "incomplete ⇒ success" **vacuously** valid. Validity holds in C only |

**Stage H: common language (09)**
| ID | Check | Expected |
|---|---|---|
| M-H1 | Row 1 reading of the episode | (8, 12, 6) on [26]; arithmetic 26 = 8 + 12 + 6 |
| M-H2 | Story-step reading | γ has 6 steps, phases (2, 4) on [6]. **It differs from M-H1**, because the unit is a step, not a column. The 05a P7 skeleton applies only when steps are measured in Row 1 units |
| M-H3 | Non-injectivity | integer twin fixture (Row 2 groups of 4, Row 3 groups of 3, w₁ = 1, span [0, 26]) gives the same skeleton (8, 12, 6). So do E1 and E3, which have different β |
| M-H4 | Information-loss report | forgotten: w₁ = 1/2 and all durations, sound attributes, heights, offsets, G/S mode, states, graph, goal, β. Preserved: N = 26, block order, lengths, equality, cuts |

#### F.5.3 Negative and counterexample fixtures

These are three different kinds, and the machine must keep them apart. Nothing is ever rounded or silently accepted.

**(a) Malformed or unsupported input → error (exit code 2)**
| ID | Input | Expected |
|---|---|---|
| N-3 | a float coordinate (for example 0.5) | `UnsupportedInput` (not "impossible") |
| N-7 | path (A, M, …) | error: edge A→M does not exist |
| N-10 | asking 08 for an outcome with no β supplied, or supplying β for E5 | error: valence is supplied, never inferred, and undefined when incomplete |

**(b) Well-formed input where something does not exist or a model condition fails → returned result (exit code 0)**
| ID | Input | Expected |
|---|---|---|
| N-1 | Row 3 lattice offset shifted by 1/4, so φ₃ = 5/4 (02/03 level) | M1 exists: w₁ = gcd(2, 3/2, −5/4) = 1/4; m′ = 8, n′ = 6, **not coprime**; common period lcm = 6 exists; `NoCommonCycle`, because φ₂ − φ₃ = −5/4 ∉ ½ℤ; no product or coprimality identity reported |
| N-2 | a boundary set with one point, or empty | `Unconstrained` (every width fits; no coarsest) |
| N-4 | t_b = 53/4 | `OffGrid`: (53/4 − 10)/(1/2) = 13/2 is not an integer |
| N-5 | t_b ≤ t*, or a terminal starting at 21/2 ≠ t* | `InvalidSpan` / `NotAtFinish` |
| N-6 | path (A, A1, M, B1, B2, B3, B, B3, B): valid edges, goal reached at step 6, then left and re-entered | `NotFirstArrival(first_arrival_index=6, last_index=8)`; prefix (A … B) reported (05a P4) |
| N-11 | E5: path (A, A1, M, B1), which never reaches the goal | `NotArrived`; outcome INCOMPLETE |

**(c) Valid inputs that are counterexamples to tempting universal rules → ordinary successful results (exit code 0)**
| ID | Input | Expected | Refutes |
|---|---|---|---|
| N-8 | N₁ = 5, c = (3, 2) | polygon CONVEX; non-affine is forced for 1 < J < 5 (03 Prop. 5.3) | "a prime count gives a linear ending" |
| N-9 | (3,3,3) with c* = 2 | affine, not a training match | "affine ⇒ matches training" (04a M6) |
| M-G2 | E2, E3 | success with a curved ending; disappointment with a straight one | Statement 26 as a universal rule (04a M4) |

---

### F.6 Integration checkpoints

ChatGPT's six checkpoints respect the dependency graph, because each one is a prefix of the build order. They are adopted with three rules:

1. A checkpoint is run only after all of its components are **individually accepted and published**.
2. Each checkpoint adds its tests to `master_example/`, runs every earlier suite and checkpoint, records a short checkpoint record (commands, environment, results, failures), and goes to independent review.
3. A checkpoint failure blocks the next component until the failure is understood (§F.7).

| Checkpoint | After | Master-example stages verified | Negative examples |
|---|---|---|---|
| A | 02 | A (fitting, G vs S, skeletons) | N-2, N-3 |
| B | 04 | B, C (merger, union, Row 1, N₁, sound alignment M-C2s/M-C5) | N-1, N-4, N-5 |
| C | 06 | D, E (shapes, refinement F1, arithmetic, N₁ vs ℓ) | N-8 |
| D | 08 | F, G (journeys, episode, outcomes, catalogue C) | N-6, N-7, N-9, N-10, N-11 |
| E | 09 | H (projections, non-injectivity, information loss) | — |
| F | 10 | the whole `MachineReport` for M, E1–E5 and the integer twin | all |

---

### F.7 Failure handling

- **A component test fails:** keep the failed evidence, find out whether the component or the test is wrong (as in PROJECT-01, run 0), and record the explanation in the completion record.
- **A checkpoint test fails while the component suites pass:** the contract between components is wrong or incomplete. Stop, and do not patch the component to satisfy the test. Apply the **Mathematical Fallback and Return Method** (README §B): state the mismatch as a mathematical question about the two interfaces, resolve it with review, then change the specification and, through a reviewed change, the component.
- **An unexplained crash or inconsistent result:** treat it as a reliability failure (README §B). Rerun in a fresh process and in a second interpreter, and do not infer a hardware cause from one failure.
- **An open question in the study is reached** (approximate fit, style invariants, H₁ vs H₂): do not force a choice into software. Keep both alternatives (A1–A5) or record it as unresolved.

---

### F.8 Final acceptance criteria for the abstract machine

The integrated abstract mathematical machine is complete only when all of these hold:

1. All ten components are individually accepted, with completion records, and published with the Author's authorization.
1a. Every component has an accepted, frozen exe whose SHA-256 is recorded and which passes its exe acceptance tests. The full master example runs end to end through PROJECT-10's exe using only the exes in its manifest.
2. Every interface in §F.3 is satisfied at its stated version, and no accepted component was changed without a reviewed change record.
3. Checkpoints A–F have passed and have records.
4. Every expected value in §F.5.2 and every negative result in §F.5.3 has been reproduced by the machine and independently verified by ChatGPT.
5. The complete regression suite (`run_all_checks.py`) passes in repeated fresh processes on at least two environments, with matching fingerprints.
6. Every `MachineReport` names its assumptions (A1–A6) and limitations.
7. No empirical conclusion about music, emotion or stories is drawn, and the machine's documentation says so (06 §13).
8. No claim of a new result about the Riemann hypothesis (06 §14).
9. The record states plainly that **completing the abstract machine is not completing an audio, visual or storytelling system.**

---

### F.9 Agreement record: how this plan was reached

| # | ChatGPT first proposed | Claude proposed (accepted) | Reason |
|---|---|---|---|
| D1 | Master example begins with widths 4 and 3 from a common origin | Rows **meet**: Row 2 on [0, 4], Row 3 on [4, 10]. The common-origin case stays as component fixture M-0 | Statement 23 and 05a P7 (sequential A-then-B). An overlapping pair cannot also carry the episode skeleton. Every number ChatGPT listed still appears (M-B2, M-B3, M-B5) |
| D2 | Integer widths 4, 3, w₁ = 1 | Rational widths 2, 3/2, w₁ = 1/2. The integer version is kept as the non-injectivity twin | The assignment requires a rational-to-integer conversion without rounding. An all-integer example never tests it |
| D3 | 06 in Layer 2, 05 with 04 in Layer 3 | Layers as in §F.1.2 | 06 depends on 05, and 05 depends on 04 (README §C) |
| D4 | 06 receives "width ratios" | 06 receives integers only (N₁, m′, n′, ℓ) | Coprimality depends on the unit (03 Prop. 7.2; 03a L5) |
| D5 | "Accepted PROJECT-01 interface" | PROJECT-01's core and its round-2 improvements are accepted (ChatGPT, review 2). Published as version 1.0.0 in commit `5a4fe40` | Accuracy of the record |
| D6 | Stage D: 08 evaluates "progression" against a schedule | The training match compares the **terminal** c_j with c*; main-journey progress is a different object | 04a M5 (the race counterexamples concern main-journey progress) and M6 |
| D7 | Error representation not specified | §F.2.3: exceptions for malformed input; returned results for mathematical non-existence | README P02 requires "a distinct unconstrained/unsupported result" |

Everything else in ChatGPT's proposal (purposes, contract fields, gradual integration, coordination without central mathematics, versioning, the fallback rule and the acceptance themes) Claude agreed with, and it is incorporated above. ChatGPT accepted D1–D7 in review 2.

#### F.9.1 ChatGPT's review-2 corrections: all accepted

| # | Correction | Where applied |
|---|---|---|
| M1 | Product and coprimality identities hold only for compatible phases; N-1 has m′ = 8, n′ = 6; common period ≠ intersection | §F.3 PROJECT-03; N-1 |
| M2 | Under G-fit only group boundaries must align; sound boundaries keep exact coordinates and are reported `Aligned`/`NonAligned` | §F.3 PROJECT-04; M-C2s, M-C5, variant M′ |
| M3 | 02, 03, 04 share a group, so "layers" must be groups with an internal order | §F.1.2 |
| M4 | Explicit step index ranges; catalogue as data; three kinds of negative fixture; N-8 and N-9 are valid counterexamples; leaving the goal versus never reaching it | §F.5.1, §F.5.3, §F.3 PROJECT-07 |
| E-A to E-F | Executable safeguards | §F.2.6 |
| Phase 2 | MIDI exactness depends on the timing format; no Phase 2 work is authorized | §F.10 |

#### F.9.2 Claude's additions beyond ChatGPT's review (approved in review 3), and why

1. **A shared infrastructure package (§F.2.6 E-G.1).** ChatGPT's E-D (strict JSON rules) and E-B/E-E (safe runner, manifests) would otherwise be written once per CLI, which means ten copies. That breaks the "reuse, don't copy" rule, and if the copies drift apart, one exe could accept a float that another rejects. One small accepted package, frozen into each exe, fixes this. It holds no mathematics, so it does not change the ten-project roadmap.
2. **Treat the built exe as irreplaceable (E-G.2).** Exe builds are generally not byte-reproducible, so a lost or damaged accepted exe cannot be proven identical by rebuilding it. This turns ChatGPT's backup recommendation into a requirement, and it defines exe verification as hash plus behaviour tests, never "rebuild and compare".
3. **Folder builds (E-G.3),** to avoid a single-file exe unpacking itself into a temporary folder on every run, which is a source of slowness and antivirus trouble. To be tested on PROJECT-01, not assumed.

---

### F.10 After the abstract machine: Phase 2, toward a functional music machine (outline only)

**This is a possible future direction only. No Phase 2 implementation is authorized; it needs separate planning and the Author's authorization (README §C, PROJECT-10 scope). It changes nothing in the ten-project roadmap. The abstract engine does not establish the empirical validity of any musical hypothesis.** It answers the Author's question of how the many small projects end up as one working music machine.

The idea: the abstract machine becomes the **engine**, and each Phase 2 project is a thin adapter around it that brings in data or shows results. The engine's mathematics is not modified. Exact data come first, and real audio comes last, because real audio raises the open approximate-fit problem and because sound output crashed in the old project.

| Proposed | Small project | What it adds | Why in this order |
|---|---|---|---|
| P2-01 | Symbolic piece file | a plain text format for a piece (rows, groups, sounds, exact rational times, finish, terminal end, journey data). It is read, validated and passed to PROJECT-10 | lets the Author write real pieces by hand; exact, no audio |
| P2-02 | Visual score | static SVG drawing of Rows 2 and 3, the merged columns, Row 1 and the terminal 2D graph (Statement 30) | the "visual music machine", standard library only |
| P2-03 | MIDI import | MIDI note timings are integer ticks, so they are exact **in ticks**. Converting to time is exact only for the supported formats: metrical timing (ticks per quarter note) with tempo in whole microseconds per quarter gives rational seconds; SMPTE timing must be handled separately. Tempo changes must be applied exactly. Row and group assignment is still supplied by the user | real music without approximation, within those formats |
| P2-04 | Group discovery (research) | suggests groups and repeats (old JOB-04 had documented limitations) | must first be defined mathematically using the Fallback Method |
| P2-05 | Sound output | renders a symbolic piece to a simple WAV | last of the exact projects, isolated, with a strict reliability gate because of the earlier WAV crash |
| P2-06 | Audio recordings | timings measured from audio | *I guess* this needs a mathematical study of approximate fit (open problem 1) before any code, and it may stay out of scope |

---

### F.11 Engineering decisions

| # | Decision | Rule | Status |
|---|---|---|---|
| E-1 | Coordinate types | `int` and `Fraction` only; everything else is `UnsupportedInput` | accepted |
| E-2 | Errors versus results | as in §F.2.3, with the three fixture kinds of §F.5.3 | accepted |
| E-3 | Canonical lattice offset | 0 ≤ φ < w | accepted |
| E-4 | Where `RowData`, `Interval`, `Lattice` and `UnsupportedInput` live | PROJECT-02, imported by later components | accepted |
| E-5 | Fit mode | required argument, no default | accepted |
| E-6 | Piece endpoints | must lie on Λ₁ | accepted as a modelling restriction |
| E-7 | Shape classes | exclusive: AFFINE, CONVEX (non-affine), CONCAVE (non-affine), MIXED | accepted |
| E-8 | Phase assignment of journey steps | supplied explicitly as data, with Row 1 index ranges | accepted |
| E-9 | Fixtures and checkpoint tests | `master_example/` (data and tests only) | accepted |
| E-10 | Versions | interface version in each `INTERFACE.md`; 1.0.0 on acceptance | accepted |
| E-11 | Root runner | `run_all_checks.py` added at checkpoint A | accepted |
| E-12 | Review handoff | one `CHATGPT_REVIEW.zip`, deleted and rebuilt for every deliverable | accepted |
| E-13 | One exe per project (**Author's decision**) | §F.2.6 | accepted |
| E-14 | Packaging tool | PyInstaller, build-time only, pinned, separate build environment | **approved by the Author** (2026-11-27); exact versions verified before installation |
| E-15 | Exchange format | §F.2.6 E-D | accepted, with ChatGPT's extra validation |
| E-16 | Where exes live | `dist/projectNN/vX.Y.Z/` plus backups (§F.2.6 E-A) | accepted, with backup protection |
| E-17 | PROJECT-01 exe | publish 1.0.0 first; then `cli.py` and exe as reviewed 1.1.0, `core.py` unchanged | accepted |
| E-18 | Shared infrastructure package | `machine_exchange/` and `machine_runner/`, accepted before PROJECT-01 1.1.0 (§F.2.6 E-G.1) | approved (ChatGPT review 3) |
| E-19 | Exe artifact is irreplaceable | backup mandatory; verification = hash + exe tests, never rebuild-and-compare (E-G.2) | approved (ChatGPT review 3) |
| E-20 | Build form | folder build (`--onedir`) preferred; both tried on PROJECT-01 (E-G.3) | approved (ChatGPT review 3) |
| E-21 | Backup locations | one folder outside the repository, plus an off-machine copy chosen by the Author | the Author's choice; private paths are not recorded in the repository |


## G. Row-and-column architecture (approved baseline)

**Status: approved for staged implementation** (ChatGPT, review of architecture revision 9; the Author's direction). It is the specification that every remaining executable, every job and the universal sorter (INFRA-03) must follow. **INFRA-03 is built and frozen** (fingerprint `e24a99c1…5dd7`, §G.2). **PROJECT-01 1.1.0 and PROJECT-02 1.0.0 are accepted and published.** PROJECT-02's publication commit is `6ce4845ca44002ee6d00d231d13ab3ce54bca9a6` (completion record §15). **PROJECT-03 1.0.0 is accepted and published.** Its publication commit is `7c20667b8b69d644f817a9ac45f4b2ea555969ed` (completion record §12). **PROJECT-04 version 1.0.0 is accepted and published.** Its publication commit is `47bdb9fd2160455141330e720f58debefccdc775` (completion record §10). **PROJECT-05 version 1.0.0 is accepted and published.** Its publication commit is `9ff243f9614d5affa33a11f7cde505b9ed144f02` (completion record §10). **PROJECT-06 version 1.0.0 is accepted and published.** Its publication commit is `1e9965d58d377218d33ccd6e437506be2f38d09d` (completion record §11). **PROJECT-07 version 1.0.0 is accepted and published.** Its publication commit is `5fc4ce7e67d99dd4fa45fe330d5939ef1a9cd02a` (completion record §9). **PROJECT-08 version 1.0.0 is accepted and published.** Its publication commit is `d48ddb3e790cca64badd071fc7af748dc8aae522` (completion record §9). **PROJECT-09 version 1.0.0 is accepted and published.** Its publication commit is `8971a7d33c1a05a1b6215637c89717300e45e4e7` (completion record §9). PROJECT-10 Stage 1, the scheduling core, is accepted and committed as `d6c342b2a9528860dc15f06a482fbf8c1c3ad9a6`. Stage 2, the production machine, is prepared for review. It is not committed, not packaged as an executable, and not §F.8 acceptance. Portability of the PROJECT-02, PROJECT-03, PROJECT-04, PROJECT-05, PROJECT-06, PROJECT-07, PROJECT-08, and PROJECT-09 executables to other Windows computers has not been established.

**Status markers:** **[A]** accepted and published · **[R]** implemented, accepted in review, not yet published · **[P]** planned, specified here only. **Verification states:** *specified* (in this section) · *implemented* (tests exist) · *verified* (tests pass and are independently reviewed).

**Precedence:** where this section and §F differ, **this section governs**, because it is the later agreed refinement. The corrections it made to §F are applied there too: the master-example sounds (AR-1) in §F.5, the dependency edges (AR-9) in §F.1.1, and the sequence in §F.0. Within this section, `§G.x` refers to its own subsections, and references such as `06 §3` refer to the embedded study (section H).

The Author's method, in brief: **describe the mathematics, the rows, the columns and their relationships; agree on them; then write code that references them.** One universal sorter, following approved rules, organizes the data of every executable into independently owned job sections, kept as separate sealed files.

### G.0 How to read this document

| § | Contents |
|---|---|
| 1 | Universal rules: table format, column types, **coordinate systems and units**, **source references**, order, absence |
| 2 | Master executable table |
| 3 | Dependency kinds and the dependency table (reconciled) |
| 4 | Shared infrastructure as tables; the common command contract; **§G.4.4 the universal tagged-data sorter (INFRA-03)** |
| 5 | PROJECT-01 … PROJECT-10: **for every command a request bundle and a result bundle**, then tables A–G |
| 6 | Integration table: every DATA edge with complete source and destination fields |
| 7 | The master example as tables, through all ten projects, plus the coordinate fixtures |
| 8 | Negative fixtures and valid counterexamples: each with its request bundle |
| 9 | Architecture verification: the nine checks plus the completeness checks |
| 10 | Cross-reference of the historical 24 jobs |
| 11 | Decisions AR-1 … AR-16 and their status |
| 12 | How code and tests reference this architecture |
| 13 | Changes from revision 1 |

---

### G.1 Universal rules

#### G.1.1 How every table is specified

Every table has an **ID** (`P02.T.Boundary`) and a **row statement** ("one row = …"). Columns are given as:

| Column | Type | Unit | Req | Key | Meaning and constraints |
|---|---|---|---|---|---|

- **Req:** **R** required · **O** optional (with the condition for presence) · **C** conditional (present iff the stated condition holds).
- **Key:** **PK** primary-key part · **FK→T** foreign key into table T of the same document.

Uniqueness = the primary key. Invariants are listed in the table's verification category (E).

**On the wire,** a table is a JSON list of tagged row objects inside a `machine_exchange` document. A command's request or result is **one bundle object** whose fields are its tables and scalar parameters (§G.4.3). **In CSV** (inspection only), the same columns appear in the same order. JSON is authoritative; CSV explains.

#### G.1.2 Column types

| Type | Wire | Python | Meaning / constraint |
|---|---|---|---|
| `ID` | string `[A-Za-z0-9][A-Za-z0-9_.-]*`, at most 64 characters | `str` | an identifier |
| `RUN` | string, 32 lowercase hex | `str` | an INFRA-02 `run_id` |
| `SHA` | string, 64 lowercase hex | `str` | a SHA-256 digest |
| `VER` | string `X.Y.Z` | `str` | a semantic version |
| `NAT` | JSON integer ≥ 0 | `int` | |
| `POS` | JSON integer ≥ 1 | `int` | |
| `INT` | JSON integer | `int` | |
| `RAT` | canonical fraction string | `Fraction` | |
| `TIME` | `RAT` | `Fraction` | an absolute time coordinate (§G.1.3) |
| `WIDTH` | `RAT` > 0 | `Fraction` | |
| `OFFSET` | `RAT`, 0 ≤ φ < its width | `Fraction` | |
| `HEIGHT` | `RAT` in [0, 1] | `Fraction` | |
| `BOOL` | `true`/`false` | `bool` | never an integer |
| `ENUM(…)` | listed strings | `str` | closed set |
| `TEXT` | string | `str` | safe-escaped free text |
| `LIST⟨T⟩` | ordered JSON array | `list` | only where order is part of the value |
| `KEY` | `LIST⟨KeyPart⟩` | `list` | a typed primary-key value (§G.1.4) |

Rationals are always strings; no floats anywhere.

#### G.1.3 Coordinate systems and units (AR-14)

**Rule U1.** A column's unit is part of its meaning. Two columns are compared or combined only when their units are equal or a named conversion below exists.
**Rule U2.** Counts with the same unit but different meanings (N₁ terminal count, ℓ cycle count, m′ and n′ row-unit counts) are never compared without a stated assumption.

| Unit | Kind | Meaning | Conversion from absolute time t (exact; `off-grid` if not an integer) |
|---|---|---|---|
| `u` | coordinate | absolute time in the piece's abstract unit | — |
| `nat(L)` | index | **native lattice index** on lattice L = (φ_L, w_L) | i = (t − φ_L)/w_L |
| `abs1` | index | **absolute Row 1 index** on Λ₁ = (φ₁, w₁) | i_abs(t) = (t − φ₁)/w₁ |
| `piece` | index | **local piece column index** (0 at the piece start a) | i_piece(t) = i_abs(t) − i_abs(a) |
| `term` | index | **local terminal index** (0 at the terminal start t_s) | i_term(t) = i_abs(t) − i_abs(t_s) |
| `cols1` | count | a number of Row 1 columns (a difference of `abs1` indices; origin-free) | — |
| `cols(L)` | count | a number of columns of L | — |
| `unit(N)` | index/count | units of a chain [N] (PROJECT-01) | — |
| `level` | index | levels 0 … J | — |
| `transition` | count | transitions | — |
| `step` | index/count | steps of a story path | — |
| `—` | none | dimensionless | — |

All conversions from `u` go through **`P02.OP.INDEX`** (§G.5.2), the only u → integer function. `piece` and `term` indices are differences of `abs1` indices and are never used as `abs1` values (fixtures S-1, S-2 in §G.7.3 exercise this).

#### G.1.4 Identity and source references (AR-13)

**Within a document,** every table has a primary key (possibly composite). **A typed key value** is written `KEY`, a list of `KeyPart` rows in primary-key column order:

`X.T.KeyPart`: one row = one primary-key column of one key value.

| Column | Type | Unit | Req | Key | Meaning and constraints |
|---|---|---|---|---|---|
| `column` | ID | — | R | | the primary-key column name |
| `int` | INT | — | C | | present iff that column's type is integer-like |
| `rat` | RAT | — | C | | present iff that column's type is rational-like |
| `text` | TEXT | — | C | | present iff that column's type is string-like (ID, ENUM, …) |

Exactly one of `int`, `rat` and `text` is present.

**Across documents,** a derived row is linked to the rows it came from by a relationship table that every result bundle may contain:

`X.T.SourceRef`: one row = one link from one row of this document to one source row. **Primary key: `ref_id`** (an ID). The full tuple (`derived_table`, `derived_key`, `role`, `source_document_sha256`, `source_table`, `source_key`) must be **unique** (corrected in revision 4, R2-1: the earlier three-column key collided when one role had several sources).

| Column | Type | Unit | Req | Key | Meaning and constraints |
|---|---|---|---|---|---|
| `ref_id` | ID | — | R | PK | |
| `derived_table` | ID | — | R | | a table of this document |
| `derived_key` | KEY | — | R | | its row's primary key |
| `role` | ID | — | R | | why the source is used (for example `lattice_a`) |
| `origin` | ENUM(fixture, upstream) | — | R | | `fixture`: supplied by the person or test; `upstream`: an earlier run's published output |
| `source_document_sha256` | SHA | — | R | | the exact source document's bytes (fixture file or published output) |
| `source_run` | RUN | — | C | | present iff origin = upstream |
| `source_table` | ID | — | R | | |
| `source_key` | KEY | — | R | | |

- A row with **no** SourceRef rows is **locally produced** by this run.
- A derived row may have **several** SourceRef rows (several roles, or several sources for one role).
- Request bundles carry the same table, so an executable knows the provenance of every input row and copies it forward. Result rows derived from input rows get SourceRef rows pointing at **the original sources**, not at the intermediate request document.

**Reference rules** (checked by PROJECT-10 on every edge, and by tests):

| ID | Rule |
|---|---|
| X.V1 | the source document's SHA-256 equals `source_document_sha256`; for `upstream`, that document is the published output of `source_run` (INFRA-02 publication check passed) |
| X.V2 | `source_table` exists in that document's schema, and exactly one row of it has `source_key` (existence and uniqueness) |
| X.V3 | every value the destination copied from the source row equals the source value exactly (copied-value equality) |
| X.V4 | each KeyPart's value kind matches the source table's key column type |

#### G.1.5 Order

Order is explicit: either a `LIST⟨T⟩` column, when order is part of the value, or an `*_index` NAT column from 0 plus a uniqueness condition. Rows appear on the wire sorted by primary key unless stated otherwise.

#### G.1.6 Absence and non-existence

- **JSON `null` is never used;** an optional column is absent.
- **Mathematical non-existence** is a row with a `status` ENUM and a `reason`, never a missing row or an exception, and never replaced by a number.
- **Malformed input** is an error document (exit 2) plus a problems CSV.
- **Conditional columns** state exactly which status values they appear with (for example `P04.T.TerminalSpan`).

---

### G.2 Master executable table

| ID | Purpose | Commands | Request → result bundles | Upstream (kind) | Downstream | Bundled | Interface / artifact | Verification state | Status |
|---|---|---|---|---|---|---|---|---|---|
| INFRA-01 | exact documents; problem reports | library | — | — | all | — | 1.0.0 / bundled | verified | **[A]** `adada2c` |
| INFRA-02 | verified isolated runs; rows; publication | library | — | INFRA-01 | P10, tests | INFRA-01 | 1.0.0 / bundled | verified (independent Linux regression: 162 tests, 159 passed, 3 skipped) | **[A]** `a46656a` |
| INFRA-03 | universal tagged-data sorter + rule checker (Author's proposal, §G.4.4) | library (`check`, `sort`, `tag`, `route`, `assemble`, `store`, `load`) | §G.4.4 | INFRA-01; uses INFRA-02 for routing published outputs | all executables' CLIs; P10 | INFRA-01, INFRA-02 | rule language 1.1.0; frozen code fingerprint `e24a99c1…5dd7` (§G.4.4.14) / bundled | verified (independent Linux regression: 405 tests, 402 passed, 3 skipped) | **[A]** frozen, `c35056c` |
| PROJECT-01 | ordered units, partitions | `describe`, `equal-partitions`, `refine`, `join-meet`, `count` | §G.5.1 | — | 02, 03, 05, 06, 07, 09 | INFRA-01, INFRA-02, INFRA-03 | core 1.0.0 **[A]**; CLI 1.1.0 **[A]** `62f7292`; executable 1.1.0 **[A]** (built from `62f7292`; manifest `e0436267…5427`, trusted records index `e5b42e21…113a`; two backups verified at the 2026-11-28 acceptance and a restore test passed; the local backup was later recovered from the external copy after it was absent) | core and CLI verified (independent Linux regression of the source: 485 tests, 468 passed, 0 failures) | core, CLI and executable 1.1.0 **[A]**, fully accepted and frozen |
| PROJECT-02 | uniform fitting (Stage A) | `fit-rows`, `fit-set`, `skeleton` | §G.5.2 | 01 (BUNDLED, skeleton only) | 03, 04 | 01, INFRA-01 | core and CLI 1.0.0 **[A]**; executable 1.0.0 **[A]** built from `c1c59fd` (manifest `52ee92ba…b9e4`, trusted records index `e1da95da…5992`, supplemental index `a54e9f42…0d92`), published in `6ce4845` | core, CLI and executable verified. Independent Linux regression: 94 executions, 87 passed, 7 method skips. Native Windows execution was on this Windows 11 AMD64 computer only | **[A]** accepted and published |
| PROJECT-03 | merger, cycles (Stage B) | `merge` | §G.5.3 | 02 (BUNDLED + DATA), 01 (BUNDLED) | 04, 06, 09 | 01, 02, INFRA-01 | interface 0.2.0; artifact 1.0.0 **[A]** built from `fb3c0f5` (manifest `12eaf1e4…a370`, trusted records index `97f8f76d…f8ff`, preserved seven-record index `90a5eaee…9a8a`), published in `7c20667` | core, CLI and executable verified on this Windows 11 AMD64 computer. Independent Linux regression of archive `ea7cc9a2`: seven suites, 637 executions, 608 passed, 29 method skips, 4 class skips, 0 failures | **[A]** accepted and published |
| PROJECT-04 | Row 1, terminal span (Stage C) | `row1` | §G.5.4 | 02 (BUNDLED + DATA), 03 (DATA) | 05, 06, 07, 09 | 01, 02, INFRA-01 | interface 0.2.0; artifact 1.0.0 **[A]** built from `52acc2f6` (manifest `8ba70042…5891`, trusted records index `045c2e09…f16d`, preserved seven-record index `a25da366…f894`), published in `47bdb9f` | core, CLI and executable verified on this Windows 11 AMD64 computer. Independent Linux regression of archive `0f8d3388`: eight suites, 710 executions, 39 skip records including class-level skips, 0 failures | **[A]** accepted and published |
| PROJECT-05 | trajectories (Stage D) | `trajectory`, `refine`, `census` | §G.5.5 | 01 (BUNDLED), 04 (DATA) | 06 (VERIFY), 07, 08, 09 | 01, INFRA-01 | interface 0.2.0; artifact 1.0.0 **[A]** built from `18f59f5` (manifest `eb71a1d9…8826`, trusted records index `73f5d141…c5f0`, preserved seven-record index `dcbd2468…68fd`), published in `9ff243f` | core, CLI and executable verified on this Windows 11 AMD64 computer. Independent Linux regression of archive `1c858dd7`: nine suites, 789 executions, 45 skip records including class-level skips, 0 failures | **[A]** accepted and published |
| PROJECT-06 | divisibility, counting | `arithmetic` | §G.5.6 | 01 (BUNDLED), 03 (DATA), 04 (DATA), 05 (VERIFY) | 09 | 01, INFRA-01 | interface 0.2.0; artifact 1.0.0 **[A]** built from `fa94a54` (manifest `06f105df…c189`, trusted records index `c0ddfc37…ef5a`, preserved seven-record index `dfa6392f…7b26`), published in `1e9965d` | core, CLI and executable verified on this Windows 11 AMD64 computer. Independent Linux regression of archive `72f4d502`: ten suites, 848 executions, 51 skip records including class-level skips, 0 failures | **[A]** accepted and published |
| PROJECT-07 | journeys, episode | `journey` | §G.5.7 | 01 (BUNDLED), 04 (DATA), 05 (DATA) | 08, 09 | 01, INFRA-01 | interface 0.2.0; artifact 1.0.0 **[A]** built from `4e40aaf` (manifest `13017c1c…2028`, trusted records index `f8444516…d122`, preserved seven-record index `3193b9a6…bf36`), published in `5fc4ce7` | core, CLI and executable verified on this Windows 11 AMD64 computer. Independent Linux regression of archive `376e153d`: eleven suites, 919 executions, 57 skip records including class-level skips, 0 failures | **[A]** accepted and published |
| PROJECT-08 | outcomes, catalogue | `outcome`, `catalogue` | §G.5.8 | 05 (DATA), 07 (DATA) | 09 | INFRA-01 | interface 0.2.0; artifact 1.0.0 **[A]** built from `76d587a` (manifest `f1b8cc29…6ce7`, trusted records index `d59eb16a…a9b7`, preserved seven-record index `abbd1441…9141`), published in `d48ddb3` | core, CLI and executable verified on this Windows 11 AMD64 computer. Independent Linux regression of archive `9a46eda4`: twelve suites, 990 executions, 63 skip records including class-level skips, 0 failures | **[A]** accepted and published |
| PROJECT-09 | correspondences, losses | `project`, `correspond`, `losses` | §G.5.9 | 01 (BUNDLED), 01–08 (DATA) | 10 | 01, INFRA-01 | interface 0.2.0; artifact 1.0.0 **[A]** built from `932d5fa` (manifest `17d95364…fbee`, trusted records index `d87f2836…e503`, preserved seven-record index `1e3f8c9f…293b`), published in `8971a7d` | core, CLI and executable verified on this Windows 11 AMD64 computer. Independent Linux regression of archive `7f543f65`: thirteen suites, 1,059 executions, 69 skip records including class-level skips, 0 failures | **[A]** accepted and published |
| PROJECT-10 | coordination; machine report | `machine` | §G.5.10 | 01–09 (subprocess) | — | INFRA-01, INFRA-02, INFRA-03 | 1.0.0 [P]; Stage 1 accepted; Stage 2 prepared for review | fixture M published P01–P08, the skeleton, the catalogue, correspond and project; losses is not-run | [P] Stage 2 prepared for review; not §F.8 acceptance |

---

### G.3 Dependency kinds and dependency table (reconciled with §G.2 and §G.6)

| Kind | Meaning | Mechanism |
|---|---|---|
| **BUNDLED** | imports the upstream package's code | frozen copy inside the exe |
| **DATA** | consumes rows of another executable's published run | PROJECT-10 edge (§G.6) with SourceRef rows |
| **VERIFY** | a cross-component relationship checked in tests and checkpoints only | no runtime call |
| **subprocess** | PROJECT-10 runs the executable | INFRA-02 |

| From → to | Kind | What crosses | §G.6 edges |
|---|---|---|---|
| 01 → 02 | BUNDLED | `SegmentedChain` for `skeleton` only (AR-12); the fitting itself does not use 01 | — |
| 01 → 03 | BUNDLED | `SegmentedChain`, `join` (union) | — |
| 02 → 03 | BUNDLED + DATA | `Lattice`, `index_of` (code); Fit and Lattice rows (data) | I-01, I-02 |
| 02 → 04 | BUNDLED + DATA | `index_of`, row model (code); Row, Sound, Group, Boundary, Fit (data) | I-04 |
| 03 → 04 | DATA | M1 | I-03 |
| 01 → 05 | BUNDLED | `SegmentedChain` | — |
| 04 → 05 | DATA | TerminalSpan | I-05 |
| 01 → 06 | BUNDLED | equal partitions | — |
| **03 → 06** | **DATA** (AR-9) | RowUnits, M2 | I-08 |
| **04 → 06** | **DATA** (AR-9) | TerminalSpan.n1 | I-09 |
| 05 → 06 | **VERIFY** (AR-9) | affine structures ↔ census | — |
| 01 → 07 | BUNDLED | episode chain | — |
| 04 → 07 | DATA | TerminalSpan, GroupSpan (one producer; P07 computes Phase) | I-06 |
| 05 → 07 | DATA | Curve, Knot | I-07 |
| 05 → 08 | DATA | Curve (composition) and Shape | I-10 |
| 07 → 08 | DATA | Journey, Episode | I-11 |
| 01 → 09 | BUNDLED + DATA | chains for projections (code); P01 CountResult (data, `correspond`) | I-20 |
| 02, 03, 04, 05, 06, 07, 08 → 09 | DATA | Sound (02); Union + Chain (03); Row1 (04); census (05); arithmetic rows (06); Episode, skeleton Chain, Phase, State, Edge, Goal, Journey (07); Outcome (08); each edge has one producer, assembled per request | I-12 … I-15, I-17 … I-19, I-21 |
| 01–09 → 10 | subprocess | runs | I-16 |
| INFRA-03 → every executable's CLI, P10 | BUNDLED | the sorter, generated schemas, rule checker (§G.4.4) | all edges, as EdgeRule rows |

Every edge goes from a lower to a higher project number, so there are **no cycles**.

---

### G.4 Shared infrastructure as tables

#### G.4.1 INFRA-01 **[A]**

| Table | One row = | Columns |
|---|---|---|
| `X.T.Document` | one exchange document | `format` · `format_version` · `schema` · `schema_version` · `payload` · `provenance` (O) |
| `X.T.Provenance` | a producer statement | `producer` (component, interface_version, artifact_version) · `inputs` LIST⟨(name, sha256)⟩ |
| `X.T.Error` | one rejection | `category` · `kind` (14 kinds) · `message` · `location` · `line`, `column` (O) |
| `X.T.Problem` (CSV) | one located problem | `role`, `kind`, `line`, `column`, `path`, `text`, `message` |
| `X.T.KeyPart`, `X.T.SourceRef` | §G.1.4 | **new in this architecture:** a shared schema to be defined in each project's registry (a reserved table name); no change to INFRA-01 |

#### G.4.2 INFRA-02 **[A]** (`a46656a`)

| Table | One row = | Primary key | Other columns |
|---|---|---|---|
| `R.T.ApprovedArtifact` | one approved executable | `component` | versions, paths, `manifest_sha256` |
| `R.T.ArtifactFile` | one artifact file | (`component`, `artifact_version`, `path`) | `size`, `sha256` |
| `R.T.Invocation` | one question (sealed before running) | `run_id` | component, versions, command, both manifest digests, input digest |
| `R.T.Result` | one answer (sealed after verification and recording) | `run_id` (FK→Invocation) | the invocation columns, output digest, exit code, status, completion flags, record digest |
| `R.T.Finding` (CSV) | one artifact or run problem | (`run_id`, row number) | `source`, `kind`, `path`, `detail` |
| `R.T.PublicationCheck` (CSV) | one of the 23 comparisons | (`run_id`, `field`) | `expected`, `actual`, `match`, `reason` |

Status ENUM (10 values) as in INFRA-02; only `ok` with an intact sealed row is publishable.

#### G.4.3 Common command contract

| Item | Rule |
|---|---|
| invocation | `projectNN.exe <command> --input <dir>/input.json --output <dir>/output.json` |
| request document | schema `projectNN.io` 1.0.0; payload = the command's request bundle (§G.5); fixture or coordinator-built, with a `SourceRef` table for every non-local row |
| result document, exit 0 | the same schema with provenance; payload = the command's result bundle, which includes `SourceRef` |
| exit 2 / 1 / other | error document plus problems CSV / error document if possible / crash, nothing trusted |
| bundle naming | `<Command>Request`, `<Command>Result` (for example `FitRowsRequest`) |

#### G.4.4 INFRA-03 `machine_sorter`: the universal tagged-data sorter (the Author's proposal) [A] (as of its publication commit; [R] before it)

**Idea (the Author):** tag every piece of data with what it is, hand it to **one** sorter, and let the sorter put it into the right rows and columns by following approved rules. The sorter is written and verified once. Each new kind of data needs new **rule rows**, not new sorting code.

**Status:** accepted in principle by ChatGPT (review of revision 3); this is revision 4 of the section. **Built, independently verified and frozen (2026-11-28).** How the implementation reads this section, the accepted corrections, the frozen fingerprint and the known limits are in **§G.4.4.14**, which takes precedence where the two differ in wording.

| Mechanism | Responsibility | Never does |
|---|---|---|
| **Bootstrap reader** (§G.4.4.2) | reads rule documents with a small, fixed, hand-written, independently reviewed schema | depend on the checker, the generator or the sorter |
| **Rule checker** (S.OP.CHECK) | verifies the rule tables | sort data |
| **Schema generator** (S.OP.GENERATE) | builds each project's `machine_exchange` registry from checked rules | — |
| **Sorter** (S.OP.SORT, TAG, ROUTE) | organizes tagged data into bundles and routes results between executables, reporting every rejection | mathematics; guessing, correcting, converting or overwriting |
| **Executables** (P01–P10) | mathematical operations | data organization |
| **Runner** (INFRA-02) | runs and publishes the programs | — |

**No circular dependency:** bootstrap reader → checker → generator → sorter. The sorter can *also* sort rule documents through a meta rule set describing the rule tables. That is only a **cross-check** (S.V10), never the trusted path.

**Built on, not duplicating:** INFRA-01 provides every document, exact number, canonical form and error; INFRA-02 provides every run and publication.

##### G.4.4.1 The data flow

```
raw data ──tag──▶ tagged records ──SORT (request rules)──▶ request bundle ──▶ executable (math)
                                                                                 │
  next request ◀──SORT◀──ROUTE (edge rules: select, join, map)◀──TAG◀───────────┘ published result bundle
```

**Honest limit (ChatGPT):** routing replaces hand-written *data transfer* only where every transformation can be expressed in the rule language of §G.4.4.4: selection, joins, copying and key mapping. **Any computation is an operation of an executable, never of routing.** PROJECT-10 keeps hand-written *scheduling* (order, invocation, recording). Writing the routing rules for I-06 exposed one computation (step → group column ranges); it is now a P04 output table (`P04.T.GroupSpan`, §G.5.4), so that routing only copies.

##### G.4.4.2 Bootstrap schema and rule tables

The **bootstrap schema** (`machine-sorter.rules` 1.0.0; **1.1.0 as built**, with FieldConditionRule below and the additions of §G.4.4.14) is a fixed `machine_exchange` registry written by hand in INFRA-03 and reviewed on its own. It defines exactly the rule tables below. A rule document is decoded with it, then checked by S.OP.CHECK, then approved by SHA-256 in trusted configuration. Each rule table has a primary key, and **uniqueness of rule-table keys is the checker's S.K1**.

`S.T.RuleSet`: `ruleset_id`, `version` PK · `schema` ID · `schema_version` VER · `description` TEXT (O).

`S.T.TableRule`: (`ruleset_id`, `version`, `table`) PK · `architecture_id` ID (for example `P02.T.Sound`) · `row_statement` TEXT · `key_columns` LIST⟨ID⟩ (non-empty; their order is the key order) · `producers`, `consumers` LIST⟨ID⟩.

`S.T.ColumnRule`: one row = one column of one table; its **cell tag is `<table>.<column>`**.

| Column | Type | Req | Meaning |
|---|---|---|---|
| (`ruleset_id`, `version`, `table`, `column`) | | PK | |
| `rule_id` | ID | R, unique | for example `P02.R.Sound.end` |
| `position` | NAT | R | column order (unique within the table) |
| `type` | ENUM(§G.1.2 types) | R | `OFFSET` is not used here: the offset range is a relation rule (below), because it depends on another column |
| `list_item_type` | ENUM(§G.1.2 scalar types) | C: type = LIST | lists hold scalars only; no lists of lists, no objects in lists. **The only structured column type is `KEY`** (a list of KeyPart rows, §G.1.4); the bootstrap schema, the generator and the sorter support it directly. Typed literal values inside rule tables (condition values, routing filters) are written as `S.T.Literal` rows: exactly one of `int`, `rat`, `text`, `bool` (revision 5) |
| `unit` | ENUM(§G.1.3 units) | R | |
| `presence` | ENUM(required, optional, conditional) | R | key columns are required |
| `is_key` | BOOL | R | iff the column is in `key_columns` |
| `enum_values` | LIST⟨TEXT⟩ | C: type = ENUM | |
| `constraints` | LIST⟨ID⟩ | R | from the closed catalogue S.C (may be empty) |

`S.T.ForeignKeyRule`: one row = **one whole relationship**, whatever its number of columns.

| Column | Type | Req | Meaning |
|---|---|---|---|
| (`ruleset_id`, `version`, `fk_id`) | | PK | |
| `table` | ID | R | the referencing table |
| `columns` | LIST⟨ID⟩ | R | ordered referencing columns (they may be key columns) |
| `target_table` | ID | R | |
| `target_columns` | LIST⟨ID⟩ | R | must equal the target's `key_columns` in order; equal types and units |
| `presence` | ENUM(required, optional) | R | optional: if all referencing columns are absent, there is no check; partly absent is a `bad-reference` |
| `scope` | ENUM(same-bundle, upstream, either) | R | where the target row may be: this bundle, an upstream published document through SourceRef, or either |

**The whole tuple must match one target row.** With target keys (R2, 0) and (R3, 1), the reference (R2, 1) is refused, even though R2 and 1 each appear somewhere (acceptance example E-S9).

`S.T.ConditionRule`: (`ruleset_id`, `version`, `table`, `column`) PK · `when_column` ID · `when_values` LIST⟨TEXT⟩. The column is **present iff** `when_column`'s value is in the list and **absent otherwise**. Values are typed: ENUM values verbatim, BOOL as `true`/`false`. Conditions may depend on conditional columns, but the dependency graph must be **acyclic** (S.K5).

`S.T.RelationRule`: one row = one comparison between two columns of the same row.
- (`ruleset_id`, `version`, `table`, `relation_id`) PK · `left` ID · `op` ENUM(lt, le) · `right` ID.
- Both columns must have the same rational type and unit.
- Example: `Lattice`: offset `lt` width, with offset ≥ 0 by `S.C.nonneg`.
- This makes the OFFSET range explicit (ChatGPT). Relations are structural comparisons only, never mathematical derivations.

`S.T.BundleRule`: one row = one field of one bundle.

| Column | Type | Req | Meaning |
|---|---|---|---|
| (`ruleset_id`, `version`, `bundle`, `field`) | | PK | |
| `field_kind` | ENUM(table, scalar) | R | |
| `table` | ID | C: table | **each table appears in at most one field of a bundle** (S.K6), so a row's field is determined by its table |
| `scalar_type`, `scalar_unit` | ENUM | C: scalar | for example `CountRequest.n`: POS, `unit(n)` |
| `presence` | ENUM(required, optional, conditional) | R | `conditional`: rule language 1.1.0, governed by one FieldConditionRule row |
| `min_rows`, `max_rows` | NAT | C: table (max optional) | |

`S.T.FieldConditionRule` (rule language 1.1.0, CR-07): (`ruleset_id`, `version`, `bundle`, `field`) PK · `when_field` ID · `when_column` ID (O) · `when_values` LIST⟨TEXT⟩. A **whole bundle field** (a table or a scalar) of presence `conditional` is **present iff** its controller's value is in `when_values`.
- **The controller** is a scalar field of the same bundle (`when_column` absent), or the column `when_column` of a table field with `max_rows` 1. Its type is ENUM or BOOL (`true`/`false` as text).
- **True → present** (a present empty table counts as present); **false → absent** (no records at all). When present, the field's own `min_rows` and `max_rows` apply.
- **A missing or ambiguous controller** is refused (`condition`). Exception, the chained case: a controller that is itself a conditional field and correctly absent makes the dependent field absent. A rejected controller value is not judged again (no cascade).
- **Enforced on the complete request only** (SORT step 10), never on one contribution. Generated schemas allow conditional fields to be absent.
- **Checker:** S.K6 codes `not-conditional-field`, `missing-field-condition`, `unknown-controller`, `controller-not-singleton`, `bad-controller-type`, `bad-controller-value`, `field-condition-cycle`; S.K10 `field-condition-mismatch` against the reference table `ArchFieldCondition`.
- **Combined conditions** (for example P03 `union`: M2 exists **and** a given cycle start is shared) are computed by the executable as one status value, which the sorter then checks. No mathematics is in the sorter.

**Closed constraint catalogue S.C** (single values only): `S.C.nonneg`, `S.C.nonzero`, `S.C.unit-interval`, `S.C.nonempty-list`, `S.C.strictly-increasing`, `S.C.unique-elements`. None has parameters in 1.0.0. The checker verifies applicability: numeric constraints on numeric types; list constraints on LIST. **Mathematical invariants are not here;** they belong to each executable's category E.

##### G.4.4.3 Tagged records: five record kinds

**Destination identity (ChatGPT C).** Because each table appears in at most one bundle field, the identity of a row is (`table`, `key`) and of a cell (`table`, `key`, `column`); the field follows from BundleRule. Records therefore carry no `bundle_field` column, so it can never disagree with the rule.

`S.T.TaggedDocument` (schema `machine-sorter.tagged` 1.0.0): `ruleset_id`, `ruleset_version`, `ruleset_sha256` · `bundle` ID · `records`: TaggedRecord · `sources`: SourceRef.

`S.T.TaggedRecord`: one row = one record.

| Column | Type | Req | Meaning |
|---|---|---|---|
| `record_id` | ID | R PK | |
| `kind` | ENUM(cell, row, scalar, empty-table) | R | see the table below |
| `tag` | ID | R | cell: `<table>.<column>`; row and empty-table: `<table>`; scalar: `<bundle>.<field>` |
| `key` | KEY | C: cell, row | typed key values in key order |
| `int` / `rat` / `text` / `bool` / `list` | per type | C: cell, scalar | exactly one, matching the rule's type; a `list` holds scalars of `list_item_type` and **may be empty** |
| `unit` | ENUM(§G.1.3) | C | iff the rule's unit ≠ `—`; must equal it |
| `source_refs` | LIST⟨ID⟩ | O | `ref_id`s of SourceRef rows to attach to the destination row |

| Kind | Represents | Rules |
|---|---|---|
| **cell** | one non-key value of one row | the key comes from `key`; **key columns are never sent as cells** (`key-tagged`) |
| **row** | a row's existence | required for tables whose columns are all key columns (P07 Edge, Goal, State); allowed for any table; a row is created by any of its cells, or by a row record |
| **scalar** | a bundle scalar field | for example `CountRequest.n` = 6 |
| **empty-table** | a table field present with **zero rows** | it is a `cardinality` error to combine it with rows of the same table |
| *(no record)* | an **absent** optional field | an absent required field is a `cardinality` error, even when its `min_rows` is 0: zero rows must be stated with an empty-table record |

**An empty list is not an empty table:** `fit-set` with no boundary points is one BoundarySet row whose `points` cell is the empty list `[]` (E-S10). **Nesting:** bundle → field (table or scalar) → rows → cells (scalar, list of scalars, or KEY). There is nothing deeper; relationships between rows are foreign keys, never nesting.

`X.T.SourceRef` **(corrected in this revision):** it gains `ref_id` ID as its **primary key**, with the full tuple (`derived_table`, `derived_key`, `role`, `source_document_sha256`, `source_table`, `source_key`) **unique**. Revision 2 used (`derived_table`, `derived_key`, `role`) as the key, which collided when one role had several sources (inferred finding R2-1).

##### G.4.4.4 Routing rules (select, join, map)

An edge is an **ordered relational pipeline** over **one** producer's published result bundle. It produces a **contribution**: validated tagged records for one planned consumer stage. A consumer request may need contributions from several edges, and from the fixture; they are **assembled** and only then sorted as a whole (S.OP.ASSEMBLE, below).

**One producer per edge** (revision 6). An edge never joins across documents. Information from several producers arrives as several edges, and any combination is an operation of the consuming executable. I-06 and I-18 are re-specified in this form (§G.6).

| Table | One row = | Columns |
|---|---|---|
| `S.T.Edge` | one edge | `edge_id` PK (I-xx) · `from_ruleset`, `from_bundle` (exactly one producer bundle) · `to_ruleset`, `to_bundle` |
| `S.T.EdgeStep` | one pipeline step | (`edge_id`, `pipeline` ID, `step` NAT) PK · `op` ENUM(start, join, filter, expect, status) · `table` (start, join) · `on_left`, `on_right` LIST⟨ID⟩ (join; ordered `Table.column` lists; equal types and units) · `column` (filter, status) · `values` LIST⟨Literal⟩ (filter) · `cardinality` ENUM(exactly-one, zero-or-one, one-or-more, zero-or-more) (expect) · `ok_values`, `blocked_values` LIST⟨Literal⟩ (status) · `scope` ENUM(each) (status) |
| `S.T.EdgeMap` | one copied column | (`edge_id`, `pipeline`, `item`) PK · `from` (`Table.column` of the pipeline's tuples, or a key column) · `to_kind` ENUM(cell, scalar) · `to_table`, `to_column` or `to_field` · `to_key` ENUM(same-key, from-columns, fixture-qualified) · `key_columns` (C) · `role` |

An edge may have several **pipelines** (for example I-04: one each for Row, Sound and Group). Each pipeline is evaluated independently over the same producer bundle.

| Op | Effect | Failure |
|---|---|---|
| `start` | tuple set = the rows of `table` | — |
| `join` | pairs each tuple with the rows of `table` whose `on_right` values equal the tuple's `on_left` values | — (checked by a later `expect`) |
| `filter` | keeps tuples whose `column` value is in `values` (**structural selection**) | — |
| `expect` | checks the number of tuples against the cardinality: **exactly-one** (a single object), **zero-or-one** (an optional object), **one-or-more** (a non-empty collection), **zero-or-more** (a collection that may be empty) | violation → **routing-error** |
| `status` | inspects a mathematical status column **of each tuple in the current set** (`scope` = each) | any tuple in `blocked_values` → **blocked**; any value in neither list → **routing-error** |

**Mapping over collections:**
- `fixture-qualified` (corrected in revision 9) prepends the **source fixture's** `fixture_id`, taken from the trusted source context of the contribution (the P10 StagePlan row of the **producing** stage, whose fixture produced `from_run`), **not** the consumer stage's fixture. The qualifier must agree with the contribution's SourceRef chain back to that fixture document (X.V1); otherwise `routing-error`. Example (P09 `losses`, one shared consumer stage): fixture M's Sound (row2, 0, 0) → (M, row2, 0, 0); the integer twin's → (Twin, row2, 0, 0). Both survive assembly, with their original SourceRefs.
- Each EdgeMap is applied **to every tuple** of its pipeline's final set.
- Maps into a **table** field need the last `expect` to be any cardinality. Maps into a **scalar** field need `exactly-one` or `zero-or-one`.
- `same-key` copies the source row's key unchanged (destination-key preservation). `from-columns` builds it from the named columns.
- Two tuples mapping to the **same destination cell** → **routing-error** (`map-collision`), even if the values are equal, because it means the pipeline is ambiguous.
- A collection field whose pipeline yields **zero** tuples, under `zero-or-more` or `zero-or-one`, contributes an **explicit empty-table record**, so that "routed, but empty" is never confused with "not routed".

**Outcomes per edge:** **routed** (a contribution), **blocked** (only from `status`), or **routing-error** (from `expect`, an unknown status value, or a map collision).

**I-01**, a singleton pipeline in evaluation order:

| step | op | detail | on failure |
|---|---|---|---|
| 1 | start | Row | |
| 2 | filter | Row.phase ∈ [A] | |
| 3 | expect | exactly-one | routing-error |
| 4 | join | Fit on Row.row_id = Fit.row_id | |
| 5 | filter, expect | Fit.mode ∈ [G]; exactly-one | routing-error (a missing Fit is **not** non-existence) |
| 6 | status | Fit.status: ok [fitted], blocked [unconstrained] | blocked |
| 7 | join | Lattice on Fit.lattice_id = Lattice.lattice_id | |
| 8 | expect | exactly-one | routing-error |
| 9 | maps | Lattice.lattice_id → scalar `lattice_a`; Lattice.width, Lattice.offset → `Lattice` cells (same-key); role `lattice_a` | |

Fit is joined to the phase-A row **before** the cardinality check, so the master example's four Fit rows give one match. *(Revision 4 got this order wrong.)*

**I-04**, a collection edge (P02 `fit-rows` result → P04 `Row1Request`), with three pipelines:

| pipeline | steps | maps |
|---|---|---|
| `rows` | start Row · expect one-or-more | Row.phase → `rows` (same-key) |
| `sounds` | start Sound · expect one-or-more | Sound.start, Sound.end, Sound.attribute → `sounds` (same-key) |
| `groups` | start Group · expect one-or-more | Group.span_start, Group.span_end → `groups` (same-key) |

On fixture M this routes 2 Row, 12 Sound and 6 Group rows. Their existence is **not** an ambiguity, because the cardinality is a collection.

**Contribution and assembly:**

`S.T.Contribution`: (`fixture_id`, `to_stage`, `contribution_id`) PK · `source` ENUM(edge, fixture) · `edge_id` (C: edge) · `from_run` RUN (C: edge) · `outcome` ENUM(routed, blocked, routing-error) · `records`: the tagged records (C: routed) · `reason` (C).

Validation happens at two levels:

| Level | When | Checks |
|---|---|---|
| **contribution** | after each edge (or for each fixture document) | the source document (X.V1); the pipeline outcome; **record-level** SORT checks 3–6 against the consumer's rules (tag, key, value, unit); no duplicate cell **within** the contribution. **Not** checked: required fields, foreign keys, cardinality, because other contributions may supply them |
| **request** | once all required contributions of the planned stage are present (S.OP.ASSEMBLE) | (a) the same cell from two contributions → `contribution-conflict`, **always** (two producers must never both claim a cell); (b) the SourceRefs of all contributions are kept; (c) the full SORT over the union of records, which covers required fields, foreign keys **across** contributions, conditions, relations and cardinality |

The consumer is **prepared and executed only after the request-level SORT succeeds**.

##### G.4.4.5 Operations

| Op ID | Definition |
|---|---|
| S.OP.READ | the bootstrap decode of a rule document (INFRA-01 strict) |
| S.OP.CHECK | §G.4.4.7; produces a CSV of checks; must pass before the rule set's SHA may be approved |
| S.OP.GENERATE | a registry for each rule set: tables → `ObjectSchema`, columns → kinds, bundles → `ObjectSchema` with ListOf/scalar fields |
| S.OP.SORT | the steps below |
| S.OP.TAG | bundle payload → records: a cell record per present non-key cell; a row record for every row of an all-key table, and for any row with no present non-key cell; a scalar record per present scalar; an empty-table record per present field with zero rows |
| S.OP.ROUTE | one edge over one published producer bundle → a Contribution (routed records with SourceRef: origin upstream, run, table, key, document SHA), or `blocked`, or `routing-error` (§G.4.4.4) |
| S.OP.ASSEMBLE | all Contributions for one planned consumer stage, **each with its own trusted WriterContext** (edge + from_run + to_stage, or fixture) → (1) **each context is authorized separately** for the target input section and stage (SectionWriter); one authorized edge never authorizes content from another source → `unauthorized-writer` for that contribution; (2) `contribution-conflict`; (3) the full S.OP.SORT of the union → the complete request. The coordinator then STOREs it with an **assembled** WriterContext that lists every contributor (§G.4.4.13) |

**S.OP.SORT steps** (rejections are collected; no partial bundle is ever produced):

1. The rule set's SHA equals the trusted approved digest and the document's `ruleset_sha256`; otherwise `ruleset-not-approved`, and stop.
2. INFRA-01 strict decoding (its errors go to the exit-2 path unchanged).
3a. **Writer** (§G.4.4.12): the trusted **WriterContext** passed by the caller (never the records' SourceRefs) is a permitted writer of this section → otherwise `unauthorized-writer` for the whole document.
3. Each record: the tag resolves to a rule of its kind; a tag for a key column → `key-tagged`; otherwise `unknown-tag`.
4. **Key** (cell, row): names, order and value kinds equal the key columns → `bad-key`. **A record failing steps 3–4 forms no row; its later checks are skipped** (no cascade).
5. **Value** (cell, scalar): exactly one value field of the right type (INFRA-01 exact) → `wrong-type`; ENUM membership → `bad-enum`; S.C constraints → `constraint`.
6. **Unit** equals the rule's → `wrong-unit`.
7. **Group** into rows by (table, key). The same cell twice: equal → `duplicate`; different → `conflict` (**never overwritten**). The same scalar twice: likewise.
8. **Row** checks: required columns present → `missing-required`; conditional presence → `condition`; relation rules → `relation`. A cell rejected in steps 5–7 counts as present for this step.
9. **Foreign keys:** every whole tuple matches one target row within the scope → `missing-reference`; partly present → `bad-reference`.
10. **Fields and cardinality:** each present table field within [min, max]; required fields present (empty-table counts as present); empty-table together with rows → `cardinality`.
11. If there were no rejections: attach SourceRefs, encode the payload **canonically** through the generated registry, and record Placements.

##### G.4.4.6 Verification of the sorter (qualified per ChatGPT)

| ID | Condition |
|---|---|
| S.V1 | **same sorter, different rules:** one unchanged build sorts the acceptance examples of at least three rule sets (P01, P02, P07) |
| S.V2 | **round trip, payload level, on the canonical order:** SORT(TAG(p)) = **normalize(p)**, where normalize sorts every table's rows by the canonical order of S.V3 and leaves everything else unchanged (scalars, empty tables, absent optional fields, SourceRef rows, list contents). For payloads already in canonical order, which **every published result is**, because executables emit their results through the generator's canonical encoder, this is byte-for-byte equality of payloads. Whole-document equality is not claimed (the envelope is regenerated) |
| S.V3 | **canonical table order:** rows are sorted by primary key under the typed order: key parts compared in key order; INT and NAT numerically; RAT numerically; TEXT, ID and ENUM by code point; BOOL false < true. Mathematically meaningful order is never carried by row position: it lives in index key columns (for example `group_index`, `step_index`) or in LIST values, both preserved. Shuffling the records gives the same payload |
| S.V4 | **placement correspondence:** cell records ↔ non-key cells is a bijection; key values come from the rows' keys; every row arises from at least one cell or row record; scalars ↔ scalar fields; empty-table records ↔ empty fields |
| S.V5 | **all rejections reported**, for the constructed example E-S6 (8 faults on 8 different sounds → exactly 8 rejections). **No general claim** that every malformed input has a well-defined number of faults; the no-cascade rules of steps 4 and 8 define which later checks are skipped |
| S.V6 | **no partial output** for a rejected input |
| S.V7 | **routing and assembly:** ROUTE + ASSEMBLE give exactly the §G.7.2 request rows of the next stage, with SourceRefs satisfying X.V1–X.V4. Singletons (I-01) and collections (I-04: 2 Row, 12 Sound, 6 Group rows) are both covered. A multi-producer request (P09 `correspond` from I-13, I-14, I-20) is sorted only when complete. `blocked`, `routing-error`, `map-collision`, explicit empty contributions and `contribution-conflict` are produced exactly as specified |
| S.V8 | the generated schemas accept exactly the documents whose **per-field structure and value kinds** match the rules (property test). **Table-wide invariants are not schema properties:** primary-key uniqueness, foreign keys, conditional presence, relations and cardinality are enforced by SORT steps 7–10, and routing invariants by ROUTE. S.V8 does not claim them |
| S.V9 | **mutation:** removing any of SORT steps 3–10, any S.K check, or a ROUTE cardinality check is caught by the tests |
| S.V10 | **self-description (cross-check only):** the meta rule set, sorted by the sorter, reproduces the bootstrap-decoded rule tables |

##### G.4.4.7 Rule checker (S.OP.CHECK)

| ID | Check |
|---|---|
| S.K1 | every rule-table primary key is unique (all rule tables); tags and `rule_id`s are unique |
| S.K2 | types, list item types (scalars only), units and constraint IDs are in their closed lists, and each constraint suits its type |
| S.K3 | key columns exist, are required, are not LIST, and agree with `is_key` |
| S.K4 | **composite FKs:** columns exist in order; `target_columns` equal the target's key columns in order; types and units equal; presence and scope are valid |
| S.K5 | **conditions:** `when_column` is in the same table and is ENUM or BOOL; `when_values` are typed members of its values; the conditional column has presence `conditional`; the condition dependency graph is acyclic |
| S.K6 | **bundles:** each field is a table or a scalar (never both); each table appears in at most one field of a bundle; scalar types and units are valid; min ≤ max |
| S.K7 | **relations:** both columns exist, with the same rational type and unit |
| S.K8 | **routing:** every edge has exactly one producer bundle; every EdgeStep references a table of that bundle and columns of tables already in its pipeline's tuples; join columns are pairwise equal in type and unit; no table occurs twice in one pipeline; every `status` step has disjoint `ok` and `blocked` sets; every EdgeMap's source is reached through an `expect` of a suitable cardinality (any for table fields; exactly-one or zero-or-one for scalars); map source and destination types and units are equal; across all edges and the fixture feeding a planned stage, every required consumer field has at least one contributor; the edge graph is acyclic |
| S.K9 | every TableRule's `architecture_id` exists in this document, and its columns match the §G.5 dictionary |
| S.K11 | **sections:** every bundle has exactly one SectionRule, whose `command` is one of the rule set's commands; an output section has exactly one SectionWriter, of kind job, with component = owner (the rule set's executable) and command = the section's command; input writers are `fixture` or edges whose `to_bundle` is this bundle; no two commands share a section; the listed operations exist (§G.4.4.12) |
| S.K10 | every executable command (§G.2) has exactly one request and one result bundle rule set |

##### G.4.4.8 Errors

| `check` | Meaning |
|---|---|
| `ruleset-not-approved` | the rule set's SHA does not match the trusted digest |
| `unknown-tag` | no rule for the tag |
| `key-tagged` | a key column sent as a cell |
| `bad-key` | key names, order or kinds wrong |
| `wrong-type` · `bad-enum` · `constraint` | the value does not fit its rule |
| `wrong-unit` | the unit differs (no conversion) |
| `duplicate` · `conflict` | the same cell or scalar twice, equal / different |
| `missing-required` | a required column is absent |
| `condition` | a conditional column present or absent wrongly |
| `relation` | a relation rule fails (for example offset ≥ width) |
| `missing-reference` · `bad-reference` | an FK tuple has no target / is partly present |
| `cardinality` | field row counts, missing required fields, or empty-table together with rows |
| `unauthorized-writer` | a record from a writer not allowed for that section (§G.4.4.12) |

Rejections are rows of `S.T.Rejection` (`rejection_id`, `check`, `record_id` (C), `table`, `key`, `column` (C), `rule_id` (C), `expected`, `actual`, `reason`) and a neutralized CSV. Front ends report them with exit code 2.

##### G.4.4.9 Acceptance examples

Keys are written `name=value` in key order.

| ID | Rule set / bundle | Records | Expected |
|---|---|---|---|
| E-S1 | `project02.io` / FitRowsRequest | Row.phase {row_id=row2} = A; Sound.start and Sound.end for {row2, 0, 0} = 0, 3/2 and {row2, 0, 1} = 3/2, 2 (u); scalar `FitRowsRequest.modes` = [G, S] | sorted; two sounds stay apart because their keys differ |
| E-S2 | `project01.io` / DescribeRequest | Chain.n {c1} = 6; Chain.cuts {c1} = [2, 4] | sorted (the range of the cuts is checked by P01, not the sorter) |
| E-S3 | `project03.io` / MergeRequest | Lattice width and offset cells for {row2.G} and {row3.G}, each with a SourceRef to the P02 run; scalars `lattice_a`, `lattice_b` | sorted; a third lattice → `cardinality`; offset 2 with width 2 → `relation` |
| E-S4 | `project07.io` / JourneyRequest | **row** records for State {A} … {B} and Edge {A, A1} …; PathStep.state cells | sorted; Edge rows exist without any cells |
| E-S5 | `project04.io` result | TerminalSpan status `off-grid` together with an `n1` cell | `condition` |
| E-S6 | `project02.io` | 8 faults, one on each of 8 different sounds (unknown tag, key-tagged, bad key, wrong type, wrong unit, conflict, missing `end`, a Sound of `row9` with no Row `row9`) | exactly 8 rejections; no bundle |
| E-S7a | routing I-01 on the published P02 `fit-rows` result of fixture M (**four** Fit rows: row2 G and S, row3 G and S) | | **routed**: the §G.7.2 Stage B request, SourceRef role `lattice_a` to (P02 run, Lattice, row2.G); the steps of §G.4.4.4 select row2 before checking that exactly one G Fit exists |
| E-S7b | the same, but the P02 run was asked for modes [S] only | | **routing-error** at step 5 (no G Fit): a missing Fit is a data or plan defect, **not** mathematical non-existence |
| E-S7c | a **test edge** over a P02 `fit-set` result (N-2: set s0 has no points) with its own pipeline: start Fit · filter Fit.set_id ∈ [s0] · expect exactly-one · **status** Fit.status (ok [fitted], blocked [unconstrained]) · join Lattice · expect zero-or-one | | **blocked** at the status step (`unconstrained`). It starts from Fit, which `fit-set` publishes, so it reaches the status check instead of failing earlier. *Note:* via `fit-rows` a G Fit is never unconstrained, so I-01's blocked branch cannot occur there |
| **E-S7d** | I-04 on fixture M; then the same with a P02 result containing no Group rows | | routed: 2 + 12 + 6 rows (collections). Without groups → **routing-error** (`one-or-more`) |
| **E-S7e** | P09 `correspond`: contributions from I-20 (P01), I-13 (P05), I-14 (P06), with I-14 still missing; then complete; then with I-13 and I-14 both supplying a `Class` cell | | missing I-14: each present contribution is valid at the contribution level, and the request is **not yet sorted** (the stage waits). Complete: SORT succeeds. Both claiming a cell: `contribution-conflict` |
| **E-S8** | `project01.io` / CountRequest | **scalar** `CountRequest.n` = 6 | sorted: the payload holds n = 6 and no tables (ChatGPT A) |
| **E-S9** | a test rule set with Group key (row_id, group_index) and FK Sound(row_id, group_index) → Group | Groups (R2, 0), (R3, 1); a Sound referring to (R2, 1) | `missing-reference` (the whole tuple is checked) |
| **E-S10** | `project02.io` / FitSetRequest | BoundarySet.mode {s0} = given; BoundarySet.points {s0} = `[]` | sorted (an empty **list**, a valid input; P02 then reports `unconstrained`) |
| **E-S11** | a bundle with an optional table field | (a) no records for the field; (b) an empty-table record; (c) an empty-table record plus a row of that table | (a) field absent; (b) field present, 0 rows; (c) `cardinality`. Round trip S.V2 keeps (a) and (b) distinct |

##### G.4.4.10 Limits

- **"Made once, works every time" holds for the frozen sorter code.** Every new or changed rule set must pass the checker and its own acceptance examples.
- **The sorter checks structure, not meaning.**
- **Routing covers selection, joins, copying and key mapping only;** computations stay in executables, and scheduling stays in P10.
- A strict tagged-CSV reader for people is deferred (S-AR-3).

##### G.4.4.11 Implementation sequence (each stage independently reviewable)

| Stage | Builds | Accepted when |
|---|---|---|
| S-1 | the bootstrap schema and S.OP.READ | valid and invalid rule documents are read or refused (INFRA-01 errors with paths) |
| S-2 | the checker S.K1–S.K10 | each check has a passing rule set and a failing one; mutation of every check is caught |
| S-3 | the generator | S.V8 property test |
| S-4 | SORT | E-S1 … E-S6, E-S8 … E-S11; S.V3 … S.V6; mutation of steps 3–10 |
| S-5 | TAG | S.V2 on every master-example payload; S.V4 |
| S-6 | ROUTE + ASSEMBLE | E-S7a (routed), E-S7b (routing-error), E-S7c (blocked), E-S7d (collection), E-S7e (multi-producer); S.V7 |
| S-7 | the meta rule set | S.V10 |
| then | PROJECT-01 1.1.0 | its CLI uses READ, GENERATE and SORT/TAG with the transcribed P01 rule set |

Reviews are proposed after S-2, after S-5 and after S-7. **All seven stages were accepted** (S-1, S-2: `de24c4c`; S-3 … S-5: `85fb3a1`; S-6, S-7: the commit that adds §G.4.4.14).

##### G.4.4.12 Sections and ownership (the Author's master-sorter proposal; a clarification, not a new mechanism)

**The Author's idea:** the sorter is one master rows-and-columns structure, divided into sections. Each executable and each of its jobs owns a section, so that no other job can write over it, and the sorter moves the data from the protected section into rows and columns.

**Interpretation:** the master structure is **logical**. A section is not a region of one shared, changeable table, where one fault could reach every section. Instead:
- **a section is a type:** one executable, one job, and the job's role (input or output), defined by rules;
- **a section instance is one sealed, immutable document:** that section filled by **one** invocation.

Protection comes from three things: who may write (checked by the sorter), sealing (INFRA-02), and immutability (a new run makes a new instance and never changes an old one).

**The address hierarchy, which revision 6 already provides:**

| Level | Given by | Already in revision 6? |
|---|---|---|
| machine | the approved rule sets as a whole | yes |
| **executable section** | the rule set (`project02.io`) | yes |
| **job subsection** | the bundle (`FitRowsRequest`, `FitRowsResult`): one command = one job, named by its operation IDs (§G.5) | yes |
| **section instance** | the invocation's `run_id` (INFRA-02) for outputs; the fixture document's SHA, or the planned stage, for inputs | yes |
| table → row → column → value | TableRule → KEY → ColumnRule → typed value | yes |

So a value's **full address** is (rule set, bundle, run or document, table, key, column). The tag carries only `table.column`, because the rest is fixed for the whole document (S-AR-3, S-AR-7). *"Job" here means a command or operation of §G.5, not one of the historical JOB-01 … JOB-24.*

**What was missing: one explicit ownership rule.** `TableRule.producers` lists who may supply rows of a table, but it does not say who owns a whole section, or which writers may fill each input section. Added:

`S.T.SectionRule`: one row = one section (one job's input or output). *Revision 8:* the writer list is a separate table, and the writer is established from **trusted context**, never from provenance.

| Column | Type | Req | Key | Meaning |
|---|---|---|---|---|
| (`ruleset_id`, `version`, `bundle`) | | R | PK, FK→BundleRule | the section |
| `owner` | ID | R | | the executable that owns it (P01 … P10) |
| `operations` | LIST⟨ID⟩ | R | | the operation IDs of the job (for example [P02.OP.BOUNDARIES, P02.OP.FIT]) |
| `role` | ENUM(input, output) | R | | |
| `command` | ID | R | | the job (the §G.2 command) whose request or result this section is |
| *(writers)* | | | | given by `S.T.SectionWriter` rows (below), not by a list |
| `verification_tables` | LIST⟨ID⟩ | O | | the output tables that record checks (for example P02 `memberships`, `gaps`; P03 `identities`) |

`S.T.SectionWriter`: one row = one permitted writer of one section.

| Column | Type | Req | Key | Meaning |
|---|---|---|---|---|
| (`ruleset_id`, `version`, `bundle`) | | R | PK, FK→SectionRule | |
| `writer_id` | ID | R | PK | |
| `kind` | ENUM(job, fixture, edge) | R | | **output sections have exactly one writer, of kind `job`**, which is (owner, command). Input sections have `fixture` and/or `edge` writers |
| `component`, `command` | ID | C: job | | must equal the section's owner and command |
| `edge_id` | ID | C: edge | | an edge whose `to_bundle` is this bundle |

**Writer identity ≠ provenance (ChatGPT, review of revision 7).** SourceRef rows record **where values came from**: fixtures and earlier runs. They are kept in a result, and they never grant permission to write. **The writer is the trusted context of the whole document**, handed to the sorter by its trusted caller (the INFRA-02 runner or the P10 coordinator), and never read from the records:

`S.T.WriterContext` (an argument of SORT and STORE, not part of the tagged document):

| Column | Type | Req | Meaning |
|---|---|---|---|
| `kind` | ENUM(invocation, fixture, edge, assembled) | R | `assembled` (revision 9): an input section built by ASSEMBLE; it carries `contributors`, the list of the individual fixture and edge contexts, each already authorized |
| `invocation` | the sealed INFRA-02 Invocation row | C: invocation | provides component, **command**, `run_id`, call- and artifact-manifest digests |
| `ruleset_sha256` | SHA | R | the approved rule set in use |
| `fixture_document_sha256` | SHA | C: fixture | |
| `edge_id`, `from_run` | ID, RUN | C: edge | |
| `to_stage` | ID | C: fixture, edge | the planned consumer stage (P10 StagePlan), whose command must be the section's command |

**Output check:** kind = invocation; component = owner; **command = the section's command** (so two jobs of one executable cannot write each other's outputs); the bundle = that command's result bundle; `ruleset_sha256` = the approved rule set; and the instance ID will be the invocation's `run_id`.
**Input check:** a `fixture` context needs a fixture writer; an `edge` context needs that `edge_id` among the writers, with the edge's `to_bundle` = this bundle and `to_stage`'s command = the section's command.

**Sorter check** (SORT step 3a, before any record is examined): the **WriterContext** satisfies the output or input check above → otherwise **`unauthorized-writer`**, and the whole document is refused. SourceRefs are kept as provenance and checked by X.V1–X.V4, but never used to decide the writer.

**New checker rule S.K11:**
- every bundle has exactly one SectionRule;
- an output section's only SectionWriter row is its `owner` (writer kind `invocation`), and `owner` is the executable of the rule set (§G.4.4.7; revision 8 replaced the earlier `writers` list with SectionWriter rows);
- every input writer is `fixture` or an edge whose `to_bundle` is this bundle;
- every listed operation exists in §G.5 for that executable.

**Protection summary (corrected in revision 8).** Three **different** guarantees, stated precisely:

| Guarantee | Meaning | Provided by | Not provided |
|---|---|---|---|
| **Logical write protection** | only the permitted job or route can **create** a section's content | WriterContext + SORT step 3a; the section store refuses an existing path (§G.4.4.13) | — |
| **Alteration detection** | a changed section is **detected and refused** before use, including after a restart | SHA-256 in the section ledger, with a hash chain (§G.4.4.13); INFRA-02's in-process seals during a run | **prevention**: a person or another program with file access can still change or delete files |
| **Operating-system access protection** | other programs cannot open or write the files | — | **out of scope**; separate files are not a security boundary |

| Threat | What happens | Where |
|---|---|---|
| another program, or another job of the same program, writes my output section | refused: `unauthorized-writer` | SORT step 3a |
| forged SourceRefs try to grant permission | no effect: permission comes from WriterContext only | §G.4.4.12 |
| a second run produces results | a **new instance** at a new path (new `run_id`); the old one is untouched | §G.4.4.13 |
| storing at an existing section path | refused: `section-exists` (no-overwrite creation) | §G.4.4.13 |
| a stored section's bytes are later changed | **detected** on load: `section-modified`; refused before use | §G.4.4.13 |
| two writers fill the same input cell | `contribution-conflict` | ASSEMBLE |
| a duplicate or conflicting cell within a section | `duplicate` / `conflict`, never overwritten | SORT step 7 |

*Revision 7 said that replacing a sealed output was "impossible". That was wrong:* INFRA-02's `publish` writes with `os.replace`, which **can** replace an existing file (its accepted contract, unchanged), and its HMAC seal only proves which verified bytes belonged to which run **within one process**. Sections therefore use the section store of §G.4.4.13.

**Worked example 1: PROJECT-01, job `count`** (operation P01.OP.COUNT)

| Section | Owner | Role | Writers | Instance |
|---|---|---|---|---|
| `project01.io` / CountRequest | P01 | input | fixture, I-xx (none planned) | the fixture document's SHA |
| `project01.io` / CountResult | P01 | output | [P01] | run r1 |

1. The tagged input is one **scalar** record `CountRequest.n` = 6, writer fixture. The sorter checks that the writer is allowed, sorts it into the input section, and verifies it complete.
2. P01 runs P01.OP.COUNT.
3. It returns the result record CountResult {n=6}: partitions = 32, equal_partitions = 4, written by P01 run r1.
4. The sorter places it in the **output section instance r1**; INFRA-02 seals it.
5. A later run r2 for n = 6 creates instance r2; r1 stays as it was.

**Worked example 2: PROJECT-02, job `fit-rows`** (P02.OP.BOUNDARIES, P02.OP.FIT)

| Section | Owner | Role | Writers | Verification tables |
|---|---|---|---|---|
| `project02.io` / FitRowsRequest | P02 | input | fixture | — |
| `project02.io` / FitRowsResult | P02 | output | [P02] | `memberships`, `gaps` |

1. The fixture M records (Row.phase for row2 and row3; 12 × Sound.start and Sound.end; the scalar `modes` = [G, S]) are sorted into the input section.
2. P02 runs.
3. Its tagged results (Rows and Sounds copied; Groups, Boundaries, 4 Fits, 4 Lattices, Memberships, Gaps) go into **output instance r2**; INFRA-02 seals it.
4. The routing edge I-01 then **reads** this sealed instance to build P03's input section. It reads only; it can never write into it.

**Negative example:** a P03 run's result contains a `Lattice` record addressed to `project02.io` / FitRowsResult → `unauthorized-writer` (the writer is P03, the owner is P02). The P02 section is untouched.

##### G.4.4.13 Section store: no-overwrite creation and a restart-proof ledger (within INFRA-03)

A small **section-publication policy** built on the accepted infrastructure. **INFRA-02's `publish` contract is not changed;** it stays available for person-named destinations, where replacement is intended.

**Layout:** `sections/<ruleset_id>/<bundle>/<instance_id>.json`.
- **Outputs:** `instance_id` is the invocation's `run_id` (128 random bits, unique).
- **Inputs (revision 9):** a fresh `in-<128 random bits>` for every stored input, because a fixture-SHA prefix plus a reusable stage name could collide across repeated machine runs. The **full** fixture document SHA-256, the stage, the machine run and the full approved rule-set SHA-256 are kept in the ledger entry, not in the name.
- The path is checked by the INFRA-02 safe-path and no-links rules.

| Op ID | Definition |
|---|---|
| S.OP.STORE | **Output sections (revision 9):** STORE(runner, result, expected_invocation) reuses INFRA-02 unchanged:
1. WriterContext check (§G.4.4.12), from the expected Invocation;
2. the final path; if it exists → `section-exists`;
3. **`runner.publish(result, <unique new temp name in the section folder>, expected=invocation)`**, so the accepted INFRA-02 publication check runs in full: result seal, runner ledger, invocation identity, verification and recording completed, output SHA-256, and its 23 compared columns, with its CSV evidence;
4. the temp file's SHA-256 equals the sealed row's `output_sha256`;
5. `os.link(temp, final)` (no-overwrite), then remove the temp;
6. read back the final file and compare;
7. ledger append.

**The stored section is exactly the verified output document's bytes.** Sorting a published output (TAG → SORT) is a **validation only** (S.V2): if it would give different bytes → `normalization-mismatch`, and nothing is stored; no derived document is ever stored under the original result identity.

**Input sections:** the WriterContext (fixture, edge, or assembled) check; then the same temp, link, read-back and ledger steps on the canonical request document. Filesystems without links → `store-unsupported` (fail closed) |
| S.OP.LOAD | (1) the ledger chain is intact from entry 1 to the head; (2) a ledger entry exists for the section → otherwise `section-unrecorded`; (3) the file's SHA-256 and size equal the entry → otherwise **`section-modified`**; (4) if the caller supplies a **trusted head digest**, the head equals it → otherwise `ledger-mismatch`. Only then are the bytes decoded (INFRA-01) and used. **Loading never writes** |

`S.T.SectionRecord`: one row = one ledger entry, stored as `ledger/<seq>.json`, each created exclusively, append-only.

| Column | Type | Req | Meaning |
|---|---|---|---|
| `seq` | POS | R PK | 1, 2, 3, … with no gaps |
| `ruleset_id`, `bundle`, `instance_id` | ID | R | the section instance (unique) |
| `ruleset_sha256` | SHA | R | the approved rule set used |
| `writer_kind` | ENUM(invocation, fixture, edge, assembled) | R | from the WriterContext |
| `contributors_sha256` | SHA | C: assembled | the SHA-256 of the canonical list of contributor contexts, stored as `S.T.SectionContributor` rows (below) |
| `machine_run` | ID | C: input | the P10 machine execution that stored it |
| `component`, `command`, `run_id` | | C: invocation | |
| `fixture_document_sha256` / `edge_id`, `from_run` / `to_stage` | | C | |
| `path` | TEXT | R | the relative section path |
| `sha256`, `size` | SHA, NAT | R | the stored bytes |
| `previous_entry_sha256` | SHA | C: seq > 1 | the SHA-256 of the previous entry's canonical bytes (**hash chain**) |

**Checked on this Windows machine (NTFS, CPython 3.15.2) during planning:** `os.link` onto an existing name raises `FileExistsError` and the original bytes remain, while `os.replace` overwrites. **Confirmed independently on Linux by ChatGPT** (CPython 3.13.5), including a concurrent race in which exactly one of two `os.link` writers succeeded. This verifies the primitive, not the unwritten STORE.

**After a restart:** INFRA-02's HMAC keys are per process and are **not** used for saved sections. A section is verified by its SHA-256 against the ledger, and the ledger by its hash chain.

`S.T.SectionContributor`: (`seq`, `contributor_index`) PK · `kind` ENUM(fixture, edge) · `fixture_document_sha256` (C) · `edge_id`, `from_run` (C) · `to_stage`. These are the contributors of an assembled input, recorded beside its ledger entry.

**Trust model (honest):**
- The chain shows that **no recorded entry was changed or removed in the middle**.
- Anchoring the chain needs a **trusted head digest held elsewhere**: recorded in completion records and the backups (README E-A.5), or supplied by the person.
- Without an anchor, LOAD reports `chain-intact-unanchored`. That is accepted for ordinary-error protection, and says nothing about someone who rewrites both files and ledger.
- **Without an independently trusted head digest, a hash chain cannot detect that its final entries were removed** (truncation). Only the anchor detects that (ChatGPT).
- An interrupted STORE (file created, ledger not yet appended) leaves a file that LOAD refuses as `section-unrecorded`, and the instance can never be re-stored at that path, so a new run is needed. Such files are never deleted automatically.

**Section-store implementation acceptance conditions** (checked at stage S-6; the design above is not extended):

| # | Condition |
|---|---|
| SS-1 | **one ledger writer at a time:** an append first creates `ledger/.lock` exclusively (O_EXCL), and removes it afterwards. A lock that already exists → `ledger-busy`: refuse, never break it automatically, and report it for the person to resolve |
| SS-2 | **no partial ledger entry is ever committed:** an entry is written to a unique temp file, fsynced and read back, then committed by `os.link(temp, ledger/<seq>.json)`. Its sequence number is the next after the verified head. A partially written temp is never a committed entry |
| SS-3 | **interruption tests at every persistence boundary:** before the temp; temp written; final linked but temp left; temp removed but ledger not written; entry temp written but not linked; entry linked but lock left. Each restarts to a defined state: leftover temps are untrusted and may be listed; final-without-entry → `section-unrecorded`; a stale lock → `ledger-busy` |
| SS-4 | **three distinct states:** `file-created` (the final link exists) → `ledger-recorded` (its committed entry exists) → **`accepted`** (recorded, read back and verified, and for outputs the INFRA-02 publication check passed). Only `accepted` sections may be LOADed for use |
| SS-5 | input instance IDs are unique across repeated machine executions (`in-<random>`), and the full fixture and rule-set digests are in the entry |
| SS-6 | restart verification uses the trusted head digest (recorded in the MachineReport and in the backup records, README E-A.5); without it LOAD reports `chain-intact-unanchored` and states the truncation limit |
| SS-7 | tests: concurrency (two STOREs to one path: exactly one succeeds), concurrent appends (lock), interruption (SS-3), repeated invocation (new instances), and earlier sections byte-for-byte unchanged after every test |

**Ownership and preservation acceptance tests** (ChatGPT, review of revision 7). Every refusal leaves all existing sections and ledger entries byte-for-byte unchanged:

| ID | Case | Expected |
|---|---|---|
| E-S12 | P02 `fit-rows` invocation stores its FitRowsResult | stored; ledger entry seq n with writer (P02, fit-rows, run) |
| E-S13 | a P03 invocation context stores into `project02.io`/FitRowsResult | `unauthorized-writer` |
| E-S14 | a P02 **`fit-set`** invocation context stores into FitRowsResult | `unauthorized-writer` (right program, wrong job) |
| E-S15 | a P03 result whose SourceRefs claim origin `fixture` and component P02, stored with a P03 context into P02's section | `unauthorized-writer`: provenance cannot grant permission |
| E-S16 | P02 FitRowsResult containing SourceRefs to fixture M | stored, with the SourceRefs preserved (provenance ≠ writer) |
| E-S17 | two P02 `fit-rows` runs | two instances, two paths, two ledger entries; the first is unchanged |
| E-S18 | STORE again at an existing instance path | `section-exists` |
| E-S19 | one byte of a stored section changed, then LOAD | `section-modified`; not used |
| E-S20 | P03 reads P02's section (LOAD + ROUTE I-01) | P02's file, ledger and SHA are unchanged afterwards |
| E-S21 | a new process (new HMAC key) LOADs earlier sections with the trusted head digest | verified by SHA + chain + anchor; a deliberately broken chain → `ledger-mismatch` |

New rejection kinds: `section-exists`, `section-unrecorded`, `section-modified`, `ledger-mismatch`, `store-unsupported`, `ledger-busy`, `normalization-mismatch`, plus the status `chain-intact-unanchored` and the section states `file-created`, `ledger-recorded`, `accepted`. Stage S-6 of §G.4.4.11 gains S.OP.STORE and S.OP.LOAD, with E-S12 … E-S21 and SS-1 … SS-7.

---

##### G.4.4.14 INFRA-03 as built, verified and frozen (2026-11-28)

**Status:** **[A] is the intended state of the publication commit that adds this section; before that commit the actual status is [R]** (accepted in review, not yet published). This text does not claim that publication has already occurred. All of S-1 … S-7, CR-07, the corrections below and the plug-in container architecture were accepted by ChatGPT's independent review.

**The freeze.** The permanent sorter is the code of the package `machine_sorter`, excluding `tests/` and `evidence/`. It has 11 modules: `__init__`, `bootstrap`, `checker`, `generator`, `meta`, `router`, `sorter`, `store`, `tagged`, `tagger`, `values`. Its identity is the SHA-256 of the module list with their hashes (`machine_sorter/evidence/sorter_fingerprint.csv`):

    e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7

- **Stored bytes:** the fingerprint hashes raw bytes, and the modules are stored with LF line endings everywhere: the working tree, the commit, and every checkout. `.gitattributes` holds `machine_sorter/*.py text eol=lf`.
- **Historical approval:** the same code was first approved as `c03fbc4e…7e18`, computed over a Windows working tree with mixed line endings. The two forms differ only by CRLF → LF, and their syntax trees are identical. The fingerprint algorithm is unchanged.

- **Rule language:** `machine-sorter.rules` **1.1.0**.
- **Package version string:** `0.7.0`. It is part of the fingerprinted code, so it is left as accepted.
- **The freeze is not silently modified.** A later change is a new, separately reviewed and versioned sorter with a new fingerprint.

**The permanent sorter and the variable container** (the Author's proposal, accepted; `machine_sorter/CONTAINER.md`):

| | Permanent sorter | Plug-in container |
|---|---|---|
| what | the frozen general-purpose code | an approved **rule document** plus its independently reviewed **architecture reference** (trusted SHA-256 of each) |
| says | *how* tags, rows, keys, columns, values, units, relationships, ownership, routing, assembly, storage and loading are handled | *what* exists in one machine: executables, commands, tables, columns, keys, foreign keys, conditions, relations, bundles, field conditions, edges, sections, writers |
| changes when | a genuinely new general-purpose kind of rule is needed: reviewed and versioned separately (as CR-07 became rule language 1.1.0) | the machine changes: a new container version, its own review, acceptance examples and approval |

Adding supported tables, columns, keys, relationships, conditions, commands or connections changes **only the container**. This is shown by one unchanged sorter running nine different containers. Two of them are unrelated to the machine. **A frozen sorter does not make a new container correct:** each container is verified and approved on its own.

**Accepted implementation readings and corrections** (details and evidence: `machine_sorter/COMPLETION_RECORD.md`):

| ID | Reading or correction |
|---|---|
| F-1 | BundleRule gains the optional `scalar_list_item_type` and `scalar_enum_values`, for LIST and ENUM scalar fields |
| F-2 | P01's table `P01.T.CountResult` is named **`Count`** in its rule set, because the bundle `CountResult` has that name; S.K1 `name-collision` refuses any such clash |
| F-3 | ColumnRule's `type` is written **`column_type`** (INFRA-01 reserves `type`) |
| F-4 | a rule table **`Command`** (`ruleset_id`, `version`, `command` PK · `component` · `request_bundle` · `result_bundle`) |
| F-5 (revised), H-1 … H-9 | the checker compares rules with a trusted **ArchitectureReference** document (Arch* tables, in the same bootstrap schema), so it checks conformity to the approved architecture, not only internal consistency (S.K10) |
| F-6 | S.K7: both columns of a rational type (RAT, TIME, WIDTH, HEIGHT) with the same unit |
| F-7, F-18 | coverage and `to_stage` checks at the rule level; the planned-stage level is bound to PROJECT-10's StagePlan (an open obligation) |
| F-8, F-11 | the S.K8 graph is (rule set, command) nodes; a map's cardinality comes from its pipeline's last `expect` |
| F-9, F-13, F-14 | wider S.K1/S.K2 scope (orphans, name collisions, formats); BOOL, LIST and KEY key columns refused; reserved names `KeyPart`, `SourceRef`, `sources` refused |
| F-10 | the S.K11 wording in §G.4.4.12 (corrected above) |
| F-12, F-15, F-22, F-23 | list values are `Value` rows; every bundle has an optional `sources` field; existing codes are used for unnamed cases; BOOL condition values are compared as `true`/`false` |
| F-16 | E-S1 … E-S6 and E-S10 run on test-only rule sets copying the README columns, as later projects have no approved rule sets yet |
| F-17 | approval needs the trusted SHA-256 of the canonical rule document **and** of the reference, and a passing S.OP.CHECK |
| F-19, F-20, F-21 | producers and consumers checked (new code `unauthorized-reader`); SORT checks that an `upstream` FK target is **claimed** by a SourceRef with the matching typed source identity (table and typed key). That claim is **verified against the actual source documents** only by source verification (`verify_sources` / LOAD, X.V1–X.V4, V-1 … V-3); SourceRef rows are checked |
| L-1 … L-5 | a repeated row record is `duplicate`; approved rules hold only trusted bytes and are regenerated at each use; KEY cells use `key_value`; typed keys compared; `record_id` must be an ID |
| N-1 … N-5 | each step re-derives from verified bytes: routing, assembly, storage of requests, ledger metadata and section direction cannot be substituted |
| V-1, V-2, V-3 | source verification reports `problems` and `identity_only` separately and is `complete` only with neither; an upstream SourceRef must match an approved edge map from that producer bundle; fixture rows are checked against the fixture's bytes, after the fixture passes the existing contribution-level SORT |
| CR-07 | FieldConditionRule (§G.4.4.2), rule language 1.1.0 |
| S-7 | the meta rule set `machine-sorter.meta` is generated from the bootstrap schema. Every rule document of the tests, including the meta rule set itself, round-trips through SORT (S.V10). It is a cross-check, never the trusted path |

**Verification results** (the final archive, SHA-256 `22ac6218…8820`):
- **ChatGPT's independent regression** (Linux CPython 3.13.5, all five components): 405 tests, 402 passed, 3 skipped (Windows junctions), 0 failures, 0 archived files modified.
- **Independent checks by ChatGPT:**
  - all 11 module fingerprints and the combined fingerprint recomputed and matched;
  - the targeted V-3 mutant run: 4 expected failures, and the positive test passed;
  - the mathematical checks repeated: 900 block-length pairs, 32 compositions of six.
- **Claude's execution** (Windows CPython 3.15.2):
  - 243 sorter tests on three interpreters and in five fresh processes;
  - 405 tests in all (401 passed, 4 skipped);
  - **385/385 mutants caught**, a figure ChatGPT inspected but did not rerun in full;
  - 174/174 S-2 negative cases.

**Known limits:**
- The sorter checks **structure, not meaning** (§G.4.4.10).
- Lists hold scalars only.
- Column conditions depend on one same-row column, and field conditions on one controller value.
- Durability against power loss is not claimed.
- An unanchored ledger rewrite is detected only with the trusted ledger head.
- Support is claimed **only for the verified rule language 1.1.0**, not for structures outside it.

**Deferred obligations** (later projects):
- **CR-19:** structures §G.5 does not foresee. Any new *kind* of rule is investigated and versioned separately.
- The PROJECT-10 StagePlan binding and planned-stage coverage (CR-16, F-7, F-18).
- A preserved home for the trusted ledger head (CR-17: PROJECT-10 and the backups).
- PROJECT-02's container was transcribed, reviewed and published in `6ce4845`. PROJECT-03's container was transcribed, reviewed and published in `7c20667`. PROJECT-04's container was transcribed, reviewed and published in `47bdb9f`. PROJECT-05's container was transcribed, reviewed and published in `9ff243f`. PROJECT-06's container was transcribed, reviewed and published in `1e9965d`. PROJECT-07's container was transcribed, reviewed and published in `5fc4ce7`. PROJECT-08's container was transcribed, reviewed and published in `d48ddb3`. PROJECT-09's container was transcribed, reviewed and published in `8971a7d`. The container of PROJECT-10 remains deferred (CR-18).
- Real later-project routing examples, S.V1, and complete master-fixture verification.

### G.5 Executables

#### G.5.1 PROJECT-01 — Ordered units and partitions (core **[A]**; CLI and executable 1.1.0 **[A]**, fully accepted and frozen)

**Commands**

| Command | Request bundle | Result bundle | Operations |
|---|---|---|---|
| `describe` | `chains`: Chain (cuts given) **or** `compositions`: Composition | `chains`: Chain · `blocks`: Block · `properties`: ChainProperties | OP.DESCRIBE |
| `equal-partitions` | `n` POS · `d` POS (O; absent = all divisors) | `chains`, `blocks`, `properties` | OP.EQUAL |
| `refine` | `chains`: Chain · `pairs`: ChainPair | `refinements`: Refinement | OP.REFINE |
| `join-meet` | `chains`: Chain · `pairs`: ChainPair | `chains` (the input, join and meet chains) · `joinmeet`: JoinMeet | OP.JOINMEET |
| `count` | `n` POS | `counts`: CountResult | OP.COUNT |

**A. Objects**
- `P01.T.Chain`: `chain_id` ID PK · `n` POS (`unit(n)`) · `cuts` LIST⟨NAT⟩ (strictly increasing, in 1 … n−1).
- `P01.T.Composition` (request only): `chain_id` ID PK · `parts` LIST⟨POS⟩ (non-empty).
- `P01.T.Block`: (`chain_id` FK→Chain, `block_index` NAT) PK · `start` NAT · `length` POS (`unit(n)`).

**B. Properties**
- `P01.T.ChainProperties`: `chain_id` PK · `block_count` POS · `is_equal` BOOL · `block_length` POS (C: iff `is_equal`) · `composition` LIST⟨POS⟩.
- `P01.T.CountResult`: `n` POS PK · `partitions` POS (= 2^(n−1)) · `equal_partitions` POS (= τ(n)).

**C. Relationships**
- `P01.T.ChainPair` (request): `pair_id` PK · `a_chain_id`, `b_chain_id` FK→Chain (same n). The chains are rows of the `chains` field, never nested inside the pair (S-AR-7).
- `P01.T.Refinement`: `pair_id` PK · `a_refines_b`, `b_refines_a` BOOL.
- `P01.T.JoinMeet`: `pair_id` PK · `join_id`, `meet_id` FK→Chain.

**D. Operations** (map to the accepted functions)

| Op | Definition | Accepted function |
|---|---|---|
| OP.DESCRIBE | blocks are the differences of 0, K, n; cuts are the partial sums | `SegmentedChain`, `cuts_to_composition`, `composition_to_cuts` |
| OP.EQUAL | K_d = {d, 2d, …} ∩ [1, n−1] for d ∣ n | `equal_partition_cuts`, `equal_partitions` |
| OP.REFINE | a refines b ⇔ cuts(b) ⊆ cuts(a) | `refines` |
| OP.JOINMEET | join = cuts(a) ∪ cuts(b); meet = cuts(a) ∩ cuts(b) | `join`, `meet` |
| OP.COUNT | 2^(n−1); τ(n) | `count_partitions`, `count_equal_partitions` |

**E. Verification**

| ID | Condition |
|---|---|
| P01.V1 | Σ `length` = n; every length ≥ 1 |
| P01.V2 | `start₀` = 0; `start_{k+1}` = `start_k` + `length_k` |
| P01.V3 | cuts → composition → cuts and composition → cuts → composition are identities |
| P01.V4 | `is_equal` ⇔ all lengths equal; then `block_length` ∣ n |
| P01.V5 | refines ⇔ inclusion of cut sets (05a P2) |
| P01.V6 | K_d ⊇ K_e ⇔ d ∣ e (Prop 3.3) |
| P01.V7 | **join:** refines a and b; every common refinement refines it. **meet:** refined by a and b; it refines every common coarsening (lattice property, 05 Def 3.2) |
| P01.V8 | **count:** `partitions` = the number of enumerated cut sets; `equal_partitions` = the number of divisors (exhaustive oracles; accepted tests for n ≤ 8) |

**F. Errors:** P01.E1 InputError/`schema` (n ≤ 0, cut out of range, duplicate cut, malformed composition, sum mismatch, d not a divisor, pair with different n) · P01.E2 any INFRA-01 error.

**G. Integration:** bundled by 02 (skeleton only), 03, 05, 06, 07, 09.

#### G.5.2 PROJECT-02 — Independent uniform column fitting (version 1.0.0 accepted and published, 2026-12-02, commit `6ce4845`)

*Synchronized with the accepted production container (ChatGPT, stage-2 approval): the readings R-1 … R-10 of PROJECT-02's COMPLETION_RECORD §7.2 are applied below, marked "(accepted R-n)".*

**Commands**

| Command | Request bundle | Result bundle | Operations |
|---|---|---|---|
| `fit-rows` | `rows`: Row · `sounds`: Sound · `modes` LIST⟨ENUM(G, S)⟩ | `rows`, `sounds` (both copied; consumed by I-04 and I-18), `groups`, `boundaries`, `fits`, `lattices`, `memberships`, `gaps` | OP.BOUNDARIES, OP.FIT |
| `fit-set` | `sets`: BoundarySet (direct boundary sets; **may be empty or a singleton**; each with an explicit `mode`) | `fits`, `boundaries` (accepted R-7), `lattices`, `memberships`, `gaps` (the last four may be empty: R-8) | OP.FIT |
| `skeleton` | `rows`, `sounds` (as `fit-rows`, G-fit; at most one row per phase, C5) | `skeletons`: GroupSkeleton · `chains`: P01 Chain · `blocks`: SkeletonBlock (accepted R-7) | OP.BOUNDARIES, OP.FIT, OP.SKELETON |

**A. Objects**
- `P02.T.Row`: `row_id` ID PK · `phase` ENUM(A, B). For the episode model, exactly one A row and exactly one B row (AR-4).
- `P02.T.Sound`: (`row_id` FK, `group_index` NAT, `sound_index` NAT) PK · `start` TIME (u) · `end` TIME (u) · `attribute` TEXT (O). end > start.
- `P02.T.BoundarySet` (request): `set_id` ID PK · `mode` ENUM(G, S, given) · `points` LIST⟨TIME⟩ (strictly increasing; **may have 0 or 1 points**).
- `P02.T.Group` (derived): (`row_id`, `group_index`) PK, `row_id` FK→Row (accepted R-6) · `span_start` = min start · `span_end` = max end of the group's sounds (02 Prop 1). **No requirement that sounds fill the span** (AR-1 qualification): gaps inside a group are allowed; only the outer endpoints define the span.
- `P02.T.Boundary` (derived): (`set_id`, `boundary_index`) PK, `set_id` FK→Fit (accepted R-6) · `t` TIME. For `fit-rows`, `set_id` = `<row_id>.<mode>`; G = group span endpoints, S = all sound endpoints.

**B. Properties**
- `P02.T.Fit`: `set_id` PK · `row_id` ID (C: from `fit-rows`; FK→Row) · `mode` ENUM(G, S, given) (R) · `status` ENUM(fitted, unconstrained) · `lattice_id` ID (C: fitted) · `reason` TEXT (C: unconstrained, "fewer than 2 boundary points"). `lattice_id` FK→Lattice, optional as it is conditional (accepted R-6).
- `P02.T.Lattice`: `lattice_id` PK · `width` WIDTH (u) = the generator of D(B) · `offset` OFFSET (u) = B₀ mod width.

**C. Relationships**
- `P02.T.Membership`: (`set_id`, `boundary_index`) PK, FK→Boundary · `native_index` INT (`nat(L)`).
- `P02.T.Gap`: (`set_id`, `gap_index`) PK, `set_id` FK→Fit (accepted R-6) · `gap` RAT (u, > 0) · `multiple` POS = gap/width.
- `P02.T.GroupSkeleton`: `row_id` PK · `chain_id` FK→Chain, where n = (last span_end − first span_start)/width_G, with a cut at **every** group start and end inside the span (native index minus that of the first start). **Corrected (R2-3):** with gaps between groups (allowed by AR-2), the gap intervals are blocks too, so the skeleton has group blocks **and gap blocks**.
- `P02.T.SkeletonBlock`: (`row_id`, `block_index`) PK, `row_id` FK→GroupSkeleton (accepted R-6) · `kind` ENUM(group, gap) · `group_index` NAT (C: kind = group) · `length` POS (`cols(L)`).

  M-A4 (no gaps): row2 → (1, 1) on [2]; row3 → (1, 1, 1, 1) on [4], all `group`. Example with a gap: groups [0, 2] and [4, 6], width 2 → chain (1, 1, 1) on [3] with kinds group, gap, group.

**D. Operations**

| Op | Definition | Notes |
|---|---|---|
| OP.BOUNDARIES | groups from sounds; B^G = span endpoints; B^S = all sound endpoints | |
| OP.FIT | width g = gcd of consecutive gaps (exact rational gcd); offset = B₀ mod g; fewer than 2 points → unconstrained | 02 Prop 2, Cor 2.1 |
| OP.INDEX | (lattice, t) → INT, or `off-grid`: q = (t − φ)/w is an integer iff its denominator = 1 | **library function**; the only u → integer conversion (U1) |
| OP.SKELETON | the GroupSkeleton via P01 `SegmentedChain` | BUNDLED 01 (AR-12) |

**E. Verification**

| ID | Condition | Source |
|---|---|---|
| P02.V1 | every sound has end > start | |
| P02.V2 | B^G ⊆ B^S | 02 Prop 1 |
| P02.V3 | every `native_index` is an integer | exact fit |
| P02.V4 | **coarsest:** gcd of all `multiple` = 1 | 02 Cor 2.1 |
| P02.V5 | for a row fitted in both modes: width_G / width_S is a positive integer | 02 Prop 3 |
| P02.V6 | 0 ≤ offset < width | E-3 |
| P02.V7 | groups of a row do not overlap: span_end_k ≤ span_start_{k+1} (AR-2, a modelling restriction) | |
| P02.V8 | skeleton: group blocks have length (span_end − span_start)/width_G; gap blocks have the gap length / width_G; blocks are in **chronological order**; group blocks may be adjacent (no gap block between groups that meet), while two gap blocks are never adjacent; Σ lengths = n | M-A4; AR-18 |

**F. Errors and non-existence**

| ID | Kind | Condition |
|---|---|---|
| P02.E1 | InputError/`schema` | **malformed sound data:** end ≤ start; key gaps (group or sound indices not 0 … k−1); a row with no sounds; overlapping groups; phase not unique when `skeleton` or the episode needs it |
| P02.E2 | InputError/`schema` | `fit-set` points not strictly increasing |
| P02.N1 | non-existence (exit 0) | `unconstrained`: **only** from an empty or singleton boundary set; malformed rows never become `unconstrained` |
| P02.E3 | UnsupportedInput | a float |

**G. Integration:** Lattice and Fit → 03 (I-01, I-02); Row, Sound, Group, Boundary, Fit → 04 (I-04).

#### G.5.3 PROJECT-03 — Common subdivisions and cycles (version 1.0.0 accepted and published, 2026-12-02, commit `7c20667`)

**Command `merge`**

| Request bundle `MergeRequest` | Result bundle `MergeResult` |
|---|---|
| `lattices`: exactly 2 Lattice rows (copied from P02 with SourceRef roles `lattice_a`/`lattice_b`, **or** given directly with origin `fixture`, as for N-1) · scalars `lattice_a`, `lattice_b` ID (FK→Lattice; which row is a and which is b) · `cycle_start` TIME (O) | `m1`, `period`, `m2`, `row_units`, `identities`, `union` (C), `cycle_check` (C), `SourceRef` |

**A. Objects:** the two input lattices (`a`, `b`) are kept with their input `lattice_id`s.

**B. Properties**
- `P03.T.M1`: `lattice_id` PK · `width` WIDTH (u) = gcd(w_a, w_b, φ_a − φ_b) · `offset` OFFSET (u) = φ_a mod width.
- `P03.T.Period`: `lcm` WIDTH (u) = lcm(w_a, w_b); a common period of the widths, **not** a claim of shared lines.
- `P03.T.M2`: `status` ENUM(exists, no-common-cycle) · `base` TIME (C: exists; the canonical shared line in [0, lcm)) · `period` WIDTH (C: exists; = lcm) · `cycle_units` POS (C: exists; `cols1`, ℓ = lcm/w₁) · `reason` (C: no-common-cycle).
- `P03.T.RowUnits`: `lattice` ENUM(a, b) PK · `units` POS (`cols1`) = w/w₁.
- `P03.T.Identity`: `identity` ENUM(width-product, m1-product, coprime-units, cycle-units) PK · `applicable` BOOL · `holds` BOOL (C: applicable). Only width-product applies when M2 does not exist.

**C. Relationships**
- `P03.T.CycleCheck` (C: `cycle_start` given): `cycle_start` TIME · `on_a`, `on_b` BOOL · `status` ENUM(shared, not-shared).
- `P03.T.Union` (C: M2 exists and, if a `cycle_start` was given, it is shared): `start` TIME (= `cycle_start` if given and shared, else `base`) · `chain_id` FK→P01 Chain on [ℓ] · `uniform` BOOL.

**D. Operations**

| Op | Definition |
|---|---|
| OP.M1 | w₁ = gcd(w_a, w_b, φ_a − φ_b); offset φ_a mod w₁ (02 Prop 7, F2) |
| OP.PERIOD | lcm(w_a, w_b) |
| OP.M2 | exists iff (φ_a − φ_b)/gcd(w_a, w_b) is an integer (02 Prop 8); base = the shared line in [0, lcm) |
| OP.CYCLE | cycle_start on both lattices? (via P02.OP.INDEX) |
| OP.UNION | on [ℓ] from the start: K = K_{m′} ∪ K_{n′} (P01 join; 05 Prop 6.1) |

**E. Verification**

| ID | Condition |
|---|---|
| P03.V1 | w_a/w₁, w_b/w₁, (φ_a − φ₁)/w₁ **and (φ_b − φ₁)/w₁** are integers: M1 contains both lattices (corrected, R2-2: revision 2 omitted φ_b; the φ_a term holds by construction) |
| P03.V2 | gcd(w_a/w₁, w_b/w₁, (φ_a − φ_b)/w₁) = 1 (coarsest) |
| P03.V3 | the width-product identity always holds |
| P03.V4 | if M2 exists: base is on both lattices; m1-product, coprime-units and cycle-units hold |
| P03.V5 | if not: those three are `applicable = false`; there is no Union |
| P03.V6 | **(corrected, AR-15)** `uniform` ⇔ one of m′, n′ divides the other; since gcd(m′, n′) = 1 here, ⇔ min(m′, n′) = 1. Checked exhaustively for m′, n′ ≤ 30 (no exception). Master example (4, 3): not uniform; N-12 (1, 3): uniform |
| P03.V7 | a given `cycle_start` is used only if `shared` |

**F. Errors and non-existence:** P03.E1 InputError/`schema` if there are not exactly 2 lattices, or `lattice_a` = `lattice_b` · P03.N1 `no-common-cycle` · P03.N2 `not-shared` (no Union is built from it).

**G. Integration:** M1 → 04 (I-03); RowUnits, M2 → 06 (I-08); Union → 09 (I-12).

#### G.5.4 PROJECT-04 — Row 1 and boundary preservation (version 1.0.0 accepted and published, 2026-12-02, commit `47bdb9f`)

**Command `row1`**

| Request bundle `Row1Request` | Result bundle `Row1Result` |
|---|---|
| `lattice`: the M1 Lattice (SourceRef role `row1_lattice`) · `fit_mode` ENUM(G, S) · `rows`, `sounds`, `groups` (copied from P02) · `piece`: Piece | `row1`, `columns`, `alignments`, **`group_spans`** (consumed by I-06), `terminal`, `SourceRef` |

**A. Objects:** `P04.T.Piece`:

| Column | Type | Unit | Req | Meaning |
|---|---|---|---|---|
| `piece_id` | ID | — | R PK | |
| `span_start` (a) | TIME | u | R | on Λ₁; any coordinate, including negative ones (AR-3) |
| `span_end` | TIME | u | R | on Λ₁; > a |
| `finish` (t*) | TIME | u | O | default: span_end of the last group of the unique phase-B row (A4, AR-4) |
| `terminal_start` (t_s) | TIME | u | O | default: = finish. A different value is allowed and is reported as `not-at-finish` (N-5) |
| `terminal_end` (t_b) | TIME | u | O | absent → terminal status `absent` |

**B. Properties**
- `P04.T.Row1`: `row1_id` PK · `fit_mode` · `start_abs` INT (`abs1`) = i_abs(a) · `column_count` POS (`cols1`) = i_abs(span_end) − i_abs(a).
- `P04.T.Column`: `piece_index` NAT PK (`piece`) · `abs_index` INT (`abs1`) · `start`, `end` TIME (u); end = start + w₁.

**C. Relationships**
- `P04.T.Alignment`: (`row_id`, `kind` ENUM(group, sound), `boundary_index`) PK · `t` TIME (u; the **source coordinate, unaltered**) · `required` BOOL (true for the fit mode's set) · `status` ENUM(aligned, non-aligned) · `abs_index` INT (`abs1`, C: aligned) · `piece_index` INT (`piece`, C: aligned).
- `P04.T.TerminalSpan`, one row (conditional columns):

| Column | Type | Unit | Present when |
|---|---|---|---|
| `status` | ENUM(valid, absent, not-at-finish, off-grid, invalid-span, outside-piece) | — | always |
| `finish` | TIME | u | always (the designated t*) |
| `finish_abs` | INT | `abs1` | always (t* is on Λ₁, P04.V4) |
| `terminal_start` | TIME | u | all except `absent` |
| `terminal_end` | TIME | u | all except `absent` |
| `start_abs`, `end_abs` | INT | `abs1` | `valid`, `invalid-span` |
| `start_piece`, `end_piece` | INT | `piece` | `valid` |
| `n1` | POS | `cols1` | `valid` (= end_abs − start_abs) |
| `reason` | TEXT | — | all except `valid` |

The status is decided **in this order**: no terminal_end → `absent`; t_s ≠ t* → `not-at-finish`; t_s or t_b off Λ₁ → `off-grid`; t_b ≤ t_s → `invalid-span`; **t_s < a or t_b > span_end → `outside-piece`** (R2-4: Row 1 covers only the piece, so a terminal must lie inside it); otherwise `valid`.

- `P04.T.GroupSpan`: one row = one group seen on Row 1: (`row_id`, `group_index`) PK · `phase` ENUM(A, B) (copied from the Row) · `span_start`, `span_end` TIME (u, copied) · `start_abs`, `end_abs` INT (`abs1`) · `start_piece`, `end_piece` INT (`piece`). Present for every group, because group span endpoints are required boundaries under G-fit.

**D. Operations:** OP.ROW1 (Λ₁ over the piece; Columns; Alignments via P02.OP.INDEX) · OP.TERMINAL (the status order above; N₁).

**E. Verification**

| ID | Condition | Source |
|---|---|---|
| P04.V1 | a and span_end are on Λ₁ | E-6 |
| P04.V2 | every `required` alignment is `aligned` | F.3 |
| P04.V3 | `t` equals the copied source coordinate (X.V3) | Statement 8 |
| P04.V4 | t* is on Λ₁ (conditional on A4; 02 Prop 11, 02a K5) | |
| P04.V5 | `piece_index` = `abs_index` − `start_abs` for every row; never interchanged (U1) | AR-14 |
| P04.V6 | valid: n1 = end_abs − start_abs > 0, and a ≤ t_s < t_b ≤ span_end | 02a K5; R2-4 |
| P04.V7 | coverage ≠ occupancy (no claim of sound in every column) | 02a K4 |

**F. Errors and non-existence:** P04.E1 InputError/`schema`: a required boundary off Λ₁; span endpoints off Λ₁; t* off Λ₁; no unique phase-B row when finish is defaulted · P04.N1–N5 terminal statuses `absent`, `not-at-finish`, `off-grid`, `invalid-span`, `outside-piece`.

**G. Integration:** TerminalSpan → 05 (I-05), 06 (I-09), 07 (I-06); GroupSpan → 07 (I-06); Row1 → 09 (I-21).

#### G.5.5 PROJECT-05 — Polygon and staircase trajectories (version 1.0.0 accepted and published, 2026-12-02, commit `9ff243f`)

**Commands**

| Command | Request bundle | Result bundle |
|---|---|---|
| `trajectory` | `curves`: Curve (with SourceRef role `terminal_span` when n1 comes from P04) | **`curves`** (copied; consumed by I-07, I-10), `knots`, `samples`, `second_differences`, `shapes`, `SourceRef` |
| `refine` | `curve`: Curve · `factor` POS | `curves` (original and refined) · `knots`, `samples`, `shapes` for both · `refined`: Refined |
| `census` | `n` POS | `census`: CensusRow |

**A. Objects:** `P05.T.Curve`: `curve_id` PK · `n1` POS (`cols1`) · `composition` LIST⟨POS⟩ (the c_j; sum = n1; J = its length).

**B. Properties**
- `P05.T.Knot`: (`curve_id`, `j` NAT 0 … J) PK · `column` NAT (`term`) = C_j · `height` HEIGHT = j/J.
- `P05.T.Sample`: (`curve_id`, `representation` ENUM(polygon, staircase), `k` NAT 0 … n1) PK · `height` HEIGHT. `k` is a `term` index.
- `P05.T.SecondDifference`: (`curve_id`, `representation`, `k` 1 … n1−1) PK · `value` RAT.
- `P05.T.Shape`: (`curve_id`, `representation`) PK · `class` ENUM(affine, convex, concave, mixed), exclusive.
- `P05.T.CensusRow`: (`n`, `class`) PK · `count` NAT. **Polygon classification only** (the stated counts concern polygons).

**C. Relationships:** `P05.T.Refined`: (`curve_id`, `factor`) PK · `refined_curve_id` FK→Curve (each c_j × factor) · `polygon_class_same` BOOL · `staircase_class_same` BOOL.

**D. Operations**

| Op | Definition |
|---|---|
| OP.POLYGON | for C_j ≤ k ≤ C_{j+1}: y_k = j/J + (k − C_j)/(c_{j+1} J) |
| OP.STAIRCASE | y_k = j/J with j = max{ j : C_j ≤ k } (02a K6a) |
| OP.CLASSIFY | Δ²: all 0 → affine; all ≥ 0 → convex; all ≤ 0 → concave; else mixed |
| OP.REFINE | multiply every c_j by `factor`; classify both representations; compare |
| OP.CENSUS | classify the polygons of all 2^(n−1) compositions of n |

**E. Verification**

| ID | Condition | Source |
|---|---|---|
| P05.V1 | y₀ = 0, y_{n1} = 1, samples non-decreasing | |
| P05.V2 | polygon affine ⇔ all c_j equal | 02 Prop 13 |
| P05.V3 | staircase affine ⇔ all c_j = 1 | 02a K6a |
| P05.V4 | refine: `polygon_class_same` is always true; `staircase_class_same` may be false | 02 Prop 14; F1 |
| P05.V5 | census: Σ counts = 2^(n−1); affine = τ(n); affine + convex = p(n); affine + concave = p(n) | 06 §5 |

**F. Errors:** P05.E1 InputError/`schema`: composition sum ≠ n1, a part ≤ 0, an empty composition, factor ≤ 0.

**G. Integration:** Curve and Knot → 07 (I-07); Curve and Shape → 08 (I-10); census → 09 (I-13); VERIFY with 06.

#### G.5.6 PROJECT-06 — Divisibility and counting identities (version 1.0.0 accepted and published, 2026-12-02, commit `1e9965d`)

**Command `arithmetic`**

| Request bundle | Result bundle |
|---|---|
| `integers`: Integer rows (any number, each with a role) · `pairs`: RowPair requests (O) | for **every** Integer: Divisor, PrimePower, Class, FactorPair, CoprimePair, SquareFactor, AffineStructure; for every pair: PairCheck; `SourceRef` |

**A. Objects:** `P06.T.Integer`: `integer_id` PK · `value` POS · `role` ENUM(terminal-count, cycle-count, row-units, other). The role keeps N₁, ℓ and m′/n′ apart (U2). **Every integer is analysed in full whatever its role**: the row-unit counts 4 and 3 are analysed even if no common cycle exists.

**B. Properties**
- `P06.T.Divisor`: (`integer_id`, `d`) PK.
- `P06.T.PrimePower`: (`integer_id`, `p`) PK · `exponent` POS.
- `P06.T.Class`: `integer_id` PK · `class` ENUM(unit, prime, composite) · `tau` POS · `omega` NAT · `B` POS = 2^ω · `squarefree` BOOL.

**C. Relationships**
- `P06.T.FactorPair`: (`integer_id`, `a`) PK · `b` (a·b = value).
- `P06.T.CoprimePair`: (`integer_id`, `a`) PK · `b`.
- `P06.T.SquareFactor`: (`integer_id`, `d`, `u`) PK · `v` (d²uv = value, gcd(u, v) = 1).
- `P06.T.AffineStructure`: (`integer_id`, `J`) PK · `c` (J·c = value).
- `P06.T.PairCheck`: `pair_id` PK · `m_id`, `n_id` FK→Integer · `coprime` BOOL · `product` POS · `product_integer_id` FK→Integer (C: an Integer with that value and role cycle-count is supplied) · `is_coprime_pair_of_product` BOOL (C: same).

**D. Operations:** OP.ARITHMETIC (trial division; exact).

**E. Verification**

| ID | Condition | Source |
|---|---|---|
| P06.V1 | tau = #Divisor = #FactorPair = #AffineStructure | 03 §4–5 |
| P06.V2 | B = #CoprimePair ≤ tau, with equality ⇔ squarefree | 03a B1 |
| P06.V3 | #SquareFactor = tau | 03a B3; 04a M11 |
| P06.V4 | prime ⇔ exactly 2 divisors (value ≥ 2); 1 is a unit | 06 §5 |
| P06.V5 | PairCheck: if coprime and product = ℓ, then (m, n) is a CoprimePair of ℓ | 03 Prop 8.2 |
| P06.V6 | VERIFY with 05: the AffineStructure rows = the affine census count τ | 05 → 06 |

**F. Errors:** P06.E1 InputError/`schema` for value ≤ 0, or duplicate `integer_id`. ζ identities are reference material only.

**G. Integration:** from 03 (I-08) and 04 (I-09); → 09 (I-14).

#### G.5.7 PROJECT-07 — Main and terminal journeys (version 1.0.0 accepted and published, 2026-12-03, commit `5fc4ce7`)

**Command `journey`**

| Request bundle `JourneyRequest` | Result bundle `JourneyResult` |
|---|---|
| `states`, `edges`, `goals`, `path`: PathStep · `step_groups`: StepGroup (fixture) · `group_spans`: P04 GroupSpan (I-06, collection) · `terminal`: the P04 TerminalSpan (I-06, zero-or-one) · `curve`: the P05 Curve and Knots (I-07, optional) | `journey`, `prefix` (C), **`phases`** (computed by OP.PHASES), `terminal_steps` (C), `episode` (C), `chains` (C: episode produced), `states`, `edges`, `goals` (copied), `SourceRef` |

**A. Objects**
- `P07.T.State`: `state` ID PK.
- `P07.T.Edge`: (`from_state`, `to_state`) PK.
- `P07.T.Goal`: `state` PK.
- `P07.T.PathStep`: `step_index` NAT PK · `state` FK.
- `P07.T.StepGroup` (fixture, supplied): `step` POS PK · `row_id` ID · `group_index` NAT. It says which group each step corresponds to (phase assignment, E-8; never inferred).
- `P07.T.Phase` (**result**, computed by OP.PHASES): `step` POS PK (step i joins PathStep i−1 and i) · `phase` ENUM(A, B) · `start_abs`, `end_abs` INT (`abs1`). For each step, its StepGroup (row_id, group_index) is looked up in the routed GroupSpan rows. A missing or duplicate lookup is an InputError; the lookup is an operation of P07, because routing does not join across documents.

**B. Properties:** `P07.T.Journey`: `journey_id` PK · `status` ENUM(main-journey, not-first-arrival, not-arrived) · `first_arrival_index` NAT (C: not `not-arrived`) · `last_index` NAT · `episode_status` ENUM(produced, journey-not-main, not-arrived, terminal-not-valid, no-terminal-supplied).

**C. Relationships**
- `P07.T.Prefix` (C: `not-first-arrival`): `step_index` NAT PK (0 … first_arrival_index) · `state`. This is the main journey contained in the path; it is reported and **never silently substituted** for the path.
- `P07.T.TerminalStep` (C: episode produced): `level` NAT PK · `knot_term` NAT (`term`) = C_level · `knot_abs` INT (`abs1`) = finish_abs + C_level.
- `P07.T.Episode` (C: episode produced): `episode_id` PK · `journey_id` FK · `n2`, `n3`, `n1` POS (`cols1`) · `skeleton_chain_id` FK→P01 Chain (n₂ + n₃ + n₁; cuts {n₂, n₂ + n₃}).

**D. Operations:** OP.PHASES (StepGroup ⋈ GroupSpan → Phase) · OP.JOURNEY (edges, first arrival, status, prefix) · OP.EPISODE (only if status = main-journey **and** the terminal is supplied with status valid: n₂, n₃ from the phase ranges; terminal steps; skeleton via P01).

**E. Verification**

| ID | Condition |
|---|---|
| P07.V1 | every consecutive PathStep pair is an Edge |
| P07.V2 | main-journey ⇔ first goal index = last_index (04a M1; 05a P4) |
| P07.V3 | all A steps precede all B steps; step ranges are contiguous; the first B step starts where the last A step ends (A3) |
| P07.V4 | the terminal starts at the finish: TerminalSpan status valid and its start_abs = finish_abs, which equals the end of the last B step |
| P07.V5 | the skeleton composition = (n₂, n₃, n₁) (05a P7) |
| P07.V6 | episode rows exist ⇔ `episode_status` = produced |

**F. Errors:** P07.E1 InputError/`schema`: a path through a missing edge (N-7); a step without a phase; an unknown state · non-existence: `not-first-arrival`, `not-arrived` (journey); `journey-not-main`, `terminal-not-valid` (episode).

**G. Integration:** from 04 (I-06), 05 (I-07); → 08 (I-11); → 09 (I-15).

#### G.5.8 PROJECT-08 — Goals, outcomes and catalogue logic (version 1.0.0 accepted and published, 2026-12-03, commit `d48ddb3`)

**Commands**

| Command | Request bundle | Result bundle |
|---|---|---|
| `outcome` | `journey` (P07 Journey; required) · `episode` (**conditional:** present iff the journey's episode_status = produced) · `curve`: the **terminal Curve** (P05, role `terminal_curve`; **optional field, required when `episode` is present**) · `shape`: its polygon Shape (P05; same rule as `curve`) · `valuation`: Valuation (required) | `outcome`: Outcome, `SourceRef` |
| `catalogue` | `items`: CatalogueItem · `complements`: Complement · `implications`: ImplicationRequest | `shared`: Shared · `implications`: Implication |

**A. Objects**
- `P08.T.Valuation`: `episode_ref` ID PK · `valence` ENUM(success, disappointment) (O; **supplied, never inferred**) · `reference_c` POS (O; c*).
- `P08.T.CatalogueItem`: (`item_id`, `attribute`) PK.
- `P08.T.Complement`: (`attribute`, `complement`) PK.
- `P08.T.ImplicationRequest`: `implication_id` PK · `premise`, `conclusion` LIST⟨ID⟩.

**B. Properties:** `P08.T.Outcome`:

| Column | Type | Req | Meaning |
|---|---|---|---|
| `evaluation` | ENUM(evaluated, not-evaluated) | R | `not-evaluated` iff the journey is `not-first-arrival` (it is not a main journey; reason given) |
| `outcome` | ENUM(incomplete, success, disappointment) | C: evaluated | incomplete ⇔ journey `not-arrived` |
| `shape` | ENUM | C: completed | the terminal curve's polygon class |
| `training_match` | BOOL | C: completed and c* given | all c_j of the **terminal composition** = c* |
| `reason` | TEXT | C: not-evaluated | |

**C. Relationships**
- `P08.T.Shared`: `attribute` PK (I(C)).
- `P08.T.Implication`: `implication_id` PK · `valid` · `vacuous` BOOL · `counterexample` ID (C: not valid).

**D. Operations:** OP.OUTCOME · OP.CATALOGUE.

**E. Verification**

| ID | Condition |
|---|---|
| P08.V1 | not-arrived ⇔ incomplete; valence then absent |
| P08.V2 | training_match ⇒ shape affine; with n1 = J·c* fixed, affine ⇔ match (04a M6) |
| P08.V3 | `valid` ⇔ every item having the premise has the conclusion; `vacuous` ⇔ no item has the premise |
| P08.V4 | every item has exactly one attribute of each complement pair (05a P5) |
| P08.V5 | the curve's SourceRef is the same curve as the episode's terminal (X.V2 via I-10/I-11) |

**F. Errors:** P08.E1 InputError: a valence on an incomplete or not-evaluated journey; an outcome requested on a completed episode without a valence (N-10); a training match requested without a terminal curve.

**G. Integration:** from 05 (I-10), 07 (I-11); → 09.

#### G.5.9 PROJECT-09 — Common mathematical representations (version 1.0.0 accepted and published, 2026-12-03, commit `8971a7d`)

**Commands**

| Command | Request bundle | Result bundle |
|---|---|---|
| `project` | `fixtures`: FixtureReadings (Episode, skeleton **Chain** and Phase from P07; composition) · `unions` (O): P03 Union with its **Chain** (I-12) | `projections`: Projection · `chains` · `witnesses`: Witness |
| `correspond` | `n` POS · `counts`: P01 CountResult (**I-20**) · `census`: P05 CensusRow (I-13) · `arithmetic`: P06 Class, CoprimePair, FactorPair, SquareFactor (I-14) — all with SourceRef | `correspondences`: Correspondence |
| `losses` | *(every table of this request is keyed by (`fixture_id`, source key…), filled by `fixture-qualified` maps)* · `fixtures`: two FixtureReadings; their full objects arrive as contributions: `sounds` (P02, I-18), `row1` (P04, I-21), `journeys`, `states`, `edges`, `goals` (P07, I-19), `outcomes` (P08, I-17) | `losses`: Loss |

**A. Objects:** `P09.T.FixtureReading`: `fixture_id` PK · the referenced rows above (by SourceRef only; P09 never recomputes them).

**B. Properties**
- `P09.T.Projection`: (`fixture_id`, `reading` ENUM(row1-columns, arithmetic, story-steps, boundary-union)) PK · `chain_id` FK→Chain · `unit` ENUM(`cols1`, `unit(n)`, `step`). `boundary-union` comes from I-12; it is informational, with unit `cols1` on [ℓ], and is never treated as Row 1 (06 §8).
- `P09.T.Correspondence`: (`name` ENUM(cuts-compositions, equal-divisors, affine-divisors, coprime-subsets, factor-square), `n`) PK · `left_count` NAT · `right_count` NAT · `method` TEXT · `holds` BOOL = (left_count = right_count).

| name | left_count from | right_count from |
|---|---|---|
| cuts-compositions | P01 `count.partitions` | 2^(n−1) by P09's own enumeration |
| equal-divisors | P01 `equal_partitions` | P06 `tau` |
| affine-divisors | P05 census `affine` | P06 `tau` |
| coprime-subsets | P06 #CoprimePair | 2^ω from P06 `omega` |
| factor-square | P06 #FactorPair | P06 #SquareFactor |

**C. Relationships**
- `P09.T.Witness`: `witness_id` PK · `fixture_a`, `fixture_b` FK · `same_skeleton` BOOL · `differs_in` LIST⟨ID⟩ (properties whose full values differ).
- `P09.T.Loss`: (`fixture_pair`, `property`) PK · `status` ENUM(preserved, forgotten): **forgotten** iff the full objects differ in the property and the projections are equal.

**D. Operations**

| Op | Definition |
|---|---|
| OP.PROJECT | row1-columns: the Episode skeleton chain; arithmetic: the same n and composition read as a sum (n = n₂ + n₃ + n₁); story-steps: from the Phase rows, the number of steps in A and B, as a chain on [steps] |
| OP.CORRESPOND | as in the table above: counts taken from upstream rows and compared |
| OP.LOSSES | for each property in {n, block order, block lengths, equality, cuts, w₁, durations, sound attributes, heights, offsets, fit mode, states, graph, goal, valence}, compare the full values and the projections of the two fixtures |

**E. Verification**

| ID | Condition |
|---|---|
| P09.V1 | the row1-columns and arithmetic readings have the same n and composition |
| P09.V2 | story-steps uses unit `step`; any difference from row1-columns is reported, not forced (README M-H2) |
| P09.V3 | every Correspondence `holds` (05 Bijections 2.1, 3.1, 4.1, 6.2, 7.1) |
| P09.V4 | at least one Witness has `same_skeleton` and a non-empty `differs_in` (05 Prop 13.1) |
| P09.V5 | Loss: n, order, lengths, equality and cuts are never `forgotten` (06 §9) |

**F. Errors:** P09.E1 InputError: a reading with an unknown reading type; comparing chains of different n as the same fixture; a missing upstream row for `correspond`.

**G. Integration:** from 01, 03, 05, 06, 07 (I-12 … I-15); → 10.

#### G.5.10 PROJECT-10 — Integration (Stage 1 accepted; Stage 2 prepared for review, not §F.8 acceptance)

**Command `machine`**

| Request bundle `MachineRequest` | Result bundle `MachineReport` |
|---|---|
| `fixtures`: fixture input documents (by SHA) · `plan`: StagePlan · **`requirements`: StageRequirement** · `edges`: the approved edge rule set (by SHA) | `stages`: Stage · `contributions`: Contribution (outcomes only) · `edges`: EdgeCheck · `status`: MachineStatus · `assumptions`: Assumption · `limitations`: Limitation |

**A. Objects:**
- `P10.T.StagePlan`: one row = one **planned stage** (the planned identity, known before anything runs): (`fixture_id`, `stage_id`) PK · `component` ID · `command` ID.
- `P10.T.StageRequirement`: (`fixture_id`, `stage_id`, `requires_stage`, **`edge_id`**) PK (one row per carrying edge; revision 8, A) · `mode` ENUM(required, optional). **Scheduling follows the optional-dependency rules table below** (revision 8, C): a required requirement that is blocked makes this stage blocked; a required requirement that is not-run, routing-error or failed makes it not-run; an optional requirement that is blocked lets the stage run without that field; an optional requirement that is not-run, routing-error or failed makes the stage not-run. Examples: P07 `journey` requires P04 (required) and P05 (**optional**), so with N-4 (blocked P05) the journey still runs and reports episode_status `terminal-not-valid`. P08 `outcome` requires P07 (required) and P05 (optional), so with N-11 it runs and reports `incomplete`. P06 requires P03 (required) and P04 (optional: terminal-count only if valid).

**B. Properties:** `P10.T.Stage` (**scheduling status ≠ execution status**):

| Column | Type | Req | Meaning |
|---|---|---|---|
| `fixture_id`, `stage_id` | ID | R PK | |
| `schedule` | ENUM(completed, blocked, not-run, routing-error, failed) | R | **completed:** ran and published. **blocked:** a required input is a mathematical non-existence result. **not-run:** a requirement was not-run, routing-error or failed (see the optional-dependency table below). **routing-error:** a required contribution failed to route, or the request-level SORT failed, **before** any invocation (no run_id). **failed:** prepared and executed, with a non-ok execution status or a refused publication (has a run_id) |
| `run_id` | RUN | C | completed or failed only; **a blocked or not-run stage has no invocation** |
| `execution` | INFRA-02 status ENUM | C | completed or failed only |
| `publication` | ENUM(accepted, refused) | C | completed or failed only |
| `blocked_by` | ID | C | blocked or not-run: the requirement stage |
| `reason` | TEXT | C | not completed |

**Optional-dependency rules** (a requirement with `mode` = optional):

| The optional dependency … | The consumer … | Report |
|---|---|---|
| completed (published) | runs, with the input included | normal |
| **blocked** (mathematical non-existence) | runs **without** that input; its field is absent | stage note: "optional input absent: blocked by <stage>" |
| **routing-error** | is **not-run** | the defect stays visible; it is never treated as non-existence |
| **failed** (execution or publication) | is **not-run** | the failure stays visible |
| not-run | is **not-run** | |

Only legitimate mathematical non-existence lets a stage proceed without an input; every defect stops its dependants.

`P10.T.MachineStatus` (one row): `status` ENUM(complete, complete-with-nonexistence, incomplete) · `completed`, `blocked`, `not_run`, `routing_error`, `failed` NAT (stage counts).
- **complete:** every stage completed.
- **complete-with-nonexistence:** some stages blocked or skipped optional inputs only because of mathematical non-existence, and nothing failed.
- **incomplete:** any routing-error, failed or not-run caused by a defect.

**C. Relationships**
- `P10.T.EdgeCheck`: one row = one routing attempt for one planned consumer stage: (`fixture_id`, `edge_id`, `to_stage`) PK · `from_run` RUN (the producer's published run; R) · `outcome` ENUM(routed, blocked, routing-error) · `to_run` RUN (**C: only once the consumer has been prepared**, which happens only after `routed`) · `reason` (C).
- `P10.T.EdgeCheckItem`: (`fixture_id`, `edge_id`, `to_stage`, `check`) PK · `check` ENUM(X.V1, X.V2, X.V3, X.V4, version, units, assumptions) · `passed` BOOL · `detail` TEXT.
- (`StageRequirement` replaces the revision-4 StageDependency.)

**D. Operations:** OP.SCHEDULE (topological order of StagePlan) · OP.RUN (INFRA-02 `prepare` → `execute` → `publish`) · OP.BUILD-INPUT (copy published rows, add SourceRef) · OP.CHECK-EDGE (§G.6 checks).

**E. Verification**

| ID | Condition |
|---|---|
| P10.V1 | every completed stage has a published, intact result row (INFRA-02) |
| P10.V2 | every edge's EdgeCheck passed before its consumer ran |
| P10.V3 | a non-existence result blocks dependants; it never becomes `failed` or a number |
| P10.V4 | blocked, not-run and **routing-error** stages have no `run_id`; an EdgeCheck has a `to_run` only after the consumer was prepared |
| P10.V5 | the report lists assumptions A1–A6 and the limitations |

**F. Errors:** a failed stage (crash, timeout, invalid output, refused publication) gives `schedule` = failed, and dependants are not-run. P10 itself exits 0 with the report, unless its own trusted configuration is broken (exit 1).

**G. Integration:** runs 01–09 (I-16). Contains no mathematics.

---

### G.6 Integration table (DATA edges, complete fields)

| Edge | Producer: table(columns) | Consumer: bundle.field (columns) | SourceRef role | Precondition |
|---|---|---|---|---|
| I-01 | P02 Fit(status, lattice_id) + Lattice(width, offset), row of phase A | P03 MergeRequest.lattices[a] (width, offset) | `lattice_a` | Fit status = fitted; mode = the requested fit mode |
| I-02 | the same, phase B row | P03 MergeRequest.lattices[b] | `lattice_b` | as I-01; a different row |
| I-03 | P03 M1(width, offset) | P04 Row1Request.lattice | `row1_lattice` | the P03 run's SourceRefs are I-01/I-02 of the same fixture |
| I-04 | P02 Row, Sound, Group (all columns) | P04 Row1Request.rows, sounds, groups | `row`, `sound`, `group` | the same P02 run(s) as I-01/I-02 |
| I-05 | P04 TerminalSpan(n1, status) | P05 Curve.n1 | `terminal_span` | status = valid; otherwise the P05 stage is **blocked** |
| I-06 | P04 TerminalSpan (pipeline `terminal`, zero-or-one) + GroupSpan (pipeline `group_spans`, one-or-more): **one producer** | P07 JourneyRequest.terminal, .group_spans | `terminal_span`, `group_span` | the same P04 run; P07 computes Phase from StepGroup ⋈ GroupSpan (OP.PHASES) |
| I-07 | P05 Curve(composition) + Knot(j, column) | P07 JourneyRequest.curve | `terminal_curve` | the curve's `terminal_span` SourceRef = the I-06 P04 row |
| I-08 | P03 RowUnits(units) + M2(cycle_units, status) | P06 Integer (role row-units; role cycle-count, C: M2 exists) | `row_units`, `cycle` | row-units always; cycle-count only if M2 exists |
| I-09 | P04 TerminalSpan(n1) | P06 Integer (role terminal-count) | `terminal_count` | status = valid |
| I-10 | P05 Curve(composition) + Shape(polygon class) | P08 OutcomeRequest.curve, shape | `terminal_curve`, `terminal_shape` | the same curve as I-07 |
| I-11 | P07 Journey, Episode | P08 OutcomeRequest.journey, episode | `journey`, `episode` | — |
| I-12 | P03 Union + its Chain | P09 `ProjectRequest.unions` → Projection reading `boundary-union` | `union` | M2 exists; otherwise the field is absent (optional requirement) |
| I-13 | P05 CensusRow | P09 CorrespondRequest | `census` | n equal |
| I-14 | P06 Class, CoprimePair, FactorPair, SquareFactor | P09 CorrespondRequest | `arithmetic` | n equal |
| I-15 | P07 Episode(skeleton), Phase | P09 ProjectRequest | `episode`, `phases` | — |
| I-16 | every stage | P10 report | — | — |
| **I-17** | P08 Outcome(evaluation, outcome, shape) | P09 LossesRequest | `outcome` | the same fixture (R2-5) |
| **I-18** | P02 Sound (one-or-more): **one producer** | P09 LossesRequest.sounds | `sound` | the same fixture |
| **I-21** | P04 Row1 (exactly-one) | P09 LossesRequest.row1 | `row1` | the same fixture (split from the revision-5 I-18, which had two producers) |
| **I-19** | P07 Journey(status) + State, Edge, Goal (published by P07 `journey`) | P09 LossesRequest | `journey`, `graph` | the same fixture |
| **I-20** | P01 CountResult(partitions, equal_partitions) | P09 `CorrespondRequest.counts` | `counts` | n equal (AR-20) |

**Every edge** checks X.V1–X.V4 (§G.1.4), interface versions, units (U1, U2), the recorded assumptions, and propagates non-existence as `blocked`, never as numbers.

---

### G.7 Master example as tables (fixture `M`, corrected per AR-1)

#### G.7.1 Input rows (fixture M)

**P02.T.Row:** `row2` phase A · `row3` phase B.

**P02.T.Sound** (u)

| row_id | group_index | sound_index | start | end |
|---|---|---|---|---|
| row2 | 0 | 0 | 0 | 3/2 |
| row2 | 0 | 1 | 3/2 | 2 |
| row2 | 1 | 0 | 2 | 7/2 |
| row2 | 1 | 1 | 7/2 | 4 |
| row3 | 0 | 0 | 4 | 5 |
| row3 | 0 | 1 | 5 | 11/2 |
| row3 | 1 | 0 | 11/2 | 13/2 |
| row3 | 1 | 1 | 13/2 | 7 |
| row3 | 2 | 0 | 7 | 8 |
| row3 | 2 | 1 | 8 | 17/2 |
| row3 | 3 | 0 | 17/2 | 19/2 |
| row3 | 3 | 1 | 19/2 | 10 |

**P04.T.Piece:** span [0, 13]; finish default (= 10); terminal_start default; terminal_end 13.
**P05:** composition (2, 2, 2).
**P07:**
- states A, A1, M, B1, B2, B3, B;
- edges A→A1, A1→M, M→B1, B1→B2, B2→B3, B3→B, B→B3;
- goal {B};
- path A … B (7 states).

**P08:** valence success; c* = 2.

#### G.7.2 Expected rows by stage (exact; independently recalculated by ChatGPT for stages A–D)

**A — P02 `fit-rows`, modes G and S**

| set_id | B | width | offset | native (G) | multiples | V4 |
|---|---|---|---|---|---|---|
| row2.G | 0, 2, 4 | 2 | 0 | 0, 1, 2 | 1, 1 | ✓ |
| row2.S | 0, 3/2, 2, 7/2, 4 | 1/2 | 0 | — | 3, 1, 3, 1 | ✓ |
| row3.G | 4, 11/2, 7, 17/2, 10 | 3/2 | 1 | 2, 3, 4, 5, 6 | 1, 1, 1, 1 | ✓ |
| row3.S | 4, 5, 11/2, 13/2, 7, 8, 17/2, 19/2, 10 | 1/2 | 0 | — | 2, 1, 2, 1, 2, 1, 2, 1 | ✓ |

- P02.V5: width_G/width_S = 4 for row2 and 3 for row3.
- `skeleton`: row2 (1, 1) on [2]; row3 (1, 1, 1, 1) on [4].

**B — P03 `merge` (row2.G, row3.G; no cycle_start)**
- M1: w₁ = 1/2, offset 0.
- lcm 6.
- M2: exists, base 4, ℓ = 12.
- RowUnits: a 4, b 3.
- Identities: all 4 applicable and holding.
- Union: start 4; chain (12, {3, 4, 6, 8, 9}) = (3, 1, 2, 2, 1, 3); `uniform` false (min(4, 3) ≠ 1).

**C — P04 `row1` (G)**
- Row1: start_abs 0; column_count 26.
- Group alignments (required, aligned; abs = piece here because a = 0): row2 0, 4, 8; row3 8, 11, 14, 17, 20.
- Sound alignments (not required; all aligned here because g^S = w₁): row2 0, 3, 4, 7, 8; row3 8, 10, 11, 13, 14, 16, 17, 19, 20.
- TerminalSpan: valid; finish 10; finish_abs 20; terminal 10 → 13; start_abs 20, end_abs 26; start_piece 20, end_piece 26; n1 6.

**D — P05 `trajectory` (c = (2, 2, 2))**
- Knots: (j, term, height) = (0, 0, 0), (1, 2, 1/3), (2, 4, 2/3), (3, 6, 1).
- Polygon samples 0, 1/6, 1/3, 1/2, 2/3, 5/6, 1 → affine.
- Staircase samples 0, 0, 1/3, 1/3, 2/3, 2/3, 1 → Δ² = 1/3, −1/3, 1/3, −1/3, 1/3 → mixed.
- `refine` ×2: (4, 4, 4) is polygon affine (same); (1, 1, 1, 1, 1, 1) → (2, …, 2) changes staircase affine → mixed.
- `census` n = 6: affine 4, convex 7, concave 7, mixed 14.

**E — P06 `arithmetic`** (integers: 6 terminal-count, 12 cycle-count, 4 and 3 row-units; pair (4, 3))

| value | role | divisors | class | τ | ω | B | squarefree |
|---|---|---|---|---|---|---|---|
| 6 | terminal-count | 1, 2, 3, 6 | composite | 4 | 2 | 4 | yes |
| 12 | cycle-count | 1, 2, 3, 4, 6, 12 | composite | 6 | 2 | 4 | no |
| 4 | row-units | 1, 2, 4 | composite | 3 | 1 | 2 | no |
| 3 | row-units | 1, 3 | prime | 2 | 1 | 2 | yes |

- 6: affine structures (1, 6), (2, 3), (3, 2), (6, 1).
- 12: coprime pairs (1, 12), (3, 4), (4, 3), (12, 1); square factors 4 (d = 1) + 2 (d = 2: (2, 1, 3), (2, 3, 1)) = 6 = τ.
- PairCheck (4, 3): coprime; product 12; is a coprime pair of 12.

**F — P07 `journey`**
- Phases: steps 1–2 A [0, 4], [4, 8]; steps 3–6 B [8, 11], [11, 14], [14, 17], [17, 20] (abs1).
- Journey: main-journey, first 6, last 6, episode produced.
- TerminalSteps: (level, term, abs) = (0, 0, 20), (1, 2, 22), (2, 4, 24), (3, 6, 26).
- Episode: n2 8, n3 12, n1 6; skeleton (26, {8, 20}) = (8, 12, 6).

**G — P08**
- `outcome`: evaluated; success; affine; training_match yes.
- `catalogue` (E1–E4): Shared {completed}.
  - {success} ⇒ {affine}: invalid (E2).
  - {affine} ⇒ {success}: invalid (E3).
  - {incomplete} ⇒ {success}: valid, vacuous.

**H — P09**
- `project`: row1-columns (26, {8, 20}) unit `cols1`; arithmetic 26 = 8 + 12 + 6; story-steps (6, {2}) = (2, 4) unit `step`.
- `correspond` n = 6: cuts-compositions 32 = 32; equal-divisors 4 = 4; affine-divisors 4 = 4; coprime-subsets 4 = 2²; factor-square 4 = 4.
- `losses` (M against its integer twin): w₁ and durations forgotten; n, order, lengths, equality and cuts preserved.

**P10:** all stages completed and published; all EdgeChecks passed.

#### G.7.3 Coordinate fixtures (AR-14), verified exactly

| Fixture | Change from M | Λ₁ | Piece start a | i_abs(a) | Row 2 group boundaries (abs / piece) | Finish (abs / piece) | Terminal (abs / term) | M2 base (in [0, 6)) |
|---|---|---|---|---|---|---|---|---|
| **S-1** non-zero start | every time + 4 (span [4, 17]) | w₁ 1/2, φ₁ 0 (row3 offset 1/2) | 4 | 8 | 8, 12, 16 / 0, 4, 8 | 28 / 20 | 28 … 34 / 0 … 6 | 2 |
| **S-2** negative start | every time − 3 (span [−3, 10]) | w₁ 1/2, φ₁ 0 (row2 offset 1, row3 offset 1) | −3 | −6 | −6, −2, 2 / 0, 4, 8 | 14 / 20 | 14 … 20 / 0 … 6 | 1 |

**Expected:**
- `piece` and `term` columns are identical to fixture M;
- `abs1` columns differ by +8 and −6;
- every count (26, 6, 12) is unchanged.

These fixtures catch any code that uses an absolute index as a local one. In S-1 the M2 base (2) lies before the piece; a requested `cycle_start` of 8 is shared and is used for the union (P03.V7).

---

### G.8 Negative fixtures and counterexamples (each with its request)

| ID | Request (command: changed rows) | Expected result rows | Kind |
|---|---|---|---|
| N-1 | P03 `merge`: lattices given directly (origin fixture): (2, 0), (3/2, 5/4) | M1 w₁ 1/4; RowUnits 8, 6; M2 `no-common-cycle`; only width-product applicable; no Union | non-existence |
| N-2 | P02 `fit-set`: points [] and [0] | Fit `unconstrained` for both | non-existence |
| N-3 | P02 `fit-rows`: a sound start written as `0.5` | error UnsupportedInput / float, with path | error |
| N-4 | P04 `row1`: terminal_end 53/4 | TerminalSpan `off-grid` | non-existence |
| N-5a | P04: terminal_end 10 (≤ t_s) | `invalid-span` (start_abs 20, end_abs 20) | non-existence |
| N-5b | P04: terminal_start 21/2, finish unchanged 10 | `not-at-finish` | non-existence |
| N-6 | P07: path …, B, B3, B | Journey `not-first-arrival` (6, 8); Prefix A … B; episode_status `journey-not-main` | non-existence |
| N-7 | P07: path A, M, … | error: missing edge A→M | error |
| N-8 | P05 `trajectory`: n1 5, c (3, 2) | polygon convex | counterexample |
| N-9 | P08 `outcome`: terminal curve (3, 3, 3), c* 2 | affine; training_match false | counterexample |
| N-10 | P08 `outcome`: no valence on a completed episode; or a valence with the E5 journey | error | error |
| N-11 | P07: path A, A1, M, B1; then P08 | `not-arrived`; episode_status `not-arrived`; outcome incomplete | non-existence |
| **N-12** | P03 `merge`: lattices (1/2, 0), (3/2, 0) | w₁ 1/2; RowUnits 1, 3; ℓ 3; Union (1, 1, 1) **uniform true** (AR-15) | counterexample |
| M′ | P02/P04: row2 group 0 sounds [0, 5/4], [5/4, 2] | S-fit width 1/4; sound 5/4 `non-aligned` under G; Row 1 still 26 columns | valid |
| Gap-in-group | P02: row2 group 0 sounds [0, 1/2], [3/2, 2] (a gap inside the group) | group span [0, 2] unchanged; valid (AR-1 qualification) | valid |
| Blocked | P10 with N-4 | P05 `blocked` (blocked_by the P04 stage); P07 episode `terminal-not-valid`; no run_id for the blocked stage | non-existence |

---

### G.9 Architecture verification

#### G.9.1 The nine checks

| # | Check | Result |
|---|---|---|
| 1 | every required input has a defined source | ✓ request bundles in §G.5; SourceRef in §G.1.4; edges in §G.6 |
| 2 | every output has a defined meaning | ✓ row statements and column meanings |
| 3 | every relationship has a verification condition | ✓ category E; X.V1–V4; edge preconditions |
| 4 | every operation has a source or an identified engineering decision | ✓ §G.5 sources; AR decisions in §G.11 |
| 5 | accepted components remain compatible | ✓ P01 mapped to accepted functions; INFRA-01/02 unchanged; KeyPart/SourceRef are new per-project schemas |
| 6 | no undocumented conversions | ✓ §G.1.3: OP.INDEX only; piece/term defined as differences |
| 7 | no dependency cycles | ✓ §G.3: all edges go upward |
| 8 | non-existence never becomes a number | ✓ status ENUMs; P10 `blocked` |
| 9 | no conjecture becomes a fact | ✓ no musical or narrative claims in any table; valence supplied |

#### G.9.2 Completeness checks (ChatGPT, review of revision 1)

| Check | Result in revision 2 |
|---|---|
| every command has request and result bundles | ✓ 21 commands, §G.5 command tables |
| every referenced table and column exists | ✓ by construction; to be confirmed by the traceability tool (§G.12) |
| every primary and foreign key is defined | ✓ PK/FK columns in every table |
| every derived value has an operation | ✓ Op tables |
| every operation has verification IDs | ✓ |
| every negative fixture is representable | ✓ §G.8 names the request bundle and fields (N-1 direct lattices, N-2 `fit-set`, N-5b `terminal_start`) |
| every DATA edge has complete source and destination fields | ✓ §G.6 |
| §G.2, §G.3, §G.5.G and §G.6 are reconciled | ✓ (03→06, 04→06 added everywhere) |
| planned vs completed verification is distinguished | ✓ the "Verification state" column in §G.2 |

*An honest limit:* these checks were made by reading. A machine check (the traceability tool, §G.12) is planned for checkpoint A and will be the first proof.

---

### G.10 Historical 24 jobs: cross-reference

**Class:** **M** supported by the abstract machine (exact, supplied inputs) · **E** Phase-2 engineering (not authorized) · **U** unresolved mathematics first (Fallback Method) · **X** empirical (outside scope, 06 §13).

| Job | Short title | Supported by | Class | What remains |
|---|---|---|---|---|
| 01 | MIDI/JSON ingestion | INFRA-01 | E | P2-01, P2-03 |
| 02 | audio, sheet music | — | U + X | approximate fit (open problem 1) |
| 03 | playback | — | E | P2-05 (reliability gate) |
| 04 | loop discovery | — | U | define recurrence (P2-04) |
| 05 | phrasing, breath | — | X | Statement 19 untested |
| 06 | storyboard binding | P07 (supplied) | M / X | automatic binding |
| 07 | row assignment | P02 input (supplied) | M / U | allocation algorithm |
| 08 | Stage A fitting | **P02** | M | measured data needs open problem 1 |
| 09 | grid u without snapping | **P02.OP.INDEX**, §G.1.3 | M | — |
| 10 | Stage B merger | **P03** | M | M1 chosen conditionally (02 Rem 10.2) |
| 11 | uniformity verification | **P03.V1–V2**, P04.V2 | M | — |
| 12 | Row 1, identity | **P04** | M / U | identity is an analogy (Statements 3, 14) |
| 13 | journey 1 + 1 | **P07** | M | "= 2" is an analogy |
| 14 | terminal and outcome | **P04, P07, P08** | M / U | gesture detection |
| 15 | 2D graph | **P05** | M | H₁ vs H₂ (open problem 3) |
| 16 | cross-piece comparison | **P10**, P09 | M / X | meaning untested |
| 17–19 | displays | P03/P05 tables | E | P2-02 |
| 20 | animation | — | E | outside current phases |
| 21 | audit inspector | INFRA-02 records, CSVs, §G.5 tables | M (non-GUI) / E | GUI |
| 22 | regression gates | `run_all_checks.py`, checkpoints | M | — |
| 23 | authentic validation | — | X | out of scope |
| 24 | final demonstration | **P10** (abstract) | M / E | the visual machine is Phase 2 |

This is a planning overview, not an authorization.

---

### G.11 Decisions AR-1 … AR-16

| # | Decision | Status |
|---|---|---|
| AR-1 | corrected master fixture (§G.7.1); spans are defined by their outer endpoints only, with **no** occupancy requirement (gap-in-group fixture) | **accepted** (ChatGPT r1) |
| AR-2 | groups of a row do not overlap (P02.V7): a modelling restriction | **accepted** |
| AR-3 | the piece may start at any time on Λ₁, including negative times; absolute and local indices kept separate (AR-14) | **accepted** |
| AR-4 | default finish = the last group end of the **unique** phase-B row; terminal start is a separate column (P04.T.Piece) | **accepted** |
| AR-5 | domain validation uses InputError/`schema`; INFRA-01 is unchanged | **accepted** |
| AR-6 | object identity: replaced by AR-13 | **revised** |
| AR-7 | P10 copies published values only, verified by X.V1–V4 | **accepted** |
| AR-8 | H₁ height samples: deferred until an input contract exists; stays in the mathematical reference | **accepted (deferred)** |
| AR-9 | 03→06 and 04→06 are DATA; 05→06 is VERIFY; reconciled in §§2, 3, 5, 6 | **accepted** |
| AR-10 | a command may run several operations; operation IDs stay distinct | **accepted** |
| AR-11 | registry schemas represent the wire tables; operations enforce domain invariants | **accepted** |
| AR-12 | P02 bundles P01 for `skeleton` (M-A4) only; the fitting does not use P01 | **accepted** |
| AR-13 | source references by (`origin`, document SHA, `source_run`, `source_table`, typed `source_key`); a multi-source `SourceRef` table; X.V1–V4 | **for review** |
| AR-14 | coordinate systems `u`, `nat(L)`, `abs1`, `piece`, `term`, plus count units; fixtures S-1, S-2 | **for review** |
| AR-15 | P03.V6 corrected: the union is uniform ⇔ one block count divides the other (⇔ min = 1 in the coprime case); exhaustive check to 30; N-12 | **for review** |
| S-AR-1 | **the Author's universal tagged-data sorter** is supporting infrastructure INFRA-03 `machine_sorter` (not an eleventh project): rule tables + checker + sorter (§G.4.4); it is built after INFRA-02 is published and before PROJECT-01 1.1.0 | **for review** |
| S-AR-2 | rule tables are the **single source** of every column dictionary; project registry schemas are generated from them (refines AR-11); the §G.5 markdown is checked against them (S.K8) | **for review** |
| S-AR-3 | the rule set is pinned once per tagged document by its SHA-256, so a per-record schema version is not needed (difference from ChatGPT's list); an optional strict tagged-CSV reader for people is deferred | **for review** |
| S-AR-4 | tables whose columns are all key columns are supplied as `row` records (revision 4: a record **kind**, replacing the `@row` tag) | **for review** |
| S-AR-5 | the sorter checks **structure only** (types, units, keys, FKs, presence, conditions, cardinality, the closed S.C catalogue); mathematical invariants stay in each executable's category E; the sorter never invents, corrects, converts or overwrites | **for review** |
| AR-16 | complete request and result bundles for all 21 commands; the P04 terminal_start column; the P06 analysis of every role; the P07 prefix and episode_status; the P08 terminal curve and `not-evaluated`; P09 and P10 complete; P10 scheduling ≠ execution | **for review** |
| S-AR-6 | five record kinds (cell, row, scalar, empty-table, absent); an empty list ≠ an empty table; no nesting below cells | **for review** |
| S-AR-7 | each table appears in at most one field of a bundle, so the destination identity is (table, key) and records carry no field; P01 ChainPair refers to chains by key | **for review** |
| S-AR-8 | `ForeignKeyRule`: whole-tuple foreign keys with presence and scope; `RelationRule`: offset < width made explicit | **for review** |
| S-AR-9 | routing = an **ordered pipeline** (Edge, EdgeStep: start, join, filter, expect, status; EdgeMap) with the outcomes routed, blocked and routing-error; the order fixes when selection, joins, cardinality and mathematical status are checked (revision 5); computations stay in executables (P04 GroupSpan) | **for review** |
| S-AR-11 | **sections and ownership** (the Author): one logical master structure; a section = (rule set, bundle) owned by one executable and job; a section instance = one sealed document; `SectionRule` + SORT step 3a + S.K11; no shared mutable table (§G.4.4.12) | **for review** |
| S-AR-12 | **writer identity from trusted context** (WriterContext: the invocation's component and command, the rule set, the fixture or edge and its stage), never from provenance; SectionWriter rows; output = exactly one job writer (revision 8) | **for review** |
| S-AR-13 | **section store** (S.OP.STORE/LOAD): no-overwrite creation via `os.link`, fail closed; an append-only hash-chained ledger with an optional trusted head anchor; restart verification by SHA-256, not by HMAC; INFRA-02 `publish` unchanged (revision 8) | **for review** |
| S-AR-10 | a hand-written bootstrap schema reads the rule tables; the self-describing meta rule set is a cross-check only | **for review** |

**Identifier note:** ChatGPT's review of revision 2 used AR-17 … AR-20 for its findings; that review was recovered and is mapped above. The sorter decisions use the S-AR namespace.

**ChatGPT's revision-2 findings, now received** (relayed with the review of revision 4), and their status:

| Finding | Correction | Status |
|---|---|---|
| AR-13 complete source identities | R2-1 (`ref_id` key) and §G.1.4 | **accepted** |
| AR-17 merger verification (both offsets; gcd(w_a/w₁, w_b/w₁, (φ_a − φ_b)/w₁) = 1; for N-1 the wrong form gives gcd(8, 6, 0) = 2, the right form gcd(8, 6, −5) = 1) | R2-2; P03.V1–V2 | **accepted** |
| AR-18 group gaps and skeletons ([0, 2], [3, 5] → (2, 1, 2)) | R2-3; P02.V8 reworded in revision 5 (chronological, not alternating) | **accepted** |
| AR-19 finite terminal coverage ([10, 14] in [0, 13]) | R2-4 (`outside-piece`) | **accepted** |
| AR-20 integration completeness | revision 5: result bundles now publish Sound (P02), Chain (P03), GroupSpan (P04), Curve (P05), Chain, Phase, State, Edge, Goal (P07); I-20 (P01 → P09 `correspond`); I-12 receives `ProjectRequest.unions`; P10 separates the planned stage (StagePlan) from the invocation (`to_run` only after prepare); `routing-error` has no run_id; optional requirements let P07/P08 run for N-4/N-11 | **for review** |

**Revision-2 defects corrected in revision 4,** inferred from the headings ChatGPT gave and to be checked against its review:

| # | Defect | Correction |
|---|---|---|
| R2-1 | SourceRef primary key (derived_table, derived_key, role) collides when one role has several sources | `ref_id` primary key; the full tuple is unique (§G.1.4) |
| R2-2 | P03.V1 omitted (φ_b − φ₁)/w₁, so it did not prove that M1 contains lattice b | added (§G.5.3) |
| R2-3 | the group skeleton ignored gaps between groups (allowed by AR-2) | cuts at every group start and end; `SkeletonBlock` kinds group and gap (§G.5.2) |
| R2-4 | a terminal span could extend beyond the piece that Row 1 covers | status `outside-piece`; P04.V6 (§G.5.4) |
| R2-5 | the P09 `losses` inputs and P08 → P09 had no integration edges | I-17, I-18, I-19 (§G.6) |

---

### G.12 How code and tests reference this architecture

| Element | Rule |
|---|---|
| package | `projectNN_<name>/`: `rules/` (the approved rule set: request and result rules, as a `machine-sorter.rules` document plus CSV), `core.py` (operations), `cli.py` (commands: decode → INFRA-03 sort → operation → tag → encode), tests, INTERFACE, COMPLETION_RECORD, evidence. The registry schemas are **generated** from the rules (AR-18) |
| docstrings | the first line names the operation ID, for example `"""P02.OP.FIT — …"""` |
| tests | named by verification, error or fixture ID (`test_P02_V4_…`, `test_N_12_…`); every V-ID and E-ID has at least one test |
| fixtures | `master_example/`: §G.7.1 inputs and §G.7.3/§G.8 fixtures as request documents; §G.7.2 expected rows as tables |
| traceability tool | is the INFRA-03 rule checker (S.K8, S.K9) plus an ID scan of code and tests: one CSV row per ID, implemented? tested? It is the machine check behind §G.9.2 |
| changes | a change to a table or operation changes this architecture first (reviewed), then the code |

---

### G.13 Changes

**Revision 9** (localized, after ChatGPT's review of revision 8, which accepted S-AR-12 and S-AR-13 in principle; **proposed as the final architecture before consolidation and the staged INFRA-03 implementation**):
- **STORE bound to verified bytes** by calling INFRA-02 `Runner.publish` unchanged into a unique temp name, then linking; the stored section is exactly the verified output; `normalization-mismatch`.
- **Assembled inputs:** each contribution's WriterContext is authorized separately; the `assembled` context and SectionContributor rows; `contributors_sha256` in the ledger.
- **`fixture-qualified`** uses the source fixture's ID from the producing stage, verified against the SourceRef chain.
- **Section-store implementation acceptance conditions SS-1 … SS-7:** single ledger writer by lock, no partial entries, interruption boundaries, three section states, unique input IDs, an anchored restart and the truncation limit, concurrency tests.
- Independent Linux confirmation of the `os.link` / `os.replace` behaviour (ChatGPT) recorded.

**Revision 8** (localized, after ChatGPT's review of revision 7, which accepted S-AR-11 in principle):
- **Writer identity:** WriterContext from trusted context, SectionWriter rows, `command` in SectionRule, S.K11 extended (S-AR-12).
- **§G.4.4.13 section store:** no-overwrite `os.link` creation, hash-chained ledger, restart verification, honest trust model, E-S12 … E-S21 (S-AR-13).
- **Protection summary corrected:** three distinct guarantees; the revision-7 claim of "impossible" replacement is withdrawn.
- **Revision-6 corrections A–E:** `edge_id` in the StageRequirement key; `fixture-qualified` keys for P09; precise scheduling wording; P08 curve and shape conditional on the episode; P04 Row1 → I-21.

**Revision 7** (the Author's master-sorter sections): §G.4.4.12 sections and ownership (address hierarchy, `SectionRule`, SORT step 3a `unauthorized-writer`, checker S.K11, protection summary, worked examples for P01 `count` and P02 `fit-rows`, a negative example); S-AR-11. Revision 6's review is pending; nothing else changed.

**Revision 6** (localized, after ChatGPT's review of revision 5):
- **Collections:** routing cardinalities exactly-one, zero-or-one, one-or-more, zero-or-more; mapping over collections; map-collision; explicit empty contributions; per-tuple status (I-04 written out; E-S7d).
- **One producer per edge;** Contribution and S.OP.ASSEMBLE, with contribution-level vs request-level validation and `contribution-conflict` (E-S7e).
- **I-06** single-producer; P07 computes Phase (OP.PHASES); GroupSpan carries `phase`.
- **I-18** split, with **I-21** added.
- **P10:** MachineRequest gains `requirements`; optional-dependency rules (only mathematical non-existence lets a stage proceed); MachineStatus.
- **E-S7c** has its own `fit-set` pipeline.
- The stale identifier note and the stale header are removed.

**Revision 5** (localized, after ChatGPT's review of revision 4 and the recovered revision-2 findings):
- **AR-20:** the result bundles are completed and the edges reconciled (§§3, 5, 6); P10 has StagePlan/StageRequirement (required vs optional), schedule `routing-error`, EdgeCheck with a conditional `to_run`, and EdgeCheckItem.
- **Routing:** an ordered EdgeStep pipeline (start, join, filter, expect, status) replaces EdgeSelect/EdgeJoin; I-01 is rewritten, and E-S7a/b/c separate routed, routing-error and blocked.
- **Structured values:** `KEY` is the only structured column type; `S.T.Literal` holds typed rule values.
- **Verification:** S.V8 limited to per-field structure; S.V2/S.V3 define normalize and the canonical typed order.
- **P02.V8** reworded (chronological, not alternating).

The mathematical formulas and existing code are unchanged.

**Revision 4** (after ChatGPT's review of revision 3): §G.4.4 completed:
- the bootstrap schema; ForeignKeyRule, RelationRule and the revised BundleRule;
- five record kinds and the destination identity;
- routing as select, join and map, with the outcomes routed, blocked and routing-error;
- SORT steps with explicit no-cascade rules;
- qualified S.V2–S.V5, plus S.V10;
- checker S.K1–S.K10;
- acceptance examples E-S8–E-S11;
- the implementation sequence S-1 … S-7.

Elsewhere:
- P01 ChainPair without nesting;
- P02 `Fit.row_id` and `Fit.mode`, `rows` in the result, the skeleton with gap blocks;
- P03 scalars `lattice_a`/`lattice_b` and V1 with φ_b;
- P04 `outside-piece` and GroupSpan;
- §G.1.4 the SourceRef key;
- §G.6 I-06 via GroupSpan, plus I-17 … I-19;
- §G.11 the S-AR namespace and R2-1 … R2-5.

**Revision 3** (the Author's sorter): §G.4.4 INFRA-03 `machine_sorter` (rule tables, tagged records, edge rules, operations CHECK/SORT/TAG/ROUTE, verification S.V1–S.V9, checker S.K1–S.K9, errors, acceptance examples E-S1 … E-S7, limits); §G.2 INFRA-03 row, P10 bundles INFRA-03; §G.3 INFRA-03 dependency row; §G.11 AR-17 … AR-21; §G.12 rules folder and the generated schemas. Revision 2 content is otherwise unchanged, and its review is still pending.

**Revision 2** (from revision 1):

| Where | Change | Finding |
|---|---|---|
| §G.1.3 | coordinate systems `abs1`, `piece`, `term`, plus count units `cols1`/`cols(L)` (replacing `row1` and `col(L)`) | AR-14 |
| §G.1.4 | `KeyPart`, `SourceRef` (multi-source, origin, document SHA), X.V1–V4 (replacing the `src` pair) | AR-13 |
| §G.2 | command lists revised; verification-state column; corrected upstream and downstream (03/04→06) | AR-9, completeness |
| §G.3 | reconciled dependency table with edge numbers | AR-9 |
| §G.5 | request/result bundles for every command; P01 CountResult and V7–V8; P02 `fit-set`, `skeleton`, V7–V8, malformed ≠ unconstrained; P03 `cycle_start` and CycleCheck, V6 corrected, V7; P04 terminal_start and conditional columns with a decision order, V5; P05 `refine` and `census` (polygon); P06 all roles analysed, PairCheck; P07 Prefix and episode_status; P08 terminal curve, `not-evaluated`; P09 and P10 completed | AR-15, AR-16 |
| §G.6 | edges with complete fields and SourceRef roles; I-08/I-09 explicit; I-12–I-16 | AR-9, AR-13 |
| §G.7 | stage tables updated to the new columns; §G.7.3 fixtures S-1, S-2 | AR-14 |
| §G.8 | each fixture names its request; N-5 split; N-12, gap-in-group, blocked added | AR-1, AR-15, AR-16 |
| §G.9 | completeness checks added, with an honest limit | review |


## H. Embedded mathematical study



---

## Reference document: 06_FINAL_MATHEMATICAL_SUMMARY.md

# Mathematical Language — Final Mathematical Summary

**A self-contained entry point to the study.** It incorporates every correction note (02a, 03a, 04a, 05a). Proofs and longer arguments are in the detailed documents, which are cited as `02 §x` and so on. Where this summary and an earlier document differ, **this summary and the correction notes govern**.

**Date:** 2026-11-27 · **Written by:** Claude (Opus 5.5), with independent review by ChatGPT, for the Author.

---

## 0. Purpose and scope

The Author stopped the original music-machine project and asked for its ideas to be expressed **in mathematics as a language**: describing them, not building them.

The **source authority** is `music/README.md`: the Author's 32 statements, their corrected versions and agreed interpretations, read with its rules (later clarifications, Statements 23 and 28–30, govern earlier ones). The README and `music.txt` were not changed. Where the README leaves an operation open, the study **compared candidate definitions** instead of asking the Author again.

**This study contains:** definitions, established facts, propositions with proofs, counterexamples, and clearly labelled hypotheses and *I guess* interpretations.

**It contains no:** software, algorithms meant to be run, audio processing, machine construction, AI development or automated storytelling.

### How to read the labels

| Label | Meaning |
|---|---|
| **Definition** | A proposed formal meaning |
| **Fact** | Established mathematics |
| **Proposition / Theorem** | Proved here, under the stated definitions |
| **Conditional theorem** | Proved under explicitly named extra assumptions |
| **Bijection** | A proved one-to-one correspondence |
| **Counterexample** | Refutes a universal claim |
| **Analogy** | A likeness without proof |
| **Hypothesis** | The Author's, untested |
| **Conjecture** | Open mathematics (here, only RH) |

**Formalization is not validation.** Formalizing a statement means supplying a mathematical interpretation and proving its consequences. **No empirical claim about music, emotion or stories has been tested in this study** (§13).

---

## 1. Notation

| Symbol | Meaning |
|---|---|
| $[0,T]$ | time span of a piece |
| $e=(s_e,f_e,\alpha_e)$ | sound event: start, finish, abstract attribute |
| $B^G_r,\ B^S_r$ | group-boundary and sound-boundary sets of Row $r$ |
| $D(B)$ | difference group: integer combinations of gaps in $B$ |
| $\Lambda(\varphi,w)=\varphi+w\mathbb Z$ | uniform column lattice: offset $\varphi$, width $w$ |
| $g_r$ | coarsest fitting width of Row $r$ |
| $w_1$ | merged width received by Row 1 (candidate M1) |
| $\ell$ | common cycle in Row 1 columns |
| $u$ | external reference unit |
| $N_1$ | number of Row 1 columns in the terminal gesture |
| $J,\ c_j$ | number of transitions (with $J+1$ levels); columns used by transition $j$ |
| $[N],\ K$ | unit chain of $N$ units; set of internal cuts $K\subseteq\{1,\dots,N-1\}$ |
| $K_d$ | cut set of the equal partition with block length $d$ |
| $\tau(N),\ \omega(N),\ p(N)$ | number of divisors; of distinct prime factors; of partitions of $N$ |
| $\mu$ | Möbius function |
| $\gamma,\ \eta,\ E$ | main journey, terminal journey, episode $E=(\gamma,\eta)$ |
| $\beta$ | valence (success or disappointment), defined only on completed episodes |

---

## 2. The four parts

| Part | Document(s) | Principal result |
|---|---|---|
| I · Music | 02 + 02a | Uniform lattices; independent fitting; merger as a forced common refinement; terminal trajectories |
| II · Number theory | 03 + 03a | Divisors ↔ linear endings; coprime row pairs; square-factor decomposition; ζ identities; RH verdict |
| III · Storytelling | 04 + 04a | Main and terminal journeys; outcomes; Statement 26 refuted in general and recovered conditionally; catalogue logic |
| IV · Common language | 05 + 05a | The unit chain; exact bijections; two joins; what is forgotten |

---

## 3. Part I — Independent fitting and the uniform merger

**Exact fit (Definition).** A boundary set $B$ fits $\Lambda(\varphi,w)$ if $B\subseteq\varphi+w\mathbb Z$.
- **G-fit** uses group boundaries. It is the primary candidate, consistent with Statement 8: individual sounds are not automatically Row 1 boundaries.
- **S-fit** uses sound boundaries. It is a stricter candidate, retained and not prohibited.

**Proposition (02 Prop. 2, Cor. 2.1).** Let $B$ have at least two points. Then $B$ fits some $\Lambda(\varphi,w)$ iff $D(B)\subseteq w\mathbb Z$. If the gaps are commensurable, $D(B)=g\mathbb Z$ and the fitting widths are exactly $g/n$. **Each row therefore has a unique coarsest uniform width $g_r$.**
- Incommensurable gaps give no exact fit.
- One-point sets fit every width.
- Rational data always fit, but $g$ may be musically meaningless (02 Remark 2.4).

**G-fit vs S-fit (02 Prop. 3).** $g^G_r$ is a multiple of $g^S_r$, and the two can differ (CE 3.1).

**Merger (02 Props. 7–9; 05 Prop. 6.1).**
- **M1, common subdivision:** $w_1=\gcd(g_2,g_3,\varphi_2-\varphi_3)$. With a shared boundary this is $\gcd(g_2,g_3)$. Both native systems survive intact inside it.
  - **Existence (F2):** this greatest positive common subdivision exists **only when $g_2$, $g_3$ and $\varphi_2-\varphi_3$ are commensurable**, so that $D(B_2\cup B_3)$ is cyclic. For incommensurable widths or offset differences, no positive common subdivision exists (02 Prop. 7; Fact F1 in 02 §4).
- **M2, common cycle:** the lattices meet iff $\varphi_2-\varphi_3\in g_2\mathbb Z+g_3\mathbb Z$, and then they meet every $\operatorname{lcm}(g_2,g_3)$.
- **Product identity:** $\gcd\cdot\operatorname{lcm}=g_2g_3$.
- **M1 is the coarsest uniform structure containing both rows' boundaries** (02 Prop. 10.1). This is a consequence of the exact-fit definition, not a decree.
- **Different origins** can share a subdivision ($\tfrac12$) and yet never share a column line: $B_2=\{0,4,8\}$, $B_3=\{\tfrac12,\tfrac72,\tfrac{13}2\}$.

**Row 1 (02 Def. 14; 02a K4–K5).** Row 1 receives $\Lambda_1=\Lambda(\varphi_1,w_1)$ and covers the piece. Coverage is not occupancy (sound in every column). Under M1, the finish line $t^\ast=b_3$ lies on $\Lambda_1$. This is **conditional** on that formalization of Statement 32.

**Approximate fit (02 §4.2).** It is ill-posed without extra conditions. Small widths always fit (CE 4.2a), and a short span lets every width fit (CE 4.2b). This is an open problem.

---

## 4. Part I — Terminal trajectories: polygon and staircase

A **low-to-high trajectory** is $y_0=0\le y_1\le\dots\le y_{N}=1$ with $N=N_1$. It is **affine** if $\Delta^2y_k=y_{k+1}-2y_k+y_{k-1}=0$ for $1\le k\le N-1$. It is **convex** if $\Delta^2y_k\ge0$. Convexity alone does not imply increase. "Curved" means **non-affine**.

**Height models.**
- $H_1$: an external height $h$, not identified with pitch.
- $H_2$: a row-level height with $J$ transitions using $c_1,\dots,c_J$ columns. This has two representations:

| Representation | Construction | Affine exactly when |
|---|---|---|
| **Polygon** | linear interpolation between the knots $(C_j,j/J)$ | all $c_j$ equal (02 Prop. 13) |
| **Staircase** | constant during each transition, then a jump | **samples** affine iff all $c_j=1$; the continuous staircase is never affine (02a K6a; 03a L1) |

*I guess:* the staircase is closer to the literal movement in Statement 5, and the polygon is closer to the 2D graph in Statement 30. Both are kept.

**Results.**
- **For the polygon, the grid does not create the shape.** Refining $w_1$ multiplies every $c_j$ by $n$, and the polygon's shape class is unchanged (02 Prop. 14). Under $H_1$, sampling an unchanged underlying trajectory more finely preserves affine and strictly convex classes (02 Prop. 12). **This invariance does not hold for staircase samples (F1):** $(1,1)$ has affine staircase samples, but its refinement $(2,2)$ does not. This does not contradict the polygon result.
- **A convex trajectory has at least as many low samples as the line.** Equality is possible (02 Prop. 15, CE 15.2). Counting *whole* columns as low needs interpolation or monotonicity (02a K7).
- **One column cannot display curvature.** Two points are always collinear. This is a limit on observation, not proof of straightness (02 Prop. 16).
- **The M2 width cannot in general count the transitions** of an ending formed from the rows' groups (02 Prop. 17).
- **Scale invariance under $t\mapsto\lambda t+c$**, applied to the whole structure and to $h$: the counts and shape classes are invariant. Absolute widths can be compared numerically; the README only says no common width is *imposed* (02a K8).

---

## 5. Part II — Divisibility, primes, coprime pairs

**Equal partitions and linear endings (03 §4–5; 03a L3).**
- The equal regroupings of $N$ columns correspond to the divisors of $N$, so there are $\tau(N)$ of them.
- The affine polygon structures are $(J,c)$ with $Jc=N$, also $\tau(N)$ of them. All trace **one** normalized line, so $\tau$ counts internal divisions, not shapes.

**Primes.** For $N\ge2$: $N$ is prime $\iff$ there are exactly two equal regroupings $\iff$ exactly two affine structures, $(1,p)$ and $(p,1)$. *I guess this is the exact form of Statement 32's "divided by nothing but 1 and itself".* $N=1$ is neither prime nor composite.

**Forced non-affinity.** A linear polygon needs $J\mid N_1$. If $N_1=p$ is prime and $1<J<p$, the ending is non-affine (03 Prop. 5.3).

**Shape counts** among the $2^{N-1}$ compositions:
- convex: $p(N)$;
- concave: $p(N)$;
- affine: $\tau(N)$;
- mixed: $2^{N-1}-2p(N)+\tau(N)$. The first mixed case is $(1,2,1)$, at $N=4$.

**gcd and lcm.**
- **Bézout:** $\gcd=ag_2+bg_3$ for some integers $a,b$. *I guess* this is an analogy for Statement 12's "row addition".
- **Exponents:** M1 takes the minimum exponent of each prime and M2 the maximum.
- **A reduced ratio is always coprime.** That is not evidence of anything special, though the ratio still records relative size (03a L5).
- **Coprimality depends on the unit chosen** (03 Prop. 7.2).

**Row pairs (03 Prop. 8.2–8.3).** In Row 1 units with a shared boundary, $m'=g_2/w_1$ and $n'=g_3/w_1$ are coprime and $\ell=m'n'$. There are $B(\ell)=2^{\omega(\ell)}$ such ordered pairs: each prime power of $\ell$ goes wholly to one row.

**Square factors (03a B1–B3; 04a M11).** Write $A(N)=\tau(N)$.
- $B(N)\le A(N)$, with equality **iff $N$ is squarefree**.
- **Bijection:** $(a,b)\mapsto(d,u,v)$ with $d=\gcd(a,b)$ and $a=du$, $b=dv$, $\gcd(u,v)=1$, $N=d^2uv$. Hence $A(N)=\sum_{d^2\mid N}B(N/d^2)$.

**Scope.** Comparing $A$ and $B$ at the same $N$ does not assume that a piece's $N_1$ equals its $\ell$.

---

## 6. Part II — Zeta identities, with domains

| Identity | Counts | Valid for |
|---|---|---|
| $\zeta(s)=\sum n^{-s}=\prod_p(1-p^{-s})^{-1}$ | (Euler product) | $\operatorname{Re}s>1$ |
| $\sum_{N\ge1}\tau(N)N^{-s}=\zeta(s)^2$ | affine endings | $\operatorname{Re}s>1$ |
| $\sum_{N\ge2}(\tau(N)-2)N^{-s}=(\zeta(s)-1)^2$ | affine endings with $J,c\ge2$; coefficient $0$ iff $N$ prime | $\operatorname{Re}s>1$ |
| $\sum_{N\ge1}2^{\omega(N)}N^{-s}=\zeta(s)^2/\zeta(2s)$ | coprime row pairs | $\operatorname{Re}s>1$ |
| $\sum_{N\ge1}\mu(N)^2N^{-s}=\zeta(s)/\zeta(2s)$ | squarefree $N$, where $A=B$ | $\operatorname{Re}s>1$ |
| density of coprime pairs $=$ density of squarefree integers $=1/\zeta(2)=6/\pi^2$ | — | natural density |
| $\sum_{N\le x}\tau(N)=x\ln x+(2\gamma-1)x+O(\sqrt x)$ | linear endings up to $x$ | Dirichlet (1849) |

The series converge only for $\operatorname{Re}s>1$. Statements about zeros concern the **meromorphic continuations** of the right-hand sides. Zeros pass to a counting series only through a specific identity, with possible cancellations or poles checked (03a L7–L8).

---

## 7. Part III — Journeys, episodes, outcomes

**Story space and paths.** A directed graph $(S,\to)$. **All** finite paths, including the length-0 identity paths, form the **free category** under compatible concatenation. **The loops at each fixed state form a monoid under compatible concatenation** (F3; 04a M3; 05a P4).

**Main journey $\gamma$.** A path whose last state is the **first arrival** in the goal set $B$. This is stronger than "the final state lies in $B$". The steps of $\gamma$ carry phase A (Row 2), then phase B (Row 3). First-arrival journeys are **not closed** under concatenation.

**Terminal journey $\eta$.** A low-to-high path through the levels of $H_2$, occupying $[t^\ast,t^\ast+N_1w_1]$ and starting when $\gamma$ arrives.

**Episode $E=(\gamma,\eta)$.** In the sequential A-then-B model with the common unit $w_1$, its skeleton is a chain of $n_2+n_3+N_1$ units with distinguished cuts at $n_2$ and at the finish line (05a P7). **No relation between $N_1$ and $n_2+n_3$ is forced** within the arithmetic model (04a M9).

**Addition.** A contribution $v(\mathrm A)+v(\mathrm B)$ takes values in a commutative monoid: a count, a duration, a progress or a distance. In metric terms, $d(a,b)=d(a,M)+d(M,b)$ means the chain $a,M,b$ is shortest. A continuous geodesic through $M$ follows only in a geodesic space (04a M2).

**$1+1=2$ vs the Boolean.** "$1+1=2$" is true in every story, so it cannot be the outcome (04 Prop. 5.2).

**Outcomes.** There are three: incomplete; or completed with $\beta$ = success; or completed with $\beta$ = disappointment. Statement 25 has a sad ending still reach Point B.

**Proposition 6.1′ (04a M4).** Among completed episodes, all four combinations of $\beta$ and affine/non-affine terminal shape are admissible. **Neither forces the other.**

**Race (04a M5).** Each counterexample is about main-journey progress:
- R2 runs at constant speed $\tfrac12$ and loses: linear progress.
- R3, with $p=(t/0.9)^2$, finishes at $0.9<1$ and wins: convex progress.

These refute rules tied to the progress curve. They do not refute a separately defined rule about $\eta$.

**Uniform progression vs training (04a M6).**
- Uniform ($c_j$ all equal) $\iff$ affine polygon.
- A training match ($c_j=c^\ast$) implies affine, but not conversely: $(3,3,3)$ with $c^\ast=2$ is affine and does not match.
- With $N_1=Jc^\ast$ fixed, affine $\iff$ training match.

These are the **two conditional versions** of Statement 26. In general, Statement 26 does not hold.

**Equal episodes and turn-taking.**
- For fixed $K$, an equal division of $N\ge1$ steps into $K$ episodes exists iff $K\mid N$, and it is unique. There are $\tau(N)$ in total.
- Periods $m,n$ from a common origin start together every $\operatorname{lcm}(m,n)$. Alternation, non-overlap and conversational meaning are **not** implied (04a M7–M8).

**Catalogue logic (Statement 31, logic only; 05 §11; 05a P5).**
- Shared properties $I(C)$ and valid implications $\mathrm{Imp}(C)$, between attribute *sets*, are both antitone in $C$.
- An implication can be valid with neither side universal.
- Vacuous validity occurs when no item has the premise.
- Negative properties are represented as complementary attributes.
- Armstrong's rules are sound.
- **Validity in $C$ means consistency with that catalogue, not universal truth.**

---

## 8. Part IV — The common language

**The unit chain** $[N]$ with a cut set $K$ is read as columns (music), units of $1$ (arithmetic) or steps (story).

**Order convention:** cut sets are ordered by inclusion, so more cuts means finer.

| Correspondence | Kind |
|---|---|
| Cut sets $K$ ↔ compositions of $N$ ↔ subsets of $\{1,\dots,N-1\}$; there are $2^{N-1}$ | **Bijection** |
| Equal partitions ↔ $D(N)$ | **Bijection**: an order *anti*-isomorphism by block length, an isomorphism by block count (05a P2) |
| Affine polygon endings ↔ $D(N)$ | **Bijection** |
| $N$ prime ⟺ exactly two of each of the above | **Equivalence** |
| Coprime pairs with product $\ell$ ↔ subsets of the primes of $\ell$ | **Bijection** |
| Factor pairs ↔ (square factor, coprime pair) | **Bijection** |
| Episode ↔ chain with two distinguished cuts (sequential model) | **Definition** |
| "$1+1=2$" ↔ the prime $2$, $D(2)=\{1,2\}$ | **Analogy** only |

**Theorem (05 Prop. 6.1): the two joins.** On $[\ell]$ with rows of block lengths $m',n'$:

| Operation | Ordered set | Result for $(4,3)$ on $[12]$ |
|---|---|---|
| Historical **boundary union** | join among *all* partitions, $K_{m'}\cup K_{n'}$ | $[3,1,2,2,1,3]$, unequal |
| **M1** | join among *equal* partitions, $K_{\gcd}$ | width $\gcd=1$ |
| **M2** | meet, $K_{m'}\cap K_{n'}=\varnothing$ | one block, $\operatorname{lcm}=12$ |

**This is why the original project's boundary merger never gave uniform columns.** It solved the right problem in the wrong ordered set. Statement 29's demand for uniform columns is exactly the choice of the equal-partition order.

---

## 9. What the correspondences forget

The maps to the unit chain are many-to-one (05 Prop. 13.1).

**Preserved:** the number of units, the order of blocks, block lengths, equality of blocks, refinement and divisibility, and the counts.

**Forgotten:**
- actual durations ($w_1$, $u$, milliseconds) and step durations;
- sound identity and attributes;
- height values;
- which rows existed, their offsets, and whether fitting was G-fit or S-fit;
- story states, the graph and the goal;
- valence, emotion and meaning.

*The skeleton says how things divide, not what they are.*

---

## 10. Proven results (under stated assumptions)

| Area | Results |
|---|---|
| Fitting | 02 Props 1–3, 4.1 (declared period; fundamental period under 03a L2), 5.2 |
| Merger | 02 Props 7–9, 10.1; 05 Prop 6.1 |
| Row 1 | 02 Prop 11 (conditional, 02a K5) |
| Trajectories | 02 Props 12–18; 02a 13S |
| Number theory | 03 Props 4.1, 5.1–5.4, 7.1–7.2, 8.2–8.3; Identities 11.2–11.3; 03a B1–B3; 04a M11 |
| Stories | 04 Props 1.5 (conditional), 5.2, 7.2, 9.1, 9.3, 10.1, 11.2; 04a M2, M4 (6.1′), M6 (8.4′) |
| Common language | 05 Bijections 2.1, 3.1, 4.1, 6.2, 7.1; Props 3.3 (with 05a P2), 5.1, 6.1, 11.2, 13.1 |

---

## 11. Counterexamples

| Universal claim | Counterexample | Source |
|---|---|---|
| Every row has an exact uniform fit | gaps $1$ and $\sqrt2$ | 02 Cor 2.2 |
| A coarsest approximate fit exists | span $\le2\tau$ | 02 CE 4.2b |
| G-fit width = S-fit width | sound $[0,1.5]$ in $[0,4]$ | 02 CE 3.1 |
| Rows always share a column line | origins $0$ and $\tfrac12$ | 02 Ex 6.3 |
| The boundary union is uniform | $[3,1,2,2,1,3]$ | 05 Prop 6.1(a) |
| More columns ⇒ curved | $(2,2,2)$ | 02 CE 13.2 |
| Convex ⇒ strictly more low samples | $N=4$, $\theta=0.9$ | 02 CE 15.2 |
| Prime count ⇒ linear | $(3,2)$ | 03 §5 |
| Composite count ⇒ curved | $(2,2,2)$ | 03 §5 |
| Every ending is affine or convex | $(1,2,1)$ | 03 Prop 5.4 |
| Disappointment ⇒ curved progress | R2 | 04a M5 |
| Success ⇒ linear progress | R3 | 04a M5 |
| Affine ⇒ matches training | $(3,3,3)$, $c^\ast=2$ | 04a M6 |
| First-arrival journeys compose | $\gamma$ followed by a step | 05a P4 |
| Valid in the catalogue ⇒ general rule | vacuous premise | 05 Prop 11.2(d) |

---

## 12. The 32 statements: formalization and validation

**Formalization:**
- **F** — formalized: an interpretation was supplied and its consequences proved;
- **H** — hypothesis-level: a conditional formal result only;
- **A** — analogy, or not formalized;
- **L** — logic only;
- **S** — split.

**Empirical claim:**
- **none** — the statement is a design or structural statement;
- **untested** — the statement makes a musical, narrative or emotional claim that this study did not test.

| # | Subject | Formal counterpart | Form. | Empirical |
|---|---|---|---|---|
| 1 | Sound chunks in rows and columns | events, groups, rows, lattices | F | none |
| 2 | Temporary groups; constant row | Row 1 = received lattice (occupancy separate) | F | none |
| 3 | Shared style or feeling | — | A | untested |
| 4 | Blending → linear vs curved | shape classes | H | untested |
| 5 | Low-to-high; column counts | $H_2$, polygon and staircase | F | untested ("traditional" vs "mixed") |
| 6 | Valkyries, conductor | — | A | untested |
| 7 | Rows set column sizes | Stage A + merger; 02 Prop 17 | F | untested (direction of size difference) |
| 8 | Linked columns | G-fit vs S-fit | F | none |
| 9 | Plan; compare Row 1s | comparable invariants | F (partly) | none |
| 10 | Many aligned columns | lattice, reference unit | F | none |
| 11 | Each song its own structure | per-piece $w_1$; scale invariance | F | none |
| 12 | Curved has more low columns | 02 Prop 15 (weak inequality) | F | untested |
| 13 | Linearity emerges from fitting | shape = transition distribution | F | untested |
| 14 | Row 1 gives the song identity | — | A | untested |
| 15 | Duck analogy | low block then rise | A | — |
| 16 | Widths fitted to whole rows | coarsest fit $g_r$ | F | none |
| 17 | 0–9 counting | $L(n)=n\bmod10$, reference unit | F | none |
| 18 | Shared fundamental size; 4 and 3 | M1 = join among equal partitions | F | none |
| 19 | Breath and speech intervals | duration bounds (conditional) | H | untested |
| 20 | Doll A→B as group duration | main-journey timing | F | untested (durations) |
| 21 | Music ends at the goal | goal predicate; first arrival | F | untested |
| 22 | Rows 2–3 journey; Row 1 ending | $E=(\gamma,\eta)$ | F | none |
| 23 | Tail-end gesture; restart | terminal journey; path category | F | none |
| 24 | $1+1=2$ | contribution monoid; not the Boolean | F | none |
| 25 | Boolean true / false | three-valued outcome | F | none |
| 26 | Good = linear, sad = curved | false in general; two conditional theorems | H | untested |
| 27 | Same expression, different sizes | scale invariance | F | untested |
| 28 | Fit, merge, Row 1 | Stages A–C; episode | F | none |
| 29 | Rows independently uniform | 02 Cor 2.1 | F | none |
| 30 | Merged columns → Row 1 → 2D graph | trajectories; height model open | F | none |
| 31 | Books, music, catalogue | $I(C)$, $\mathrm{Imp}(C)$ | L | out of scope |
| 32 | Primes, RH | $D(p)$ ↔ two affine structures; RH untouched | S | — |

**Totals:**

| | Count |
|---|---|
| F (formalized) | 23 |
| H (hypothesis-level) | 3 |
| A (analogy / not formalized) | 4 |
| L (logic only) | 1 |
| S (split) | 1 |
| **Total** | **32** |
| Untested empirical claims | 13: Statements 3, 4, 5, 6, 7, 12, 13, 14, 19, 20, 21, 26, 27 |
| Empirically validated claims | **0** |

---

## 13. Formalization versus empirical validation

- **What this study did:** it supplied precise mathematical meanings for the Author's ideas, proved what follows from them, and found where they fail (counterexamples) and under what conditions they hold (conditional theorems).
- **What it did not do:** test any claim about real music, listeners, emotions or stories. Whether "modern" music produces non-affine endings, whether breath sets group lengths, and whether sad endings are curved all remain **untested hypotheses**. The mathematics now states exactly what such a test would have to measure.
- **"23 formalized" ≠ "23 proven hypotheses."**

---

## 14. The Riemann hypothesis

**Statement (Riemann, 1859; unproven).** Every non-trivial zero of the continued $\zeta$ has real part $\tfrac12$. Equivalently (von Koch, 1901), $\pi(x)=\operatorname{Li}(x)+O(\sqrt x\log x)$, a bound on **the error made when $\operatorname{Li}(x)$ approximates the number of primes**.

**What the study established:**
- divisibility relations (prime $N_1$ ↔ exactly two affine structures);
- coprime and square-factor bijections;
- the density $6/\pi^2$;
- exact Dirichlet-series identities on $\operatorname{Re}s>1$.

**What it did not establish:** any constraint on the non-trivial zeros. RH can be **restated** in the model's words, for example "column counts with exactly two affine endings number $\operatorname{Li}(x)+O(\sqrt x\log x)$". That is possible only because those counts *are* the divisor function, so it is a **relabelling of known equivalent forms**, with no new method or evidence.

**Conclusion: no new result concerning the Riemann hypothesis has been established.**

---

## 15. Open problems (mathematical)

1. **Approximate fitting:** which extra conditions make a coarsest approximate width well defined (02 §4.2)?
2. **"Style or feeling" (Statements 3, 14):** what formal invariant could express it?
3. **$H_1$ vs $H_2$, polygon vs staircase:** which best formalizes "high"? They give different prime–linearity behaviour.
4. **The restatement problem:** is there a natural musical counting function whose Dirichlet series is not elementarily built from $\zeta$ (03 §13)?

## 16. Final qualifications from ChatGPT's publication review

These also amend the detailed documents.

| # | Qualification | Amends |
|---|---|---|
| F1 | Refinement invariance of shape holds for the polygon (and for unchanged underlying $H_1$ trajectories), not for staircase samples. Counterexample: $(1,1)\to(2,2)$. | 02 Prop. 14 scope; 06 §4 |
| F2 | The M1 merger exists only under commensurability of $g_2$, $g_3$ and $\varphi_2-\varphi_3$ | 06 §3; restates 02 Prop. 7 |
| F3 | "The loops at each fixed state form a monoid." No exclusivity claim is made. | 04a M3; 06 §7 |

*End of the final summary. The original music machine remains stopped. Any future implementation would be a separate decision and a separate project.*


---

## Reference document: 00_INDEX.md

# Mathematical Language — Index

A mathematics-only study of the Author's ideas: music, number theory, storytelling, and a common language joining them. It contains no software and builds nothing. The original project's `music/README.md` is the authoritative source for the Author's ideas and was not modified.

## Reading order

1. **Start here:** `06_FINAL_MATHEMATICAL_SUMMARY.md`. It is self-contained and incorporates all corrections.
2. For proofs and detail, read the parts in order. Read each part's correction note straight after it.

| Order | File | Content |
|---|---|---|
| 1 | `06_FINAL_MATHEMATICAL_SUMMARY.md` | The whole study, consolidated |
| 2 | `01_MATHEMATICAL_TRANSLATION_PROPOSAL.md` | First translation of the 24 original jobs (historical; superseded by 02) |
| 3 | `02_PART_I_MATHEMATICS_OF_MUSIC.md` | Part I: fitting, merger, Row 1, trajectories |
| 4 | `02a_PART_I_CORRECTIONS.md` | Corrections K1–K10 to Part I |
| 5 | `03_PART_II_NUMBER_THEORY.md` | Part II: divisibility, primes, ζ identities, RH |
| 6 | `03a_PART_II_CORRECTIONS_AND_EXTENSION.md` | Corrections L1–L9; square-factor results B1–B3 |
| 7 | `04_PART_III_MATHEMATICS_OF_STORYTELLING.md` | Part III: journeys, outcomes, catalogue logic |
| 8 | `04a_PART_III_CORRECTIONS.md` | Corrections M1–M11 |
| 9 | `05_PART_IV_COMMON_MATHEMATICAL_LANGUAGE.md` | Part IV: the unit chain, bijections, the two joins |
| 10 | `05a_PART_IV_CORRECTIONS.md` | Corrections P1–P9; cross-reference audit X1–X4 |

## Which document governs

- A correction note governs its base document, and any earlier documents it names.
- Later correction notes govern earlier ones.
- The final summary (06) reflects every correction note.
- Earlier documents are kept unchanged for the record.

## Status

| Item | Status |
|---|---|
| Parts I–IV | Reviewed by ChatGPT and accepted with qualifications. All qualifications are applied in the correction notes. |
| Final summary (06) | Final review passed; qualifications F1–F3 applied (06 §16) |
| Publication | Awaiting the Author's approval |


---

## Reference document: 01_MATHEMATICAL_TRANSLATION_PROPOSAL.md

# Mathematical Language — First Assignment: Translation Proposal

**From:** Claude (Opus 5.5)
**To:** The Author and ChatGPT, for independent review
**Date:** 2026-11-27
**Status:** Proposal only. Nothing here is formalized as the final theory until the Author and ChatGPT have reviewed it.

**Sources (read-only):** `music/README.md` (statement numbering follows its Section 2) and `music/music.txt`. Nothing in the music repository or the calculator repository was changed. This document contains no software or algorithms. It uses only definitions, statements and proofs.

### How to read the labels

| Label | Meaning |
|---|---|
| **Definition** | A proposed meaning for a word. It needs the Author's approval. |
| **Fact** | Established mathematics, true whatever we decide about music. |
| **Proposition** | Something I derived from the definitions here. The proof is included. It is only as good as the definitions it uses. |
| **Hypothesis (Author)** | A claim made by the Author that is not proven. |
| **Analogy** | A likeness, not an equivalence. |
| **Question** | Something only the Author can settle. |
| *I guess …* | My own speculative interpretation. |

---

## 0. Summary

1. **Most of the music idea can be translated into exact mathematics.** Rows become sets of time points. A "uniform column structure" becomes an arithmetic lattice $\varphi + w\mathbb{Z}$. "Fitting" becomes containment in a lattice. Once "fit" is defined, the merger of Rows 2 and 3 is no longer a free design choice. **The merger follows from the definition** (Proposition 2).
2. **The linear and curved idea can be stated exactly** using second differences. One proposition gives an exact form of the Author's claim that the curve "stays low longer" (Proposition 4). Another explains why a terminal gesture spanning a single column can never look curved (Proposition 5). This connects Statement 5 with Statement 30.
3. **Statement 32 has a precise and faithful meaning.** "Row 1's columns can't be divided by anything but itself" means that the terminal gesture's column count $N_1$ admits no nontrivial equal regrouping. That holds exactly when $N_1$ is prime (Proposition 6). There is a caveat: this only makes sense relative to the coarsest fit.
4. **On how Rows 2 and 3 fit in:** under the exact-fit definition, the interaction of Rows 2 and 3 is a greatest common divisor. Through a known theorem, gcds connect to the zeta function at the value $\zeta(2)$ (Fact F6). They do **not** connect to the zeros of $\zeta$, which is what the Riemann hypothesis is about. That gap is stated honestly in §4.
5. **Of the 24 jobs, 13 have a real mathematical translation, 4 have a partial one and 7 have none** (§6). The ones with none are pure engineering: playback, the GUI, testing infrastructure and acceptance.

---

## 1. The objects

### Definition 1 (Piece, time, events)
A **piece** occupies the time interval $[0, T]$ with $T > 0$.
A **sound event** is a pair $e = (s_e, f_e)$ with $0 \le s_e < f_e \le T$ (start, finish). Any further attributes, such as pitch or loudness, are recorded but not used unless stated.

### Definition 2 (Group, row, boundary set)
A **group** $G$ is a finite non-empty set of events. Its **span** is $[\min_{e\in G} s_e,\ \max_{e \in G} f_e]$.
A **row** $R_r$ ($r = 1, 2, 3, \dots$) is a finite sequence of groups.
The **boundary set** of a row is the set $B_r \subset [0,T]$ of all start and end points of its groups' spans.

> **Question Q1.** Should $B_r$ contain only *group* boundaries, or also the start and end of every *individual sound* in the row? Statement 28 says the columns "divide into each row music group evenly", which suggests group boundaries. I use group boundaries below, but every result also holds with the other choice.

### Definition 3 (Uniform column structure)
For an offset $\varphi \in \mathbb{R}$ and a width $w > 0$, the **uniform column structure** $\Lambda(\varphi, w)$ consists of the columns
$$C_k = [\varphi + k w,\ \varphi + (k+1) w), \qquad k \in \mathbb{Z},$$
whose borders form the **lattice** $\varphi + w\mathbb{Z} = \{\varphi + k w : k \in \mathbb{Z}\}$.
Every column has the same width, so the column-width variance is $\sigma^2 = 0$ by construction.

### Definition 4 (Exact fit) — *the central definition*
A row $R_r$ **fits** $\Lambda(\varphi, w)$ when every boundary lies on a column border:
$$B_r \subseteq \varphi + w\mathbb{Z}.$$
In words, every group in the row starts and ends exactly on a column line. Each group then spans a whole number of columns, so the columns "divide into each row music group evenly" (Statement 28).

### Definition 5 (Difference group)
$D_r$ is the set of all sums and differences, with integer coefficients, of the numbers $b - b'$ for $b, b' \in B_r$. In symbols, $D_r = \langle\, b - b' : b, b' \in B_r \,\rangle_{\mathbb{Z}}$, the additive subgroup of $\mathbb{R}$ generated by the gaps between boundaries.

### Fact F1 (subgroups of the real line)
- Every subgroup of $\mathbb{R}$ generated by finitely many **rational** numbers is **cyclic**: it equals $g\mathbb{Z}$ for one $g > 0$. That $g$ is the rational gcd of the generators.
- A subgroup generated by two numbers whose ratio is **irrational** is **dense** in $\mathbb{R}$, so it is not of the form $g\mathbb{Z}$.
- Every subgroup of a cyclic group $w\mathbb{Z}$ is itself cyclic.

---

## 2. Part I — The mathematics of the music idea

### 2.1 Stage A: each row's own uniform columns (Statements 16, 28, 29)

**Proposition 1 (Which widths fit a row).** Let $B_r$ have at least two points. Then
$$\exists\, \varphi:\ B_r \subseteq \varphi + w\mathbb{Z} \quad\Longleftrightarrow\quad D_r \subseteq w\mathbb{Z}.$$

*Proof.* (⇒) If every $b \in B_r$ equals $\varphi + k_b w$, then $b - b' = (k_b - k_{b'})w \in w\mathbb{Z}$. Since $w\mathbb{Z}$ is closed under integer combinations, $D_r \subseteq w\mathbb{Z}$.
(⇐) Choose any $b_0 \in B_r$ and set $\varphi = b_0$. For every $b$, we have $b - b_0 \in D_r \subseteq w\mathbb{Z}$, so $b \in \varphi + w\mathbb{Z}$. ∎

**Corollary 1.1 (The natural width of a row).** Suppose all boundaries are rational numbers. This is always true for MIDI ticks and written sheet music. Then $D_r = g_r\mathbb{Z}$, and the widths that fit Row $r$ are **exactly**
$$w \in \left\{ g_r,\ \tfrac{g_r}{2},\ \tfrac{g_r}{3},\ \dots \right\}.$$
So every row has one **coarsest** fitting width $g_r$, and every other fitting width is an equal subdivision of it.

*I guess this $g_r$ is what the Author means by "Row 2 has its own unique set of uniform columns that fit the entire set of sounds in the row" (Statement 29). It is unique, uniform, determined by the whole row, and not chosen arbitrarily.*

**Corollary 1.2 (When no exact fit exists).** Suppose two boundary gaps have an irrational ratio. This can happen with times measured from a real recording. Then $D_r$ is dense by Fact F1, so no width $w > 0$ fits exactly.
→ Exact fit is a **notated-music** concept. Recorded music would need an approximate fit (§2.6, open question O1).

**Example (README §3, the 4 and 3 example).** On a 12-unit passage:
- Row 2 has boundaries $\{0,4,8,12\}$, so $D_2 = 4\mathbb{Z}$ and $g_2 = 4$.
- Row 3 has boundaries $\{0,3,6,9,12\}$, so $D_3 = 3\mathbb{Z}$ and $g_3 = 3$.

### 2.2 Stage B: the merger (Statements 18, 28, 29, 30)

**Definition 6 (Common fit).** A uniform structure $\Lambda(\varphi, w)$ **fits Rows 2 and 3 together** if $B_2 \cup B_3 \subseteq \varphi + w\mathbb{Z}$.

**Proposition 2 (The merger is forced by the definition of fit).** Let
$$D_{23} = D_2 + D_3 + (b_2 - b_3)\mathbb{Z}$$
for any $b_2 \in B_2$ and $b_3 \in B_3$. The result does not depend on which $b_2$ and $b_3$ are chosen. Then:
1. A common fit exists if and only if $D_{23}$ is cyclic, $D_{23} = w_1 \mathbb{Z}$. This is always true for rational boundaries.
2. $w_1$ is the coarsest common width, and every common width is $w_1 / n$.
3. If the two rows share at least one boundary, for example both start at $0$, then $w_1 = \gcd(g_2, g_3)$.
4. $w_1$ divides both $g_2$ and $g_3$. So each of Row 2's own columns is exactly $g_2 / w_1$ merged columns, and each of Row 3's own columns is exactly $g_3/w_1$ merged columns. **Both native structures survive intact inside the merged one.**

*Proof.* Apply Proposition 1 to the single set $B_2 \cup B_3$. Its difference group is generated by the within-row gaps, which give $D_2$ and $D_3$, together with the cross-row gaps $b - b'$. Every cross-row gap equals $(b_2 - b_3)$ plus an element of $D_2 + D_3$. That gives (1) and (2), using Fact F1. For (3), a shared boundary means $b_2 = b_3$ can be chosen, so $D_{23} = g_2\mathbb{Z} + g_3\mathbb{Z} = \gcd(g_2,g_3)\mathbb{Z}$. For (4), $D_2 \subseteq D_{23} = w_1\mathbb{Z}$, so $g_2 \in w_1\mathbb{Z}$, and the same holds for $g_3$. ∎

**Example.** $g_2 = 4$ and $g_3 = 3$ give $w_1 = \gcd(4,3) = 1$. Row 2's columns are 4 merged columns wide, Row 3's are 3, and Row 1 receives width 1.

*I guess this matches Statement 18 closely:* "both rows share the same fundamental column size making the two columns width … one row … width 4 and another … width 3 … so the two columns share a same column design." On this reading, 4 and 3 are both built from the shared size 1.

**Relation to the historical result.** The old boundary union $\{0,3,4,6,8,9,12\}$, with unequal slices $[3,1,2,2,1,3]$, lies entirely on the merged lattice $\mathbb{Z}$. **Proposition 2 says the merged structure is the coarsest uniform structure that contains the old union.** The README's concern that the old union was non-uniform is resolved by this, not contradicted.

**The alternative reading (needs a decision).** "Fit" could instead mean a **common enclosing cycle**: one big column that contains whole groups of *both* rows. That gives width $\operatorname{lcm}(g_2,g_3)$, which is 12 in the example. Both readings are mathematically valid. They answer different questions:

| Reading | Width | Meaning |
|---|---|---|
| Common subdivision (refinement) | $\gcd(g_2, g_3)$ | The smallest shared building block |
| Common cycle (coarsening) | $\operatorname{lcm}(g_2, g_3)$ | When both rows come back into line together |

> **Question Q2.** Which one is Row 1's column? *I guess the common subdivision (gcd), because of Statements 17 and 18.* The README deliberately left this open, so the decision is the Author's.

### 2.3 Uniformity check (JOB-11)
Under Definitions 3–6, uniformity ($\sigma^2 = 0$) is **automatic**: every column of a lattice has the same width. The real content of JOB-11 is therefore the *fit*, not the uniformity. Under exact fit, the fit is a yes/no property. Under approximate fit (§2.6), it becomes a residual that has to be measured.

### 2.4 Stage C: Row 1 (Statements 2, 3, 11, 14, 30)

**Definition 7 (Row 1's structure).** Row 1 receives $\Lambda(\varphi_1, w_1)$ from Proposition 2. It is not chosen in advance. This preserves the README's order of operations: Row 1 receives the structure, it does not impose it.

**Consequence.** Different pieces have different $g_2$ and $g_3$, so they get different $w_1$. This matches "Row 1 column size differs between music" (Statement 30) and "the columns fit rows 1, 2, 3, but not across music songs" (Statement 11).

The *constant style or feeling* that binds the rows (Statements 3 and 14) has **no mathematical translation yet**. *I guess it could become an invariant: a quantity that stays the same across every group of the piece.* No such quantity is proposed here.

### 2.5 Stage D: the terminal low-to-high graph (Statements 4, 5, 12, 23, 26, 30)

**Definition 8 (Terminal interval and column count).** The terminal gesture occupies $[t_a, t_b]$, with both ends on Row 1's lattice (Statement 23 puts it at the tail end). Its **column count** is
$$N_1 = \frac{t_b - t_a}{w_1} \in \mathbb{Z}_{>0}.$$

**Definition 9 (Height and trajectory).** A **height** function $h$ assigns to each time a "how high" value. The **trajectory** is the list of points $(k, y_k)$ with $y_k = h(t_a + k w_1)$ for $k = 0, \dots, N_1$. The Author says "from low row to high row" (Statement 7). There are two candidates for $h$:
- (a) the row index: *I guess* the sound moves upward through the rows;
- (b) a pitch-register value (the README says this is **not** agreed).

> **Question Q3.** What is "high"? Is it the row number, the pitch, or something else?

**Definition 10 (Linear and curved).** Write $\Delta^2 y_k = y_{k+1} - 2y_k + y_{k-1}$ for the second difference.
- The trajectory is **linear** if $\Delta^2 y_k = 0$ for every $k$. Equal steps: it rises by the same amount each column.
- It is **curved** otherwise.
- It is **convex** ("stays low, then rises") if $\Delta^2 y_k \ge 0$ for all $k$ and is curved.

**Proposition 3 (The column size does not create the shape).** If $h$ is a straight line over $[t_a,t_b]$, the trajectory is linear for **every** $w_1$. If $h$ is strictly convex and $N_1 \ge 2$, the trajectory is curved for every $w_1$.
*Proof.* A straight line sampled at equal steps rises by equal amounts, so $\Delta^2 y = 0$. For strictly convex $h$, the middle sample lies strictly below the chord through its neighbours, so $\Delta^2 y_k > 0$. ∎
→ This confirms the README's warning that a uniform grid alone cannot decide linear or curved. The shape comes from $h$, the music, and not from $w_1$.

**Proposition 4 (A curve stays low longer).** This is an exact form of Statements 5 and 12. Normalize the gesture so it runs from height 0 to height 1 over the interval $[0,1]$. Let $f$ be the normalized height function. If $f$ is convex, then $f(x) \le x$ for all $x$. Consequently, the number of columns spent in the lower half,
$$L(f) = \#\{k : f(k/N_1) < \tfrac12\},$$
is at least the number a straight line spends there.
*Proof.* Convexity gives $f(x) \le (1-x)f(0) + x f(1) = x$. Every column where the line is below ½ is therefore also a column where $f$ is below ½. ∎

*I guess this is what Statement 5 means by "a mixture of musical styles has to go low, stay low on the timeline to go high", and what Statement 12 means by "the curved has more on the lower row hence it has more columns connecting to the row".*

**Proposition 5 (One column can never look curved).** If $N_1 = 1$, the trajectory has two points and is automatically linear. Curvature can only be seen when $N_1 \ge 2$.
*Proof.* Definition 10 needs three points to form a second difference. ∎

*I guess this connects Statement 5, "traditional music can go low row to single column but a mixture … has to go several columns", with Statement 30.* A gesture that completes in one column is linear by necessity. A gesture spread over several columns *can* show its curve. This is a derived relationship, not a musical finding.

### 2.6 Open mathematical problem O1: approximate fit
For recorded music (Corollary 1.2), define the fit error
$$\varepsilon_r(\varphi, w) = \max_{b \in B_r} \operatorname{dist}(b,\ \varphi + w\mathbb{Z}).$$
**Difficulty:** for any tolerance $\tau > 0$, every width $w \le 2\tau$ fits within $\tau$. So "the widths that fit" always includes all very small widths, and something must reward coarseness. One option is the coarsest $w$ with $\varepsilon_r \le \tau$. Whether this is well-defined and stable is an **open question**. It should be settled before recorded music is discussed.

### 2.7 Journey and outcome (Statements 22, 24, 25, 26, 28)

**Definition 11 (Journey arithmetic).** Rows 2 and 3 each contribute one completed segment of the journey, each counted as $1$. The target in Row 1 is their sum, $1 + 1 = 2$ (Statement 24). If the segments differ, write $a + b$.

**Definition 12 (Outcome).** $\beta \in \{0, 1\}$, where $\beta = 1$ means the goal was reached well ("the harvest, the win") and $\beta = 0$ means a sad ending ("aww"), as in Statement 25.

**Hypothesis (Author, Statement 26):** $\beta = 1 \iff$ the terminal trajectory is linear. Since Definition 10 applies only to $[t_a, t_b]$, this is consistent with "linear at the start and during training", where the shape only changes at the end.

> **Question Q4.** Are Rows 2 and 3 **simultaneous** layers (both sounding at once) or **consecutive** stages (A, then B)? Statement 23 says "group a sound playing into group b sound", which suggests consecutive. The merger idea suggests simultaneous. Propositions 1–2 work either way, but the meaning of $1 + 1$ depends on the answer.

---

## 3. Part II — Number theory and the Riemann hypothesis (established facts)

**F2 (Prime).** An integer $p \ge 2$ is prime when its only positive divisors are $1$ and $p$: $D(p) = \{1, p\}$.

**F3 (Zeta function).** For $\operatorname{Re}(s) > 1$:
$$\zeta(s) = \sum_{n=1}^{\infty} n^{-s} = \prod_{p\ \text{prime}} \frac{1}{1 - p^{-s}}.$$
The product form, due to Euler, is the reason zeta is tied to the primes. The function extends to all complex $s \ne 1$.

**F4 (Zeros).** The **trivial zeros** are $s = -2, -4, -6, \dots$. All other zeros, the **non-trivial** ones, lie in the strip $0 < \operatorname{Re}(s) < 1$.

**F5 (Riemann hypothesis — unproven).** Every non-trivial zero has $\operatorname{Re}(s) = \tfrac12$. An equivalent statement (von Koch, 1901) is
$$\pi(x) = \operatorname{Li}(x) + O(\sqrt{x}\,\log x),$$
where $\pi(x)$ counts the primes up to $x$. In plain words, **the RH says the primes are spread out as evenly as they possibly could be.**

**F6 (Coprimality and $\zeta(2)$).** The probability that two "randomly chosen" positive integers have gcd $1$ is $1/\zeta(2) = 6/\pi^2 \approx 0.608$. More generally, the probability that their gcd equals $d$ is $1/(d^2\,\zeta(2))$. This is a natural-density statement.

**F7 (Primes thin out).** Near $N$, roughly one integer in $\ln N$ is prime (the prime number theorem).

---

## 4. Part II — Connecting the music to the number theory

### 4.1 What "Row 1 is like a prime" means (Statement 32)

**Proposition 6 (Indivisible terminal gesture).** The terminal gesture's $N_1$ columns can be regrouped into equal blocks of $d$ columns exactly when $d$ divides $N_1$. Therefore:
$$\text{the only equal regroupings are "all } N_1 \text{ together" and "one column each"} \iff N_1 \text{ is prime (or } N_1 = 1).$$
*Proof.* Equal blocks of $d$ columns tile $N_1$ columns exactly when $N_1 = d \cdot m$ for an integer $m$. ∎

*I guess this is the faithful mathematical form of "the low to high in row 1 is the columns that can't be divided by anything but itself".*

**Caveat (important).** $N_1$ depends on which lattice Row 1 uses. Subdividing Row 1 by a factor $n$ multiplies $N_1$ by $n$, and then $N_1$ is composite whenever $n \ge 2$ and $N_1 \ge 2$. **Primality only has meaning relative to the coarsest fit $w_1$ of Proposition 2.** This is one reason Corollary 1.1 matters.

### 4.2 The "1" and the "2" (Statements 24 and 32 together)
- Statement 32: the finish line is $1$.
- Statement 24: the target is $1 + 1 = 2$.

These do not conflict. $1$ counts the *endpoints*, one arrival. $2$ counts the *segments*, two journeys.

*I guess (analogy, not a theorem):* $2$ is itself the smallest prime, with $D(2) = \{1, 2\}$. Its two divisors are exactly "the one endpoint" (1) and "the whole journey" (2). In this sense the target $1 + 1 = 2$ already carries the structure the Author described in Statement 32. It is still only an analogy.

### 4.3 How Rows 2 and 3 might fit in (the Author's open question)
Under Proposition 2, the interaction of Rows 2 and 3 is $w_1 = \gcd(g_2, g_3)$. Measured in a reference unit $u$, write $m = g_2/u$ and $n = g_3/u$. Fact F6 then says that among all pairs of integer row widths, a fraction $6/\pi^2$ are coprime and merge into width $u$ itself. **This is a genuine, established link between "two rows merging" and the zeta function.**

**But it is the wrong part of zeta for the RH.** F6 uses the *value* $\zeta(2)$. The Riemann hypothesis concerns the *zeros* (F5). I know of no mathematics that leads from gcds of row widths to the location of the zeros. It would be dishonest to suggest otherwise.

**A note on counting.** By F7, a typical $N_1$ near 10 is prime about 40% of the time ($1/\ln 10 \approx 0.43$). Finding prime column counts in some examples would therefore mean nothing without comparing against a baseline. The README already says this in its Section 11.

> **Open question O2 (mathematical).** Is there *any* natural family of row structures whose counts behave like $\pi(x)$? Only that would let the RH's prime-spacing statement (F5) say something about music. This is the honest form of the Author's question "how would rows 2 and 3 fit the Riemann hypothesis?"

---

## 5. Part III and Part IV — Preview only (not started)

**Part III (storytelling, Statements 20–26, 31).** A journey is a path $A = x_0 \to x_1 \to \dots \to x_m = B$ in a set of story states. The goal is a yes/no property of $B$, and the outcome is $\beta \in \{0,1\}$ (Definition 12). A "catalogue" (Statement 31) is a finite set of pairs (story, music) together with a relation saying which pairs belong together. A *new* pair is "logical like previous books" if it satisfies the same relation. The AI-training part of Statement 31 is outside the rules of this study and is not translated.

**Part IV (a common language).** *I guess* all three subjects share one skeleton: **segments → combine → one terminal event → outcome.** In music this is Rows 2 and 3 → merge → Row 1 gesture → linear or curved. In arithmetic it is $1 + 1 \to 2$, with divisors $\{1, 2\}$. In a story it is A → B → arrival → $\beta$. Whether this skeleton is a real shared structure or only an analogy is exactly what Part IV should investigate. It is not claimed here.

---

## 6. The 24 jobs, translated

**Key:** **Yes** = the job has a real mathematical content. **Partial** = only part of it does. **No** = engineering only, with nothing mathematical left. I have not stretched any job to keep the count at 24.

| Job | Original purpose (short) | Mathematical idea | Where here | Translation |
|---|---|---|---|---|
| 01 | Read MIDI/JSON without rounding | Events as intervals with **rational** endpoints; no rounding | Def 1, Cor 1.1 | **Yes** |
| 02 | Read audio and sheet music | Rational (notated) times vs real (recorded) times | Cor 1.2, O1 | **Partial** |
| 03 | Real-time playback | — | — | **No** |
| 04 | Find recurring loops and phrases | Repetition in a sequence: a block that occurs ≥ 2 times (combinatorics on words) | Def 2 (to be extended) | **Yes** |
| 05 | Breath and speech pauses | Groups have durations within bounds $[\ell_{\min}, \ell_{\max}]$; the bounds themselves are empirical | Def 2 + constraint | **Partial** |
| 06 | Bind sounds to character actions | A map from groups to journey steps | Part III | **Partial** |
| 07 | Assign groups to rows | A function from groups to row numbers $\{2,3,\dots\}$ | Def 2 | **Yes** |
| 08 | Stage A: each row's uniform width | The coarsest fit $g_r$ | **Prop 1, Cor 1.1** | **Yes (core)** |
| 09 | Reference grid $u$, 0–9 labels | Lattice $u\mathbb{Z}$; label $n \bmod 10$; $g_r = m u$ when commensurable | Def 3, §4.3 | **Yes** |
| 10 | Stage B: merger | Forced by the definition of fit: gcd (or lcm) | **Prop 2, Q2** | **Yes (core)** |
| 11 | Uniformity $\sigma^2 = 0$ | Automatic for lattices; the real content is the fit | §2.3 | **Yes** |
| 12 | Stage C: Row 1 | Row 1 receives $\Lambda(\varphi_1, w_1)$; the "constant style" is untranslated | Def 7 | **Yes** (style part open) |
| 13 | Journey $1+1 \to 2$ | Segment counting | Def 11 | **Yes** |
| 14 | Terminal mark and Boolean | Terminal interval $[t_a,t_b]$; outcome $\beta$ | Defs 8, 12 | **Yes** |
| 15 | Stage D: 2D graph | Trajectory, second differences, convexity | **Defs 9–10, Props 3–5** | **Yes (core)** |
| 16 | Compare pieces | Compare $(w_1, N_1, \text{shape})$ after normalization | Prop 4 normalization | **Yes** |
| 17 | GUI timeline display | — | — | **No** |
| 18 | Merger visualizer | — (the diagram is just Prop 2 drawn) | — | **No** |
| 19 | Graph panel | — (the graph itself is JOB-15) | — | **No** |
| 20 | Character animation | — | — | **No** |
| 21 | Calculation inspector | — (its spirit, *show every step*, becomes "every proposition has a proof") | — | **No** |
| 22 | Regression tests | — (its spirit becomes "re-check proofs when definitions change") | — | **No** |
| 23 | Test against real music | Empirical, not mathematical; only its *synthetic controls* survive, as worked examples and counterexamples | Examples | **Partial** |
| 24 | Final demo and acceptance | — (its analogue is the Author approving the definitions) | — | **No** |

**Totals:** 13 Yes, 4 Partial, 7 No.

---

## 7. Assumptions that need the Author's approval

| # | Assumption | Used in |
|---|---|---|
| A1 | A row's boundaries are its **group** start and end points (Q1) | Def 2 |
| A2 | "Fit" means **every boundary lies exactly on a column line** | Def 4 |
| A3 | A row's own width is its **coarsest** fit $g_r$ | Cor 1.1 |
| A4 | The merger is the **common subdivision** (gcd), not the common cycle (lcm) (Q2) | Prop 2 |
| A5 | "High" means ___ (row index? pitch?) (Q3) | Def 9 |
| A6 | Rows 2 and 3 are simultaneous / consecutive (Q4) | Def 11 |
| A7 | Linear and curved are judged only on the terminal interval | Def 10 |

## 8. For ChatGPT's independent review

Please check in particular:
1. The proofs of Propositions 1, 2, 4 and 6, and the edge cases: a row with one boundary, and offsets with no shared boundary.
2. Whether the gcd reading (A4) misrepresents Statements 17–18.
3. Whether Proposition 5's link between Statements 5 and 30 is fair or overreaching.
4. The statement of F5 and F6, and whether §4.3 is honest enough about the gap.
5. Any job you would classify differently in §6.

*End of first translation proposal. Formalization of the full theory waits for joint review.*


---

## Reference document: 02_PART_I_MATHEMATICS_OF_MUSIC.md

# Mathematical Language — Part I: The Mathematics of the Music Idea (Revised)

**From:** Claude (Opus 5.5)
**To:** ChatGPT, for independent review, and the Author
**Date:** 2026-11-27
**Supersedes:** the Part I material in `01_MATHEMATICAL_TRANSLATION_PROPOSAL.md`. That file is kept unchanged so the two can be compared.
**Sources (read-only):** `music/README.md`, meaning the 32 statements with their corrected versions and agreed interpretations, and `music/music.txt`. Statement numbers follow README Section 2.

**Working method (from the Author, through ChatGPT):** The README is the authority. Questions are answered from it, following its reading rules: later clarifications, Statements 23 and 28–30, govern earlier ones. Where the README leaves an operation open, we investigate and compare the candidates. We do **not** ask the Author to choose. Questions Q1–Q4 from document 01 are therefore withdrawn as questions to the Author and resolved from the README in §0.2.

### How to read the labels

| Label | Meaning |
|---|---|
| **Definition** | A proposed formal meaning. Its README sources are cited. |
| **Fact** | Established mathematics. |
| **Proposition** | Derived here, with a proof. Only as strong as its definitions. |
| **Counterexample** | Shows that a tempting claim is false. |
| **Hypothesis (Author)** | Stated by the Author and not proven. |
| **Finding** | The result of comparing candidate definitions. It is not an Author decision. |
| *I guess …* | Speculative interpretation. |

---

## 0. Revision record

### 0.1 Corrections from ChatGPT's review of document 01

| # | Correction | Where it is applied |
|---|---|---|
| C1 | Distinguish the trivial subgroup $\{0\}$. Empty or one-point boundary sets fit every width. State the non-degeneracy assumptions. | Fact F1, Definition 7, Propositions 2–3 |
| C2 | Rational boundaries are sufficient for commensurability but not necessary (e.g. $0, \sqrt2, 2\sqrt2$) | F1, Corollary 2.2 |
| C3 | Exact fit is **not** only for notated music. Digital sample positions are rational too. The greatest exact width need not be musically meaningful. | Remark 2.4 |
| C4 | The gcd is the *greatest* shared subdivision width, not the "smallest unit" | §6 |
| C5 | Different origins can prevent common boundaries even when a common subdivision exists. Use the example $B_2=\{0,4,8\}$, $B_3=\{\tfrac12,\tfrac72,\tfrac{13}2\}$. | Proposition 8, Example 6.3 |
| C6 | Give the index range for second differences. Separate *affine* from *increasing*. Convexity alone does not imply increase. | Definitions 15–16 |
| C7 | Proposition 4: separate counting sampled points from counting columns. "Strictly more" is not guaranteed. | Proposition 15, Counterexample 15.2 |
| C8 | Proposition 5 is about observation: two points cannot show whether the underlying function is affine | Proposition 16 |
| C9 | Approximate fit: if the boundary span is at most $2\tau$, arbitrarily large widths fit | Counterexample 4.2 |
| C10 | $N=1$ is neither prime nor composite. Primality is relative to the chosen structure. | §13 (errata to Part II) |
| C11 | Add $w_1 L = g_2 g_3$ as a proposition with stated assumptions | Proposition 9 |
| C12 | State F5 precisely. $1/\ln N$ is asymptotic only. | §13 |
| C13 | The gcd is not the only faithful reading of Statements 17–18. Statement 26 stays an Author hypothesis. | §7, §11 |

### 0.2 Q1–Q4 resolved from the README

| Q | Resolution | README basis |
|---|---|---|
| Q1: what must the columns fit? | Two candidates, **group-boundary fit** and **sound-boundary fit**, are both defined and compared (§4). Finding 4.4: group-boundary fit is the candidate consistent with Statement 8's interpretation. | Statements 8, 16, 28, 29, 30 |
| Q2: gcd or lcm? | Both are investigated (§6–§7). Finding 10.3: only refinement-type structures let the terminal gesture be counted in Row 1 columns. The lcm keeps a separate meaning as a common cycle. | Statements 17, 18, 28–30; §3 |
| Q3: what is "high"? | An abstract normalized height in $[0,1]$. Two candidates: an external height $H_1$ and a row-level height $H_2$ (§10). Not identified with pitch. | Statements 5, 7, 12, 23, 30; §3 |
| Q4: simultaneous or sequential? | Rows occupy general intervals, and all temporal relations are allowed (§3). Statement 23 makes "meets" (A flows into B) the primary case. | Statements 2, 14, 21–23, 28–30 |

---

## 1. Sound identity (README Statements 1, 3, 14)

**Definition 1 (Piece).** A piece occupies $[0,T]$ with $T>0$.

**Definition 2 (Sound event).** A sound event is a triple $e=(s_e,f_e,\alpha_e)$ with $0\le s_e<f_e\le T$, where $\alpha_e$ belongs to an abstract set $\mathcal A$ of *attributes*. $\mathcal A$ is left abstract on purpose: nothing here assumes pitch, timbre or loudness. *(Statement 1: "loops of sound"; README §3.3: source timing is kept exactly, so $s_e$ and $f_e$ are never rounded.)*

**Definition 3 (Sound identity).** Fix an equivalence relation $\sim$ on $\mathcal A$, read as "is the same sound as". The **identity** of $e$ is its class $[\alpha_e] \in \mathcal A/{\sim}$.

**Definition 4 (Same group, shifted).** Two finite event sets $G$ and $G'$ are **copies** if there is a time shift $\tau$ and a bijection $\beta: G\to G'$ such that $s_{\beta(e)}=s_e+\tau$, $f_{\beta(e)}=f_e+\tau$ and $\alpha_{\beta(e)}\sim\alpha_e$. We write $G' = G+\tau$.

*I guess the "style or feeling" that binds the rows (Statements 3, 14) would be a property shared by every group of the piece, that is, an invariant of the whole family of groups. None is proposed. A structural grid does not establish musical identity (README, Statement 14 interpretation).*

---

## 2. Groups and recurring sequences (Statements 1, 2, 23; JOB-04)

**Definition 5 (Group).** A group is a finite non-empty set of events. Its **span** is $\operatorname{sp}(G)=[\min s_e,\ \max f_e]$, a closed interval of positive length.

**Definition 6 (Loop).** A row segment is a **loop** of period $P>0$ with $K\ge 2$ repetitions if it consists of $G, G+P, \dots, G+(K-1)P$ and $\operatorname{sp}(G)$ has length exactly $P$. The copies sit back to back. *(Statement 1: "loops of sound that's repeated … they all fit into the time".)*

**Definition 6a (Word of a row).** List the identities of a row's groups in time order. The result is a finite word $x=x_1x_2\dots x_n$ over the alphabet of group identities. A group identity **recurs** if it occurs at least twice. The word has **period** $p$ if $x_i=x_{i+p}$ for all valid $i$.

**Fact F0 (Fine and Wilf, 1965).** If a word of length $n \ge p+q-\gcd(p,q)$ has periods $p$ and $q$, then it has period $\gcd(p,q)$.
*Scope:* this is about **one** sequence having two periods, not about two different rows. It is recorded because it is an established place where two repetitions combine through a gcd. *I guess it may matter later, but it is not used below.*

---

## 3. Temporary rows (Statements 1, 2, 7, 11, 21–23, 28–29; JOB-07)

**Definition 7 (Row, boundary sets).** A **temporary row** $R_r$ ($r\ge 2$) is a finite set of groups whose spans overlap only at their endpoints. It has two boundary sets:
- the **group-boundary set** $B^{G}_r$, the endpoints of all group spans;
- the **sound-boundary set** $B^{S}_r$, all $s_e$ and $f_e$ for events in the row.

A row is **non-degenerate** for a boundary set $B$ if $B$ has at least two distinct points. Every row with at least one group is non-degenerate for both sets, because a span has positive length.

**Proposition 1.** $B^G_r \subseteq B^S_r$.
*Proof.* A span's endpoints are $\min s_e$ and $\max f_e$, and both are sound boundaries. ∎

**Definition 8 (Row interval and temporal relations).** Let $I_r = [a_r,b_r]$ be the smallest interval containing all of $R_r$'s spans. Two rows **overlap**, **meet** ($b_2=a_3$ or $b_3=a_2$), are **disjoint**, or one **contains** the other, in the usual sense. No relation is imposed. *(README: no universal ordering is established.)*

*I guess Statement 23, "the Group A sound plays and transitions into the Group B sound", read with Statement 28, "Rows 2 and 3 represent Points A and B", makes **meets** the primary case: Row 2's journey ends where Row 3's begins. The model still allows every relation.*

---

## 4. Independent uniform column fitting — Stage A (Statements 16, 28, 29; JOB-08)

**Definition 9 (Uniform column structure).** For $\varphi\in\mathbb R$ and $w>0$, the structure $\Lambda(\varphi,w)$ has columns $C_k=[\varphi+kw,\varphi+(k+1)w)$ for $k\in\mathbb Z$ and border lattice $\varphi+w\mathbb Z$. All columns have width $w$, so their width variance is $\sigma^2=0$ automatically. *(Statement 29: "uniform columns", "not … vary randomly between large and small".)*

**Definition 10 (Exact fit).** A set $B$ **fits** $\Lambda(\varphi,w)$ if $B\subseteq\varphi+w\mathbb Z$.
- **Group-boundary fit (G-fit):** $B=B^G_r$. Every group starts and ends on a column line, so "columns divide evenly into each row's musical groups" (Statement 28).
- **Sound-boundary fit (S-fit):** $B=B^S_r$. Every sound starts and ends on a column line.

**Definition 11 (Difference group).** $D(B)=\langle b-b' : b,b'\in B\rangle_{\mathbb Z}$, the additive subgroup of $\mathbb R$ generated by the gaps.

**Fact F1 (Subgroups of $\mathbb R$; C1, C2).**
(a) A subgroup generated by finitely many reals is either $\{0\}$, or cyclic $g\mathbb Z$ with a unique $g>0$, or dense.
(b) It is $\{0\}$ or cyclic **if and only if** its generators are pairwise commensurable, meaning every ratio of two non-zero generators is rational. Rational generators are one sufficient case. Generators $\sqrt2$ and $2\sqrt2$ are another, with $g=\sqrt2$.
(c) Every subgroup of $w\mathbb Z$ is $\{0\}$ or cyclic.
(d) $D(B)=\{0\}$ exactly when $B$ has at most one point.

**Proposition 2 (Widths that fit).** Let $B$ be non-degenerate. Then $\exists\varphi: B\subseteq\varphi+w\mathbb Z \iff D(B)\subseteq w\mathbb Z$.
*Proof.* (⇒) Gaps between lattice points are in $w\mathbb Z$, which is closed under integer combinations. (⇐) Take $\varphi=b_0\in B$. Then $b-b_0\in D(B)\subseteq w\mathbb Z$. ∎

**Corollary 2.1 (Coarsest width).** If $B$ is non-degenerate and $D(B)=g\mathbb Z$ with $g>0$, the fitting widths are exactly $g/n$ for $n=1,2,3,\dots$. The **coarsest fit** is $g$. Write $g^G_r$ and $g^S_r$ for the two kinds of boundary set.

**Corollary 2.2 (No exact fit).** If $D(B)$ is dense, no width fits. This happens when two gaps have an irrational ratio.

**Remark 2.3 (Degenerate sets; C1).** If $B$ has at most one point, every $w>0$ fits, so no coarsest fit exists. Non-degeneracy is always assumed below.

**Remark 2.4 (Meaning; C3).** Exact fit is not limited to notated music. Recorded digital audio has rational sample positions, so $D(B)$ is cyclic there too. However, the resulting $g$ may be tiny, as small as one sample period, and then it says nothing musical. **Existence of a coarsest fit is a mathematical fact. Whether it is a musically meaningful width is a separate question.**

**Proposition 3 (G-fit compared with S-fit).** For a row with commensurable sound boundaries:
1. $D(B^G_r)\subseteq D(B^S_r)$, so $g^G_r$ is an integer multiple of $g^S_r$.
2. Every S-fitting structure G-fits as well. The converse is false.

*Proof.* (1) follows from Proposition 1, since a subgroup of $g^S\mathbb Z$ is generated by a multiple of $g^S$ (F1(c)). (2) follows from Proposition 1 and Definition 10. ∎

**Counterexample 3.1.** Row 2 has groups with spans $[0,4]$ and $[4,8]$, and one sound in the first group lasts $[0,1.5]$. Then $g^G_2=4$ and $g^S_2=\tfrac12$. The two notions give different widths.

**Counterexample 3.2.** Replace $1.5$ with $\sqrt2$. G-fit still gives $4$, but $D(B^S_2)\ni 4,\sqrt2$ is dense, so no exact S-fit exists.

**Finding 4.4 (Which candidate matches the README).** Under S-fit, every individual sound boundary lies on the fitted lattice. After merging (§7), it also lies on Row 1's lattice. The README's interpretation of Statement 8 says: *"Individual sound onsets and offsets are not automatically Row 1 boundaries."* G-fit respects this, and S-fit does not. Under G-fit, every sound still lies inside the whole columns its group occupies, so the structure "fits the entire set of sounds in the row" (Statement 29) in a covering sense.
*I guess G-fit is the primary candidate, and S-fit is a stricter alternative kept for comparison.* Unless stated otherwise, $g_r$ below means $g^G_r$.

**Proposition 4.1 (A loop's natural width).** A row that is a single loop of period $P$ (Definition 6) has $g^G=P$.
*Proof.* $B^G=\{a, a+P, \dots, a+KP\}$, so $D=P\mathbb Z$. ∎
*So the 4-and-3 example of Statement 18 is two loops, of periods 4 and 3.*

### 4.2 Approximate fit (open problem O1, with counterexamples; C9)

For tolerance $\tau>0$, define the error $\varepsilon(\varphi,w)=\max_{b\in B}\operatorname{dist}(b,\varphi+w\mathbb Z)$.

**Counterexample 4.2a (Small widths always fit).** Every $w\le 2\tau$ has $\varepsilon\le\tau$, since every point is within $w/2$ of the lattice.

**Counterexample 4.2b (Large widths can fit too).** If $\operatorname{diam}B=\max B-\min B\le 2\tau$, put $\varphi$ at the midpoint. Then every $w>0$ has $\varepsilon\le\tau$, so there is no coarsest approximate width.

**Status.** "Coarsest width within tolerance" is not well-defined without extra conditions. One example of a condition is $w\le\min$ (group length). Settling such conditions is open, and nothing below depends on it.

---

## 5. Fundamental reference units (Statements 17, 18; README §3.2; JOB-09)

**Definition 12 (Reference unit).** A reference unit for a piece is any $u>0$ with $B^G_r\subseteq\varphi_u+u\mathbb Z$ for every temporary row $r$ and one common $\varphi_u$. Then $g_r = m_r u$ for positive integers $m_r$. **Display labels** are $L(n)=n \bmod 10$ for $n\in\mathbb Z$ (Statement 17).

**Remark 5.1.** $L$ is not injective, so labels are not coordinates (README). The roles of reference unit $u$, native widths $g_r$ and merged width $w_1$ stay distinct even if values coincide (README §3.2).

**Proposition 5.2.** The reference units of a piece are exactly the widths that fit $\bigcup_r B^G_r$. If that union is non-degenerate and commensurable, they are $w_1/n$, where $w_1$ is the coarsest common width of §6.
*Proof.* Apply Proposition 2 to the union. ∎

*I guess this is Statement 18's "both rows still share the same fundamental column size": the rows' widths 4 and 3 are built from a shared fundamental cell. Proposition 5.2 says the coarsest such cell is the one from §6. Statement 18's interpretation adds that the example "does not select a merger algorithm", so this is a finding about the fundamental cell, not a choice of merger.*

---

## 6. Common subdivisions and common cycles (Statements 17, 18, 28–30; JOB-10)

Fix non-degenerate, commensurable Rows 2 and 3 with lattices $\Lambda_r = \varphi_r+g_r\mathbb Z$ (each from Corollary 2.1, with $\varphi_r\in B_r$).

**Definition 13.**
- The **common subdivision group** is $D_{23}=D(B_2\cup B_3)$.
- The **greatest common subdivision width** $w_1$ is its positive generator, when it is cyclic. *(C4: it is the greatest shared width, not the smallest unit; every $w_1/n$ is also shared.)*
- For commensurable positive reals $a,b$: $\gcd(a,b)$ is the positive generator of $a\mathbb Z+b\mathbb Z$, and $\operatorname{lcm}(a,b)$ is the positive generator of $a\mathbb Z\cap b\mathbb Z$.

**Proposition 7 (Common subdivision).** $D_{23}=g_2\mathbb Z+g_3\mathbb Z+(\varphi_2-\varphi_3)\mathbb Z$. So when $D_{23}$ is cyclic, $w_1=\gcd(g_2,g_3,\varphi_2-\varphi_3)$. If the rows share a boundary, $w_1=\gcd(g_2,g_3)$. In every case, $g_2/w_1$ and $g_3/w_1$ are integers, so both native column systems survive intact inside the common one.
*Proof.* Within-row gaps generate $g_2\mathbb Z$ and $g_3\mathbb Z$. Every cross-row gap is $(\varphi_2-\varphi_3)$ plus an element of $g_2\mathbb Z+g_3\mathbb Z$. A shared boundary lets us take $\varphi_2=\varphi_3$. Divisibility holds because $g_r\in D_{23}=w_1\mathbb Z$. ∎

**Proposition 8 (Common cycle; C5).** $\Lambda_2\cap\Lambda_3\neq\varnothing$ if and only if $\varphi_2-\varphi_3\in g_2\mathbb Z+g_3\mathbb Z$. When non-empty, $\Lambda_2\cap\Lambda_3=x_0+\operatorname{lcm}(g_2,g_3)\mathbb Z$ for any $x_0$ in it.
*Proof.* A point $x=\varphi_2+ag_2=\varphi_3+bg_3$ exists exactly when $\varphi_3-\varphi_2=ag_2-bg_3$. The difference of two common points lies in $g_2\mathbb Z\cap g_3\mathbb Z=\operatorname{lcm}\cdot\mathbb Z$. Conversely, adding any multiple of the lcm to a common point keeps it in both lattices. ∎

**Corollary 8.1.** If the rows **meet** (Definition 8, the primary case from Statement 23), the meeting point is a shared boundary. Then both $w_1=\gcd(g_2,g_3)$ and a common cycle of length $\operatorname{lcm}(g_2,g_3)$ through the meeting point exist.

**Proposition 9 (Product identity; C11).** For commensurable $g_2,g_3>0$: $\gcd(g_2,g_3)\cdot\operatorname{lcm}(g_2,g_3)=g_2g_3$.
*Proof.* Choose $u$ with $g_2=mu$ and $g_3=nu$, where $m$ and $n$ are positive integers. Then $g_2\mathbb Z+g_3\mathbb Z=u(m\mathbb Z+n\mathbb Z)=u\gcd(m,n)\mathbb Z$ and $g_2\mathbb Z\cap g_3\mathbb Z=u\operatorname{lcm}(m,n)\mathbb Z$. Use the integer identity $\gcd(m,n)\operatorname{lcm}(m,n)=mn$. ∎
*Scope:* the identity is about widths and holds without a common origin. Reading $L=\operatorname{lcm}$ as "when the rows realign" needs Proposition 8's condition. Under a shared boundary, $w_1 L=g_2g_3$. The identity has no bearing on the Riemann hypothesis.

**Example 6.1 (Statement 18).** $B_2=\{0,4,8,12\}$ and $B_3=\{0,3,6,9,12\}$. Then $w_1=1$, $L=12$, and $1\cdot 12=4\cdot 3$.

**Example 6.2 (History, README §3.4).** The old boundary union $\{0,3,4,6,8,9,12\}$, with unequal slices $[3,1,2,2,1,3]$, lies on $\mathbb Z=\Lambda(0,w_1)$. By Proposition 5.2, $\Lambda(0,1)$ is the **coarsest uniform** structure containing that union. The union was non-uniform, and the common subdivision is its uniform completion.

**Example 6.3 (Different origins; C5).** $B_2=\{0,4,8\}$ and $B_3=\{\tfrac12,\tfrac72,\tfrac{13}2\}$. Then $g_2=4$, $g_3=3$ and $\varphi_2-\varphi_3=-\tfrac12$, so $w_1=\gcd(4,3,\tfrac12)=\tfrac12$. For a common cycle we would need $-\tfrac12\in 4\mathbb Z+3\mathbb Z=\mathbb Z$, which is false. **The rows never share a column line, although they share a subdivision of width ½.**

**Generalization (more rows, JOB-07).** For Rows $2,\dots,R$: $w_1$ is the generator of $D(\bigcup_r B_r)$, provided it is cyclic. Pairwise lcms generalize to $\bigcap_r\Lambda_r$, and that intersection is non-empty only under the analogous conditions.

---

## 7. Candidate mergers (Statements 28–30; JOB-10, JOB-11)

The README requires: *independent fitting → merger → Row 1*. The merged output must be **uniform** and must **fit both rows' sounds**. The README does not select an operation.

| Candidate | Output | Uniform? | Contains $B_2\cup B_3$? | Keeps native systems intact? | Exists when |
|---|---|---|---|---|---|
| M1 Common subdivision | $\Lambda(\varphi,w_1)$ | yes | **yes** (Prop. 7) | yes: $g_r/w_1\in\mathbb Z$ | $D_{23}$ cyclic |
| M2 Common cycle | $\Lambda(x_0,\operatorname{lcm})$ | yes | **no** in general (e.g. $4\notin 12\mathbb Z$) | as whole multiples only | Prop. 8 condition |
| M3 Boundary union (historical) | $B_2\cup B_3$ | **no** | yes | yes | always |
| M4 Any finer subdivision $w_1/n$ | $\Lambda(\varphi,w_1/n)$ | yes | yes | yes | $D_{23}$ cyclic |

**Proposition 10.1 (M1 is the coarsest candidate meeting the README's requirements).** Among uniform structures that contain $B_2\cup B_3$, which is the exact-fit reading of "fits both rows' sounds" in Statement 30, the coarsest is $\Lambda(\varphi,w_1)$. All others are M4.
*Proof.* Propositions 2 and 7. ∎

**Remark 10.2 (C13).** This does **not** make M1 the Author's merger. It shows that M1 is forced *if* "fit" means G-fit containment. Under a different notion of fit, for example a common cycle in which each column contains whole groups of both rows, M2 would be the natural answer. A third reading of Statements 17–18 may exist that neither captures. Uniformity (JOB-11) is automatic for M1, M2 and M4. Only the fit distinguishes them.

**Finding 10.3** (proved in §10, Proposition 17): if Row 1 must be able to *count* the terminal gesture's dwell in whole columns, the structure Row 1 receives must divide the durations formed from the rows' groups. M1 and M4 always do. M2 in general does not. *I guess M2 keeps its own meaning as the cycle on which loops realign (Statement 1), alongside Row 1 rather than as Row 1.*

---

## 8. Transfer into Row 1 — Stage C (Statements 2, 11, 12, 29, 30; JOB-12)

**Definition 14 (Row 1).** Row 1 is the structure $\Lambda_1=\Lambda(\varphi_1,w_1)$ received from the merger. Under M1, $w_1$ is from Proposition 7 and $\varphi_1\in B_2\cup B_3$. It spans the whole piece, consistent with "the row with sound in every column" (Statement 2). Row 1 does not set its width before the merger (Statement 29).

**Proposition 11 (The finish line lies on a Row 1 column line).** Let the journey's finish line be the end of the last temporary row, $t^\ast=b_3$. Statement 32 places the start of the terminal gesture "at the same spot". Then $t^\ast\in\Lambda_1$.
*Proof.* $b_3\in B^G_3\subseteq\Lambda_1$ by Propositions 7 and 10.1. ∎
*I guess this is the formal content of Statement 32's "the 1 and the low to high share the same spot": the arrival point of the journey is always a Row 1 column line.*

**Remark 11.1 (Different pieces).** Each piece gets its own $w_1$, and no common cross-song width is imposed (Statements 11, 30).

---

## 9. The terminal interval (Statements 5, 22, 23, 30; JOB-13, JOB-14)

**Definition 15 (Terminal gesture).** The terminal gesture occupies $[t_a,t_b]$ with $t_a=t^\ast$, so it is located at the tail end (Statement 23). If $t_b\in\Lambda_1$, its **column count** is $N_1=(t_b-t_a)/w_1\in\mathbb Z_{>0}$. Otherwise, $N_1$ is not defined under exact fit.

**Definition 15a (Journey and outcome).** The journey is the pair of rows in the order of Statement 23. The Author's analogy $1+1=2$ (or $a+b$) labels the two journey stages and the result. The README interprets this as "not a numerical equation for column width" (Statement 24 interpretation), and it is not used as one here. The **outcome** is $\beta\in\{0,1\}$, success or sad ending (Statement 25).

---

## 10. Low-to-high trajectories: linear and curved (Statements 4, 5, 7, 9, 12, 13, 26, 27, 30; JOB-15)

**Definition 16 (Low-to-high trajectory; C6).** A trajectory is a sequence $y_0,\dots,y_N$ with $N=N_1$, $y_k\in[0,1]$, $y_0=0$ and $y_N=1$. It is **low-to-high** if, in addition, it is non-decreasing. For $1\le k\le N-1$, define the second difference $\Delta^2y_k=y_{k+1}-2y_k+y_{k-1}$.
- **Affine (linear):** $\Delta^2y_k=0$ for all $1\le k\le N-1$. With $y_0=0$ and $y_N=1$, this forces $y_k=k/N$, which is automatically increasing.
- **Convex:** $\Delta^2 y_k\ge 0$ for all such $k$. **Curved convex:** convex and not affine.
- Convexity alone does not imply increase. Example: $1, 0, 1$ is convex but not low-to-high.

There are two candidate sources for $y_k$:

**$H_1$ (external height).** A function $h:[t_a,t_b]\to[0,1]$ is given from outside the row structure, and $y_k=h(t_a+kw_1)$. Its meaning, whether pitch, register, intensity or something else, is not fixed. The README says pitch is not agreed.

**$H_2$ (row-level height).** *I guess, from Statement 7 "from low row to high row" and Statement 5 "count the temporary rows to find the column count".* The gesture passes through levels $0,1,\dots,J$, with $J\ge 1$. It dwells $c_j\in\mathbb Z_{>0}$ Row 1 columns at level $j-1$ before stepping to level $j$. So $N_1=\sum_j c_j$. Its **knots** are $P_0=(0,0)$ and $P_j=(C_j,\,j/J)$, where $C_j=c_1+\dots+c_j$. The trajectory is the polygon through the knots.

### Results under $H_1$

**Proposition 12 (The grid does not create the shape).** If $h$ is affine, the samples are affine for every $w_1$. If $h$ is strictly convex and $N\ge 2$, the samples are curved convex for every $w_1$.
*Proof.* Equal steps of an affine function are equal. A strictly convex function lies strictly below each chord, so $\Delta^2y_k>0$. ∎

### Results under $H_2$

**Proposition 13 (Shape equals the dwell pattern).** The polygon slopes are $1/(J c_j)$. Therefore:
- the polygon is affine $\iff$ $c_1=c_2=\dots=c_J$;
- it is convex ("stays low, then rises") $\iff$ $c_1\ge c_2\ge\dots\ge c_J$;
- it is curved convex $\iff$ the sequence is non-increasing and not constant.

*Proof.* A polygon is convex exactly when its successive slopes do not decrease, and affine exactly when they are equal. ∎

**Corollary 13.1 (Statement 5, formally).** "Traditional music can move from a low row across a single column" corresponds to $c_j=1$ for all $j$: affine, with $N_1=J$. "A mixture … must traverse several columns" with a long early dwell corresponds to, say, $c=(3,2,1)$: curved convex, with $N_1=6>J=3$.

**Counterexample 13.2 ("more columns" is not enough).** $c=(2,2,2)$ uses more columns than $(1,1,1)$ but is still affine. What makes a curve is the **unequal distribution** of columns, not their number.
*I guess Statement 9's "column difference with less = linear and more = curved" is best read as the differences $c_j-c_{j+1}$: all zero means linear, positive means curved. This differs from a plain count of columns.*

**Proposition 14 (Scale invariance).** Refining Row 1 by a factor $n$ ($w_1\to w_1/n$) replaces every $c_j$ by $n c_j$ and leaves the shape class unchanged. Under $H_2$, too, the column size alone does not create the shape, in agreement with the README's interpretation of Statement 27 that "width ratios alone [do not] establish graph curvature".

**Proposition 17 (Representability; supports Finding 10.3).** Suppose each dwell duration $d_j$ is a sum of whole group lengths from Rows 2 and 3, as in Statement 7: the columns from low row to high row are created by the temporary rows. If Row 1 has M1 or M4 width, then every $c_j=d_j/w_1$ is an integer. If Row 1 had M2 width $L$, then there are durations formed from single groups with $d_j/L\notin\mathbb Z$.
*Proof.* Each group length is a multiple of $g_2$ or $g_3$, hence of $w_1$. For M2, take $d_j=g_2<L$ when $g_3\nmid g_2$. In the example, $4/12\notin\mathbb Z$. ∎

### Counting "low" columns (Statements 5, 12; C7)

**Proposition 15 (A convex curve is low at least as long).** Let $y$ be convex with $y_0=0$ and $y_N=1$, and fix a threshold $\theta\in(0,1)$. Then:
(a) **Sampled points:** $\#\{k: y_k<\theta\}\ \ge\ \#\{k: k/N<\theta\}$.
(b) **Whole columns,** where column $k$ is "low" if $\max(y_k,y_{k+1})<\theta$: the convex count is at least the affine count.

*Proof.* Convexity gives $y_k\le k/N$ for every $k$, because a convex sequence lies below its chord. Both statements follow pointwise. ∎

**Counterexample 15.2 (Not strictly more).** Take $N=4$ and $\theta=0.9$. The affine samples $0, .25, .5, .75, 1$ give 4 low points. The convex samples $0, .2, .4, .7, 1$ also give 4. Equality can happen. In contrast, with $N=2$ and $\theta=.5$, affine $0, .5, 1$ gives 1 low point and convex $0, .4, 1$ gives 2.

### What one column can show (C8)

**Proposition 16 (An observation limit).** If $N_1=1$, the trajectory has two points. Two points always lie on an affine line, so the samples cannot reveal whether the underlying $h$ ($H_1$) is affine. Under $H_2$, $N_1=1$ forces $J=1$ and a single segment.
*Scope:* this limits what can be **observed**. It does not prove that the underlying relationship is straight. *I guess it explains why Statement 5 associates the single-column ending with "traditional" linear motion. A one-column ending cannot display curvature.*

### Outcome hypothesis (C13)

**Hypothesis (Author, Statement 26):** a good ending is linear and a sad ending is curved. Formally, $\beta=1 \leftrightarrow$ affine and $\beta=0 \leftrightarrow$ curved, restricted to $[t_a,t_b]$. This is **not** a mathematical fact. The README adds: "not a rule that geometric curvature determines emotion."

---

## 11. Comparing structures across pieces (Statements 9, 11, 27, 30; JOB-16)

**Proposition 18 (What is comparable).** Under a change of time scale and origin, $t\mapsto\lambda t+c$ with $\lambda>0$ (for example, a tempo change), the following happens:
- all widths $g_r$ and $w_1$ and the lcm scale by $\lambda$;
- the counts $g_r/w_1$, $N_1$, $J$ and $(c_j)$ are unchanged;
- the shape class, affine or curved convex, is unchanged.

*Proof.* Every definition above is a ratio of time differences, except the widths themselves. ∎

**Consequence.** Absolute widths are not comparable across songs ("columns fit … but not across music songs", Statement 11). The dimensionless quantities are: the reduced width ratio $g_2/w_1 : g_3/w_1$, which is coprime when the rows share a boundary, together with $N_1$, $J$, the dwell pattern $(c_j)$ and the shape class.

**Remark 18.1.** Statement 27 says the same expression can occur with different column sizes. By Propositions 14 and 18, different $w_1$ with the same dwell *pattern* give the same shape. *I guess this is consistent with Statement 27: what distinguishes linear from curved is the pattern Points A and B produce, not the size alone.*

---

## 12. Status summary

| Item | Status |
|---|---|
| Fitting widths, coarsest fit (Props 2, 2.1) | **Proved** (non-degenerate, commensurable) |
| G-fit vs S-fit (Prop 3; CEs 3.1–3.2) | **Proved**; differ in general |
| G-fit consistent with Statement 8 (Finding 4.4) | **Finding** + *I guess* |
| Loop width = period (Prop 4.1) | **Proved** |
| Approximate coarsest width | **Open**; CEs 4.2a–b show it is ill-posed without conditions |
| Common subdivision (Prop 7), common cycle (Prop 8) | **Proved** |
| $\gcd\cdot\operatorname{lcm}=g_2g_3$ (Prop 9) | **Proved**; no RH relevance |
| M1 coarsest uniform containing both rows (Prop 10.1) | **Proved** under G-fit |
| Finish line on a Row 1 column line (Prop 11) | **Proved** under M1 |
| Shape not created by grid: $H_1$ (Prop 12), $H_2$ (Prop 14) | **Proved** |
| Shape = dwell pattern under $H_2$ (Prop 13) | **Proved**; $H_2$ itself is *I guess* |
| M2 cannot represent dwells in general (Prop 17) | **Proved** |
| Convex is low at least as long (Prop 15) | **Proved**; not strictly (CE 15.2) |
| One column cannot show curvature (Prop 16) | **Proved** as an observation limit |
| Outcome ↔ shape (Statement 26) | **Author hypothesis**, untested |
| Constant style or feeling as an invariant (Statements 3, 14) | **Not formalized** |
| Which of $H_1$ and $H_2$ matches the idea | **Open**, to be compared further |

---

## 13. Errata to Parts II–III of document 01 (applied before Part II begins)

- **F5, stated precisely (C12).** The Riemann hypothesis is equivalent to $\pi(x)=\operatorname{Li}(x)+O(\sqrt x\log x)$ as $x\to\infty$ (von Koch, 1901). It is also equivalent to: for every $\varepsilon>0$, $\pi(x)-\operatorname{Li}(x)=O(x^{1/2+\varepsilon})$. In words, it bounds **the error made when $\operatorname{Li}(x)$ approximates the number of primes up to $x$**, and it is equivalent to all non-trivial zeros satisfying $\operatorname{Re}(s)=\tfrac12$. The informal phrase "as evenly as possible" in document 01 is withdrawn.
- **Prime density (C12).** "About one in $\ln N$" is an asymptotic statement (the prime number theorem). It is not an accurate probability at small $N$ such as $10$, where 4 of the integers $1$ to $10$ are prime.
- **Proposition 6, restated (C10).** For $N\ge 2$, $N$ columns admit no equal regrouping other than $1$ block or $N$ blocks $\iff N$ is prime. $N=1$ is a separate case, neither prime nor composite. Primality of $N_1$ is relative to the chosen structure. Under M1, Row 1 has a canonical coarsest width, which gives a canonical $N_1$ within the model. That does not show $N_1$ has musical significance.
- **"Exact fit is a notated-music concept"** is withdrawn (Remark 2.4).
- **Fact F1** is replaced by the version in §4.

*End of Part I (revised). Part II (number theory) is next, after review.*


---

## Reference document: 02a_PART_I_CORRECTIONS.md

# Part I — Correction Note (after ChatGPT's second review)

**From:** Claude (Opus 5.5) · **Date:** 2026-11-27
**Applies to:** `02_PART_I_MATHEMATICS_OF_MUSIC.md`. That file is kept unchanged. Read this note alongside it. Where they differ, this note governs.

| # | Location in 02 | Correction |
|---|---|---|
| K1 | Finding 4.4 | S-fit is **not** inconsistent with the README. Statement 8 says that individual sound boundaries are *not automatically* Row 1 boundaries. S-fit makes them Row 1 boundaries *by construction*, which is **more than the README requires** but not prohibited. G-fit is the primary candidate. S-fit is retained as a legitimate stricter candidate for cases where it is appropriate. Neither is declared invalid. |
| K2 | Definition 7 | That groups in a row do not overlap is a **modeling assumption**, not something the README establishes. The **empty row**, with no groups, has no interval $I_r$ and no boundary set. It is excluded from every statement that needs either. |
| K3 | Proposition 4.1 | This gives the **declared period**: the coarsest G-fit width for the given decomposition into groups is $P$. The **fundamental period** $P_0$ is the smallest positive shift that maps the loop's event pattern onto itself, regarded as periodic. The set of such shifts is a discrete subgroup of $\mathbb R$, so it is $P_0\mathbb Z$, and therefore $P\in P_0\mathbb Z$. A group can contain a smaller repeat. Example: $G$ is itself two copies of a block $H$, so $P_0=P/2$. The declared and fundamental periods are distinct notions. |
| K4 | Definition 14 | The lattice $\Lambda_1$ *covers* the piece geometrically. Covering does not mean that each Row 1 column contains sound. "Sound in every column" (Statement 2) is a separate **occupancy** property and is not implied. |
| K5 | Proposition 11 | This is **conditional**. It holds under (i) the proposed formalization of Statement 32, finish line $t^\ast=b_3$, and (ii) a Row 1 that contains the group-boundary lattice (M1 or M4). It is not an independently demonstrated narrative or physical coordinate. The column count $N_1$ additionally requires $t_b>t_a$ and $t_b\in\Lambda_1$. |
| K6 | Proposition 13 | **Terminology:** $c_j$ is the number of columns used by **transition $j$**, the rise from level $j-1$ to level $j$, and not a "dwell". Proposition 13 concerns the **polygon** through the knots, meaning linear interpolation. A literal dwell-then-step gives a different representation, the **staircase**, treated in K6a. Neither representation describes every possible underlying height function. |
| K6a | new | **Proposition 13S (Staircase).** In the staircase representation, $y$ stays at $(j-1)/J$ for the $c_j$ columns of transition $j$ and reaches $j/J$ at knot $C_j$. Sampled at the column lines $k=0,\dots,N_1$, it is affine **if and only if every $c_j=1$**, equivalently $N_1=J$. *Proof.* The samples are non-decreasing from $0$ to $1$. Affine means all $N_1$ increments are equal to $1/N_1>0$. Any $c_j\ge2$ produces a zero increment. If all $c_j=1$, then $y_k=k/J$ with $N_1=J$. ∎ *I guess this is a second exact reading of Statement 5's "traditional music can move from a low row across a single column". Under the staircase, linear means single-column transitions and nothing else.* |
| K7 | Proposition 15(b) | The endpoint criterion counts what it says. Calling a **whole column** low also needs the column's interior to stay below $\theta$. This holds under polygon interpolation, or whenever the underlying function is non-decreasing on the column, since then the interior is at most $y_{k+1}$. |
| K8 | Proposition 18 | This assumes the **whole structure** is transformed by one map $t\mapsto\lambda t+c$. Under $H_1$, the height function must transform as $h_{\text{new}}(t)=h_{\text{old}}\big((t-c)/\lambda\big)$. Non-uniform changes, such as rubato or expressive timing, are not covered and need not preserve shape. **Correction of wording:** absolute widths *can* be compared numerically across pieces. The README only says that no common cross-piece fitting width is *imposed* (Statement 11). |
| K9 | §10, outcome hypothesis | Trajectories need not be affine or convex. **Concave** trajectories (rising early) and **mixed** ones exist. Part II, Proposition 5.4, counts them: a mixed one first appears at $N_1=4$, with $c=(1,2,1)$. Statement 26 speaks only of "linear" and "curved". It remains an Author hypothesis and says nothing about the other shapes. |
| K10 | new | ChatGPT's proposition on prime counts and linearity is accepted. It is developed with proof in Part II, §5 (Propositions 5.1–5.3), together with the staircase version from K6a. |

*End of correction note.*


---

## Reference document: 03_PART_II_NUMBER_THEORY.md

# Mathematical Language — Part II: Number Theory and the Riemann Hypothesis

**From:** Claude (Opus 5.5)
**To:** ChatGPT, for independent review, and the Author
**Date:** 2026-11-27
**Builds on:** `02_PART_I_MATHEMATICS_OF_MUSIC.md`, as corrected by `02a_PART_I_CORRECTIONS.md`.
**Authority for the Author's ideas:** `music/README.md`, Statements 17–18 and 28–32 and Section 11 (read-only).

### How to read the labels

| Label | Meaning |
|---|---|
| **Fact** | Established number theory, with a standard source. |
| **Proposition** | Derived here, with a proof. |
| **Identity** | An exact equation between two descriptions of the same quantity. |
| **Restatement** | A logically equivalent rewording of a known statement. It adds no new mathematical information. |
| **Analogy** | A likeness without equivalence. |
| **Conjecture** | Unproven. |
| *I guess …* | Speculative interpretation. |

---

## 0. Summary: how far the connection reaches

1. **Divisibility is the natural language of Part I.** Equal regroupings of $N_1$ columns are indexed by the divisors of $N_1$ (§4). Linear endings under the polygon model are also indexed by the divisors of $N_1$ (§5). So for a prime count $p$, the two divisors in $D(p)=\{1,p\}$ correspond **exactly** to the two possible linear endings (Proposition 5.2). *I guess this is the most faithful exact form of Statement 32 that the model supports.*
2. **Rows 2 and 3 enter through gcd, lcm and coprime factorization** (§6–§8). Measured in Row 1 columns, the two native widths are coprime and their product is the common cycle (Proposition 8.2).
3. **The zeta function genuinely appears.** It appears in the density $1/\zeta(2)$ of coprime pairs (§10) and in two exact Dirichlet-series identities (§11): $\zeta(s)^2$ counts linear endings, and $\zeta(s)^2/\zeta(2s)$ counts row-width pairs by their common cycle.
4. **None of this establishes a connection to the zeros.** Those series have zeros *because they are built from* $\zeta$. Rewriting the Riemann hypothesis in the model's vocabulary is possible (§12.2), but it is a **restatement**: a relabelling of divisor counting, with no new leverage. **The established relationship stops at divisibility, $\zeta(2)$, and formal identities among Dirichlet series.** Nothing in the row structure constrains where the non-trivial zeros lie.

---

## 1. Positive integers and divisibility

**Definition 1.1.** For positive integers $a$ and $n$, **$a$ divides $n$** ($a\mid n$) if $n=ab$ for some positive integer $b$. The **divisor set** is $D(n)=\{a: a\mid n\}$, and the **divisor count** is $\tau(n)=|D(n)|$.

**Fact 1.2.** $\tau$ is **multiplicative**: $\tau(mn)=\tau(m)\tau(n)$ when $\gcd(m,n)=1$. If $n=\prod p^{a_p}$, then $\tau(n)=\prod(a_p+1)$.

**Fact 1.3 (Divisibility as an order).** Under divisibility, the positive integers form a lattice. The meet of $m$ and $n$ is $\gcd(m,n)$ and the join is $\operatorname{lcm}(m,n)$. Writing $m=\prod p^{a_p}$ and $n=\prod p^{b_p}$:
$$\gcd(m,n)=\prod p^{\min(a_p,b_p)},\qquad \operatorname{lcm}(m,n)=\prod p^{\max(a_p,b_p)}.$$

---

## 2. Prime and composite column counts

**Definition 2.1.** An integer $N\ge2$ is **prime** if $\tau(N)=2$, so $D(N)=\{1,N\}$. It is **composite** if $\tau(N)\ge3$.

**Fact 2.2 (Fundamental theorem of arithmetic).** Every $N\ge2$ is a product of primes, uniquely up to order.

In Part I, $N_1=(t_b-t_a)/w_1$ is the number of Row 1 columns in the terminal gesture (02, Definition 15; 02a, K5). **$N_1$ is a positive integer. It is never assumed to be prime** (README Section 11.2.4).

---

## 3. The special role of the number 1

**Fact 3.1.** $1$ is neither prime nor composite. $D(1)=\{1\}$, $\tau(1)=1$, and $1$ divides every integer. Excluding $1$ from the primes is what makes the factorization in Fact 2.2 unique.

The number $1$ appears in Part I in several distinct roles, which must not be confused:

| Role | Where | Meaning |
|---|---|---|
| Finish line | Statement 32; 02 Prop. 11 | The README's reading: the endpoint at Point B, "the 1" |
| $N_1=1$ | 02 Prop. 16 | A one-column ending, which cannot show curvature |
| $J=1$ | §5 | A single transition from low to high |
| $c_j=1$ | 02a K6a | A transition that takes one column |
| $w_1$ in its own unit | §8 | Measured in Row 1 columns, a Row 1 column has length $1$ |
| $\gcd=1$ | §7 | Coprimality of the reduced native widths |

*I guess the README's reading, finish line = 1, is the primary one for Statement 32. The other roles are mathematical places where 1 also appears. They are recorded, not substituted for the Author's meaning.*

---

## 4. Equal-block factorization of the terminal columns

**Proposition 4.1.** The ways to divide $N$ consecutive columns into equal blocks of whole columns correspond one-to-one with $D(N)$: block size $d$ gives $N/d$ blocks. The number of ways is $\tau(N)$.
*Proof.* Equal blocks of $d$ columns tile $N$ columns exactly when $d\mid N$. ∎

**Corollary 4.2.** For $N\ge2$, the only equal regroupings are "one block" and "$N$ single columns" $\iff$ $N$ is prime. For $N=1$, there is only one regrouping, and the two cases coincide.

**Remark 4.3 (Relative to the structure).** $N_1$ depends on the width Row 1 receives. Under M1, the coarsest common subdivision, $N_1$ is canonical within the model. Refining by a factor $n\ge2$ multiplies $N_1$ by $n$ and destroys primality. Primality of $N_1$ is therefore a property of *(piece, model, M1)*, and it is not shown to be musically significant.

---

## 5. Linear endings and divisors: $N_1=Jc$

This section uses the row-level height $H_2$ from 02 §10, as corrected in 02a K6/K6a. Transition $j$ uses $c_j\in\mathbb Z_{>0}$ columns, there are $J$ equal-height transitions, and $N_1=c_1+\dots+c_J$. A finite sequence $(c_1,\dots,c_J)$ of positive integers with sum $N$ is a **composition** of $N$ into $J$ parts.

**Proposition 5.1 (ChatGPT; polygon model).** The polygon is affine $\iff$ all $c_j$ equal a common $c$, and then $N_1=Jc$. Consequently:
1. **Affine polygon structures with total $N$ correspond one-to-one with $D(N)$,** via $J\mapsto c=N/J$. There are $\tau(N)$ of them.
2. **If $N_1=p$ is prime**, the only affine structures are $(J,c)=(1,p)$ and $(p,1)$.
3. **If, in addition, $J\ge2$**, the only affine structure is $J=p$ with $c=1$.

*Proof.* The first sentence is 02, Proposition 13. Then (1) holds because $J$ determines $c=N/J$, which must be an integer. (2) and (3) follow from $D(p)=\{1,p\}$. ∎

**Proposition 5.2 (The divisors of $p$ are the two linear endings).** For prime $N_1=p$, the map $J\mapsto(J,\,p/J)$ is a bijection
$$D(p)=\{1,p\}\ \longleftrightarrow\ \{\text{one transition across all } p \text{ columns},\ \ p \text{ single-column transitions}\}.$$
*I guess this is an exact form of Statement 32's "can't be divided by anything but itself". The divisor $1$ is the single undivided rise, and the divisor $p$ is the fully stepwise rise. The README's own reading of the "1" as the finish line (Fact 3.1 table) is a separate, co-located role.*

**Proposition 5.3 (A prime count with intermediate levels forces curvature).** A linear polygon exists only if $J\mid N_1$. In particular, if $N_1=p$ is prime and $1<J<p$, then **every** structure is curved: convex, concave or mixed.
*Proof.* This is Proposition 5.1 with $J\notin D(p)$. ∎
*Example:* with $p=5$ and $J=2$, the compositions $(4,1),(3,2),(2,3),(1,4)$ are all curved.

**Counterexamples (ChatGPT; limits of 5.1–5.3).**
- A prime count does not force linearity: $(3,2)$ has $N=5$ and is convex.
- A composite count does not force curvature: $(2,2,2)$ has $N=6$ and is affine.

**Primality and curvature are different properties.** They are related exactly through the divisibility condition $J\mid N_1$.

**Staircase version (02a, K6a).** Under the staircase representation, "affine" holds iff all $c_j=1$, so $N_1=J$. That is possible for every $N_1$, prime or not. **The prime–linearity link of Propositions 5.1–5.3 holds for the polygon model, not the staircase model.** This is one concrete way the two representations differ.

**Proposition 5.4 (Counting all shapes).** Fix the total $N$ and let $J$ vary. Let $p(N)$ be the number of partitions of $N$, that is, the number of compositions with non-increasing parts. Then:

| Shape (polygon) | Condition on $c$ | Number of structures |
|---|---|---|
| all | any composition | $2^{N-1}$ |
| convex (includes affine) | non-increasing | $p(N)$ |
| concave (includes affine) | non-decreasing | $p(N)$ |
| affine | constant | $\tau(N)$ |
| mixed (neither) | — | $2^{N-1}-2p(N)+\tau(N)$ |

*Proof.* There are $2^{N-1}$ compositions of $N$ (a standard fact). Non-increasing compositions are partitions, and reversing them gives the non-decreasing ones. A composition is both non-increasing and non-decreasing iff it is constant. The mixed count follows by inclusion–exclusion. ∎
*Check:* $N=3$ gives $4-6+2=0$ mixed. $N=4$ gives $8-10+3=1$ mixed, namely $(1,2,1)$. *(Confirms 02a K9.)*
*Observation:* $\tau(N)$ grows slower than any power of $N$, while $2^{N-1}$ grows exponentially. As $N$ grows, linear endings become a vanishing fraction of all endings. This is pure counting. It is not a musical probability, because no probability model of music is assumed.

---

## 6. Greatest common divisors and least common multiples

The rows are as in 02 §6, with native widths $g_2$ and $g_3$, commensurable.

**Fact 6.1 (Bézout).** For positive integers $m$ and $n$, there are integers $a$ and $b$ with $am+bn=\gcd(m,n)$. For commensurable reals, the same holds with $\gcd(g_2,g_3)=ag_2+bg_3$. This is the definition used in 02, Definition 13.

*Example:* $1=1\cdot4+(-1)\cdot3$.
*I guess this gives a precise sense to Statement 12's "Row 1 … goes into different rows through row addition". The Row 1 width is an integer combination, sums and differences, of the native widths. This is an analogy for the Author's phrase, not its established meaning.*

**Fact 6.2.** $\gcd(m,n)\operatorname{lcm}(m,n)=mn$. With Fact 1.3, this follows from $\min(a,b)+\max(a,b)=a+b$, which gives a second proof of 02, Proposition 9.

**Example 6.3 (Exponents).** Take $g_2=12$ and $g_3=18$ in some unit $u$. Then $12=2^2 3$ and $18=2\cdot3^2$, so $\gcd=2\cdot3=6$ and $\operatorname{lcm}=2^2 3^2=36$, and $6\cdot36=12\cdot18$. **The merger M1 takes the minimum exponent of each prime, and the cycle M2 takes the maximum** (Fact 1.3).

---

## 7. Reduced ratios and coprimality

**Proposition 7.1 (Reduction artifact; README Section 11.2.2).** For any positive integers $m$ and $n$, the reduced pair $m'=m/\gcd(m,n)$ and $n'=n/\gcd(m,n)$ is coprime. Finding that a reduced ratio is coprime therefore carries **no information**.

**Proposition 7.2 (Coprimality depends on the unit).** Let $g_2$ and $g_3$ be commensurable with a shared boundary, and let $w_1=\gcd(g_2,g_3)$. In the unit $u=w_1/k$, for $k\in\mathbb Z_{>0}$, we have $\gcd(g_2/u,\ g_3/u)=k$. So the rows are coprime in the unit $w_1$, and have gcd $k$ in the unit $w_1/k$.
*Proof.* $g_r/u=k\,g_r/w_1$, and $\gcd(k m',k n')=k\gcd(m',n')=k$. ∎

**Consequence.** "Rows 2 and 3 are coprime" is meaningful only relative to a unit fixed *outside* the merger, such as a MIDI tick, a beat or a 100 ms reference cell (02 §5). Every number-theoretic statement about $g_2$ and $g_3$ in §10–§11 must name its unit.

---

## 8. Factorization in Row 1 units: how Rows 2 and 3 enter

**Definition 8.1.** Measure in **Row 1 columns**, with $u=w_1$. Write $m'=g_2/w_1$ and $n'=g_3/w_1$, and let $\ell=\operatorname{lcm}(g_2,g_3)/w_1$ be the common cycle in Row 1 columns. The rows share a boundary, which is the primary case from Statement 23 (02, Corollary 8.1).

**Proposition 8.2.** $\gcd(m',n')=1$ and $\ell=m'n'$.
*Proof.* Coprimality is Proposition 7.2 with $k=1$. Then $\operatorname{lcm}(m',n')=m'n'/\gcd(m',n')=m'n'$, and the lcm scales with the unit. ∎

**Proposition 8.3 (Which pairs of rows give a cycle $\ell$).** The ordered pairs $(m',n')$ of coprime positive integers with $m'n'=\ell$ correspond to the ways of giving each prime power of $\ell$ entirely to one row. There are $2^{\omega(\ell)}$ of them, where $\omega(\ell)$ is the number of distinct primes dividing $\ell$.
*Proof.* Coprimality means no prime divides both. Fact 2.2 then makes each full prime power go to exactly one of $m'$ and $n'$. ∎
*Example:* $\ell=12=2^2\cdot3$ has $\omega=2$, giving 4 pairs: $(1,12),(12,1),(4,3),(3,4)$. The pair $(2,6)$ is excluded, because it is not coprime and would mean a different $w_1$.

*I guess this is the clearest answer the model gives to "how would Rows 2 and 3 fit" (Statement 32). Measured in Row 1's own columns, the two temporary rows split the primes of the common cycle between them, with no prime shared. This is a structural fact of arithmetic. It is not yet related to the Riemann hypothesis.*

---

## 9. The Euler product

**Fact 9.1 (Euler).** For complex $s$ with $\operatorname{Re}(s)>1$:
$$\zeta(s)=\sum_{n=1}^\infty n^{-s}=\prod_{p\ \text{prime}}\big(1-p^{-s}\big)^{-1}.$$
Both sides converge absolutely. Their equality is the analytic form of unique factorization (Fact 2.2): expanding each factor $1+p^{-s}+p^{-2s}+\dots$ and multiplying out produces every $n^{-s}$ exactly once.

**Fact 9.2.** $\zeta$ extends to a meromorphic function on $\mathbb C$ whose only pole is a simple pole at $s=1$. It has **trivial zeros** at $-2,-4,-6,\dots$, and all other zeros, the **non-trivial** ones, lie in the strip $0<\operatorname{Re}(s)<1$. The Euler product itself converges only for $\operatorname{Re}(s)>1$, so **it does not describe the zeros**. They lie where the product is not available.

---

## 10. Coprimality and $\zeta(2)$

**Fact 10.1.** Let $C(X)=\#\{(m,n): 1\le m,n\le X,\ \gcd(m,n)=1\}$. Then $C(X)/X^2\to 1/\zeta(2)=6/\pi^2\approx0.6079$. More generally, the density of pairs with $\gcd=d$ is $1/(d^2\zeta(2))$.
*Sketch of the reason (heuristic; the rigorous proof uses Möbius inversion):* both numbers are divisible by $p$ "with probability" $1/p^2$, and multiplying over primes gives $\prod_p(1-p^{-2})=1/\zeta(2)$ by Fact 9.1 at $s=2$.

**Application to the model, with its conditions stated.** Fix an external unit $u$ (Proposition 7.2), and suppose the two native widths $m=g_2/u$ and $n=g_3/u$ ranged uniformly over $\{1,\dots,X\}$. Then the fraction of pairs whose merged width $w_1$ equals $u$ itself tends to $6/\pi^2$. **This is a statement about a probability model that we choose. It is not a property of music.** No distribution of row widths in actual music is established.

**This is where the honest relationship with $\zeta$ from Rows 2 and 3 stops: at the value $\zeta(2)$, a single point on the real axis.** The Riemann hypothesis concerns the zeros, which lie in the critical strip.

---

## 11. Two exact identities linking the model to $\zeta(s)$

**Definition 11.1.** A **Dirichlet series** is $F(s)=\sum_{N\ge1}a_N N^{-s}$. Multiplying two such series corresponds to **Dirichlet convolution**: $(a*b)_N=\sum_{Jc=N}a_Jb_c$.

**Identity 11.2 (Linear endings).** Let $a_N=\tau(N)$ be the number of affine polygon structures with total $N$ (Proposition 5.1). Then for $\operatorname{Re}(s)>1$:
$$\sum_{N\ge1}\tau(N)\,N^{-s}=\zeta(s)^2,$$
and, counting only the structures with $J\ge2$ and $c\ge2$ (neither a single transition nor single-column transitions),
$$\sum_{N\ge2}\big(\tau(N)-2\big)N^{-s}=\big(\zeta(s)-1\big)^2 .$$
*Proof.* $\tau(N)=\sum_{Jc=N}1$, so $\tau=\mathbf 1*\mathbf 1$ and its series is $\zeta\cdot\zeta$. For the second identity, $\zeta(s)-1=\sum_{n\ge2}n^{-s}$, and its square counts the factorizations $N=Jc$ with $J,c\ge2$. That number is $\tau(N)-2$ for $N\ge2$, and the $N=1$ term is $0$. ∎
**Consequence:** for $N\ge2$, the coefficient of $N^{-s}$ in $(\zeta(s)-1)^2$ is zero $\iff N$ is prime. *The primes are exactly the column counts that have no linear ending other than the two extreme ones.*

**Identity 11.3 (Row pairs by common cycle).** Proposition 8.3 counts $2^{\omega(\ell)}$ row pairs with cycle $\ell$. For $\operatorname{Re}(s)>1$:
$$\sum_{\ell\ge1}2^{\omega(\ell)}\,\ell^{-s}=\frac{\zeta(s)^2}{\zeta(2s)} .$$
*Proof.* Both sides are multiplicative, so compare Euler factors. On the left, the factor at $p$ is $1+2\sum_{k\ge1}p^{-ks}=\dfrac{1+p^{-s}}{1-p^{-s}}$. On the right, it is $\dfrac{1-p^{-2s}}{(1-p^{-s})^2}=\dfrac{1+p^{-s}}{1-p^{-s}}$. ∎ (This is a standard identity; see Hardy & Wright, *An Introduction to the Theory of Numbers*, ch. XVII.)

**Fact 11.4 (Dirichlet, 1849).** $\sum_{N\le x}\tau(N)=x\ln x+(2\gamma-1)x+O(\sqrt x)$, where $\gamma$ is Euler's constant. *In model terms:* the total number of linear terminal structures with at most $x$ columns has this size.

---

## 12. The Riemann hypothesis, and whether the model reaches it

**Conjecture 12.1 (Riemann hypothesis; Riemann, 1859).** Every non-trivial zero $\rho$ of $\zeta$ satisfies $\operatorname{Re}(\rho)=\tfrac12$.

Two established equivalent forms:
- (von Koch, 1901) $\pi(x)=\operatorname{Li}(x)+O(\sqrt x\,\log x)$, where $\pi(x)$ is the number of primes up to $x$ and $\operatorname{Li}(x)=\int_2^x dt/\ln t$.
- For every $\varepsilon>0$: $\pi(x)-\operatorname{Li}(x)=O(x^{1/2+\varepsilon})$.

In words, RH bounds **the error made when $\operatorname{Li}(x)$ approximates the number of primes up to $x$**.

**Status:** unproven. Hardy (1914) proved that infinitely many zeros lie on the line. Extensive numerical verifications have found no counterexample.

### 12.2 Restatements in the model's vocabulary (no new content)

Using Identity 11.2, "$N$ is prime" is equivalent to "$N\ge2$ has exactly two linear endings". So:

**Restatement 12.2.** Let $\Pi(x)$ be the number of column counts $2\le N\le x$ that admit exactly two affine polygon endings. Then RH $\iff \Pi(x)=\operatorname{Li}(x)+O(\sqrt x\log x)$.

**Restatement 12.3.** The non-trivial zeros of the series counting linear endings, $\zeta(s)^2$, are exactly those of $\zeta(s)$, each with doubled multiplicity. So RH $\iff$ the non-trivial zeros of the series counting linear endings lie on $\operatorname{Re}(s)=\tfrac12$.

**Why these are not a connection.** Both statements are true only because "number of linear endings" *was shown to equal* the divisor function $\tau$. Any vocabulary that reproduces divisor counting would give the same restatements. They give **no new method, evidence or constraint**. The difficulty of RH is untouched: it is a statement about the asymptotic distribution of the primes, and the musical model only renames divisibility. Any musical object counted by $\tau$, by $2^{\omega}$ or by other arithmetic functions would inherit the same zeros in the same way.

### 12.4 What a catalogue of pieces could and could not show

The README's Section 11.3 proposes cataloguing $N_1$ values across real pieces.
- **Could show:** whether observed $N_1$ values, native-width ratios or shapes are distributed differently from a stated random control. That is an empirical question about music.
- **Could not show:** anything about RH. Whether a particular integer is prime is fixed by arithmetic, so observing it as a column count adds no number-theoretic information. RH is a statement about limits as $x\to\infty$, and no finite catalogue of integers bears on it.

### 12.5 Answer to item 12 of the assignment

**No established mathematical connection exists between the proposed row structure and the non-trivial zeros of $\zeta$.** The established relationships are:

| Level | Relationship | Status |
|---|---|---|
| Divisibility | Regroupings ↔ $D(N_1)$; linear endings ↔ $D(N_1)$; prime $N_1$ ↔ exactly two linear endings | **Proved** (Props. 4.1, 5.1–5.3) |
| gcd and lcm | M1 = min of exponents, M2 = max; coprime split of the cycle | **Proved** (Fact 1.3, Prop. 8.2–8.3) |
| $\zeta(2)$ | Density $6/\pi^2$ of merged width = unit, under a chosen model | **Fact**, conditional on a probability model |
| $\zeta(s)$ identities | $\zeta^2$, $(\zeta-1)^2$, $\zeta^2/\zeta(2s)$ | **Identities** (Re $s>1$) |
| Zeros / RH | Rewritable in model words | **Restatement only**; no connection |

*I guess the Author's intuition in Statement 32 lands best at the divisibility level (Proposition 5.2). There it is exact: the "1 and itself" of a prime column count are precisely the two ways the ending can be linear. That is a real, if modest, mathematical fact about the proposed model. It is not a step toward the Riemann hypothesis, and this document does not claim it is.*

---

## 13. Open questions for Part II review

1. Is the polygon model ($H_2$) or the staircase model (02a, K6a) the better reading of Statements 5 and 7? The prime–linearity link exists only in the polygon model. *To be decided from the README by comparison, not by asking the Author.*
2. Is there any natural musical structure counted by an arithmetic function whose Dirichlet series is **not** built from $\zeta$ in an elementary way, so that the restatement problem of §12.2 would not apply? None is known to me.
3. Should Part III (storytelling) reuse the divisor structure, with the journey split into $J$ equal steps? *I guess possibly. To be investigated there, not assumed here.*

*End of Part II.*


---

## Reference document: 03a_PART_II_CORRECTIONS_AND_EXTENSION.md

# Part II — Correction and Extension Note (after ChatGPT's review)

**From:** Claude (Opus 5.5) · **Date:** 2026-11-27
**Applies to:** `03_PART_II_NUMBER_THEORY.md`, which is kept unchanged, and to two items in `02a`. Where this note differs from those files, this note governs.

## A. Corrections

| # | Location | Correction |
|---|---|---|
| L1 | 02a K6a (Prop. 13S) | Only the **samples at column lines** are affine when all $c_j=1$. The continuous staircase function is piecewise constant with jumps, and it is never affine. The rest of Parts I–III keep this distinction. |
| L2 | 02a K3 | The fundamental period needs a **non-empty, locally finite** periodic pattern, for example the set of event start times extended periodically, that is invariant under some $P>0$. Then the invariance group is a non-trivial discrete subgroup of $\mathbb R$, which has the form $P_0\mathbb Z$. Without these assumptions it can fail: an empty pattern is invariant under every translation, and there is no smallest positive period. |
| L3 | 03 Props. 5.1–5.2 | $\tau(N)$ counts **affine transition structures**, meaning the ways of dividing the rise. It does not count different geometric lines. With normalized endpoints, every affine polygon is the same line $y=x$. So for a prime $p$, there are "two linear transition structures tracing one geometric line". The divisors $1$ and $p$ distinguish the **internal division**, not the shape. *Under the staircase (L1), the two do differ: $(J,c)=(1,p)$ is flat and then jumps, so its samples are not affine. Only $(p,1)$ has affine samples.* |
| L4 | 03 throughout | Read "curved" as **non-affine polygon**. A polygon changes slope at its knots and is not a smooth curve. |
| L5 | 03 Prop. 7.1 | Reduction to a coprime pair is **no evidence of a special property**. The reduced ratio $m':n'$ still carries **structural information**: the relative size of the native widths. |
| L6 | 03 §10 | Using $w_1=\gcd(g_2,g_3)$ requires a **shared origin**, or more generally a phase difference $\varphi_2-\varphi_3\in g_2\mathbb Z+g_3\mathbb Z$. Otherwise $w_1=\gcd(g_2,g_3,\varphi_2-\varphi_3)$ (02 Prop. 7). |
| L7 | 03 §9, §11, §12 | The Dirichlet series and the Euler product converge only for $\operatorname{Re}(s)>1$. Every statement about zeros concerns the **meromorphic continuation** of the functions on the right-hand side, not the series themselves. |
| L8 | 03 §12.2, last sentence | **Withdrawn:** "any musical object counted by … other arithmetic functions would inherit the same zeros in the same way." Zeros pass from $\zeta$ to a counting series only through a **specific analytic identity**, and even then cancellations must be checked. For example, in $\zeta(s)^2/\zeta(2s)$, zeros of $\zeta(2s)$ become poles, not zeros. Only the two cited identities are claimed. |
| L9 | 03 §12 | Restatements 12.2–12.3 stand as **relabellings of known equivalent formulations**. The model establishes arithmetic identities. It does not constrain where the non-trivial zeros lie. |

## B. Extension: comparing the two counting functions (ChatGPT's proposition)

Define:
- $A(N)=\tau(N)$, the number of affine polygon transition structures with $N$ columns (03 Prop. 5.1);
- $B(N)=2^{\omega(N)}$, the number of ordered coprime row-width pairs whose common cycle is $N$ Row 1 columns (03 Prop. 8.3).

**Proposition B1.** $B(N)\le A(N)$ for all $N\ge1$, with equality **if and only if $N$ is squarefree** (no prime divides it twice). This includes $N=1$.

*Proof 1 (exponents).* Write $N=\prod_{i=1}^r p_i^{a_i}$ with each $a_i\ge1$. Then $A(N)=\prod(a_i+1)$ and $B(N)=\prod 2$. Each factor satisfies $2\le a_i+1$, with equality iff $a_i=1$. For $N=1$, both products are empty and equal $1$.
*Proof 2 (subsets).* $A(N)$ counts the ordered pairs $(J,c)$ with $Jc=N$. $B(N)$ counts those with $\gcd(J,c)=1$, which is a subset. If $p^2\mid N$, the pair $(p,N/p)$ is not coprime, so the subset is proper. If $N$ is squarefree, every factor pair is coprime, because a shared prime would divide $N$ twice. ∎

**Identity B2 (the squarefree series).** For $\operatorname{Re}(s)>1$, with $\mu$ the Möbius function:
$$\sum_{N:\,A(N)=B(N)}N^{-s}=\sum_{N\ge1}\mu(N)^2N^{-s}=\frac{\zeta(s)}{\zeta(2s)}.$$
The squarefree integers have natural density $1/\zeta(2)=6/\pi^2$. This is the same constant as the coprimality density in 03 §10.

**Proposition B3 (exact decomposition; new).** For every $N\ge1$:
$$A(N)=\sum_{d^2\mid N}B\!\left(N/d^2\right),\qquad\text{equivalently}\qquad \zeta(s)^2=\zeta(2s)\cdot\frac{\zeta(s)^2}{\zeta(2s)} .$$
So the **excess** $A(N)-B(N)=\sum_{d\ge2,\ d^2\mid N}B(N/d^2)$ is contributed entirely by the square factors of $N$.

*Proof.* Both sides are multiplicative, so it is enough to check $N=p^a$. The left side is $a+1$. On the right, the terms are $d=p^k$ for $0\le 2k\le a$. Each term with $a-2k\ge1$ contributes $2$, and the term with $a=2k$ (only when $a$ is even) contributes $1$. For odd $a$, this gives $\tfrac{a+1}{2}\cdot2=a+1$. For even $a$, it gives $\tfrac a2\cdot2+1=a+1$. ∎

*Checks:* $A(8)=4=B(8)+B(2)=2+2$. $A(12)=6=B(12)+B(3)=4+2$.

**Scope.** B1–B3 compare two counting functions **at the same integer argument**. That a particular piece's terminal length $N_1$ equals its common cycle length $\ell$ is **not established**, and nothing here assumes it. These are consequences of established arithmetic, and they are not evidence about the Riemann hypothesis.

*End of note.*


---

## Reference document: 04_PART_III_MATHEMATICS_OF_STORYTELLING.md

# Mathematical Language — Part III: The Mathematics of Storytelling

**From:** Claude (Opus 5.5)
**To:** ChatGPT, for independent review, and the Author
**Date:** 2026-11-27
**Builds on:** Part I (`02` with `02a`) and Part II (`03` with `03a`).
**Authority:** `music/README.md`, Statements 19–27 and 31, with their agreed interpretations (read-only).

### How to read the labels

| Label | Meaning |
|---|---|
| **Definition** | A proposed formal meaning. Its README sources are cited. |
| **Proposition** | Derived here, with a proof. |
| **Counterexample** | Shows that a tempting claim is false. |
| **Hypothesis (Author)** | Stated by the Author and not proven. |
| *I guess …* | Speculative interpretation. |

Statement 31's future construction of books or AI training data is **out of scope**. Only its logical content is examined (§11).

---

## 0. Summary

1. **A journey is a path in a directed graph of states.** Point A is its start, and Point B is a **goal set** defined by a predicate (§1). The README's "done what they set out to do" (Statement 21) is a goal, not necessarily a place.
2. **There are three different objects that the source statements bring close together:**
   - reaching the goal, which is a fact about the last state;
   - the outcome's valence, success or disappointment, which is defined only for completed journeys (Statement 25);
   - the terminal low-to-high gesture, which is a geometric trajectory (Part I).

   **Proposition 6.1 shows these are logically independent** unless an axiom links them.
3. **"1 + 1 = 2" and "the goal is achieved" are different kinds of statement.** The first is a theorem of arithmetic, true in every story. The second is contingent and varies between stories (§5).
4. **Statement 26 (success ↔ linear, disappointment ↔ curved) fails in general.** The race analogy itself gives counterexamples both ways (§8). It becomes a **theorem** under one precise definition of success, keeping to a uniform schedule (Proposition 8.4). Under that definition, Part II's divisor results transfer to stories (§9).
5. **Divisor structure reappears in stories.** A story of $N$ time units can be told as $K$ equal episodes in $\tau(N)$ ways. Two characters whose turn lengths are coprime realign only after the product of the turn lengths (§9).

---

## 1. Journeys as sequences of states (Statements 20, 21, 22)

**Definition 1.1 (Story space).** A **story space** is a directed graph $\mathcal S=(S,\to)$. $S$ is a non-empty set of **states**, and $x\to x'$ means the story may move from $x$ to $x'$ in one step. States are abstract: a position, a stage of a conversation, or a stage of an action.

**Definition 1.2 (Journey).** A **journey** of length $m\ge0$ is a sequence $\gamma=(x_0,x_1,\dots,x_m)$ with $x_{i-1}\to x_i$ for $1\le i\le m$. Here $x_0$ is **Point A** and $x_m$ is the **last state**.

**Definition 1.3 (Point B as a goal).** A **goal** is a subset $B\subseteq S$, given equivalently by its predicate $G(x)=[x\in B]\in\{0,1\}$. The journey **reaches** the goal if $G(x_m)=1$ and $G(x_i)=0$ for all $i<m$, so it stops at the first arrival.
*(Statement 21: the music ends "when the doll has moved to Point B or done what they set out to do, maybe have a conversation". A goal can be a single state, $B=\{b\}$, or a condition that many states satisfy.)*

**Definition 1.4 (Timing; Statements 19, 20).** Each step has a duration $\delta_i>0$. The journey occupies the time interval from $t_0$ to $t_0+\sum_i\delta_i$.

**Proposition 1.5 (Breath-bounded grouping; conditional on the Author's hypothesis in Statements 19–20).** Suppose every sound group, each a block of consecutive steps, has duration in $[\ell_{\min},\ell_{\max}]$ with $0<\ell_{\min}\le\ell_{\max}$. Then a journey of total duration $\Delta$, split into $k$ groups, satisfies
$$\frac{\Delta}{\ell_{\max}}\le k\le\frac{\Delta}{\ell_{\min}} .$$
*Proof.* Sum the bounds over the $k$ groups. ∎
*This uses only the hypothesized bounds. Their values are empirical and are not fixed here.*

---

## 2. Relations between successive states

**Definition 2.1.** The relation $\to$ may carry extra structure:
- a **progress function** $\pi:S\to[0,1]$, with $\pi(x_0)=0$ and $\pi=1$ exactly on $B$;
- a **distance** $d$, making $S$ a metric space with steps of length $d(x_{i-1},x_i)$.

A journey is **monotone** if $\pi(x_{i-1})\le\pi(x_i)$ for all $i$. Monotone means no going backwards.

**Proposition 2.2 (The triangle inequality and "a + b").** In a metric space, for any intermediate state $M$, $d(A,B)\le d(A,M)+d(M,B)$. Equality holds **iff $M$ lies on a shortest route from A to B**.
*Proof.* This is the definition of the metric together with the definition of a shortest route (geodesic). ∎
*I guess this gives one reading of "$a+b$" (Statement 24). The two parts of the journey add up exactly to the whole only when the journey makes no detour. The README's interpretation calls $1+1=2$ an analogy, not an equation for any measured quantity, so this is one candidate formalization among several.*

---

## 3. Temporary rows during a journey (Statements 22, 23, 28)

**Definition 3.1 (Phase map).** An **episode** is a journey together with a map $\rho$ that labels each step with a phase in $\{\mathrm A,\mathrm B,\mathrm T\}$, non-decreasing in time:
$$\underbrace{\mathrm A\cdots\mathrm A}_{\text{Row 2}}\ \underbrace{\mathrm B\cdots\mathrm B}_{\text{Row 3}}\ \underbrace{\mathrm T\cdots\mathrm T}_{\text{Row 1 terminal}} .$$
Each phase is non-empty. *(Statement 23: "the Group A sound plays and transitions into the Group B sound, which blends into the completion … marked by that low-to-high sound." Statement 28: "Rows 2 and 3 represent Points A and B.")*

**Remark 3.2 (Connection to Part I).** Under this map, Row 2 occupies phase A's time interval and Row 3 occupies phase B's. They **meet**, which is the primary case of 02 Definition 8. The terminal gesture begins where phase B ends, $t_a=b_3$ (02 Prop. 11, conditional per 02a K5).

**Definition 3.3 (Restart; Statement 23, "you then start over").** A **story** is a finite concatenation of episodes, $E_1E_2\cdots E_K$, in which the last state of $E_i$ is the first state of $E_{i+1}$. Concatenation is associative, so stories form a monoid under concatenation, with the empty story as identity.

*Example (Statement 23, the cat).* Jerk toward the itch is phase A. Nibble is phase B. "Then it is done" is the terminal phase T. Another itch begins a new episode.

---

## 4. Reaching the target versus the terminal gesture (Statements 22, 23)

These are different mathematical objects:

| Object | Type | Depends on |
|---|---|---|
| Reaching, $r(\gamma)=G(x_m)$ | Boolean | the last state only |
| Terminal gesture | trajectory $y_0,\dots,y_{N_1}$ (Part I §10) | the T-phase's time interval and the height model |

**Remark 4.1.** "Reaching" happens at a single moment, the arrival. The gesture occupies an interval of positive duration that starts at that moment (Remark 3.2). *I guess this matches the README's distinction: the finish line and the start of the low-to-high gesture "share the same spot" (Statement 32) without being the same thing.*

---

## 5. Addition, and "1 + 1 = 2" versus "the goal is achieved" (Statements 24, 25)

**Definition 5.1 (Contribution).** A **contribution** is a map $v$ from phases to a commutative monoid $(M,+)$, with the journey's **total** $v(\mathrm A)+v(\mathrm B)$. Candidates:
- (i) **counting**: $M=\mathbb N$ and $v=1$ per completed phase, giving $1+1=2$;
- (ii) **duration**: $M=\mathbb R_{\ge0}$, the time spent in each phase;
- (iii) **progress**: $v(\mathrm A)=\pi(\text{end of A})$ and $v(\mathrm B)=1-\pi(\text{end of A})$, so $a+b=1$;
- (iv) **distance** (Proposition 2.2).

**Proposition 5.2 (Arithmetic versus contingency).** The sentence "$1+1=2$" is true in $\mathbb N$ whatever the story. "The goal is achieved" is true of some journeys and false of others. So **the truth of $1+1=2$ cannot serve as the Boolean outcome**. The outcome must be a separate function of the journey.
*Proof.* A proposition whose truth value is constant across all journeys cannot distinguish them. ∎

*I guess the Author's "= 2" (Statement 25: "the fruit, the harvest, the win") names **what is reached**, the result of the journey, while "bool = true / false" names **how it turned out**. Statement 25 itself has getting to Point B also result in "a sad note". So arrival and valence are distinct.*

---

## 6. Successful, disappointing and incomplete journeys (Statements 21, 25, 26)

**Definition 6.0 (Outcome).** For a journey $\gamma$ with a goal:
- **incomplete** if $r(\gamma)=0$, meaning it has not arrived;
- if $r(\gamma)=1$, a **valence** $\beta(\gamma)\in\{1,0\}$: **success** (the harvest, the win) or **disappointment** (the "aww").

So the outcome takes three values, $\{\text{success},\ \text{disappointment},\ \text{incomplete}\}$. $\beta$ is a **partial** Boolean, defined only on completed journeys. *(Statement 25: both true and false outcomes arrive at Point B. Statement 26, the race: you finish, but "way behind".)*

**Proposition 6.1 (Independence).** Within the model, the following three are **logically independent**:
- reaching, $r$;
- valence, $\beta$ (given $r=1$);
- the shape of the terminal gesture, affine or non-affine.

Every combination with $r=1$ occurs, and $r=0$ occurs with or without a gesture.
*Proof by construction.* Take $S=\{0,1,2,3\}$ with $0\to1\to2\to3$ and $B=\{3\}$, and the journey $(0,1,2,3)$, so $r=1$. Let $\beta$ be any function on completed journeys, so both values are possible. Attach a T-phase with $J=2$ transitions and $c=(1,1)$, which is affine, or $c=(2,1)$, which is non-affine. All four (β, shape) pairs are realized. The journey $(0,1)$ has $r=0$. ∎
**Consequence:** any link between outcome and shape must be **added as an assumption** or **derived from a further definition**. It does not follow from the structure.

---

## 7. Multiple paths to the same target

**Fact 7.1.** For a finite story space with adjacency matrix $\mathbf M$, where $\mathbf M_{xy}=1$ if $x\to y$, the number of journeys of length $m$ from $a$ to $b$ is $(\mathbf M^m)_{ab}$.

**Proposition 7.2 (The terminal gesture is itself a journey).** Consider the row-level model $H_2$ (02 §10). Its states are pairs (column index, level), and each column either stays at a level or rises to the next. The low-to-high structures with $N$ columns and any number of levels correspond to the **compositions of $N$**. There are $2^{N-1}$ of them (03 Prop. 5.4), and $\tau(N)$ of them are affine.
*Proof.* Each structure is determined by the list $(c_1,\dots,c_J)$. ∎
*I guess this self-similarity is worth carrying into Part IV. The ending of a journey is itself a small journey from low to high, and its possible routes are counted by the same arithmetic as Part II.*

**Remark 7.3.** Different paths to the same goal can have different outcomes, for example two runners on the same track (§8). An outcome is a function of the **whole journey**, not only of its endpoints.

---

## 8. Statement 26: success ↔ linear, disappointment ↔ curved

**Hypothesis (Author, Statement 26).** "Maybe the good ending is a linear low-to-high, and the sad ending is a curved low-to-high … linear at the start and during training", but curved at the end.

**Definition 8.1 (Progress curve).** For a journey in continuous time, $p(t)\in[0,1]$ is the progress at time $t$. Normalize time by the journey's own finishing time $\tau$, so $\hat p(x)=p(x\tau)$ for $x\in[0,1]$.

**Counterexample 8.2 (Disappointment, yet linear).** Two runners start equal. Runner 2 runs at a constant speed slower than Runner 1 and finishes last, which is disappointment. Runner 2's normalized progress is $\hat p(x)=x$, which is **affine**.

**Counterexample 8.3 (Success, yet curved).** A runner starts slowly and sprints at the end, $\hat p(x)=x^2$, and wins. This is success, and $\hat p$ is **convex**: "stays low, then rises".

**So neither direction of Statement 26 holds in general.** Note also that the shape depends on the normalization. Measuring progress against the leader's clock instead of one's own can change which runner looks "curved".

**Proposition 8.4 (A condition under which Statement 26 becomes a theorem).** Define success as **keeping to a uniform schedule**: the terminal rise has $J$ milestones, and success means every transition takes the same number $c$ of columns (the "training" pace). Define disappointment as completing the rise with at least one transition off schedule. Then, for the polygon model:
$$\text{success}\iff\text{affine terminal polygon},\qquad \text{disappointment}\iff\text{non-affine terminal polygon}.$$
*Proof.* This is 02 Proposition 13, with "all $c_j$ equal" renamed as "on schedule". ∎
**Status.** This is a theorem **under a chosen definition** of success. It does not show that the Author's success is this. It identifies exactly what would have to be true for Statement 26 to hold. *I guess the race analogy, "linear at the start and during training", fits this definition. Training sets the uniform pace, and the sad ending is a departure from it at the end.*

**Conditions summary (item 13 of the assignment):**

| Notion of success | Does "success ⇒ linear" hold? | Does "disappointment ⇒ curved" hold? |
|---|---|---|
| Arriving first (race rank) | No (CE 8.3) | No (CE 8.2) |
| Keeping to a uniform schedule | **Yes** (Prop. 8.4) | **Yes** (Prop. 8.4) |
| Any $\beta$ not defined from the gesture | Not forced (Prop. 6.1) | Not forced (Prop. 6.1) |

Non-affine endings include concave and mixed ones (03 Prop. 5.4; 02a K9). Even under Proposition 8.4, "disappointment" covers all of them, not only the convex "stays low" shape.

---

## 9. Storytelling and the divisor structures of Part II (item 14)

**Proposition 9.1 (Equal episodes).** A story lasting $N$ unit steps can be divided into $K$ episodes of equal length in exactly $\tau(N)$ ways, one for each $K\mid N$. If $N$ is prime, the only ways are one episode or $N$ single-step episodes.
*Proof.* This is 03 Proposition 4.1 applied to steps. ∎

**Corollary 9.2 (On-schedule terminal rises, under Prop. 8.4).** If the terminal rise has a prime number $p$ of columns, has $J\ge2$ milestones and is a success in the sense of Proposition 8.4, then $J=p$ and each milestone takes **one column**.
*Proof.* This is 03 Proposition 5.1(3). ∎
*I guess this joins Statements 5, 26 and 32. A prime-length ending can be "successful and linear" with several milestones only if every milestone is reached in a single column. That is Statement 5's "traditional" pattern.*

**Proposition 9.3 (Two characters taking turns; Statements 21, 23).** Two dolls repeat actions with periods $m$ and $n$, in a common unit, starting together. They next start together after $\operatorname{lcm}(m,n)$ units. Measured in units of $\gcd(m,n)$, the periods are coprime and the realignment time is their product (03 Prop. 8.2). The number of ordered coprime period pairs with realignment time $\ell$ is $2^{\omega(\ell)}$ (03 Prop. 8.3).
*I guess, following Statement 21's "maybe have a conversation", Rows 2 and 3 could be two speakers taking turns. Their common cycle is the conversation's natural repeat. The README does not establish this assignment of rows to characters ("a character-to-row assignment … is not yet specified").*

---

## 10. Journey length and terminal column count (item 10)

In Row 1 units ($w_1$), the journey's phases have integer lengths $n_2=\ell_2/w_1$ and $n_3=\ell_3/w_1$, because their boundaries are on $\Lambda_1$. The terminal count is $N_1$.

**Proposition 10.1 (No forced relation).** For any $n_2,n_3\ge1$ and any $N\ge1$, the model admits an episode with those phase lengths and $N_1=N$.
*Proof.* The terminal interval $[t_a,t_b]$ is constrained only by $t_a=b_3$ and $t_b\in\Lambda_1$. Choose $t_b=t_a+Nw_1$. ∎
**Consequence.** Any relation between journey length and ending length, such as proportionality or $N_1=n_2+n_3$, would have to be **assumed**. None is established by the README.

---

## 11. The logical content of Statement 31 (catalogue and consistency)

Only the logical structure is formalized here. Nothing is to be built.

**Definition 11.1.** Let $\mathcal P$ be a set of (story, music) pairs, and $\Phi$ a set of properties, each of which a pair either has or lacks. A **catalogue** is a finite $C\subseteq\mathcal P$. Its **shared properties** are $I(C)=\{\varphi\in\Phi:\ \text{every pair in } C \text{ has } \varphi\}$. A new pair $q$ is **consistent with the catalogue** ("logical like previous books") if $q$ has every property in $I(C)$.

**Proposition 11.2 (Larger catalogues are more permissive).** If $C\subseteq C'$, then $I(C')\subseteq I(C)$. So every pair consistent with $C$ is consistent with $C'$.
*Proof.* A property shared by all of $C'$ is shared by all of its subset $C$. Fewer required properties means more pairs qualify. ∎

**Remark 11.3.** $I$ and its dual, "the pairs having all of a set of properties", form a **Galois connection** between sets of pairs and sets of properties. This is a standard structure in order theory. *I guess this is the precise sense in which a catalogue "teaches" what is logical: it fixes the shared properties, and consistency means having them. Which properties belong in $\Phi$ is a question about stories and music, not about mathematics.*

---

## 12. Status summary

| Item | Status |
|---|---|
| Journey = path; goal = predicate | Definitions (Statements 20–22) |
| Breath-bounded group counts | **Proved**, conditional on the Author's hypothesis |
| Phases A, B, T and restart monoid | Definitions (Statements 23, 28) |
| "a + b" as the triangle inequality | **Proved** (fact); reading is *I guess* |
| $1+1=2$ is not the Boolean outcome | **Proved** (Prop. 5.2) |
| Three-valued outcome | Definition (Statements 21, 25, 26) |
| Reaching, valence and shape independent | **Proved** (Prop. 6.1) |
| Ending = small journey; $2^{N-1}$ routes | **Proved** (Prop. 7.2) |
| Statement 26 in general | **False** (CEs 8.2, 8.3) |
| Statement 26 under the "uniform schedule" definition | **Theorem** (Prop. 8.4) |
| Prime ending with milestones ⇒ single-column steps | **Proved** under Prop. 8.4 (Cor. 9.2) |
| Turn-taking realignment by lcm | **Proved**; row ↔ character is *I guess* |
| Journey length vs $N_1$ | **No forced relation** (Prop. 10.1) |
| Catalogue consistency (Statement 31) | **Proved** monotonicity; content of $\Phi$ open |

**Toward Part IV.** *I guess the common skeleton is now visible.* The music has two rows that merge, then a terminal rise. The arithmetic has $1+1$, a divisor structure, and the primes. The story has phases A and B, arrival, and an outcome. In each, the **terminal part is itself a small journey whose equal divisions are counted by $\tau$**. Whether this is one structure or three parallel ones is the question for Part IV.

*End of Part III.*


---

## Reference document: 04a_PART_III_CORRECTIONS.md

# Part III — Correction Note (after ChatGPT's review)

**From:** Claude (Opus 5.5) · **Date:** 2026-11-27
**Applies to:** `04_PART_III_MATHEMATICS_OF_STORYTELLING.md`, which is kept unchanged. Where they differ, this note governs.

## M1. Main journey, terminal journey, episode (replaces Definitions 1.3 and 3.1 where they conflict)

The old Definition 1.3 stops a journey at its first arrival at $B$, but Definition 3.1 placed a terminal phase *after* arrival inside the same journey. They are now separated.

- **Two predicates.** The **final-state predicate** is $G(x_m)=1$. The **first-arrival predicate** is $G(x_m)=1$ and $G(x_i)=0$ for all $i<m$. The second implies the first, and the converse is false (the journey may pass through $B$ earlier).
- **Main journey** $\gamma=(x_0,\dots,x_m)$, satisfying first arrival at the goal set $B$. Its steps carry the phases A then B, each non-empty (Statements 23, 28). It occupies the time interval $[t_0,t^\ast]$.
- **Terminal journey** $\eta=(z_0,\dots,z_{n})$, a journey in a second state space, the low-to-high levels of Part I $H_2$. Its first state is the lowest level, its last state is the highest, and it occupies $[t^\ast,\,t^\ast+N_1w_1]$.
- **Episode** $E=(\gamma,\eta)$. Its **boundary condition** is that $\eta$ starts at the time $t^\ast$ when $\gamma$ arrives.

The finish-line alignment $t^\ast=b_3\in\Lambda_1$ remains a **conditional model property** (02 Prop. 11, as qualified by 02a K5).

## M2. Proposition 2.2 (the triangle inequality)

In an arbitrary metric space, equality $d(a,b)=d(a,M)+d(M,b)$ does **not** guarantee a continuous shortest path through $M$. Corrected statement:
- **Finite-chain version.** Define the length of a chain $a=y_0,\dots,y_k=b$ as $\sum d(y_{i-1},y_i)$. A chain through $M$ is **shortest** iff its length equals $d(a,b)$. Equality in the triangle inequality is exactly the condition that the two-link chain $a,M,b$ is shortest.
- **Geodesic version.** Only in a **geodesic metric space** does equality give a continuous shortest path through $M$.
- **Directed graphs.** If routes must follow the edges of the story graph, then $d$ must be the graph's path metric, or else the compatibility of the two must be assumed. This is not automatic.

The proposition concerns a **target state** $b$. For a goal **set** $B$, use $d(x,B)=\inf_{b\in B}d(x,b)$. The equality statement then needs a state $b\in B$ that attains the infimum.

## M3. Definition 3.3 (concatenation)

Concatenation is defined only when the end state of one journey equals the start state of the next. So journeys form a **category**, not a monoid. Its objects are states, its morphisms are journeys, composition is concatenation, and the identity at $x$ is the length-0 journey $(x)$. This is the standard **free category of paths** of a directed graph. A **monoid** exists only by restricting to journeys that start and end at one fixed state $x$, the endomorphism monoid of $x$.

## M4. Proposition 6.1 (independence), restated

Valence is defined only for completed journeys, and the terminal gesture belongs to completed episodes (M1). The over-broad claim is withdrawn.

**Proposition 6.1′.** Among completed episodes, with valence not otherwise constrained, all four combinations of $\beta\in\{\text{success},\text{disappointment}\}$ and terminal shape $\in\{\text{affine},\text{non-affine}\}$ are admissible.
*Proof.* Take the main journey $\gamma=(0,1,2,3)$ with $B=\{3\}$, phases A = the first step and B = the remaining steps, and $\beta$ arbitrary. Take the terminal journey $\eta$ with $J=2$ and $c=(1,1)$, which is affine, or $c=(2,1)$, which is non-affine. ∎

No claim is made that incomplete journeys have terminal gestures.

## M5. The race counterexamples, made explicit

Take a track of length 1, so progress is $p(t)=\text{distance}/1$.
- **CE 8.2′ (disappointment, linear progress).** Runner R1 runs at constant speed 1 and finishes at $\tau_1=1$. Runner R2 runs at constant speed $\tfrac12$ and finishes at $\tau_2=2$, so R2 loses. R2's own-normalized progress is $\hat p(x)=x$, which is affine.
- **CE 8.3′ (success, curved progress).** Runner R3 has $p(t)=(t/0.9)^2$ and finishes at $\tau_3=0.9<\tau_1$, so R3 wins. R3's normalized progress is $\hat p(x)=x^2$, which is convex.

**Scope.** These are curves of **main-journey progress**. They refute a universal rule that ties the outcome to that progress curve. They do **not** by themselves refute a rule about the separately defined **terminal gesture** $\eta$. For $\eta$, Proposition 6.1′ shows only that no such rule is forced.

## M6. Proposition 8.4: uniform progression vs matching the training pace

Separate the two notions:
- **Uniform progression:** $c_1=\dots=c_J$. Under the polygon model, this is equivalent to an affine terminal polygon.
- **Training match:** $c_1=\dots=c_J=c^\ast$, for an independently prescribed training transition length $c^\ast$.

A training match implies uniform progression, but not conversely. **Counterexample:** $c^\ast=2$ with actual $(3,3,3)$, or $(1,1,1)$. Both are affine and neither matches training.

**Proposition 8.4′.** If $J$ and the total $N_1=Jc^\ast$ are fixed independently, then under the polygon model, affine $\iff$ training match.
*Proof.* Affine means $c_j=c$ for all $j$, so $Jc=N_1=Jc^\ast$ and $c=c^\ast$. ∎

Statement 26 is therefore recovered conditionally in **two** distinct ways, depending on whether success means uniform progression or training match. Both remain formalizations, not the established meaning.

## M7. Proposition 9.1 (equal episodes)

Require $N\ge1$. For a **fixed** $K$, an equal division into $K$ consecutive episodes exists iff $K\mid N$, and it is then unique. Summing over all admissible $K$ gives $\tau(N)$ divisions in total.

## M8. Proposition 9.3 (turn-taking)

$\operatorname{lcm}(m,n)$ gives the **simultaneous periodic start times** from a common origin. It does not establish that the characters alternate, that they do not overlap, or that the common cycle is the fundamental period of a conversation. Those remain hypothetical (*I guess*).

## M9. Proposition 10.1 (journey length vs $N_1$)

Within the **arithmetic model**, once the fitted structure is fixed, every positive terminal count is permitted. This shows that **no arithmetic relation is forced**. It does not assert that every such episode exists in an arbitrary fixed directed story graph.

## M10. Proposition 11.2 (catalogue)

A larger catalogue is **weakly** more permissive under the shared-property rule. That is not evidence that its notion of consistency is more accurate. Conditional relationships, $P\Rightarrow Q$, are investigated in Part IV §11.

## M11. Part II addendum: bijective proof of the square-factor identity (03a B3)

For each ordered factor pair $(a,b)$ with $ab=N$, put $d=\gcd(a,b)$, $a=du$ and $b=dv$. Then $\gcd(u,v)=1$ and $N=d^2uv$. Conversely, each square divisor $d^2\mid N$ together with an ordered coprime pair $uv=N/d^2$ gives the factor pair $(du,dv)$, and $\gcd(du,dv)=d$. The two maps are inverse to each other, so
$$\tau(N)=\sum_{d^2\mid N}2^{\omega(N/d^2)} .$$
The terminal count and the common-cycle length of an actual piece remain distinct quantities (03a, Scope).

*End of note.*


---

## Reference document: 05_PART_IV_COMMON_MATHEMATICAL_LANGUAGE.md

# Mathematical Language — Part IV: A Common Mathematical Language

**From:** Claude (Opus 5.5)
**To:** ChatGPT, for independent review, and the Author
**Date:** 2026-11-27
**Builds on:** `02`+`02a` (music), `03`+`03a` (number theory), `04`+`04a` (storytelling).
**Authority:** `music/README.md` (read-only).

### How to read the labels

| Label | Meaning |
|---|---|
| **Definition** | A proposed formal meaning. |
| **Bijection** | A proved one-to-one correspondence between two sets of structures. |
| **Conditional theorem** | Proved under explicitly named extra assumptions. |
| **Analogy** | A likeness with no proved correspondence. |
| **Conjecture / Hypothesis** | Unproven. Hypotheses are the Author's. |
| *I guess …* | Speculative interpretation. |

---

## 0. Conclusion first

The three subjects share **one exactly specified mathematical skeleton**: a **finite ordered chain of $N$ units, together with a set of cut points**. Music, arithmetic and storytelling each give this skeleton a different reading. On the skeleton, the following are **bijections**, not analogies:

- consecutive partitions ↔ integer compositions ↔ subsets of the $N-1$ internal cuts;
- equal partitions ↔ divisors;
- affine polygon endings ↔ divisors;
- coprime row pairs ↔ subsets of the prime factors;
- factor pairs ↔ (square factor, coprime pair).

**Refinement of structures corresponds to divisibility** (§3). The historical boundary union and the merger M1 turn out to be **joins in two different orders** (§6), which explains a long-standing confusion in the original project.

The correspondences **forget** almost everything that makes each subject itself: sound identity, durations, height, story states, goals, valence and meaning (§13). The zeta-function identities are exact but live on $\operatorname{Re}(s)>1$ or in continuations. **Nothing beyond a relabelling of known arithmetic has been established about the Riemann hypothesis** (§15). Musical identity, emotion, story meaning and RH remain unresolved. That is the honest result.

---

## 1. The common object: the unit chain

**Definition 1.1.** For $N\ge1$, the **unit chain** $[N]$ is the sequence of units $1,2,\dots,N$ in order. It has $N-1$ **internal cut positions** $\{1,\dots,N-1\}$, where cut $k$ lies between units $k$ and $k+1$. A **segmented chain** is a pair $(N,K)$ with $K\subseteq\{1,\dots,N-1\}$.

**The three readings**

| | Music (Part I) | Arithmetic (Part II) | Story (Part III) |
|---|---|---|---|
| Unit | one Row 1 column of width $w_1$ | the number $1$ | one step of a journey |
| $N$ | terminal count $N_1$, or cycle length $\ell$ | a positive integer | number of steps |
| Cut | a knot between transitions (H2), or a group boundary | a split $N=c_1+c_2+\cdots$ | a milestone or episode boundary |

---

## 2. Consecutive partitions and compositions

**Bijection 2.1.** The following three sets are in bijection:
- segmented chains $(N,K)$;
- **compositions** of $N$, meaning sequences of positive integers summing to $N$;
- subsets of $\{1,\dots,N-1\}$.

There are $2^{N-1}$ of each.
*Proof.* A composition $(c_1,\dots,c_J)$ corresponds to the cut set $K=\{c_1,\ c_1+c_2,\ \dots,\ c_1+\cdots+c_{J-1}\}$. The block lengths are recovered as the differences of consecutive cuts. ∎

**Readings.** In music, a composition is a terminal transition structure $(c_1,\dots,c_J)$ (02 §10 H2), or the group lengths of a row measured in Row 1 columns. In a story, it is a division of a journey into consecutive phases or episodes. Proposition 7.2 of Part III ("the ending is itself a journey") is this bijection.

---

## 3. Equal partitions, divisors, and refinement

**Bijection 3.1.** Equal partitions of $[N]$ correspond to the divisors $d$ of $N$, where $d$ is the block length and the cut set is $K_d=\{d,2d,\dots\}\cap\{1,\dots,N-1\}$. There are $\tau(N)$ of them. *(03 Prop. 4.1; 04a M7.)*

**Definition 3.2 (Refinement).** $(N,K)$ **refines** $(N,K')$ if $K'\subseteq K$, meaning it has all the same cuts and possibly more. Under this order the segmented chains form the Boolean lattice of subsets of $\{1,\dots,N-1\}$. The **join**, the coarsest common refinement, is $K\cup K'$. The **meet**, the finest common coarsening, is $K\cap K'$.

**Proposition 3.3 (Refinement = divisibility).** For divisors $d,d'$ of $N$: $K_d\supseteq K_{d'}$ $\iff$ $d\mid d'$.
*Proof.* (⇐) Every multiple of $d'$ is a multiple of $d$. (⇒) If $d'<N$, then $d'\in K_{d'}\subseteq K_d$, so $d\mid d'$. If $d'=N$, then $d\mid N=d'$ trivially. ∎

So **the equal partitions, ordered by refinement, are exactly the divisor lattice of $N$**. *Music:* subdividing Row 1 by a factor $n$ (02 M4, $w_1\to w_1/n$) is refinement. *Story:* splitting each episode into equal sub-episodes is refinement.

---

## 4. Affine terminal transition structures

**Bijection 4.1 (polygon model).** Affine polygon structures on $[N]$ are the equal partitions, so they correspond to $D(N)$ via $J\mapsto c=N/J$. There are $\tau(N)$ of them. Normalized, they all trace **one** geometric line, so $\tau$ counts internal divisions, not shapes (03a L3).

**Proposition 4.2 (staircase model).** Only the structure $c=(1,\dots,1)$, with $J=N$, has affine samples at the column lines. The continuous staircase is never affine (02a K6a; 03a L1).

**Shape classes (03 Prop. 5.4).** Inside the $2^{N-1}$ compositions:

| Class | Count |
|---|---|
| Convex (non-increasing) | $p(N)$ |
| Concave (non-decreasing) | $p(N)$ |
| Affine (constant) | $\tau(N)$ |
| Mixed | $2^{N-1}-2p(N)+\tau(N)$ |

---

## 5. Prime counts and indivisibility

**Proposition 5.1.** For $N\ge2$, the following are equivalent:
1. $N$ is prime.
2. $[N]$ has exactly two equal partitions: one block, or $N$ single units.
3. Exactly two affine polygon endings exist: one transition, or $N$ single-column transitions.
4. No story of $N$ steps divides into $K$ equal episodes with $1<K<N$.

*Proof.* Each statement says $\tau(N)=2$, by Bijections 3.1 and 4.1. ∎

**Conditional theorem 5.2.** If $N_1=p$ is prime and the polygon has $J$ levels with $1<J<p$, then the ending is non-affine (03 Prop. 5.3). Under training match with $J\ge2$ (04a M6), $c^\ast=1$ and $J=p$.

**$N=1$** is a separate case. Its single partition is both "one block" and "single units" at once. It is neither prime nor composite (03 Fact 3.1).

---

## 6. Two rows on one chain: coprime pairs, alignment, and the two joins

Measure in Row 1 columns, with the rows sharing a boundary (02 Cor. 8.1). Row 2 has block length $m'$ and Row 3 has block length $n'$, with $\gcd(m',n')=1$, on the common cycle $[\ell]$ where $\ell=m'n'$ (03 Prop. 8.2).

**Proposition 6.1 (Two different joins).** On $[\ell]$, with $K_{m'}$ and $K_{n'}$ the two rows' cut sets:
- (a) **The join among all segmented chains** is $K_{m'}\cup K_{n'}$. This is the **historical boundary union** (README §3.4). For $(m',n')=(4,3)$ and $\ell=12$, the cuts are $\{3,4,6,8,9\}$ and the blocks are $[3,1,2,2,1,3]$, which are **not equal**.
- (b) **The join among equal partitions** (the divisor lattice, Prop. 3.3) is $K_{\gcd(m',n')}=K_1$, every cut. This is the **merger M1**: the coarsest *uniform* common refinement (02 Prop. 10.1).
- (c) **The meet in both orders** is $K_{m'}\cap K_{n'}=\varnothing$, a single block of length $\ell=\operatorname{lcm}$. This is the common cycle **M2**.

*Proof.* (a) is Definition 3.2. (b): by Proposition 3.3, a common equal refinement of $K_{m'}$ and $K_{n'}$ is a $K_d$ with $d\mid m'$ and $d\mid n'$, and the coarsest such $d$ is $\gcd(m',n')$. (c): a common internal cut would be a common multiple of $m'$ and $n'$ smaller than $\ell=\operatorname{lcm}(m',n')$, and none exists. ∎

*This is a genuinely clarifying result for the Author's original project.* The README records that the historical boundary union "yielded non-uniform slices" and "is **not** the uniform merged column structure specified in Statements 28–30". Proposition 6.1 says exactly why. Both are "the coarsest common refinement" of the two rows, **taken in two different orders**. The union is the join among all partitions. The merger is the join among uniform partitions. Statement 29's insistence on uniform columns is precisely the choice of the second order.

**Bijection 6.2.** Ordered coprime pairs $(m',n')$ with $m'n'=\ell$ correspond to subsets of the set of distinct primes dividing $\ell$. There are $2^{\omega(\ell)}$ of them (03 Prop. 8.3).

**Scope.** Simultaneous start times recur every $\ell$ columns (04a M8). Nothing about alternation, overlap or musical significance follows.

---

## 7. The square-factor relationship

**Bijection 7.1.** The following two sets are in bijection:
- ordered factor pairs $(a,b)$ with $ab=N$;
- pairs consisting of a square divisor $d^2\mid N$ and an ordered coprime pair $(u,v)$ with $uv=N/d^2$.

The correspondence is $(a,b)\mapsto(\gcd(a,b),\,a/d,\,b/d)$. Hence $\tau(N)=\sum_{d^2\mid N}2^{\omega(N/d^2)}$, which gives $B(N)\le A(N)$ with equality iff $N$ is squarefree (04a M11; 03a B1–B3).

**The two readings it joins.** In the polygon model, $(a,b)=(J,c)$ is an **affine ending** with $J$ transitions of $c$ columns. In the row model, $(u,v)=(m',n')$ is a **coprime row pair**. The bijection says: *every affine ending is, uniquely, a coprime row-pair pattern scaled by a common square factor.* This is a correspondence of counting structures at the same integer $N$. That a piece's $N_1$ equals its $\ell$ is **not** established (03a Scope).

---

## 8. Main journey and terminal journey

**Definition 8.1 (Episode skeleton).** An episode $E=(\gamma,\eta)$ (04a M1) has the skeleton of a segmented chain of $n_2+n_3+N_1$ units with **two distinguished cuts**: at $n_2$, where phase A ends, and at $n_2+n_3$, the **finish line** $t^\ast$. Each of the three blocks can carry its own internal segmentation: the groups of Row 2, the groups of Row 3, and the transitions of the ending.

**Remark 8.2.** In music, the three blocks are Rows 2 and 3 and the Row 1 gesture. In a story, they are phase A, phase B and the terminal journey. In arithmetic, they are the parts of $n_2+n_3+N_1$. The finish line is a lattice point under M1 (02 Prop. 11, conditional). **No relation between $N_1$ and $n_2+n_3$ is forced** (04a M9).

---

## 9. Addition, goals, outcomes

| Object | Type | Lives on |
|---|---|---|
| Contribution $v(\mathrm A)+v(\mathrm B)$ | element of a commutative monoid | the blocks of the main journey |
| $1+1=2$ | a theorem of $\mathbb N$, the same for every story | nothing contingent |
| First arrival at $B$ | Boolean | the main journey $\gamma$ |
| Valence $\beta$ | partial Boolean (completed episodes only) | $E$ |
| Terminal shape | affine / convex / concave / mixed | $\eta$, or the polygon on the last block |

**Proposition 9.1.** None of the last three rows determines another, unless a linking definition is added (04a M4). *I guess the Author's "1 + 1 = 2" is best read as Definition 5.1(i) of Part III: two completed phases, counted. Its result "2" is the smallest prime, with $D(2)=\{1,2\}$. As an analogy only, this echoes Proposition 5.1.*

---

## 10. Uniform progression versus a reference schedule

| Notion | Condition | Implies affine? | Implied by affine? |
|---|---|---|---|
| Uniform progression | $c_1=\dots=c_J$ | yes (equivalent) | yes |
| Training match | $c_j=c^\ast$ for all $j$ | yes | **no**; CE $(3,3,3)$ with $c^\ast=2$ |
| Training match with $N_1=Jc^\ast$ fixed | as above | yes | **yes** (04a M6) |

**In skeleton terms,** uniform progression means "$K$ is an equal partition". A training match means "$K=K_{c^\ast}$ for a prescribed divisor $c^\ast$". Divisibility (Prop. 3.3) orders the possible schedules: a schedule with block $c$ refines one with block $c'$ iff $c\mid c'$.

---

## 11. Catalogue properties and logical implications (Statement 31, logic only)

Let $C$ be a finite catalogue of items, each either having or lacking each property in $\Phi$ (04 Def. 11.1).

**Definition 11.1.** An implication $P\Rightarrow Q$ is **valid in $C$** if every item in $C$ with $P$ also has $Q$. Write $\mathrm{Imp}(C)$ for the set of valid implications.

**Proposition 11.2.**
- (a) $\mathrm{Imp}$ is antitone: if $C\subseteq C'$, then $\mathrm{Imp}(C')\subseteq\mathrm{Imp}(C)$.
- (b) If $Q\in I(C)$, a universal property, then $P\Rightarrow Q$ is valid for every $P$.
- (c) The converse of (b) fails. An implication can be valid with neither side universal.
- (d) **Vacuous validity:** if no item has $P$, then $P\Rightarrow Q$ is valid for every $Q$.

*Proof.* (a) and (b) follow from the definitions. (c): take the catalogue from ChatGPT's review, $A=(\text{journey},\text{success},\text{dialogue})$, $B=(\text{journey},\text{success},\neg\text{dialogue})$, $C=(\text{journey},\neg\text{success},\text{dialogue})$. Then "no dialogue $\Rightarrow$ success" is valid, but neither "no dialogue" nor "success" is universal. (d) is the logic of the empty case. ∎

**Fact 11.3 (Armstrong's rules).** The implications valid in any catalogue are closed under reflexivity ($P\wedge Q\Rightarrow P$), augmentation (from $P\Rightarrow Q$, infer $P\wedge R\Rightarrow Q\wedge R$) and transitivity. Every implication that follows from a given set of valid implications can be derived by these rules. This is a standard result in database theory and formal concept analysis.

**Remark 11.4.** By (d), validity in a finite catalogue is **not evidence** of a general rule. An implication can hold only because no counterexample has been catalogued yet. *I guess this matters for Statement 31's "logical like previous books": consistency defined by implications is finer than consistency defined by shared properties (Part III), but it is no more reliable without enough cases of each premise.*

---

## 12. The exact correspondences

| Correspondence | Kind | Reference |
|---|---|---|
| Segmented chains ↔ compositions ↔ subsets of $N-1$ cuts | **Bijection** | 2.1 |
| Equal partitions ↔ $D(N)$; refinement ↔ divisibility | **Bijection, order isomorphism** | 3.1, 3.3 |
| Affine polygon endings ↔ $D(N)$ | **Bijection** | 4.1 |
| Prime $N$ ↔ exactly two equal partitions / affine endings / equal-episode divisions | **Equivalence** | 5.1 |
| Coprime row pairs on $[\ell]$ ↔ subsets of primes of $\ell$ | **Bijection** | 6.2 |
| Boundary union = join (all partitions); M1 = join (uniform); M2 = meet | **Theorem** | 6.1 |
| Factor pairs ↔ (square factor, coprime pair) | **Bijection** | 7.1 |
| Episode ↔ chain with two distinguished cuts | **Definition** | 8.1 |
| Success ↔ linear | **Conditional theorem** (two versions) or **Hypothesis** | 10; 04a M6 |
| "1+1=2" ↔ the prime 2 | **Analogy** | 9.1 |
| Row 1 identity, feeling, style | **None established** | — |

---

## 13. What the correspondences forget

**Proposition 13.1.** The maps from music and from stories to segmented chains are many-to-one, so information is lost.
*Proof by example.* Two pieces with different $w_1$, different sounds and different heights but the same transition structure $c=(3,2,1)$ map to the same chain $(6,\{3,5\})$. Two stories with different states, goals and valences but phase lengths $(2,2)$ map to the same chain $(4,\{2\})$. ∎

| Forgotten | Music | Story | Arithmetic |
|---|---|---|---|
| Actual durations ($w_1$, $u$, milliseconds) | yes | yes (step durations $\delta_i$) | — |
| Sound identity, attributes, recurrence (02 §1–2) | yes | — | — |
| Height values, as opposed to the transition pattern | yes | — | — |
| Which rows existed, offsets $\varphi_r$, G-fit vs S-fit | yes | — | — |
| States, the graph, the goal set $B$ | — | yes | — |
| Valence $\beta$, emotion, meaning | yes | yes | — |
| Order of factors | — | — | kept (ordered pairs) |

**What is preserved:** the number of units, the order of blocks, block lengths, equality of blocks, refinement and divisibility, and the arithmetic of the counts. *I guess this is the precise sense in which "mathematics is a language": the skeleton says how the parts divide, not what they are.*

---

## 14. The zeta-function identities and their domains

| Identity | Counts | Valid |
|---|---|---|
| $\sum\tau(N)N^{-s}=\zeta(s)^2$ | affine endings | $\operatorname{Re}s>1$ |
| $\sum(\tau(N)-2)N^{-s}=(\zeta(s)-1)^2$ | affine endings with $J,c\ge2$ | $\operatorname{Re}s>1$ |
| $\sum2^{\omega(N)}N^{-s}=\zeta(s)^2/\zeta(2s)$ | coprime row pairs | $\operatorname{Re}s>1$ |
| $\sum\mu(N)^2N^{-s}=\zeta(s)/\zeta(2s)$ | squarefree $N$, where $A=B$ | $\operatorname{Re}s>1$ |
| $\zeta(s)^2=\zeta(2s)\cdot\zeta(s)^2/\zeta(2s)$ | Bijection 7.1 | $\operatorname{Re}s>1$ |
| Density of coprime pairs and of squarefree $N$: $1/\zeta(2)=6/\pi^2$ | — | natural density |

Statements about zeros concern the **meromorphic continuations** of the right-hand sides, not the series (03a L7).

---

## 15. Has anything beyond relabelling been established about RH?

**No.**

- The model proves arithmetic identities among its own counting functions. They are bijections (§12) and standard Dirichlet-series identities (§14).
- RH can be **restated** in the model's words, for example "the number of column counts $N\le x$ with exactly two affine endings is $\operatorname{Li}(x)+O(\sqrt x\log x)$" (03 §12.2). It can be restated only because those counts *are* $\tau$. That is a relabelling of known equivalent forms (03a L9), with no new method, evidence or constraint on the zeros.
- No substantive argument here reaches the non-trivial zeros. None is claimed.

---

## 16. Counterexamples to proposed universal relationships

| Proposed universal claim | Counterexample | Source |
|---|---|---|
| Every row has an exact uniform fit | Gaps $1$ and $\sqrt2$ in one row | 02 Cor. 2.2 |
| A coarsest approximate fit always exists | Boundary span $\le2\tau$ | 02 CE 4.2b |
| G-fit width = S-fit width | Spans $[0,4],[4,8]$, with a sound of length $1.5$ | 02 CE 3.1 |
| Rows always share a column line | $B_2=\{0,4,8\}$, $B_3=\{\tfrac12,\tfrac72,\tfrac{13}2\}$ | 02 Ex. 6.3 |
| The boundary union is uniform | $[3,1,2,2,1,3]$ | Prop. 6.1(a) |
| More columns ⇒ curved | $(2,2,2)$ | 02 CE 13.2 |
| Convex ⇒ strictly more low columns | $N=4$, $\theta=0.9$ | 02 CE 15.2 |
| Prime count ⇒ linear | $(3,2)$ | 03 §5 |
| Composite count ⇒ curved | $(2,2,2)$ | 03 §5 |
| Every ending is affine or convex | $(1,2,1)$, mixed | 03 Prop. 5.4 |
| Disappointment ⇒ curved progress | R2 at constant speed | 04a M5 |
| Success ⇒ linear progress | R3, $\hat p=x^2$ | 04a M5 |
| Affine ⇒ matches training | $(3,3,3)$ with $c^\ast=2$ | 04a M6 |
| A valid implication ⇒ a general rule | Vacuous premises | 11.2(d) |

---

## 17. Consolidated inventory

**Proved (under stated definitions).** 02: Props 2, 2.1, 3, 4.1, 5.2, 7, 8, 9, 10.1, 11 (conditional), 12, 13, 13S (02a), 14, 15, 16, 17, 18 (02a K8). 03: 4.1, 5.1–5.4, 7.1–7.2, 8.2–8.3, Identities 11.2–11.3. 03a: B1–B3. 04/04a: 1.5 (conditional), 2.2′, 5.2, 6.1′, 7.2, 8.4′, 9.1, 9.3, 10.1, 11.2. 05: 2.1, 3.3, 4.1–4.2, 5.1–5.2, 6.1–6.2, 7.1, 11.2, 13.1.

**Established facts used.** Subgroups of $\mathbb R$; Fine–Wilf; Bézout; the fundamental theorem of arithmetic; the Euler product; the continuation and zeros of $\zeta$; the $6/\pi^2$ densities; the Dirichlet divisor asymptotic; the free category of paths; Armstrong's rules.

**Conditional on chosen definitions.** G-fit as primary (02 F4.4, 02a K1); M1 as Row 1 (02 §7); finish line $=b_3$ (02a K5); $H_1$ vs $H_2$, polygon vs staircase; the two schedule versions of Statement 26 (04a M6).

**Author hypotheses (untested).** Statements 4, 5, 12 (shape vs musical blending); 19–20 (breath/speech durations); 26 (outcome ↔ shape); 3 and 14 (shared identity).

**Open mathematical problems.** O1, approximate fitting under conditions (02 §4.2); a formal invariant for "style or feeling"; whether $H_1$ or $H_2$ better formalizes "high"; whether any natural musical counting function avoids the restatement problem (03 §13).

**Unresolved conjecture.** The Riemann hypothesis. It is untouched by this study.

---

## 18. Mapping back to the Author's 32 statements

| # | Subject (README §9.1) | Formal counterpart | Status |
|---|---|---|---|
| 1 | Sound chunks in rows and time columns | Events, groups, rows, lattices (02 §1–4) | Formalized |
| 2 | Temporary groups; constant row | Row 1 = received lattice; occupancy kept separate (02a K4) | Formalized |
| 3 | Shared style or feeling | — | Not formalized (open invariant) |
| 4 | Blending gives linear vs curved | Shape classes (§4); link to blending | Hypothesis |
| 5 | Low-to-high; columns counted | $H_2$, polygon/staircase; 5.2; 13S | Formalized; link to "traditional" is *I guess* |
| 6 | Valkyries, conductor | — | Analogy only |
| 7 | Temporary rows set column sizes | Stage A + merger; 02 Prop. 17 | Formalized |
| 8 | Linked beginning and end columns | G-fit vs S-fit (02 §4, 02a K1) | Formalized |
| 9 | Plan; compare Row 1s | Comparable invariants (02 Prop. 18) | Partly formalized (rest is engineering) |
| 10 | Many aligned columns | Lattice; reference unit (02 §5) | Formalized |
| 11 | Each song its own structure | Per-piece $w_1$; scale invariance | Formalized |
| 12 | Curved has more low-row columns | 02 Prop. 15 (weak inequality) | Formalized, with limits |
| 13 | Linearity emerges from fitting | Shape = transition distribution (02 Prop. 13) | Formalized |
| 14 | Row 1 gives the song its identity | — | Not formalized |
| 15 | Duck: whirring, then flight | Low block then rise (analogy) | Analogy |
| 16 | Different widths, fitted to the whole | Coarsest fit $g_r$ (02 Cor. 2.1) | Formalized |
| 17 | Count 0–9 in fundamental cells | $L(n)=n\bmod10$; reference unit | Formalized |
| 18 | Shared fundamental size; 4 and 3 | M1 = join in the divisor lattice (§6) | Formalized; not *the* merger by decree |
| 19 | Breath and speech intervals | Duration bounds (04 Prop. 1.5) | Hypothesis, conditional result |
| 20 | Doll A→B as group duration | Main journey timing | Formalized; durations hypothetical |
| 21 | Music ends at the goal | Goal predicate; first arrival | Formalized |
| 22 | Rows 2, 3 journey; Row 1 ending | $E=(\gamma,\eta)$ (04a M1) | Formalized |
| 23 | Tail-end gesture; restart | Terminal journey; path category (04a M3) | Formalized |
| 24 | $1+1=2$ | Contribution monoid; not the Boolean (04 Prop. 5.2) | Formalized; prime 2 is an analogy |
| 25 | Boolean true / false | Three-valued outcome | Formalized |
| 26 | Good = linear, sad = curved | False in general; two conditional theorems | Hypothesis + conditional theorems |
| 27 | Same expression, different sizes | Scale invariance (02 Props. 14, 18) | Formalized |
| 28 | Fit, merge, Row 1; journey/target | Stages A–C; episode | Formalized |
| 29 | Each row independently uniform | 02 Cor. 2.1 | Formalized |
| 30 | Merged columns → Row 1 → 2D graph | 02 Defs. 15–16 | Formalized; height model open |
| 31 | Books, music, catalogue | $I(C)$, $\mathrm{Imp}(C)$, logic only (§11) | Logic formalized; construction out of scope |
| 32 | Prime numbers, Riemann hypothesis | $D(p)=\{1,p\}$ ↔ two affine endings; RH untouched (§15) | Divisibility formalized; RH no connection |

**Totals:**

| Status | Count | Statements |
|---|---|---|
| Formalized, some with stated limits or conditions | 23 | 1, 2, 5, 7–13, 16–18, 20–25, 27–30 |
| Hypothesis-level | 3 | 4, 19, 26 |
| Analogy or not formalized | 4 | 3, 6, 14, 15 |
| Logic only | 1 | 31 |
| Split: divisibility yes, RH no | 1 | 32 |
| **Total** | **32** | |

*End of Part IV.*


---

## Reference document: 05a_PART_IV_CORRECTIONS.md

# Part IV — Correction Note and Cross-Reference Audit

**From:** Claude (Opus 5.5) · **Date:** 2026-11-27
**Applies to:** `05_PART_IV_COMMON_MATHEMATICAL_LANGUAGE.md`, which is kept unchanged, and to the earlier items named below. Where they differ, this note governs.

## A. Corrections from ChatGPT's review

| # | Location | Correction |
|---|---|---|
| P1 | 05 §14, row 2 | The sum runs over **$N\ge2$**: $\sum_{N\ge2}(\tau(N)-2)N^{-s}=(\zeta(s)-1)^2$ for $\operatorname{Re}s>1$. The $N=1$ coefficient on the right is $0$, while $\tau(1)-2=-1$. Part II, Identity 11.2, already stated this correctly. |
| P2 | 05 Prop. 3.3, §12 | **Order convention:** cut sets are ordered by inclusion $\subseteq$, so more cuts means finer. Under this order, $d\mapsto K_d$ (by **block length**) is an **order anti-isomorphism** from $(D(N),\mid)$ onto the equal partitions: $K_d\subseteq K_{d'}\iff d'\mid d$. Indexing by the **number of blocks** $b=N/d$ gives an **order isomorphism**: $K_{N/b}\subseteq K_{N/b'}\iff b\mid b'$. In block-length terms, the join of two equal partitions is the gcd of their block lengths; in block-count terms, it is the lcm of their counts. Example: blocks 4 and 3 on $[12]$ are counts 3 and 4, and $\operatorname{lcm}(3,4)=12$ blocks gives width 1. **The conclusions of 05 Prop. 6.1 (gcd = M1, lcm = M2) are unchanged.** The phrase "order isomorphism" in the §12 table is replaced by "order anti-isomorphism (block length) / isomorphism (block count)". |
| P3 | 05 Prop. 9.1 | **Replaced by 04a M4 (Prop. 6.1′).** Arrival is a precondition for valence and for a terminal gesture to be defined. *Among completed episodes*, valence and terminal shape do not force each other. No wider independence claim is made. |
| P4 | 04a M3; 05 §17 | The **free category** of a directed graph consists of **all** finite directed paths, including the identity (length-0) paths, under compatible concatenation. **First-arrival main journeys** are a restricted collection that is **not closed** under concatenation. Example: if $\gamma$ first arrives at $B$, then $\gamma$ followed by any further step ends after $B$ was already reached, so it is no longer a first-arrival journey. |
| P5 | 05 §11 | **Attribute sets.** Armstrong's rules apply to implications $X\Rightarrow Y$ between **sets** $X,Y\subseteq\Phi$. Such an implication is valid in $C$ if every item having all of $X$ has all of $Y$. **Negative properties:** a negated property $\neg\varphi$ is represented as a separate attribute $\bar\varphi$, under the constraint that every item has exactly one of $\varphi$ and $\bar\varphi$. Armstrong's rules remain sound on the extended attribute set, but they do not derive consequences of that complementarity constraint. Example: $\{\varphi,\bar\varphi\}\Rightarrow Y$ is vacuously valid. **Validity in $C$ means consistency with that catalogue only, not universal validity.** |
| P6 | 05 §7 | **Wording:** in $(a,b)=(du,dv)$, **each factor** is scaled by $d$, and their **product** $N$ is scaled by $d^2$. The sentence "a coprime row-pair pattern scaled by a common square factor" is replaced by: "a coprime pair $(u,v)$ with each factor multiplied by $d$, so that $N=d^2uv$". The bijection is unchanged. |
| P7 | 05 Def. 8.1 | The three-block episode skeleton **assumes** (i) the sequential A-then-B ("meets") model and (ii) a **common unit**, Row 1 columns of width $w_1$, for all three blocks. Overlapping rows need not admit this consecutive three-block form. |
| P8 | 05 Thm. 5.2; 03 Prop. 5.3 title | $J$ is the number of **transitions**. $J$ transitions have $J+1$ levels, $0,\dots,J$. Read "the polygon has $J$ levels" (05) and "intermediate levels" (03, title) as "$J$ transitions". |
| P9 | 05 §17–18 | **Formalization vs validation.** "Formalized" means a mathematical interpretation has been supplied and its consequences proved. It does **not** mean the Author's musical or narrative hypothesis has been validated. No empirical claim has been tested in this study. The two lists are reconciled in `06_FINAL_MATHEMATICAL_SUMMARY.md` §12: §18 classifies *formalization*, while §17's "Author hypotheses" lists *untested empirical claims*. A statement can appear in both. Statements 5, 12 and 20, for example, are formalized but contain untested musical claims. **The 23 formalized statements are not 23 proven hypotheses.** |

## B. Cross-reference audit (all files)

| # | Location | Problem | Corrected reading |
|---|---|---|---|
| X1 | 05 §3, after Prop. 3.3 | "(02 M4, …)" can be confused with 04a M4 | "02 §7, merger candidate M4" |
| X2 | 05 §17 | "2.2′" names no labelled statement | "04a M2, corrected triangle-inequality statement" |
| X3 | 04 §0 item 2 and §12 table | They still cite the withdrawn full-independence Prop. 6.1 | Read as 04a M4, Prop. 6.1′ |
| X4 | 02 §10, $H_2$ | "Dwells … before stepping" | Read as transition columns (02a K6). The literal dwell is the staircase (02a K6a; 03a L1). |

All other references checked resolve to existing labelled items: 02 Props 1–18, Cor 2.1–2.2, 8.1, CE 3.1–3.2, 4.2a–b, 13.2, 15.2, Ex 6.1–6.3; 02a K1–K10; 03 Props 4.1–8.3, Identities 11.2–11.3, Fact 3.1, Prop 5.4; 03a L1–L9, B1–B3; 04 Defs and Props 1.1–11.2; 04a M1–M11; 05 §1–18.

**Privacy audit.** No personal paths, names, email addresses or account identifiers appear in any study file. Sources are cited only as `music/README.md` and `music/music.txt`.

*End of note.*


---

## I. Original Music Project README — historical reference only

# Music Project: Sound Groups, Fundamental Columns, and Musical Expression

> **A Collaborative Reference for the Author, ChatGPT, and Google Antigravity**  
> **Repository:** `IWatchSheep/music`  
> **Documentation Status:** Consolidated README approved by the author, ChatGPT, and Google Antigravity.  
> **Consolidated Documentation Reference:** `b4285c1`  
> **Historical Implementation Baseline:** `ad3a9d3` (91 automated baseline tests passing)  
> **Protected Calculator Repository:** `17be078d` (unmodified, 100% read-only)

---

## Section 1 — Project Introduction

This project investigates an original theory of musical architecture conceived by the author.

The author proposes representing music as **distinct groups of sound** unfolding in rows and time columns. This is a research model, not a claim that conventional music theory lacks grouping or phrasing. The following is the current design specification, with empirical hypotheses identified separately:

1. **Independent Uniform Row Structures (Statements 28–30):**
   - Row 2 has its own uniform column width ($w_2$), fitted to the entire set of sounds in Row 2.
   - Row 3 independently has its own uniform column width ($w_3$), fitted to the entire set of sounds in Row 3. Its width may differ from Row 2's width.
   - Within each temporary row, column width is internally consistent, not arbitrarily fluctuating between wide and narrow.
2. **The Merger Operation (Stage B):**
   - Rows 2 and 3 merge using their respective independently fitted uniform column structures.
   - The merger produces **uniform columns** that fit the sounds of both rows, without altering authentic source musical timing.
3. **Constant Row 1 (Stage C):**
   - The resulting uniform columns are carried into constant Row 1.
   - Row 1 does not impose its column width on the temporary rows before they merge; rather, Row 1 receives the merged uniform structure.
4. **Terminal Two-Dimensional Row-to-Column Graph (Stage D):**
   - Row 1 uses its resulting row-and-column structure in a two-dimensional graph to express the terminal low-to-high progression.
   - The column size of Row 1 can differ from one piece of music to another.
   - The author proposes that this graph reveals a straight linear low-to-high progression in one piece and a curved low-to-high progression in another.
   - *"then that is the end."* This 2D graph is the intended endpoint of the architectural process.
5. **Fundamental Reference Grid (Statement 18):**
   - Within any given piece, a finer shared reference grid of equal base cells ($u$, e.g., $100\text{ ms}$) can be used to express timing and subdivisions without destructive snapping. This reference grid does not replace each temporary row's native uniform column structure.
6. **Journey ($1 + 1$) and Terminal Outcome ($= 2$):**
   - Rows 2 and 3 represent the developmental journey ($1 + 1$ or $a + b$).
   - Row 1 represents the goal, target, or harvest ($= 2$), associated with the low-to-high sound heard in *Ride of the Valkyries*.
   - Statement 23 explicitly locates this low-to-high sound as a **localized terminal punctuation mark** at the very tail end of an action (analogous to an animal finishing scratching an itch), rather than a continuous slope across the entire journey.
   - The author proposes representing the outcome at Point B as `bool = true` (win/harvest/success) or `bool = false` (disappointment/sad "aww" sound). No acoustic or emotional classification rule is established.

---

### Reading rules for future contributors

Statements 23 and 28–30 resolve the earlier misunderstandings. Read all 32 statements (Statements 1–30 for the current visual music machine, Statement 31 for future literature/AI research direction, and Statement 32 for future mathematical research direction), but use later author clarifications when an earlier interpretation conflicts. Preserve earlier original wording. The design requirements are agreed; mathematical and musical validation is not. Do not ask the author to repeat documented concepts or restart a settled architectural discussion. Resolve technical uncertainties through documented investigation only after experimental work is authorized.

---

## Section 2 — The Author's 32 Original Statements

The following 32 statements are drawn directly from the authoritative source file `music.txt`.
- **Statements 1–30:** Define the mathematical model, design requirements, and engineering scope for the current Visual Music Machine repository (Sections 3–9).
- **Statement 31:** Defines a proposed future research direction connecting literature, character movement, musical accompaniment, and subsequent repository application (Section 10).
- **Statement 32:** Defines a proposed future mathematical research direction investigating prime numbers, musical resolution, and potential relationships with number theory (Section 11).

Each statement is presented in three parts:
- **A. Original Statement — Author's Exact Words:** Copied verbatim without alterations, omissions, or spelling corrections.
- **B. Grammar-Corrected Version:** Rewritten for grammatical clarity while strictly preserving the author's meaning and terminology.
- **C. Interpretation — Author’s Design and Research Status:** A reading of the statement in light of later clarifications. Assistant hypotheses are explicitly labeled `"I guess ..."`.

---

### Statement 1

#### A. Original Statement — Author's Exact Words
> "with music if you use rows and columns. you have loops of sound that's repeated. then you have other sound that's repeated. they all fit into the time the sound is played. if the time the sound is played is split into columns then the row can hold the chunks of sound"

#### B. Grammar-Corrected Version
> With music, if you use rows and columns, you have loops of sound that repeat, alongside other sounds that repeat. All of them fit into the duration during which the sound is played. If the playback duration is divided into columns, then each row can hold those chunks of sound.

#### C. Interpretation — Author’s Design and Research Status
The author proposes arranging repeated and other sound chunks in horizontal rows, with columns representing time. The method of assigning sounds to rows remains open; a row is not necessarily an instrument, pitch register or character.

---

### Statement 2

#### A. Original Statement — Author's Exact Words
> "i was thinking of constant columns to show the time the music is played. then filling in the columns with sound that belongs in groups. then the single group goes through the row and columns and then it goes to a different group and there might be a single column that stays in the two groups maybe in a separate row where like math we join rows the row with the constant sound between groups stays in the columns with sound each loop and the next row is the group filling the columns with sound unique to the group. then you could have the row with the sound in every row be constant but the group be temporary for the time the group is played."

#### B. Grammar-Corrected Version
> I was thinking of constant columns to show the time during which music is played, and then filling those columns with sounds that belong in groups. A single group moves through the row and columns, and then transitions to a different group. A single column might stay constant between two groups—perhaps in a separate row where, like in mathematics, we join rows together. The row holding the constant sound between groups remains in the columns across each loop, while the next row contains groups filling the columns with sounds unique to that group. Thus, the row with sound in every column remains constant, while the groups are temporary for the duration they are played.

#### C. Interpretation — Author’s Design and Research Status
Temporary rows hold distinct sound groups. Constant Row 1 represents a connection between them; it need not be a continuously sounding note. Statements 28–30 specify the order of independent fitting, merger and transfer.

---

### Statement 3

#### A. Original Statement — Author's Exact Words
> "the constant sound could be the style or feeling scary or happy jaws in water or valkyries in the sky sound, not just a constant sound in every row. that binds the rows together."

#### B. Grammar-Corrected Version
> The constant sound could be the style or feeling—scary or happy, Jaws in water or Valkyries in the sky sound—not just a constant sound in every row. That binds the rows together.

#### C. Interpretation — Author’s Design and Research Status
The author proposes a shared style, feeling or identity that binds groups, not necessarily a repeated pitch. The structural merger is specified in Statements 28–30; whether it captures expressive identity is a separate unverified hypothesis.

---

### Statement 4

#### A. Original Statement — Author's Exact Words
> "i think the constant row is created by the temporary rows. the temporary rows create a linear graph line when the music is not blended with other kinds of musical styles but when its joined with multiple musical styles the constant graph line changes from linear to curved. this is why modern music is curved constant line but traditional rock music like led zeplin stairway to heaven or the beach boys or old fashioned music like that has a linear constant line and modern rap and music has a curved constant line. but to see how the musical rows that are temporary function to create this difference in the constant musical row idk how to do yet."

#### B. Grammar-Corrected Version
> I think the constant row is created by the temporary rows. These temporary rows create a linear graph line when the music is not blended with other kinds of musical styles; however, when multiple styles join together, the constant graph line shifts from linear to curved. This is why modern music has a curved constant line, whereas traditional rock music (such as Led Zeppelin's *Stairway to Heaven*, the Beach Boys, or older music) has a linear constant line, and modern rap and blended music have a curved constant line. Exactly how the temporary musical rows function to create this difference in the constant musical row, I do not know how to do yet.

#### C. Interpretation — Author’s Design and Research Status
The author hypothesizes that unblended and blended music differ in the straight or curved shape of constant Row 1. The named genres and pieces are illustrative examples, not established classifications. Statement 30 specifies the graph as the endpoint.

---

### Statement 5

#### A. Original Statement — Author's Exact Words
> "i think music that's able to go low to high is traditional, but a music that has to go low stay low on the time line to go high is a mixture of musical styles. counting columns and rows the traditional music can go low row to single column but a mixture of musical style has to go several columns to go as low. then you count the temporary rows to find the column count on how row to column low to high is measured."

#### B. Grammar-Corrected Version
> I think music that is able to move directly from low to high is traditional, whereas music that must stay low on the timeline before rising represents a mixture of musical styles. Counting columns and rows, traditional music can move from a low row across a single column, but a mixture of musical styles must traverse several columns to reach that depth. You then count the temporary rows to determine the column count for how the row-to-column progression from low to high is measured.

#### C. Interpretation — Author’s Design and Research Status
The author proposes comparing how many columns are involved in moving from low to high, including dwelling low before rising. No genre rule, definition of low, or metric is established. Statement 23 confines the low-to-high ending to the tail of an action.

---

### Statement 6

#### A. Original Statement — Author's Exact Words
> "classical music ride of  valkyries has the sound of low to high. the orchestrator swinging his stick would show that sound easily i think."

#### B. Grammar-Corrected Version
> Classical music, such as *Ride of the Valkyries*, has that low-to-high sound. A conductor swinging their baton would illustrate that sound easily, I think.

#### C. Interpretation — Author’s Design and Research Status
The author identifies *Ride of the Valkyries* as an illustrative reference for low-to-high sound and proposes conductor motion as a way to visualize it. No measured conductor trajectory or analysis of the composition is claimed.

---

### Statement 7

#### A. Original Statement — Author's Exact Words
> "the columns of time from low row to high row is made by the temporary rows. but the number of columns is not static its able to be changed by the temporary rows to fit the sound of the temporary rows. look at the temporary rows music is groups of sound that fit together, these create the columns that the row that is constant goes from low to high and because the columns are changed by the temporary rows one classical traditional column might be smaller than a mixed column made from modern music."

#### B. Grammar-Corrected Version
> The columns of time from low row to high row are created by the temporary rows. The number of columns is not static; it can be changed by the temporary rows to fit their sound. Looking at the temporary rows, music consists of groups of sound that fit together. These create the columns through which the constant row progresses from low to high. Because columns are refitted by the temporary rows, a classical or traditional column might be smaller than a mixed column in modern music.

#### C. Interpretation — Author’s Design and Research Status
Temporary rows determine the column structure of Row 1. Each temporary row first has its own uniform width; the merger produces uniform columns that fit both rows. Different songs can have different resulting widths or counts. No direction of the difference is established empirically.

---

### Statement 8

#### A. Original Statement — Author's Exact Words
> "the sound in the row is made from linked columns the beginning column the ending column hold the sound the columns fit the temporary rows together. these columns fit together to create the constant row column size."

#### B. Grammar-Corrected Version
> The sound within a row is formed from linked columns: the beginning column and ending column contain the sound, fitting the temporary rows together. These columns combine to establish the column dimensions of the constant row.

#### C. Interpretation — Author’s Design and Research Status
Sounds occupy spans within a row. The author proposes that the column systems of temporary rows fit together to establish Row 1. Individual sound onsets and offsets are not automatically Row 1 boundaries.

---

### Statement 9

#### A. Original Statement — Author's Exact Words
> "you should ask google antigravity for help coming up with a plan. first there is the temporary sounds that fit columns and these columns fit the constant row and constant row is compared to constant row to find the column different with less = linear and more = curved graph. but before all that we need to use the rows and columns and for that maybe we need to reuse the calculator project. to get the gui and rows and columns. just add a musical variation on it to plug in music to the rows and columns."

#### B. Grammar-Corrected Version
> You should ask Google Antigravity for help coming up with a plan. First, there are the temporary sounds that fit columns, and these columns fit the constant row. Constant row is then compared to constant row to find the column difference, with less meaning a linear graph and more meaning a curved graph. But before all that, we need to use the rows and columns, and for that maybe we need to reuse the calculator project to get the GUI and rows and columns, just adding a musical variation on it to plug in music to the rows and columns.

#### C. Interpretation — Author’s Design and Research Status
The author proposes a development plan: build a row-and-column interface, fit temporary rows, derive Row 1 and compare pieces. The calculator is a read-only reference at `17be078d`. A historical GUI exists, but the current four-stage architecture is not yet implemented and validated.

---

### Statement 10

#### A. Original Statement — Author's Exact Words
> "i think the rows are supposed to be many many columns wide and in those many columns we fill in the sounds hear from the music playing. the idea is the number of columns functions with the musical sheet music. i look at the rows now and they are not many columns and the columns are not aligned."

#### B. Grammar-Corrected Version
> I think the rows are supposed to be many, many columns wide, and across those many columns we fill in the sounds heard from the music playing. The idea is that the number of columns corresponds with the musical sheet music. Looking at the rows now, they do not have many columns, and the columns are not aligned.

#### C. Interpretation — Author’s Design and Research Status
The author wants enough columns to hold the sounds in the piece and to represent their alignment. Historical master-grid alignment is a baseline feature, not proof that the independently fitted row systems or their merger are solved.

---

### Statement 11

#### A. Original Statement — Author's Exact Words
> "the row 2 makes columns fit the music group. row 3 makes the columns refit the musical group. then row 1 fits rows 1 and 2 musical group. music 2 repeats the process making row 1 a different number of columns. in both music songs the columns fit rows 1, 2, 3, but not across music songs. this way you can measure the linear and curved by seeing the traditional vs the non-traditional/modern, to see the column number reasoning the columns fit together across constant rows but they don't share the linear or curved structure."

#### B. Grammar-Corrected Version
> Row 2 creates columns to fit its musical group. Row 3 then refits the columns to fit its own musical group. Then Row 1 fits the musical groups of Rows 2 and 3 [clarified by the author in Statements 28–30; original statement retained]. Song 2 repeats the process, giving its Row 1 a different number of columns. In both songs, the columns fit Rows 1, 2, and 3, but not across different songs. This way you can measure linear versus curved by seeing traditional versus non-traditional/modern music, to see the column number reasoning where columns fit together across constant rows, but they do not share the same linear or curved structure.

#### C. Interpretation — Author’s Design and Research Status
Statements 28–30 resolve the intended order: independently fit Rows 2 and 3, merge their structures into uniform columns that fit both rows, then transfer the result into Row 1. Each piece establishes its own structure; no common cross-song width is imposed. The original row-number wording is preserved.

---

### Statement 12

#### A. Original Statement — Author's Exact Words
> "the idea is row 1 is constant and goes into different rows as row addition so the columns blend music together. then column numbers in rows 2 and 3 etc setup the column size for row 1. then to show the difference between modern and classical traditional rock music, vs modern music you measure to see if the columns in the modern are more to connect to the old. the curved has more on the lower row hence it has more columns connecting to the row vs the traditional that goes in linear."

#### B. Grammar-Corrected Version
> The idea is that Row 1 is constant and goes into different rows through row addition, so the columns blend the music together. Then the column numbers in Rows 2, 3, and so on set up the column size for Row 1. Then, to show the difference between modern and classical traditional rock music versus modern music, you measure to see whether the columns in the modern music are more numerous to connect to the old. The curved music has more on the lower row; hence, it has more columns connecting to the row, compared to traditional music, which proceeds in a linear way.

#### C. Interpretation — Author’s Design and Research Status
The author proposes that lower-row dwelling involves more connecting columns in curved music. The temporary rows determine Row 1 through the merger, not through a union of event boundaries. This proposed relationship remains untested.

---

### Statement 13

#### A. Original Statement — Author's Exact Words
> "its the meaning of linear which grows from the row and column and is formed from the groups of sounds fitting columns together to form the structure of the row 1 that is the sound carried from row to row."

#### B. Grammar-Corrected Version
> It is the meaning of linearity that emerges from the rows and columns, formed by sound groups fitting columns together to establish the structure of Row 1, which represents the sound carried from row to row.

#### C. Interpretation — Author’s Design and Research Status
The author proposes that linearity emerges from how sound groups and their columns fit together to form Row 1. The intended endpoint is the 2D graph in Statement 30; its coordinate mapping and shape test remain open.

---

### Statement 14

#### A. Original Statement — Author's Exact Words
> "the sound in a group is distinct from a different sound in a group but they share something from the row 1 that changes the music somehow. i think the fact that row one can change the music to go low to high. without row 1 the groups don't have a unique id to go from low to high like ride of the valkyries.you have one part of ride of the valkyries and another but there is no low to high and then the song is lost but with low to high you have the song."

#### B. Grammar-Corrected Version
> The sound in one group is distinct from the sound in another group, but they share an underlying element from Row 1 that shapes the music. I think it is the fact that Row 1 enables the music to progress from low to high. Without Row 1, the individual groups lack a cohesive identity to move from low to high as in *Ride of the Valkyries*. You can have one part of *Ride of the Valkyries* and another part, but without that low-to-high progression, the identity of the song is lost. With the low-to-high progression, you have the song.

#### C. Interpretation — Author’s Design and Research Status
The author proposes that distinct groups share an expressive identity associated with Row 1. Statement 23 specifies the low-to-high gesture at the tail end, not a gradual rise across the whole journey. A structural grid alone does not establish musical identity.

---

### Statement 15

#### A. Original Statement — Author's Exact Words
> "the sound before is low its like the whirring sound imaging a duck running on water then as the duck takes flight that is the high sound."

#### B. Grammar-Corrected Version
> The sound before is low, like a whirring noise—imagine a duck running across water—and then, as the duck takes flight, that is the high sound.

#### C. Interpretation — Author’s Design and Research Status
The duck running on water and taking flight is the author’s analogy for the low sound followed by the high sound. Read with Statement 23, the lift-off illustrates the ending. No pitch-register rule is inferred from the analogy.

---

### Statement 16

#### A. Original Statement — Author's Exact Words
> "it looks like the columns are different sizes on different rows. and not all the same size and fit into the music they describe. the columns fit the entire group of sound in the song and then multiple groups fit together and this is how they form the contstant row 1 that blends into the rows 2 and 3 etc by being able to go from low to high sound similar to a duck running on water then with a whirrring foot on water sound to flapping in the air and flying sound similar to the ride of the valkyries sound."

#### B. Grammar-Corrected Version
> It looks as though the columns have different widths in different rows, rather than all having the same size, and that they fit the music they describe. The columns should fit the entire group of sounds in the song, and multiple groups then fit together. This is how they form the constant Row 1, which blends into Rows 2, 3, and onward by moving from low to high—similar to a duck running across water with a whirring foot-on-water sound before flapping into the air and taking flight, like the sound in *Ride of the Valkyries*.

#### C. Interpretation — Author’s Design and Research Status
The author distinguishes column sizes across rows and connects their fitting to the constant row and the duck-flight analogy. Statement 29 clarifies uniformity within each temporary row; Statement 30 specifies the merged uniform output and terminal graph.

---

### Statement 17

#### A. Original Statement — Author's Exact Words
> "look at the difference in column size for master column width. i think your not using a row and column you can fill in with the difference column size. counting column in row like base counting system 0 to 9, over and over to make one column width. and repeating this to make different songs column width for all columns the same size. instead i think your using one column and trying to resize it."

#### B. Grammar-Corrected Version
> Look at the difference in column size for the master column width. I think you are not using a row and column system that you can fill in with the different column sizes. Count columns in a row like a base counting system from 0 to 9, over and over, to make one column width, and repeat this to make different songs' column width, with all columns being the same size. Instead, I think you are using one column and trying to resize it.

#### C. Interpretation — Author’s Design and Research Status
The author proposes counting equal fundamental cells using repeated labels 0–9 instead of stretching a single column. The repeating labels are not unique time coordinates. Distinguish the reference cell from the native uniform columns and the merged uniform columns.

---

### Statement 18

#### A. Original Statement — Author's Exact Words
> "did you rewrite your ideas before where the width was different to now the width is the same? the idea is the width is what groups together left to right in the row to fit the songs group sound, then you take that row of columns and a new row with different column width but both rows share the same fundamental column size making the two columns width. you have one row be a width column like 4 and another row with a width column of 3 and then you take the size 4 column and make it to size 3 column but that might not fit the sound so you make it work so the two columns share a same column design but they fit the song group that is a different length. then these multiple rows make up the top row the constant row column width that fits all rows. does that make sense?"

#### B. Grammar-Corrected Version
> Did you rewrite your earlier ideas, where widths were different, so that now all widths are forced to be identical? The idea is that fundamental cells group together from left to right within a row to accommodate a song's group sound. When you take that row and add a new row with a different group width, both rows still share the same fundamental column size. For instance, one row has a group width of 4 units, and another row has a group width of 3 units. Forcing a size-4 group into a size-3 group would distort the sound; instead, both rows share the same fundamental column design while fitting groups of different lengths. These multiple rows then determine the column structure of the top constant Row 1, which reconciles all rows. Does that make sense?

#### C. Interpretation — Author’s Design and Research Status
The author illustrates different row widths of 4 and 3 units using a shared fundamental reference design. Neither row is forced into the other’s width. This example does not select a merger algorithm. The historical boundary-union calculation is retained separately in Section 3 and is not the intended merged uniform grid.

---

### Statement 19

#### A. Original Statement — Author's Exact Words
> "fyi i think sound especially music fits into intervals the person can speak and breath. if you measure the time of breath and speaking and estimate how that is being conveyed to the listener you might be able to group sound better."

#### B. Grammar-Corrected Version
> For your information, I think sound—especially music—fits into intervals during which a person can speak and breathe. If you measure the duration of breathing and speaking, and estimate how that is conveyed to the listener, you might be able to group sounds more effectively.

#### C. Interpretation — Author’s Design and Research Status
The author hypothesizes that speech and breathing intervals could help identify groups of sound. Rest detection in synthetic passages does not measure human respiration or establish listener segmentation.

---

### Statement 20

#### A. Original Statement — Author's Exact Words
> "if you imagine the breathing speech time fitting in a doll going from point a to point b this might be the duration of the music being expressed as a group."

#### B. Grammar-Corrected Version
> If you imagine the duration of breathing and speech fitting into an animated doll moving from Point A to Point B, this might represent the duration of the music being expressed as a group.

#### C. Interpretation — Author’s Design and Research Status
The author proposes that the duration of speech and breathing might correspond to the time needed for a character to move from Point A to Point B. This is a possible sound-group duration model, not an established physical law.

---

### Statement 21

#### A. Original Statement — Author's Exact Words
> "yes, as dolls move and are animated they are given a band to play music to them to enhance the effect being displayed. if you can find the doll you can be sure the music that portrays them is near there and ends when the doll has move to point b or done what they set out to do maybe have a conversation."

#### B. Grammar-Corrected Version
> Yes, as dolls move and are animated, an accompanying band plays music for them to enhance the action being displayed. If you identify the doll, you can be sure the music portraying them is closely aligned, ending when the doll has moved to Point B or accomplished what they set out to do, such as having a conversation.

#### C. Interpretation — Author’s Design and Research Status
The author proposes that musical accompaniment aligns with the animated character’s action and concludes at its goal. A character-to-row assignment or automatic detection method is not yet specified.

---

### Statement 22

#### A. Original Statement — Author's Exact Words
> "maybe the low to high sound marks the end of the doll going from point a to b or the music playing for the doll there. then there is a association with low to high being in the constant row 1, and then rows 2 and 3 might be point a to point b that fixes row 1."

#### B. Grammar-Corrected Version
> Maybe the low-to-high sound marks the conclusion of the doll moving from Point A to Point B, or the end of the music playing for the doll at that point. There is an association with low-to-high motion existing in the constant Row 1, while Rows 2 and 3 might represent the journey from Point A to Point B that establishes Row 1.

#### C. Interpretation — Author’s Design and Research Status
The author tentatively associates Rows 2 and 3 with the journey and Row 1 with the ending. Statement 23 explicitly clarifies that low-to-high is a terminal gesture rather than a rise across the whole journey.

---

### Statement 23

#### A. Original Statement — Author's Exact Words
> "no, the low to high is at the tail end of the music. it signifies the end of the music playing for the doll. then you start over at the group a sound playing into group b sound playing that blends into the end of the doll action that is the low to high sound. if you see a animal bite a itch like a cat they jerk at the itch they nibble on it then they are done. like that."

#### B. Grammar-Corrected Version
> No, the low-to-high sound occurs at the tail end of the music. It signifies the conclusion of the music playing for the doll. You then start over: the Group A sound plays and transitions into the Group B sound, which blends into the completion of the doll's action marked by that low-to-high sound. For example, when an animal reacts to an itch, such as a cat: it jerks toward the itch, nibbles on it, and then it is done. It is just like that.

#### C. Interpretation — Author’s Design and Research Status
This author correction governs the design: Group A leads into Group B, then the low-to-high gesture marks the end of the action. The process can restart for another action. The gesture’s detection algorithm and duration are not yet defined.

---

### Statement 24

#### A. Original Statement — Author's Exact Words
> "is the music in rows 2 and 3 repeating to show motion from point a to point b. 1 + 1 is 2. the logic translates to sound. the 2 is low to high, the 1 and 1 is what leads to the high of 2 low to 2 at = 2. if not 1 and 1 then a + b = 2 the high from low to high is 2. make up something for a and b."

#### B. Grammar-Corrected Version
> Is the music in Rows 2 and 3 repeating to show motion from Point A to Point B? $1 + 1 = 2$. The logic translates to sound. The '2' is the low-to-high sound; the '1 + 1' is what leads to the high of 2 (from low to 2 at '= 2'). If not $1 + 1$, then $a + b = 2$, where the high from low to high is 2. Make up something for $a$ and $b$.

#### C. Interpretation — Author’s Design and Research Status
The author uses 1 + 1 = 2 or a + b = 2 as an analogy: the operands describe the journey and the result describes the terminal low-to-high sound. This is not a numerical equation for column width or an acoustic law. I guess two stages of a task or two dialogue turns could serve as candidate examples of a and b.

---

### Statement 25

#### A. Original Statement — Author's Exact Words
> "the sound of 1 and 1 is a journey from point a to point b. the = 2 is the fruit the harvest the win of getting to point b. it is a bool = true. but if its bool = true then some sad songs could also be bool = false to show getting to point b results in a sad note. like the aww sound."

#### B. Grammar-Corrected Version
> The sound of $1 + 1$ is a journey from Point A to Point B. The '= 2' is the fruit, the harvest, the win of getting to Point B. It is a Boolean `true`. But if it is a Boolean `true`, then some sad songs could also be a Boolean `false` to show that getting to Point B results in a sad note, like the 'aww' sound.

#### C. Interpretation — Author’s Design and Research Status
The author proposes Boolean outcomes: reaching the goal with success can be represented as true, while disappointment can be represented as false. The musical expression of either outcome remains an open hypothesis; no fixed pitch, contour or emotion rule is established.

---

### Statement 26

#### A. Original Statement — Author's Exact Words
> "maybe the good ending is linear low to high and the sad is curved low to high. you can start a track race equal to everyone but end way behind and be curved low to high at the end but linear at the start and during training."

#### B. Grammar-Corrected Version
> Maybe the good ending is a linear low-to-high, and the sad ending is a curved low-to-high. You can start a track race equal to everyone, but end up way behind and be curved low-to-high at the end, even if you were linear at the start and during training.

#### C. Interpretation — Author’s Design and Research Status
The author tentatively connects a good ending with linear low-to-high and a sad ending with curved low-to-high, using a race analogy. Both endings may be low-to-high. This is not a rule that geometric curvature determines emotion.

---

### Statement 27

#### A. Original Statement — Author's Exact Words
> "the idea was the same thing was being expressed but the point a and b created different column sizes that shows the linear from curved low to high."

#### B. Grammar-Corrected Version
> The idea was that the same thing was being expressed, but Point A and Point B created different column sizes, which distinguishes linear from curved low-to-high movement.

#### C. Interpretation — Author’s Design and Research Status
The author clarifies that the same thing can be expressed with different column sizes formed by the journey. The resulting distinction is linear versus curved low-to-high. Uniformity within each temporary row remains required; neither uneven group durations nor width ratios alone establish graph curvature. The graph is not defined as a pitch-centroid plot.

---

### Statement 28

#### A. Original Statement — Author's Exact Words
> "row 2 and 3 fit together first using columns that divide into each row music group evenly. the columns uniform in size fit the row 2, then row 3 then they merge so the uniform column size fits rows 2 and 3 then this uniform column size goes into row 1 the constant row size. the row 2 and 3 is the point a and b the 1 plus 1 then the row 1 is the goal target the sum of 1 and 1 it is the low to high crescendo heard in ride of the valkyries song."

#### B. Grammar-Corrected Version
> Rows 2 and 3 fit together first, using columns that divide evenly into each row's musical groups. The uniform-sized columns fit Row 2, then Row 3. They merge so that the uniform column size fits both rows, and this uniform column size then goes into Row 1, the constant row. Rows 2 and 3 represent Points A and B, the 1 plus 1. Row 1 represents the goal or target, the sum of 1 and 1: the low-to-high crescendo heard in *Ride of the Valkyries*.

#### C. Interpretation — Author’s Design and Research Status
The author specifies the sequence: fit the temporary rows, merge them into uniform columns fitting both, and transfer those columns into Row 1. Statement 29 clarifies that each row first has its own internally uniform column structure. The journey/result analogy associates Row 1 with the terminal low-to-high sound.

---

### Statement 29

#### A. Original Statement — Author's Exact Words
> "no, i said the rows 2 and 3 each have their own unique set of uniform columns that fit the entire set of sounds in the row. not that the column size is random large or small in the rows 2 and 3 and row 1 fits a uniform column size to fit both rows. the rows 2 and 3 fit together first using each of their uniform column size then this translates into the row 1."

#### B. Grammar-Corrected Version
> No, I said that Rows 2 and 3 each have their own unique set of uniform columns that fit the entire set of sounds in the row. I did not mean that the column sizes in Rows 2 and 3 vary randomly between large and small, or that Row 1 uses a uniform column size to fit both rows. Rows 2 and 3 fit together first, using their respective uniform column sizes, and this then translates into Row 1.

#### C. Interpretation — Author’s Design and Research Status
The author corrects earlier assistant interpretations: each temporary row has its own internally uniform column size fitted to its entire set of sounds. The rows fit together using their respective structures before translating into Row 1. This rejects Row 1 imposing a common width before the merger, not the uniform merged output clarified in Statement 30.

---

### Statement 30

#### A. Original Statement — Author's Exact Words
> "row 2 uniform columns merges with row 3 columns both have uniform columns that fit both rows sounds. and these uniform columns that fits into rows 2 and 3 goes into row 1 to use for the row and column linear from row to column in a 2d graph showing linear. then that is the end. and this shows that the row 1 column size differs between music and one row and column in row 1 on linear is actually linear and one is curved low to high. "

#### B. Grammar-Corrected Version
> Row 2's uniform columns merge with Row 3's columns. Both have uniform columns that fit the sounds of both rows. These uniform columns, which fit Rows 2 and 3, then go into Row 1 to be used for the linear relationship from row to column in a two-dimensional graph. That is the end. This shows that Row 1's column size differs between pieces of music: the row-to-column relationship in Row 1 of one piece is actually linear, while in another it is curved from low to high.

#### C. Interpretation — Author’s Design and Research Status
The author specifies the complete intended endpoint: independently fit Rows 2 and 3, merge to produce uniform columns fitting both, transfer them into constant Row 1, and use Row 1’s row-and-column structure for the terminal 2D low-to-high graph. Different pieces can have different Row 1 column sizes. The author proposes a straight relationship in one piece and a curved relationship in another. The merger algorithm, coordinate mapping and classification test remain open.

---

### Statement 31

#### A. Original Statement — Author's Exact Words
> "i was thinking, if the doll moving from row to row to make the end of their movement in row 1 the down to up, the sum of addition, then that is given music to play along, what if books were given music. then you could id the doll and music algorithm and make new books which just moves dolls and play music that makes sense, first make a catalogue so new books made with new music is logical like previous books and music moving dolls around. then the lack of books for ai to use to learn from is fixed and ai can make books with music for ai to learn from and ai gets smarter. but that is after we get this program running and then maybe that is what we do in the next repository. an idea for the future when this project gets finished."

#### B. Grammar-Corrected Version
> I was thinking that if a doll moves from row to row, completing its movement in Row 1 with the progression from low to high, representing the sum of addition, and music is played to accompany that movement, then what if books were also given music? We could identify the algorithm connecting the doll's movement and the music, and then create new books in which the dolls move and the accompanying music makes logical sense. First, we would create a catalogue so that new books made with new music would follow logical relationships similar to those found in previous books, their music, and the movements of their dolls. This could address the shortage of books available for AI to learn from. AI could create new books accompanied by music for AI to learn from, potentially allowing AI to become smarter. However, this would come after we get the current program running. Perhaps this is what we could investigate in the next repository. It is an idea for the future, once the current project is finished.

#### C. Interpretation — Author’s Design and Research Status (Joint Agreement: ChatGPT & Google Antigravity)
The author outlines a proposed future research direction connecting narrative literature, character movement, musical accompaniment, catalogue-based algorithmic synthesis, and artificial intelligence training. The character journey across Rows 2 and 3 reaching completion in Row 1 ($A + B = 2$) is extended conceptually to literary actions as a journey-and-result model rather than an established numerical algorithm. The author proposes establishing a catalogue of verified narrative and musical relationships as an empirical reference collection before generating new stories, and hypothesizes that verified synthetic pairs could serve as training material for AI learning.

**Scope and Boundary:** Statement 31 does not modify the current four-stage musical architecture, does not add a 25th engineering job, and does not alter the current 24-job engineering roadmap. Implementation is deferred to a future repository following the completion and author acceptance of the current 24-job music machine.

---

### Statement 32

#### A. Original Statement — Author's Exact Words
> "IF THE REIMANN HYPOTHESIS uses prime numbers. if the end point from point a to b = 1, 1 point the end point, and the low to high in row 1 is the columns that can't be divided by anything but itself then row 1 low to high is like the prime number. the rows 2 and 3 idk how they would fit the riemann hypothesus though but this is just a thought while we wait for google antigravity to finish.
> 
> i wrote to chatgpt the idea of the reimann hypothesus. the idea of the prime number being row 1 columns that make the linear 2d line on the graph, and that row 1 starts when rows 2 and 3 get the doll to the finish line the finish line can be the number 1 that a prime number can be divided by 1 and itself. the 1 and the low to high share the same spot and so act like a prime number, but how would the rows 2 and 3 fit the riemann hypothesus?"

#### B. Grammar-Corrected Version
> Since the Riemann hypothesis concerns prime numbers, I was thinking about whether it might relate to the musical architecture.
> 
> If the endpoint of the journey from Point A to Point B is represented by 1, meaning one endpoint, and the low-to-high movement in Row 1 consists of a number of columns that cannot be divided evenly except by 1 and itself, then the terminal movement in Row 1 might have a property comparable to a prime number.
> 
> I do not yet know how Rows 2 and 3 would fit into the Riemann hypothesis. This is an exploratory thought while Google Antigravity finishes the current engineering work.
> 
> The idea I discussed with ChatGPT is that the columns in Row 1, which form the linear two-dimensional line on the graph, might represent a prime-number structure.
> 
> The terminal movement in Row 1 begins when Rows 2 and 3 bring the doll to the finish line. The finish line can be represented by the number 1, which is one of the two positive divisors of a prime number.
> 
> The endpoint represented by 1 and the terminal low-to-high movement share the same location. Perhaps their relationship could be comparable to the relationship between a prime number and its two positive divisors, 1 and itself.
> 
> However, how would Rows 2 and 3 fit into the Riemann hypothesis?

#### C. Interpretation — Author’s Design and Research Status (Joint Agreement: ChatGPT & Google Antigravity)
The author proposes an exploratory mathematical hypothesis investigating whether the terminal musical resolution in Row 1 possesses structural properties analogous to prime numbers, and whether multi-voice accompaniment relates to number theory.

1. **Shared-Location Relationship and Divisor Analogy:** The author clarifies that the finish line (represented by $1$, marking Point B) and the beginning of the terminal low-to-high progression in Row 1 share the exact same location ("the same spot"). The author compares this co-location to the mathematical property that a prime number $p$ is divisible by only two positive integers: $1$ and itself ($D(p) = \{1, p\}$).
2. **Distinction of Quantities:** The interpretation distinguishes:
   - The single endpoint or completed action ($1$).
   - The conceptual narrative finish line where Rows 2 and 3 conclude and Row 1 begins, without assuming that a spatial coordinate system has already been established.
   - The observed terminal column count ($N_1$), reserving $p$ for a count established as prime.
   - The continuous uniform column widths ($w_2, w_3, w_{\text{merged}}$).
   - Musical indivisibility (an atomic, non-factorable musical gesture) from formal arithmetic primality.
   - The interaction of Rows 2 and 3 (analyzing factors, divisibility, and rhythmic alignment in appropriate integer units, without assuming that coprimality after ratio reduction indicates a unique musical property).
   - The Riemann zeta function $\zeta(s)$ and its non-trivial zeros.
3. **No Demonstrated Equivalence:** There is currently no demonstrated mathematical equivalence between the Riemann zeta function $\zeta(s)$ and the 2D row-to-column graph. The hypothesis remains an open empirical research question to be investigated after the music machine is operational.
4. **Scope and Boundary:** Statement 32 describes an exploratory thought. It does not modify the current four-stage musical architecture (Statements 28–30), does not add a 25th or 26th engineering job, and does not alter the current 24-job engineering roadmap. Implementation and empirical cataloguing remain deferred to future research after the completion and acceptance of the current 24-job music machine.

---

## Section 3 — Shared Mathematical Model

### 1. The Four-Stage Architecture (Statements 28–30)
```
[Stage A: Independent Uniform Row Fitting]
Row 2: Uniform w2 fitted to entire Row 2 sound set (e.g., 4u)
Row 3: Uniform w3 fitted to entire Row 3 sound set (e.g., 3u)
                      |
                      v
[Stage B: Merger into Uniform Columns]
Rows 2 and 3 merge into uniform columns that fit both rows (e.g., w_merged)
                      |
                      v
[Stage C: Transfer to Constant Row 1]
Row 1 inherits the merged uniform column structure
                      |
                      v
[Stage D: Two-Dimensional Row-to-Column Graph]
Row 1 uses the row-and-column grid to plot the low-to-high trajectory:
  - Intended outcome: linear or curved terminal low-to-high relationship
  - Coordinate mapping, axes and shape test: not yet established
```

**Design versus algorithm:** The output is a uniform merged column structure, not irregular boundary slices. The independently fitted native structures must be retained as inputs; Row 1 receives the result rather than setting the inputs. No GCD, LCM, harmonic mean, width difference or other operation is selected as the general musical merger. “Fit” must ultimately be defined and verified against the sounds, not just against two supplied widths. A uniform horizontal grid alone cannot determine whether a plotted relationship is straight or curved. I guess column index and a low-to-high row coordinate could be investigated as axes; pitch register is not an agreed definition of that coordinate.

### 2. Fundamental Reference Grid (Statement 18)
- Within a piece, time may be represented against equal-duration intervals of duration $u \in \mathbb{R}^+$ (e.g., $100.0\text{ ms}$).
- These fundamental cells serve as analytical reference columns, not physically indivisible musical quanta.
- Display coordinates cycle cyclically through `0, 1, 2, ..., 9, 0, 1...` ($L(n) = n \pmod{10}$).
- For a selected reference grid, cells remain uniform and are not stretched to fit individual sounds. The reference width u, native widths w2 and w3, and merged width w1 are distinct roles, even if numerical values happen to coincide. Fractional spans relative to u are permitted; exact source timing is retained.

### 3. Preservation of Source Musical Timing
- Original MIDI ticks and rational tempo maps (`Fraction`) are preserved as exact source ground truth.
- Continuous floating-point timestamps are derived coordinates; floating-point millisecond representations are maintained without destructive grid snapping.
- Notes that start or end between fundamental cell borders retain their authentic continuous timings.

### 4. Historical Baseline Reference (`ad3a9d3`) — Retained for Comparison Only
- In historical Milestone 4A, a boundary union was tested:
  $$B = \bigcup_{r \ge 2} \left( \bigcup_{i} \{ \text{start}(G_{r, i}), \text{end}(G_{r, i}) \} \right)$$
- For regular 4-unit groups in Row 2 and regular 3-unit groups in Row 3 over a 12-unit interval:
  - Row 2 boundaries: $\{0, 4, 8, 12\}$
  - Row 3 boundaries: $\{0, 3, 6, 9, 12\}$
  - Historical composite boundaries: $\{0, 3, 4, 6, 8, 9, 12\}$
  - Historical composite segment widths: $[3u, 1u, 2u, 2u, 1u, 3u]$
- **Important Mathematical Note:** This historical boundary union yielded *non-uniform* slices ($[3, 1, 2, 2, 1, 3]$). It is preserved strictly as a historical comparison control. It is **not** the uniform merged column structure specified in Statements 28–30.

---

## Section 4 — Research Hypotheses

The following are the author’s research hypotheses, not proven axioms. Experiments to evaluate them are currently suspended:

1. **Physiological and Narrative Grouping:** The author proposes that musical groups reflect the natural duration of human breathing and speech cadence, scaled to provide the time needed for animated characters to complete actions from Point A to Point B.
2. **The Terminal Low-to-High Gesture:** The low-to-high sound is a localized terminal punctuation mark at the tail end of an action, signaling arrival at Point B.
3. **The $1 + 1 = 2$ Arithmetic of Song:** Rows 2 and 3 represent the developmental journey ($1 + 1$ or $a + b$), while the terminal gesture represents the outcome ($= 2$).
4. **Boolean Outcomes:** The author proposes representing successful arrival at Point B as `bool = true` (the harvest/win), whereas disappointment evaluates to `bool = false` (a sad note or "aww" sound). The musical manifestation of these outcomes is an open question, not a fixed pitch rule.
5. **Row 1 Column Structure and the Terminal 2D Graph (Linear vs. Curved):** The author proposes that the uniform columns resulting from the merger of temporary rows fit into Row 1, and that Row 1's column size differs across pieces of music. The row-to-column relationship at the low-to-high ending is straight in one piece and curved in another.
   - *I guess the mapping from fitted columns to graph coordinates may reveal a measurable difference between the two shapes. No definitive coordinate mapping, formula, or threshold has been agreed yet.*
   - *Distinguish geometric shape from musical perception and emotional outcomes; do not assume that irregular durations, column counts or ratios alone establish curvature.*

---

## Section 5 — Experiments and Verification

This section records historical work, not proof of the current architecture. The 91-test published baseline and its five standalone scripts were independently run by ChatGPT in an earlier review. The additional 15 tests and local experimental sources have been reported by Antigravity but not independently reproduced. Documentation review does not require running experiments.

### 1. Completed Baseline Modules (Historical Checkpoint `ad3a9d3`)
- `music_model/timeline.py`: Dynamic column derivation and active row tracking.
- `music_model/midi_importer.py`: Pure-Python SMF Type 0/1 MIDI parser with rational tempo map arithmetic.
- `music_model/passage_format.py`: Lossless JSON passage interchange format.
- `music_gui/timeline_canvas.py`: Multi-row Tkinter visual canvas with unified master column alignment.
- **Automated Tests:** 91 baseline tests passing.

The baseline demonstrates historical event-boundary refitting and visualization; it has not been shown to implement Statements 29–30.

### 2. Milestone 4A: Fundamental Column Units (Verified Historical Baseline)
- `verify_group_units.py`: Standalone mathematical proof modeling Statement 18:
  - 12 uniform fundamental cells with cyclic `0–9` indexing.
  - Multi-unit sound groups ($4u$ and $3u$).
  - Derived historical boundary-union segments (not current Row 1) ($[3u, 1u, 2u, 2u, 1u, 3u]$).
  - Preservation of continuous off-grid note timings.

### 3. Milestone 5A: Sifter Discovery Benchmark (Locally Reported; Independent Source Review Pending)
- `music_model/group_discovery.py` & `verify_group_discovery.py`:
  - **4 Candidate Sifters:** Sifter A (Breath/Rest), Sifter B (Motoric Rhythm), Sifter C (Melodic Contour), Sifter D (Cross-Row Hand-off).
  - **2 Controls:** Control 1 (Fixed-Width Slicing) and Control 2 (Fair 100-seed Monte Carlo Random Baseline matching exact sifter boundary counts).
  - **Maximum-Cardinality 1-to-1 Bipartite Matching:** Augmenting-path algorithm provably finding maximum true positives without greedy blocking.
  - **Internal Boundary Benchmark:** Evaluates strictly internal boundaries ($0 < t < T$), eliminating artificial score inflation from endpoint matching:
    - *Passage 1 (Synthetic Orchestral Duck Flight, $N=4$ internal refs (6 including passage edges), $\tau = \pm 60\text{ ms}$):* Sifter B (Motoric) had internal precision $66.7\%$, recall $50.0\%$, $F_1 = 0.571$ vs. 100-seed random baseline $0.089 \pm 0.150$. *(Factual correction 2026-11-27, values recomputed by `verify_group_discovery.py`: previously stated as $N=6$, precision $50.0\%$, recall $66.7\%$, random baseline $0.125 \pm 0.119$.)*
    - *Passage 2 (Contrapuntal Non-Symmetric Phrasing, $N=6$ internal refs, $\tau = \pm 60\text{ ms}$):* Sifter A (Breath/Rest) had internal precision $100.0\%$, recall $100.0\%$, $F_1 = 1.000$ vs. 100-seed random baseline $0.217 \pm 0.158$.
    - *Passage 3 (Negative Control, $N=0$ internal refs):* Sifters A, B, C, D discovered 0 false internal boundaries (passage-level zero false alarms, $FP = 0$), while Fixed-Width (400ms) produced 3 false boundaries.
  - **Sub-Unit Display:** Reported formatting of fractional spans (floating-point values are approximate); $50\text{ ms}$ intervals display cleanly as `(0.50u) [Sub-Unit < 1u]`.
- **Automated Tests:** 15 unit tests in `tests/test_group_discovery.py` passing in $0.004\text{ s}$. Total local project test suite: **106/106 tests reported passing by Antigravity**.

---

### 4. Standalone Row Merger Experiment 1 (reported before suspension)

Antigravity reported that `verify_row_merger.py` exited with code 0. The source has not been supplied for independent review. In the constructed 1200 ms example, native widths 400 ms and 300 ms were supplied, not discovered from entire sound sets. GCD = 100 ms is a valid common subdivision for these aligned widths; LCM = 1200 ms is a common enclosing cycle, a different kind of fit. The harmonic mean (approximately 342.857 ms) does not divide both widths; historical boundary union produces unequal slices. These are arithmetic observations, not selection of the general musical merger.

Both synthetic trajectories used the same 100 ms grid (12 columns), with reported linear-fit R² values 0.5583 and 0.4196. Both remained low for most of the passage. This is a same-grid control, not evidence that different Row 1 widths produce different graph shapes, and not an analysis of authentic *Ride of the Valkyries*. R² is not itself a curvature classifier. The experiment is retained without further work during the documentation suspension.

---

## Section 6 — Project Roadmap

In accordance with author instructions, all experimental development is suspended until the comprehensive README documentation review is fully approved. For the complete, permanent start-to-finish implementation plan, see **Section 8 — Complete Start-to-Finish Engineering Job List** and **Section 9 — Statement Traceability, Job Completion Records, and Final Application Acceptance**.

### Stage 1: Documentation Consolidation & Review (Active Priority)
- [x] Preserve all 31 original author statements verbatim.
- [x] Review grammar-corrected statements against the source; original wording governs any ambiguity.
- [x] Review all assistant interpretations and eliminate contradictions with Statements 28–30.
- [x] Clearly segregate historical baseline code from the current architectural design.
- [x] Review this consolidated revision and obtain final author approval.
- [x] Publish the agreed, consolidated README using only author-approved Git actions.
- [ ] Obtain separate author authorization before resuming any experimental work.

### Stage 2: Independent Uniform Row Structures & Merger Research (Suspended Pending Documentation Approval)
- [ ] Define how each row’s uniform width is fitted to its entire sound set; record native widths and preserve source timing.
- [ ] Define what counts as fitting both rows; investigate candidate mergers with exact and off-grid timing, offsets, rests and crossing events.
- [ ] Transfer merged uniform columns into experimental Row 1.
- [ ] Implement the 2D row-to-column graph displaying the terminal low-to-high progression.
- [ ] Define graph coordinates and shape criteria before classifying passages; distinguish geometry, musical perception and emotion.
- [ ] Compare independently processed pieces; retain identical-event annotation controls and audible-timing controls, document duration, tempo, number of rows, reference unit and sampling differences. Use straight and curved mathematical controls separately from music-derived results.
- [ ] Preserve failed candidates and verify sources and outputs independently.

### Stage 3: Two-Doll Storyboard Benchmark (Suspended)
- [ ] Model conversational turn-taking and physical hand-offs between two animated characters.
- [ ] Measure cross-row boundary alignment against character action completion.

### Stage 4: Boolean Outcome and Emotional Ending Benchmark (Suspended)
- [ ] Implement comparative tests evaluating `bool = true` vs. `bool = false` terminal cadences across varying action contexts.
- [ ] Conduct empirical listening trials testing listener perception of linear vs. curved pacing.

---

## Section 7 — Research Rules and Preservation

To maintain scientific integrity across all human and AI contributors, the following principles are mandatory:

1. **Preserve the Author's Words:** The author's original words in `music.txt` are the permanent foundation of the project. They must never be altered, silently corrected, or omitted.
2. **Explicit Labeling of Guesses:** Any interpretation, hypothesis, or speculative extrapolation by an AI assistant must be explicitly prefixed with `"I guess ..."` (or `"i guess ..."`), keeping hypotheses strictly separated from mathematical facts.
3. **Strict Separation of Repositories:** The Calculator repository (`%USERPROFILE%\PycharmProjects\calculator`) is permanently protected at commit `17be078d`. It must never be edited, staged, committed, or pushed.
4. **Preserve Validated Code & Zero Regression:** Preserve the 91-test historical baseline and the locally reported additional 15 tests. When implementation work is authorized, rerun applicable tests and standalone scripts, report exact results and independently verify new sources. Do not run experiments as a prerequisite to approving documentation.
5. **No Destructive Quantization:** Never alter, shift, or round raw MIDI ticks, tempo fractions, or continuous audio timestamps to force them onto visual display grids.
6. **Transparent Reporting of Controls:** When evaluating algorithms against controls, report both successes and failures honestly. Synthetic benchmarks must never be claimed to prove how all music works.
7. **No Unprompted Git Commits:** Do not stage, commit, or push changes without explicit authorization from the author.
8. **Accurate Tracking of Local Workspace State:** Acknowledge all untracked files honestly; do not claim the working tree is clean when local experimental or draft files are present.
9. **Documentation First Principle:** All experimental work remains suspended until documentation is approved and the author separately authorizes resumption. Do not modify production code during documentation work. Future assistants must read the README before interpreting the theory, distinguish source statements from their own guesses, and avoid asking the author to repeat settled concepts.


---

## Section 8 — Complete Start-to-Finish Engineering Job List

```
Status Legend:
[COMPLETED]          - Fully implemented, verified, and passing regression tests in the codebase.
[PARTIALLY COMPLETE] - Baseline or prototype component exists; requires formal research, expansion, or review.
[NOT STARTED]        - Planned engineering or research task; implementation has not yet begun.
[BLOCKED]            - Downstream task waiting on the resolution of an upstream research milestone.
```

### Phase 1: Input Ingestion & Transport Engine

#### `JOB-01`: Multi-Source Music Ingestion & Non-Destructive Event Model
- **Purpose:** Parse standard MIDI files and JSON passage files into discrete `SoundEvent` streams, preserving exact source MIDI ticks and rational tempo information without destructive quantization.
- **Relevant Statements:** 1, 8, 10, 18.
- **Predecessor Jobs:** None.
- **Existing Files Reused:** `music_model/sound_event.py`, `music_model/midi_importer.py`, `music_model/passage_format.py`.
- **Expected Deliverable:** Validated event ingestion pipeline outputting immutable `SoundEvent` objects.
- **Verification Procedure:** Run `tests/test_midi_and_passage.py` and `verify_midi_import.py`.
- **Completion Criteria:** Exact preservation of raw ticks and rational tempo maps; derived floating-point timestamps accurate within numerical tolerance ($\le 10^{-6}\text{ seconds}$); clean rejection of malformed files.
- **Current Status:** **[COMPLETED]** (Part of 91-test historical baseline).

#### `JOB-02`: Continuous Audio & Sheet Music Ingestion Specifications and Adapters
- **Purpose:** Define technical interface requirements and implement prototype adapters for ingesting recorded audio (via onset/pitch detection) and digital sheet music (MusicXML) without altering source timing, clearly distinguishing required production formats from exploratory adapters.
- **Relevant Statements:** 1, 3, 7, 18.
- **Predecessor Jobs:** `JOB-01`.
- **Existing Files Reused:** `music_model/sound_event.py`.
- **Expected Deliverable:** Research specification (`docs/audio_sheet_adapter_spec.md`) and prototype adapter modules (`music_model/audio_importer.py`, `music_model/musicxml_importer.py`) detailing supported formats, onset detection thresholds, pitch tracking limits, polyphony mapping, and explicit operational limitations.
- **Verification Procedure:** Unit tests comparing ground-truth synthetic audio onsets against detected timestamps; round-trip MusicXML timing validation.
- **Completion Criteria:** Clear specification of supported formats, polyphony handling, and known limitations; prototype adapters demonstrate reproducible onset extraction on test passages without destructive quantization; prototype adapters not claimed as completed production support.
- **Current Status:** **[COMPLETED]** (published in commit `9965050`; see `JOB_02_COMPLETION_RECORD.md`).

#### `JOB-03`: Real-Time Audio Playback & Synchronized Visual Transport
- **Purpose:** Implement real-time audio playback synchronized with an advancing visual playhead cursor on the timeline canvas.
- **Relevant Statements:** 1, 2, 8, 9.
- **Predecessor Jobs:** `JOB-01`.
- **Existing Files Reused:** `music_gui/timeline_canvas.py`, `music_gui/main_window.py`.
- **Expected Deliverable:** `music_gui/audio_playback.py` providing Start, Pause, Seek, and Loop transport controls.
- **Verification Procedure:** Automated callback timestamp tests and interactive manual playback validation across benchmark passages; playback latency measured by hardware/software loopback or timestamp delta logging.
- **Completion Criteria:** Playhead smoothly tracks audio; pause halts audio immediately without buffer overrun; engineering target of $\le 20\text{ ms}$ synchronization latency evaluated and documented as a performance target rather than an author requirement.
- **Current Status:** **[COMPLETED WITH DOCUMENTED LIMITATIONS]** (independently accepted 2026-11-26; see `JOB_03_COMPLETION_RECORD.md` and the remaining-limitations report `JOB_03_REMAINING_LIMITATIONS.md`). Physical acoustic synchronization is **unmeasured**: the ≤ 20 ms engineering target is documented but has not been established by acoustic measurement. A native access violation observed once during WAV import on 2026-11-26 remains **unresolved** (root cause not identified; not claimed eliminated).

---

### Phase 2: Sound Group Discovery

#### `JOB-04`: Sifter Discovery Engine for Recurring Loops & Melodic Phrases
- **Purpose:** Algorithmically evaluate candidate methods (including n-gram matching, interval contour sifting, and repetition detectors) to discover recurring sound groups and phrases across time, preserving comparison controls.
- **Relevant Statements:** 1, 2, 4, 10, 13, 14.
- **Predecessor Jobs:** `JOB-01`.
- **Existing Files Reused:** `music_model/group_discovery.py` (local untracked prototype).
- **Expected Deliverable:** `music_model/group_discovery.py` providing configurable `discover_sound_groups()` sifter algorithms alongside baseline comparison controls.
- **Verification Procedure:** Run `tests/test_group_discovery.py` and `verify_group_discovery.py`.
- **Completion Criteria:** Automated sifting evaluated against ground-truth repeated phrases; boundary indices reported transparently; existing 15 regression tests preserved as regression evidence (not proof of general discovery); candidate algorithms and limitations documented.
- **Current Status:** **[COMPLETED WITH DOCUMENTED LIMITATIONS]** (independently accepted 2026-11-27: Stage 2a input corrections, Stage 2b recurrence discovery `discover_sound_groups()` in `music_model/recurrence_discovery.py`, Stage 2c independent held-out validation; see `JOB_04_COMPLETION_RECORD.md` and the remaining-limitations report `JOB_04_REMAINING_LIMITATIONS.md`). Matching is **exact only**; polyphony without voice information is **unsupported**; contour is **weak evidence**; nested and incidental relationships are reported, not resolved; worst-case search time is **cubic** within configured search limits. Results establish tested mathematical relation correctness on controlled symbolic passages; **general musical phrase significance is unverified** and no universal musical recognition is claimed.

#### `JOB-05`: Acoustic Phrasing, Speech Cadence, & Breath Pause Discovery
- **Purpose:** Evaluate candidate classifiers for acoustic phrase boundaries, speech cadence pauses, and breathing intervals that delineate natural sound groups.
- **Relevant Statements:** 19, 20.
- **Predecessor Jobs:** `JOB-04`.
- **Existing Files Reused:** `music_model/timeline.py` (inter-event gap logic).
- **Expected Deliverable:** `music_model/phrase_boundary.py` implementing candidate pause classifiers with configurable, documented threshold ranges.
- **Verification Procedure:** Synthetic vocal passages with variable silent gaps tested against human-annotated speech and melodic cadences.
- **Completion Criteria:** Silence thresholds treated as exploratory candidates requiring empirical validation; natural phrase pauses classified without fragmenting tied notes; limitations documented.
- **Current Status:** **[NOT STARTED]**.

#### `JOB-06`: Storyboard Action & Animated-Character Turn-Taking Binding
- **Purpose:** Bind sound groups to physical character actions, conversational turn-taking, and character hand-offs based on the author's storyboard analogies.
- **Relevant Statements:** 15, 20, 21.
- **Predecessor Jobs:** `JOB-04`, `JOB-05`.
- **Existing Files Reused:** `music_model/sound_event.py` (metadata tags).
- **Expected Deliverable:** `music_model/storyboard_binding.py` supporting character action tagging, turn-taking state tracking, and cross-character transition hand-offs ($A \rightarrow B$).
- **Verification Procedure:** Multi-character test passage evaluating cross-character transition hand-offs and action-arc boundaries.
- **Completion Criteria:** Storyboard annotations cleanly bound to sound group intervals; character turn-taking states recorded without corrupting audio timestamps; annotations distinguished from automatically discovered actions.
- **Current Status:** **[NOT STARTED]**.

---

### Phase 3: Temporary Row Construction & Stage A Independent Column Fitting

#### `JOB-07`: Multi-Row Assignment & Allocation Engine
- **Purpose:** Allocate discovered sound groups into temporary horizontal rows (Row 2, Row 3, and higher temporary rows as musical density demands) while maintaining event integrity.
- **Relevant Statements:** 1, 2, 7, 8, 11, 14.
- **Predecessor Jobs:** `JOB-04`, `JOB-05`.
- **Existing Files Reused:** `music_model/temporary_row.py`, `music_model/song.py`.
- **Expected Deliverable:** `music_model/row_allocator.py` routing sound groups to temporary rows dynamically.
- **Verification Procedure:** Unit tests in `tests/test_timeline_model.py` and `tests/test_song_timeline.py`.
- **Completion Criteria:** Sound groups allocated to temporary rows without event loss or ID collisions; polyphonic overlap cleanly handled; distinction between data containers and allocation logic maintained.
- **Current Status:** **[PARTIALLY COMPLETE]** (Historical `TemporaryRow` container exists; dynamic multi-group allocation engine is not started).

#### `JOB-08`: Stage A Native Uniform Column Discovery & Fitting Engine ($w_2, w_3$)
- **Purpose:** Investigate and implement candidate methods (e.g., event density, periodicities, rational pulse fitting) to automatically discover and fit an internally uniform column width for Row 2 ($w_2$) and Row 3 ($w_3$) across each row's entire sound set.
- **Relevant Statements:** 7, 10, 11, 13, 16, 18, 28, 29, 30.
- **Predecessor Jobs:** `JOB-07`.
- **Existing Files Reused:** `verify_row_merger.py` (local untracked prototype).
- **Expected Deliverable:** `music_model/row_column_fitter.py` discovering native uniform widths and verifying that intra-row width variance is zero ($\sigma^2_{\text{intra}} = 0$).
- **Verification Procedure:** Unit tests verifying that Row 2 has uniform $w_2$, Row 3 has uniform $w_3$, and each row has zero intra-row width variance; verification tests musical fit to the sounds independently of column uniformity.
- **Completion Criteria:** Widths discovered automatically from each row's sound set (distinguishing discovery from supplied-width experiments); musical fit defined and verified independently of column uniformity; zero intra-row width variance proven.
- **Current Status:** **[PARTIALLY COMPLETE]** (Evaluated with supplied widths in `verify_row_merger.py`; automatic discovery from entire sound sets remains an active research requirement).

#### `JOB-09`: Shared Reference Grid Mapping ($u$) without Destructive Snapping
- **Purpose:** Map sound events and uniform row columns onto an illustrative base reference grid ($u$, e.g., $100\text{ ms}$ or rational tick divisions) to facilitate calculation without destructive quantization.
- **Relevant Statements:** 10, 16, 17, 18.
- **Predecessor Jobs:** `JOB-08`.
- **Existing Files Reused:** `music_model/datasets.py`, `music_model/song.py`.
- **Expected Deliverable:** Proposed `music_model/reference_grid.py` providing continuous-to-reference-unit coordinate conversion, explicit numerical tolerance tracking ($\le 10^{-6}\text{ seconds}$), and repeated 0–9 reference counting labels (Statement 17).
- **Verification Procedure:** Precision tests verifying that derived representations map back to source timestamps within numerical precision.
- **Completion Criteria:** Native column widths $w_2$ and $w_3$ expressed accurately as rational or integer multiples of $u$; base cell count does not alter underlying event timing; distinction between base reference cells, native uniform columns, and merged columns preserved.
- **Current Status:** **[PARTIALLY COMPLETE]** (Timing math exists in baseline; standalone `reference_grid.py` and 0–9 labeling module planned).

---

### Phase 4: Stage B Uniform Column Merger & Stage C Constant Row 1

#### `JOB-10`: Candidate Merger Mathematical Engine (Stage B)
- **Purpose:** Implement and evaluate candidate mathematical operations to merge Row 2 ($w_2$) and Row 3 ($w_3$) into uniform columns ($w_{\text{merged}}$) that fit both rows' sounds, separating candidate evaluation from discovering a verified successful merger.
- **Relevant Statements:** 28, 29, 30.
- **Predecessor Jobs:** `JOB-08`, `JOB-09`.
- **Existing Files Reused:** `verify_row_merger.py` (local untracked prototype).
- **Expected Deliverable:** `music_model/row_merger.py` supporting candidate merger algorithms:
  - Candidate 1: Harmonic Mean / Continuous Alignment
  - Candidate 2: Common Submultiple / Synchronizing Unit (GCD)
  - Candidate 3: Shared Enclosing Macro-Cycle (LCM)
  - Candidate 4: Exact Boundary Union (Historical comparison control)
- **Verification Procedure:** Standalone test suite evaluating candidates against aligned, offset, polyphonic, and silent-gap passages.
- **Completion Criteria:** Validation criteria established prior to evaluation; candidate performance evaluated against positive uniform width, preservation of native row structures, fit to both sound sets, handling of offsets, rests, overlapping events, and fractional intervals; all failed candidates retained in test logs; candidate comparison distinguished from completed merger solution.
- **Current Status:** **[PARTIALLY COMPLETE]** (Candidate comparison prototyped in `verify_row_merger.py`; successful general merger remains an open research requirement).

#### `JOB-11`: Merger Uniformity & Fit Verification Sifter ($\sigma^2 = 0$)
- **Purpose:** Arithmetically and statistically verify that candidate mergers produce strictly uniform columns ($\sigma^2_{\text{merged}} = 0$) and fit both rows' sounds without residual error.
- **Relevant Statements:** 11, 28, 29, 30.
- **Predecessor Jobs:** `JOB-10`.
- **Existing Files Reused:** `verify_row_merger.py`.
- **Expected Deliverable:** `validate_uniform_merger(merged_columns)` returning exact arithmetic variance, population variance, and division proofs.
- **Verification Procedure:** Mathematical verification proving $\sigma^2 = 0$ for uniform candidates, and reporting exact non-zero variance for historical controls (e.g., $[3, 1, 2, 2, 1, 3]$ yields $\sigma^2 = \frac{2}{3} \approx 0.6667\text{ u}^2$).
- **Completion Criteria:** Column uniformity verified with exact arithmetic; musical fit to both rows verified independently of uniformity; preservation of original timing and handling of crossing events proven; unsupported cases rejected transparently; completed comparison of unsuccessful candidates not marked as completed Stage B.
- **Current Status:** **[PARTIALLY COMPLETE]** (Variance calculations verified in prototype; general fit verification requires authorized research).

#### `JOB-12`: Stage C Constant Row 1 Column Structure & Musical Identity Binding
- **Purpose:** Transfer the verified uniform merged columns into constant Row 1, establishing Row 1's time grid and recording overarching expressive and structural identity metadata.
- **Relevant Statements:** 2, 3, 4, 7, 11, 12, 14, 22, 28, 30.
- **Predecessor Jobs:** `JOB-10`, `JOB-11`.
- **Existing Files Reused:** `music_model/constant_row.py`.
- **Expected Deliverable:** Refactored `ConstantRow` receiving Stage B merged columns rather than imposing an arbitrary width on temporary rows.
- **Verification Procedure:** Unit tests in `tests/test_timeline_model.py`.
- **Completion Criteria:** Row 1 column boundaries match Stage B merged column boundaries exactly; structural column transfer verified; expressive identity metadata separated from structural transfer and labeled as exploratory hypothesis.
- **Current Status:** **[PARTIALLY COMPLETE]** (Baseline container exists; refactoring to receive Stage B output planned).

---

### Phase 5: Musical Journey, Terminal Outcome, & Stage D 2D Graph

#### `JOB-13`: Journey ($1 + 1$) to Target ($= 2$) Milestone Engine
- **Purpose:** Model the progression across Rows 2 and 3 as a two-stage journey ($1 + 1$ or $a + b$) culminating in Row 1's target ($= 2$).
- **Relevant Statements:** 5, 12, 13, 22, 24, 28.
- **Predecessor Jobs:** `JOB-07`, `JOB-12`.
- **Existing Files Reused:** `music_model/development_profile.py`, `verify_development.py`.
- **Expected Deliverable:** `music_model/journey_tracker.py` tracking progression from Point A to Point B across temporary rows into Row 1.
- **Verification Procedure:** Run `tests/test_development_profile.py` and `verify_development.py`.
- **Completion Criteria:** Start state (Point A) and terminal state (Point B) logged; row occupancy and stage hand-offs verified across time; cumulative event density separated from the author's $1+1 \rightarrow =2$ hypothesis.
- **Current Status:** **[PARTIALLY COMPLETE]** (Historical cumulative density exists; journey-milestone tracking is planned).

#### `JOB-14`: Terminal Punctuation Mark & Boolean Outcome Modeling
- **Purpose:** Identify the localized low-to-high sound at the tail end of the action (Statement 23), record exploratory outcome states (`bool = true` / success vs. `bool = false` / disappointment), and support repeated action cycles.
- **Relevant Statements:** 3, 6, 14, 15, 22, 23, 24, 25, 28.
- **Predecessor Jobs:** `JOB-13`.
- **Existing Files Reused:** None (new research module).
- **Expected Deliverable:** `music_model/terminal_outcome.py` evaluating candidate features for terminal gestures, supporting repeated action cycles (Statement 23) and recording boolean outcome flags.
- **Verification Procedure:** Unit tests with ascending vs. descending terminal cadences; analysis of the terminal cadence in Wagner's *Ride of the Valkyries*.
- **Completion Criteria:** Terminal low-to-high gesture evaluated at the tail end of the action; terminal gesture detection separated from Boolean outcome determination; pitch-energy inflection treated as candidate feature; successful, unsuccessful, absent, and indeterminate states permitted; repeated action cycles supported.
- **Current Status:** **[NOT STARTED]**.

#### `JOB-15`: Stage D Two-Dimensional Row-to-Column Terminal Graph Engine
- **Purpose:** Generate the terminal 2D row-to-column graph plotting row progression against time columns, evaluating whether the trajectory is linear or curved while leaving the coordinate mapping and classification method open.
- **Relevant Statements:** 4, 5, 12, 13, 23, 24, 26, 27, 30.
- **Predecessor Jobs:** `JOB-12`, `JOB-13`, `JOB-14`.
- **Existing Files Reused:** `verify_row_merger.py` (local untracked prototype).
- **Expected Deliverable:** `music_model/terminal_graph.py` computing $(x, y)$ coordinates derived from the eventually validated Row 1 coordinate mapping (treating row activity, cumulative density, and regression as candidate approaches rather than established mathematical requirements) and evaluating curvature against mathematical controls.
- **Verification Procedure:** Evaluation against exact straight and curved mathematical controls and authentic passage data.
- **Completion Criteria:** Graph coordinates rigorously defined before classification; mathematical controls validated; curvature and regression metrics reported transparently without predetermined genre classifications; ambiguous, unsupported, or indeterminate shapes permitted; terminal state *"then that is the end"* signaled.
- **Current Status:** **[PARTIALLY COMPLETE]** (Prototyped in `verify_row_merger.py`; formal coordinate specification and validation planned).

#### `JOB-16`: Cross-Piece Comparative Benchmarking Engine
- **Purpose:** Process distinct pieces of music independently through Stages A–D, comparing their resulting Row 1 column sizes and terminal graph shapes without forcing equal grids.
- **Relevant Statements:** 4, 9, 11, 26, 27, 30.
- **Predecessor Jobs:** `JOB-15`.
- **Existing Files Reused:** `music_model/datasets.py`.
- **Expected Deliverable:** `music_model/cross_piece_comparator.py` executing batch comparison across independent musical pieces, reporting duration, tempo, row count, reference unit, native widths, merged width, and graph coordinates.
- **Verification Procedure:** Comparative run across authentic rock, rap, and classical benchmark selections.
- **Completion Criteria:** Independent column sizes and graph shapes reported for each piece; grid resolution effects separated from audible timing; identical widths permitted where natural; differences in display scale distinguished from calculated structural differences.
- **Current Status:** **[NOT STARTED]**.

---

### Phase 6: Visual Machine — Complete GUI & Inspection Tools

#### `JOB-17`: Multi-Panel Timeline & Row-to-Column Grid Display
- **Purpose:** Render the primary visual interface showing horizontal temporary rows (Row 2, Row 3), sound event blocks, independent columns, and constant Row 1.
- **Relevant Statements:** 1, 2, 7, 8, 9, 10, 17, 18.
- **Predecessor Jobs:** `JOB-07`, `JOB-08`, `JOB-12`.
- **Existing Files Reused:** `music_gui/timeline_canvas.py`, `music_gui/coordinates.py`, `music_gui/gui_style.py`.
- **Expected Deliverable:** Canvas rendering temporary rows, independent column dividers, sound blocks, repeated 0–9 column labels (Statement 17), and constant Row 1.
- **Verification Procedure:** Run `tests/test_gui_smoke.py`, `tests/test_gui_phase2.py`, and `verify_group_units.py`.
- **Completion Criteria:** High-DPI canvas rendering with smooth pan/zoom; zero visual distortion; crisp display of row-and-column structures.
- **Current Status:** **[PARTIALLY COMPLETE]** (Historical GUI canvas functional; integration of Stages A–D pipeline planned).

#### `JOB-18`: Interactive Stage B Merger & Alignment Visualizer
- **Purpose:** Provide an interactive panel displaying how Row 2's uniform columns and Row 3's uniform columns align, subdivide, and merge into uniform columns fitting both rows.
- **Relevant Statements:** 16, 18, 28, 29, 30.
- **Predecessor Jobs:** `JOB-10`, `JOB-11`, `JOB-17`.
- **Existing Files Reused:** `music_gui/dual_view.py`.
- **Expected Deliverable:** `music_gui/merger_panel.py` rendering validated merger steps, alignment markers, and the resulting uniform column grid.
- **Verification Procedure:** Step-through visual validation verifying alignment markers and common subdivisions.
- **Completion Criteria:** Clear visual demonstration of both row structures combining into the merged Row 1 grid; visualizations strictly follow validated model outputs.
- **Current Status:** **[NOT STARTED]**.

#### `JOB-19`: Stage D 2D Graph Interactive Visualization Panel
- **Purpose:** Display the 2D row-to-column terminal graph inside the GUI, plotting the calculated trajectory and showing linear vs. curved progression.
- **Relevant Statements:** 4, 5, 12, 13, 30.
- **Predecessor Jobs:** `JOB-15`, `JOB-17`.
- **Existing Files Reused:** `music_gui/timeline_canvas.py`.
- **Expected Deliverable:** `music_gui/graph_panel.py` embedding a 2D coordinate plot with calculated points, fitted curves, and terminal outcome indicators.
- **Verification Procedure:** Automated GUI tests verifying canvas item generation for graph points and curves.
- **Completion Criteria:** Graph plots accurately alongside the timeline; toggling pieces updates curvature display; calculated points match source data without forced shapes.
- **Current Status:** **[NOT STARTED]**.

#### `JOB-20`: Storyboard Animation & Character Action Visualizer
- **Purpose:** Display character action cards (two dolls interacting, cat scratching itch, duck flight) synchronized with sound group transitions and row hand-offs.
- **Relevant Statements:** 6, 15, 20, 21, 23, 26.
- **Predecessor Jobs:** `JOB-03`, `JOB-06`, `JOB-14`, `JOB-17`.
- **Existing Files Reused:** `music_gui/dual_view.py`.
- **Expected Deliverable:** `music_gui/storyboard_view.py` rendering animated character state transitions, action cycle restarts (Statement 23), and action-release indicators.
- **Verification Procedure:** Interactive playback test verifying character visual state updates in sync with audio.
- **Completion Criteria:** Character cards transition at sound group boundaries; terminal release cue highlights only when a verified terminal gesture is detected; annotations distinguished from model-discovered actions.
- **Current Status:** **[NOT STARTED]**.

#### `JOB-21`: Mathematical Calculation Inspector & Audit Log Panel
- **Purpose:** Provide an in-app transparency inspector allowing the author to click any sound, row, or column to see exact timestamps, math steps, candidate evaluations, and assistant hypotheses.
- **Relevant Statements:** 9, 16, 17, 25, Research Rules.
- **Predecessor Jobs:** `JOB-10`, `JOB-15`, `JOB-17`.
- **Existing Files Reused:** `music_gui/main_window.py` (status bar and side inspector frame).
- **Expected Deliverable:** `music_gui/inspector_panel.py` displaying underlying math, variances, and explicit `"I guess ..."` hypothesis disclosures.
- **Verification Procedure:** Click events on canvas elements populate the inspector with verified arithmetic data.
- **Completion Criteria:** Every calculation fully auditable to source formulas; assistant hypotheses clearly labeled; zero hidden assumptions.
- **Current Status:** **[NOT STARTED]**.

---

### Phase 7: Verification, Controls, & End-to-End Acceptance

#### `JOB-22`: Continuous Regression Suite & Verification Gates
- **Purpose:** Enforce continuous verification across all 91 historical baseline tests (`ad3a9d3`) and all new tests before, during, and after every implementation milestone.
- **Relevant Statements:** Research Rules 3, 4.
- **Predecessor Jobs:** Active continuously across all jobs.
- **Existing Files Reused:** All suites in `tests/`.
- **Expected Deliverable:** Continuous test runner script enforcing a 100% test pass rate before any stage is considered complete.
- **Verification Procedure:** Continuous test execution logging exact test counts and execution times.
- **Completion Criteria:** 100% test pass rate maintained unconditionally; zero regressions on historical baseline; calculator repository verified 100% untouched; verification active as an ongoing gate; distinction between existing test suite and proposed continuous harness maintained.
- **Current Status:** **[PARTIALLY COMPLETE]** (Historical 91-test baseline verified; continuous harness integration is planned and suspended pending author authorization).

#### `JOB-23`: Authentic Musical Validation & Control Battery
- **Purpose:** Test the finished system against lawfully available, source-attributed authentic musical pieces (Led Zeppelin, Beach Boys, Wagner's *Valkyries*, Rap selections) and synthetic mathematical controls.
- **Relevant Statements:** 3, 4, 6, 7, 27, Research Rule 6.
- **Predecessor Jobs:** `JOB-15`, `JOB-16`, `JOB-22`.
- **Existing Files Reused:** `music_model/datasets.py`, `music_model/midi_fixture.py`.
- **Expected Deliverable:** `tests/test_benchmark_battery.py` running comparative evaluations across authentic and synthetic passages.
- **Verification Procedure:** Automated execution logging curvature metrics, R² fits, uncertainty, and listening evaluation notes.
- **Completion Criteria:** Evaluation criteria defined prior to examining results; transparent reporting of both confirming and non-confirming results; synthetic controls clearly distinguished from authentic audio; scientific validation separated from engineering acceptance.
- **Current Status:** **[NOT STARTED]**.

#### `JOB-24`: Final End-to-End Application Demonstration & Author Acceptance
- **Purpose:** Conduct the definitive end-to-end demonstration of the complete visual music machine for the author.
- **Relevant Statements:** 9, 30, All Statements 1–30 (Global Acceptance Requirement).
- **Predecessor Jobs:** `JOB-01` through `JOB-23`.
- **Existing Files Reused:** `main.py`.
- **Expected Deliverable:** Fully integrated standalone application launched via `python main.py`.
- **Verification Procedure:** Live interactive walkthrough performed by the author in PyCharm.
- **Completion Criteria:** The author loads music, observes sound groups, sees independent rows merge into uniform columns in Row 1, inspects the terminal 2D graph (linear vs. curved), and reviews mathematical calculations; application demonstrates a full Stage A–D run on supported musical material while handling unsupported inputs, unsuccessful mergers, and indeterminate graphs transparently; prototype adapters clearly distinguished from completed production formats; architectural research not claimed complete if merger or graph mapping remains unresolved.
- **Current Status:** **[NOT STARTED]**.

---

## Section 9 — Statement Traceability, Job Completion Records, and Final Application Acceptance

### 9.1 Traceability Matrix: Mapping Author Statements 1–30 to Engineering Jobs

| # | Actual Statement Subject in README | Role in Theory | Primary Engineering Jobs |
|:---:|:---|:---|:---|
| **1** | Repeated sound chunks arranged in rows and time columns | Direct Implementation | `JOB-01`, `JOB-02`, `JOB-03`, `JOB-04`, `JOB-07`, `JOB-17` |
| **2** | Temporary sound groups and the constant connecting row | Direct Implementation | `JOB-03`, `JOB-04`, `JOB-07`, `JOB-12`, `JOB-17` |
| **3** | Shared style, feeling and musical identity | Empirical Hypothesis | `JOB-02`, `JOB-12`, `JOB-14`, `JOB-23` |
| **4** | Temporary rows create linear or curved constant-row relationships | Empirical Hypothesis | `JOB-04`, `JOB-12`, `JOB-15`, `JOB-16`, `JOB-19`, `JOB-23` |
| **5** | Low-to-high movement, lower-row dwelling and column counts | Empirical Hypothesis | `JOB-13`, `JOB-15`, `JOB-19` |
| **6** | Ride of the Valkyries and conductor movement | Analogy / Hypothesis | `JOB-14`, `JOB-20`, `JOB-23` |
| **7** | Temporary rows determine column sizes and counts | Direct Implementation | `JOB-02`, `JOB-07`, `JOB-08`, `JOB-12`, `JOB-17`, `JOB-23` |
| **8** | Linked beginning and ending columns contain sound | Constraint | `JOB-01`, `JOB-03`, `JOB-07`, `JOB-17` |
| **9** | Development plan, comparative analysis and calculator GUI reference | Development Requirement | `JOB-03`, `JOB-16`, `JOB-17`, `JOB-21`, `JOB-24` *(protected calculator: `17be078d`)* |
| **10** | Numerous columns corresponding to music and proper alignment | Direct Implementation | `JOB-01`, `JOB-04`, `JOB-08`, `JOB-09`, `JOB-17` |
| **11** | Independent song structures and order of row fitting | Core Architectural Spec | `JOB-07`, `JOB-08`, `JOB-11`, `JOB-12`, `JOB-16` |
| **12** | Row 1 column structure and greater lower-row column involvement | Empirical Hypothesis | `JOB-12`, `JOB-13`, `JOB-15`, `JOB-19` |
| **13** | Linearity emerging from sound groups and fitted columns | Empirical Hypothesis | `JOB-04`, `JOB-08`, `JOB-13`, `JOB-15`, `JOB-19` |
| **14** | Row 1 connecting distinct groups through musical identity | Conceptual Model | `JOB-04`, `JOB-07`, `JOB-12`, `JOB-14` |
| **15** | Duck running across water and taking flight | Analogy | `JOB-06`, `JOB-14`, `JOB-20` |
| **16** | Different column widths across rows, fitted to entire sound groups | Core Architectural Spec | `JOB-08`, `JOB-09`, `JOB-18`, `JOB-21` |
| **17** | Fundamental column counting using repeated 0–9 labels | Direct Implementation | `JOB-09`, `JOB-17`, `JOB-21` *(repeated 0–9 reference labels)* |
| **18** | Shared fundamental reference design with different row widths | Constraint / Grid Model | `JOB-01`, `JOB-02`, `JOB-08`, `JOB-09`, `JOB-17`, `JOB-18` |
| **19** | Breathing and speech intervals for sound-group discovery | Conceptual Model | `JOB-05` |
| **20** | Breathing, speech and animated-character action duration | Conceptual Model | `JOB-05`, `JOB-06`, `JOB-20` |
| **21** | Musical accompaniment to animated-character actions | Analogy | `JOB-06`, `JOB-20` |
| **22** | Association of Rows 2 and 3 with the journey and Row 1 with the ending | Conceptual Model | `JOB-12`, `JOB-13`, `JOB-14` |
| **23** | Localized terminal low-to-high sound and restarting the action cycle | Constraint / Direct Impl. | `JOB-14`, `JOB-15`, `JOB-20` *(action cycle restart)* |
| **24** | Journey and result analogy: 1 + 1 = 2 | Conceptual Model | `JOB-13`, `JOB-14`, `JOB-15` |
| **25** | Boolean success and disappointment | Conceptual Model / Hypo. | `JOB-14`, `JOB-21` |
| **26** | Race analogy and possible linear versus curved outcomes | Analogy / Hypothesis | `JOB-15`, `JOB-16`, `JOB-20` |
| **27** | Same expression represented through different column sizes | Conceptual Model / Hypo. | `JOB-15`, `JOB-16`, `JOB-23` |
| **28** | Independent fitting, merger, Row 1 and journey/result relationship | Core Architectural Spec | `JOB-08`, `JOB-10`, `JOB-11`, `JOB-12`, `JOB-13`, `JOB-14`, `JOB-18` |
| **29** | Independently uniform column structures fitted to entire row sound sets | Core Architectural Spec | `JOB-08`, `JOB-10`, `JOB-11`, `JOB-18` |
| **30** | Uniform merged columns transferred into Row 1 for the terminal 2D graph | Core Architectural Spec | `JOB-08`, `JOB-10`, `JOB-11`, `JOB-12`, `JOB-15`, `JOB-16`, `JOB-18`, `JOB-19`, `JOB-24` |

*(Note: `JOB-24` covers Statements 1–30 as a global application acceptance requirement for the current music machine. Statement 31 describes a future research direction for a subsequent repository and is excluded from the current 24-job engineering matrix.)*

---

### 9.2 Permanent Job Completion Record Schema

To guarantee scientific rigor, auditability, and continuity across contributors, every completed engineering job must record a permanent entry matching this template before being marked `[COMPLETED]`:

```markdown
### Job Completion Record: JOB-XX — [Job Name]

- **Starting Validated Checkpoint:** `[commit hash]`
- **Files Modified / Added:** `[relative repository paths]`
- **Mathematical Methods & Formulas:** `[exact equations, algorithms, and definitions]`
- **Verification Commands Executed:** `[exact shell commands]`
- **Exact Test Counts & Results:** `[e.g., 106/106 tests passing in 2.65s]`
- **Successful Approaches:** `[verified technical implementation details]`
- **Unsuccessful Approaches & Controls:** `[failed candidates, negative controls, and boundary conditions]`
- **Known Limitations & Edge Cases:** `[unsupported formats, numerical precision limits, open questions]`
- **Google Antigravity Review:** `[assessment summary and signature]`
- **ChatGPT Independent Review:** `[independent audit summary and signature]`
- **Author Approval:** `[explicit authorization record]`
- **Final Validated Checkpoint:** `[commit hash]`
- **Next Authorized Job:** `[JOB-YY]`
```

---

### 9.3 Dependency-Ordered Implementation Sequence & Research Gates

Development proceeds strictly through five dependency-ordered milestones. No downstream milestone begins until upstream research gates are verified and approved:

```
[Continuous Gate: JOB-22 (Regression Verification active throughout all milestones)]

Milestone 1: Audio Playback, Ingestion, & Sound Group Sifting
├── JOB-01: Ingestion & Non-Destructive Event Model [COMPLETED]
├── JOB-02: Audio & Sheet Music Specifications [COMPLETED]
├── JOB-03: Real-Time Audio Playback & Transport [COMPLETED WITH DOCUMENTED LIMITATIONS]
├── JOB-04: Sifter Discovery Engine [COMPLETED WITH DOCUMENTED LIMITATIONS]
├── JOB-05: Phrase Boundary & Pause Classifier [NOT STARTED]
└── JOB-06: Storyboard Action & Turn-Taking Binding [NOT STARTED]
    └── Research Gate 1: Verified sound-group discovery without destructive quantization.

Milestone 2: Stage A Native Uniform Column Fitting
├── JOB-07: Multi-Row Allocation Engine [PARTIALLY COMPLETE]
├── JOB-08: Native Uniform Column Discovery Engine (w2, w3) [PARTIALLY COMPLETE]
└── JOB-09: Shared Reference Grid Mapping (u) [PARTIALLY COMPLETE]
    └── Research Gate 2: Automated discovery of native widths; musical fit verified; zero intra-row variance (sigma^2 = 0).

Milestone 3: Stage B Uniform Column Merger & Stage C Row 1
├── JOB-10: Candidate Merger Mathematical Engine [PARTIALLY COMPLETE]
├── JOB-11: Merger Uniformity & Fit Verification Sifter [PARTIALLY COMPLETE]
└── JOB-12: Stage C Constant Row 1 Column Transfer [PARTIALLY COMPLETE]
    └── Research Gate 3: Merged columns are uniform (sigma^2 = 0), fit both rows, and preserve timing.

Milestone 4: Stage D 2D Terminal Graph & Cross-Piece Benchmarking
├── JOB-13: Journey Milestone Engine [PARTIALLY COMPLETE]
├── JOB-14: Terminal Gesture & Boolean Outcome Modeling [NOT STARTED]
├── JOB-15: Stage D 2D Terminal Graph Engine [PARTIALLY COMPLETE]
└── JOB-16: Cross-Piece Comparative Benchmarking [NOT STARTED]
    └── Research Gate 4: Coordinates rigorously defined; straight vs. curved controls validated.

Milestone 5: The Visual Machine — Complete GUI, Controls, & Final Demonstration
├── JOB-17: Multi-Panel Timeline & Row-to-Column Grid Display [PARTIALLY COMPLETE]
├── JOB-18: Stage B Merger Visualizer [NOT STARTED]
├── JOB-19: Stage D 2D Graph Visualizer [NOT STARTED]
├── JOB-20: Storyboard Animation Visualizer [NOT STARTED]
├── JOB-21: Calculation Inspector & Audit Log Panel [NOT STARTED]
├── JOB-23: Authentic Validation & Control Battery [NOT STARTED]
└── JOB-24: Final Application Demonstration & Author Acceptance [NOT STARTED]
    └── Acceptance Gate: Live walkthrough fulfilling all 30 current machine README requirements (Statements 1–30).
```

---

### 9.4 Final Application Acceptance Demonstration

The completed application will be accepted when the author can perform the following live end-to-end demonstration via `python main.py`:

1. **Multi-Source Loading:** Load authentic MIDI passages and reproducible JSON passage files into the application.
2. **Synchronized Playback:** Play audio smoothly with an advancing playhead synchronized with visual sound events.
3. **Sound Group Visualization:** Visually inspect discovered sound groups highlighted cleanly in distinct colors across temporary rows.
4. **Stage A Uniformity Verification:** Observe Row 2 and Row 3 independently, confirming that each row displays its own internally uniform column width ($\sigma^2_{\text{intra}} = 0$) and fits its sound set.
5. **Stage B Step-Through Merger:** Open the merger panel, step through the mathematical merger, and confirm the derivation of uniform columns fitting both rows' sounds ($\sigma^2_{\text{merged}} = 0$).
6. **Stage C Transfer to Row 1:** Observe the verified uniform columns transferred directly into constant Row 1.
7. **Stage D Terminal 2D Graph:** View the 2D row-to-column graph displaying the terminal progression, evaluating straight vs. curved trajectories and the terminal punctuation mark.
8. **Independent Cross-Piece Comparison:** Load a second piece independently in a split view, confirming that each piece establishes its own Row 1 column structure and graph shape without forced uniformity.
9. **In-App Mathematical Audit:** Click any cell, row, or column in the Calculation Inspector to review exact source timestamps, arithmetic proofs, candidate evaluations, and explicit hypothesis labels.
10. **Graceful Edge-Case Handling:** Confirm that unsupported inputs, non-fitting structures, and indeterminate graph shapes are reported transparently without application crashes.

---

## Section 10 — Future Research Direction: Books, Character Movement, Music and AI Learning

Statement 31 introduces a long-term research direction to be investigated in a dedicated repository after the completion and acceptance of the current 24-job music machine.

### 1. Conceptual Architecture & Dependency

```mermaid
flowchart TD
    subgraph Current_Repository ["Current Repository: Music Machine (Statements 1–30)"]
        J24["24 Engineering Jobs (JOB-01 through JOB-24)"]
        Engine["Validated 4-Stage Engine\nSound Groups | Uniform Columns | Row 1 | 2D Graph"]
        J24 --> Engine
    end

    subgraph Future_Repository ["Future Repository: Statement 31 Research Direction"]
        Cat["1. Literature & Music Catalogue\n(Empirical reference collection requiring validation)"]
        Algo["2. Bidirectional Narrative Algorithm\n(Forward analysis & reverse synthesis)"]
        Syn["3. Synthetic Books & Music Generation\n(Coherent character movement & audio)"]
        AI["4. AI Learning Experiments\n(Empirical evaluation of learning gains)"]
        
        Cat --> Algo
        Algo --> Syn
        Syn --> AI
    end

    Engine -.->|"Prerequisite: Complete & Accepted Machine"| Cat
```

### 2. Six Core Research Components

1. **Character Movement as a Conceptual Journey:**  
   Extends the journey-to-outcome model ($A + B \to \text{Sum}$) from musical rows to narrative character actions and goal pursuit. The addition analogy remains a conceptual journey-and-result model rather than an established numerical algorithm for character movement or musical generation.
2. **Musical Accompaniment for Narrative Literature:**  
   Investigates whether relationships between literary events, character intentions, actions, sound groups, and row/column structures can be formalized algorithmically.
3. **Empirical Baseline Catalogue:**  
   Proposes creating a catalogue of authentic literature, character movements, and validated musical accompaniments. This catalogue serves as an empirical reference collection requiring validation rather than an automatically established ground truth.
4. **Bidirectional Algorithmic Generation:**  
   I guess this implies two coupled exploratory processes: a forward analysis process (analyzing existing stories, character movements, and musical accompaniment to identify structural relationships) and a reverse synthesis process (using identified relationships to generate new stories, movements, and music). Both processes require independent verification.
5. **AI Learning as an Empirical Hypothesis:**  
   I guess providing verified, logically structured story-music pairs could enrich training data for artificial intelligence models. However, generating additional synthetic material does not automatically establish improved intelligence; whether learning from such examples improves performance on unfamiliar tasks is an empirical hypothesis to be rigorously tested and measured.
6. **Strict Project Scope & Sequencing:**  
   Statement 31 explicitly describes a future project that depends upon completion of the current music machine. It does not modify the existing four-stage musical architecture, does not introduce a twenty-fifth engineering job, and does not authorize implementation during JOB-02 or any subsequent current engineering job. Implementation remains deferred to a future repository following the completion and author acceptance of the current 24-job music machine.

---

## Section 11 — Future Mathematical Research: Prime Numbers, Musical Resolution and the Riemann Hypothesis

Statement 32 introduces a theoretical research direction exploring connections between musical structure, prime numbers, and number theory, to be investigated after the completion and author acceptance of the current 24-job Visual Music Machine.

### 1. Conceptual Framework & Separation of Quantities

```mermaid
flowchart TD
    subgraph Journey ["The Journey: Rows 2 and 3"]
        R2["Row 2 (Width w2)"]
        R3["Row 3 (Width w3)"]
        Interact["Mathematical Interaction\nInvestigate factors, divisibility & alignment\nF(w2, w3) = unknown"]
        R2 --> Interact
        R3 --> Interact
    end

    subgraph Boundary ["The Finish Line / Shared Location"]
        FL["Finish Line (Unit = 1)\nArrival at Point B"]
    end

    subgraph Resolution ["The Terminal Resolution: Row 1"]
        R1["Row 1 Low-to-High Gesture\nObserved column count N1 (e.g., N1 = 7)"]
        Div["If N1 is prime (p):\nD(p) = {1, p}\nInvestigate author's proposed relation"]
        R1 --> Div
    end

    Interact -.->|"Empirical relation to arrival\n(research question)"| FL
    FL ---|"Shares exact location with\n(author's co-location principle)"| R1
```

To maintain mathematical accuracy, the following quantities and concepts are kept distinct:

| Quantity | Symbol | Definition & Musical Context |
|---|---|---|
| **Endpoint / Action Unit** | $1$ | The completed narrative arrival at Point B, marking the finish line. |
| **Observed Terminal Column Count** | $N_1$ | The observed number of uniform columns in Row 1 across the terminal gesture (e.g., $N_1 = 7$). |
| **Established Prime Count** | $p$ | Reserved for an observed count that has been rigorously verified as a prime number ($p \in \{2, 3, 5, 7, 11, \dots\}$). |
| **Row 2 Fitted Width** | $w_2$ | The continuous uniform column width independently fitted to Row 2 sounds. |
| **Row 3 Fitted Width** | $w_3$ | The continuous uniform column width independently fitted to Row 3 sounds. |
| **Interaction Function** | $F(w_2, w_3)$ | The mathematical operation relating Rows 2 and 3 to the terminal expression (currently unknown). |

For any prime number $p$, its set of positive integer divisors is:
$$D(p) = \{1, p\}$$
The author’s conceptual model associates the $1$ with the finish line and the $p$ with the terminal gesture, noting that both meet at the exact same location.

### 2. Core Mathematical Distinctions and Refinements

1. **Shared-Location Co-Location Principle:**  
   The author emphasizes that the finish line (represented by $1$) and the beginning of the terminal low-to-high expression in Row 1 share the exact same location ("the same spot"). I guess this narrative arrival and musical inception meet at a shared boundary, but this conceptual co-location must be distinguished from a formalized spatial coordinate system, which remains to be defined.
2. **Coprimality and Duration Units:**  
   Column widths $w_2$ and $w_3$ represent continuous physical durations in milliseconds. They cannot be evaluated for integer coprimality directly without first being expressed in appropriate common integer units. Where exact rational widths permit conversion into common integer subdivisions (for example, $w_2 = 400\text{ ms}, w_3 = 300\text{ ms}$, with common unit $u = 100\text{ ms}$, yielding integer counts $4$ and $3$, where $\gcd(4, 3) = 1$), reducing any rational ratio to lowest terms inevitably produces coprime integers. Therefore, finding coprimality after reduction alone does not establish a distinctive musical structure. I guess future research must investigate whether authentic musical structures exhibit specific width ratios, common subdivisions, and rhythmic interactions beyond basic reduction artifacts. Neither GCD nor LCM is established as the general musical merger algorithm for Stage B.
3. **Rhythmic Alignment vs. The Finish Line:**  
   I guess repeating rhythmic structures in Rows 2 and 3 may produce common boundary coincidences related to their least common multiple, subject to their starting positions and periods. However, whether those alignment boundaries correspond to the doll's arrival at Point B remains an empirical research question to be investigated rather than assumed.
4. **Observed Counts vs. Assumed Primality:**  
   The terminal column count $N_1$ must not be assumed to be prime. Future empirical surveys must distinguish:
   - $N_1 = 1$ (single-column terminal arrival).
   - Prime column counts ($N_1 = p$).
   - Composite column counts ($N_1 \in \{4, 6, 8, 9, 10, 12, \dots\}$).
   - Structural musical indivisibility (whether subdividing an action destroys its narrative or acoustic identity, evaluated independently of numerical primality).
5. **The Riemann Zeta Function and Analytic Continuation:**  
   The Dirichlet series and Euler product representations:
   $$\zeta(s) = \sum_{n=1}^\infty \frac{1}{n^s} = \prod_{p \text{ prime}} \frac{1}{1 - p^{-s}}$$
   agree and converge for $\operatorname{Re}(s) > 1$. The Riemann hypothesis concerns the non-trivial zeros of the analytically continued Riemann zeta function, stating that all non-trivial zeros satisfy:
   $$\operatorname{Re}(s) = \frac{1}{2}$$
   There is no established mathematical equivalence between ordinary musical acoustic resonance spectra and the Riemann hypothesis. Identifying the linear 2D graph of Row 1 with the critical line cannot be claimed without a rigorous mathematical derivation.

### 3. Future Empirical Research Methodology (Post-Roadmap)

Once the 24 engineering jobs of the Visual Music Machine are complete and accepted, empirical research may proceed using the working machine without forcing prime-number properties into musical compositions:

- **Empirical Cataloguing:** Record observed terminal column counts ($N_1$) across a diverse corpus of authentic musical pieces.
- **Factor and Divisor Analysis:** Examine prime versus composite counts and evaluate factor distributions against randomly generated control datasets.
- **Width Ratio Investigations:** Analyze independently fitted uniform column widths ($w_2, w_3$) and their integer ratio structures.
- **Boundary Correlation:** Test whether rhythmic coincidence boundaries empirically correlate with narrative arrival points.
- **Indivisibility Testing:** Evaluate whether subdividing terminal gestures affects perceived action identity.
- **Reporting Rigor:** Preserve both negative and positive findings with equal scientific validity.

### 4. Strict Scope & Engineering Isolation

Statement 32 is strictly an exploratory research idea. It:
- Does **not** modify the current four-stage architecture (Stages A, B, C, D).
- Does **not** alter the 24-job engineering roadmap or add JOB-25/JOB-26.
- Does **not** impose artificial constraints forcing pieces to have prime column counts.
- Does **not** claim a mathematical proof of the Riemann hypothesis or a demonstrated connection between the zeta function and music.
- Leaves the current engineering focus entirely on completing and validating the remaining jobs of the Visual Music Machine.


---

# Research appendix — Music, Gravity and Number Theory: Three-Row Architecture, Theoretical Investigation 01

**Date:** 2026-12-03  
**Review record:** Author, ChatGPT, Claude and Grok; mathematical phase accepted with corrections in the recorded dialogue. Physical verification pending.  
**Authority:** Supplemental research only. This appendix does not amend the active specification, Section G, the original Author statements, accepted components, interfaces, tests, release records, frozen infrastructure, project roadmap, or authorization gates. It neither reopens the stopped Music Project nor authorizes changes to either repository. No new implementation, commit, push, or physical experiment is authorized by this text.

**Labels:** [E] established mathematics or physics; [P] proposed interpretation or conditional model; [H] unverified empirical hypothesis.

## 1. Origin and relationship to the existing machine

The Author's four stages remain: (A) independently fit uniform columns over all selected material in Rows 2 and 3 (points A and B); (B) merge into uniform columns fitting both; (C) transfer the merged structure into constant-size Row 1, the target; (D) represent the result by linear and curved mappings in the two-dimensional graph. The musical target includes the terminal low-to-high crescendo. Row size and column width must not be conflated, nor must a graph transformation silently change source timing or fitting semantics.

The Author proposed that a falling rock and rain in air illustrate a direct spatial path; water held on a windshield illustrates Rows 2 and 3; pooling, coalescence and smoothing illustrate intermediate transformations; and sliding, detachment and falling illustrate a nonlinear route back to Row 1. An initially irregular bump becoming smooth and the unified endpoint 1 motivated an exploratory connection to primes and the Riemann hypothesis (RH).

The investigation distinguishes three layers: the original musical architecture; exact number theory of grids; and a conditional physical model. Their shared representational concepts do not imply identical operations or a shared dynamical law. In particular, the equal-span abstract grid example below is not a replacement for the general translated-lattice, rational-width or sound-fitting contracts in the active specification.

## 2. Exact two-row grid arithmetic [E]

For positive integer n, define $P(n)=\{k/n:0\le k\le n\}$, the boundaries of n uniform cells on the common interval [0,1]. For positive row counts a,b, write g=gcd(a,b), l=lcm(a,b), and u=a+b−g.

- Common uniform refinement: P(l), the coarsest uniform grid containing both boundary sets.
- Boundary union: P(a) ∪ P(b), with u cells (not generally uniform).
- Common coarsening: P(g)=P(a) ∩ P(b), with g cells.
- P(a) ⊆ P(b) exactly when a divides b. In this convention, more boundaries means finer.
- Prime exponents give componentwise min for gcd, max for lcm and addition for multiplication. Since min(α,β)+max(α,β)=α+β, gl=ab.

| a | b | g | u | l | ab |
|---:|---:|---:|---:|---:|---:|
| 3 | 4 | 1 | 6 | 12 | 12 |
| 4 | 6 | 2 | 8 | 12 | 24 |
| 2 | 15 | 1 | 16 | 30 | 30 |
| 3 | 10 | 1 | 12 | 30 | 30 |

The triple (l,u,g) recovers the unordered pair of row sizes as the roots of $z^2-(u+g)z+gl=0$. The pair (g,l) alone does not. The triple does not recover row order, origin, musical content, offsets or source observations. Per-prime unordered exponent pairs are equivalent to (g,l), not sufficient to recover the cross-prime assignments. If a,b differ at k≥1 primes, there are 2^(k−1) compatible unordered integer pairs; if k=0 there is one.

For coprime rows g=1, the shared grid is P(1)={0,1}, with no internal shared boundary. The limiting density of coprime integer pairs is 1/ζ(2)=6/π². For two loops of a and b pulses on a common pulse, simultaneous phase advancement on ℤ/a × ℤ/b gives g orbits of length l, covering ab phase pairs. Coprimality yields one orbit. This is a separate polymeter interpretation, not a change to the four-stage pipeline. Neither row needs to be prime (e.g. 4 and 9). The integer 1 is a unit, not a prime.

## 3. Two classical RH equivalences [E]

### 3.1 Farey accumulation (Franel–Landau)

Let F_N=⋃_{n=1}^N P(n). A reduced internal fraction k/n first occurs at denominator n precisely when gcd(k,n)=1. For n≥2 there are φ(n) such points; P(1) supplies both endpoints. Let Φ(N)=Σ_{n≤N}φ(n), list F_N in (0,1] as r_1,…,r_Φ, and let u_ν=ν/Φ(N), δ_ν=r_ν−u_ν. RH is equivalent to each of the following classical estimates, for every ε>0 as N→∞:

- Σ δ_ν² = O(N^(−1+ε)).
- Σ |δ_ν| = O(N^(1/2+ε)).

### 3.2 Uniform accumulation (Chebyshev/von Koch)

L(N)=lcm(1,…,N); F_N ⊆ P(L(N)), the coarsest uniform hull. Unique factorization gives L(N)=∏_{q≤N}q^⌊log_q N⌋, with q prime. For N≥2, L(N)/L(N−1)=q when N=q^k (k≥1), and 1 otherwise. Consequently log L(N)=Σ_{n≤N}Λ(n)=ψ(N), where Λ is the von Mangoldt function. RH is equivalent to ψ(x)=x+O(√x log²x) as x→∞. For Re(s)>1, −ζ′(s)/ζ(s)=Σ Λ(n)n^(−s), providing the classical Dirichlet-series context.

These are known equivalences, not proofs of RH or novel theorems. They concern cumulative grids of every integer size through N, not arbitrary pairs of musical rows. F_N determines L(N); L(N) alone need not determine N (L(5)=L(6)=60). Finite examples verify arithmetic only, not the asymptotic conjecture.

| N | Φ(N) | L(N) | Σ abs(δ) | Σδ² |
|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 0 | 0 |
| 2 | 2 | 2 | 0 | 0 |
| 3 | 4 | 6 | 1/6 | 1/72 |
| 4 | 6 | 12 | 1/6 | 1/72 |
| 5 | 10 | 60 | 11/30 | 49/1800 |
| 6 | 12 | 60 | 4/15 | 1/60 |
| 7 | 18 | 420 | 43/90 | 197/7560 |
| 8 | 22 | 840 | 61/110 | 1339/55440 |

## 4. Coordinate transformations and preservation of evidence [E]

The transported discrepancy f(r_ν)−f(u_ν) is not the discrepancy f(r_ν)−u_ν against an unchanged uniform reference. For a bi-Lipschitz increasing map f fixing the endpoints, the transported absolute and squared discrepancy sums are comparable to the originals by constants independent of N (for fixed f). This does not imply the same result against the untransformed uniform reference. A nonlinear map can introduce order-Φ(N) discrepancy against that reference.

For f(x)=x+c x(x−1), |c|≤1, the map is increasing and endpoint-preserving. Reflection r↔1−r, u↔1−u pairs opposite deviations. Since f(r)−f(u)=(r−u)[1+c(r+u−1)], paired absolute deviations sum to 2|r−u|. The transported absolute sum is therefore unchanged, even for f(x)=x², which is not bi-Lipschitz on the whole interval. This special identity does not automatically preserve the squared sum or apply to arbitrary monotone maps.

Exact N=8 check for f(x)=x²:

| Measurement | Absolute discrepancy sum |
|---|---:|
| Original | 61/110 |
| Transformed points, unchanged reference | 20047/5040 ≈ 3.9776 |
| Both points and reference transformed | 61/110 |

Equalization r_ν↦u_ν removes deviations from output coordinates. Keeping δ_ν permits exact reconstruction r_ν=u_ν+δ_ν. A known Farey construction can also be regenerated from N (or its uniquely identifying count Φ(N)); arbitrary measured inputs cannot generally be regenerated this way. An invertible curve is not inherently information-losing; a changed measurement is not equivalent to discarded data. Constant row length and uniform widths are different constraints. Preserve original reference coordinates, map definitions, and provenance when they matter. These observations are analytical notes, not new mandatory machine fields or acceptance tests.

## 5. Complementary operations [E/P]

For positive scalar A,B and real p≠0 define M_p=(A^p+B^p)^(1/p), Q_p=((A^p+B^p)/2)^(1/p). For two inputs M_p M_−p=AB and Q_p Q_−p=AB: A^(−p)+B^(−p)=(A^p+B^p)/(AB)^p. Neither identity generalizes to the product of three or more inputs (e.g. 1,1,2 at p=1 gives M_1 M_−1=8/5). The unnormalized power sum is singular at p=0; Q_0=√(AB). For p>0, M_p+M_−p>A+B at finite p, approaching equality as p→∞. Limits are max/min. For finite p>0 the scalar pair M_p,M_−p recovers the unordered inputs: A^p,B^p are roots of t²−M_p^p t+(M_p M_−p)^p=0.

Power sums are associative on appropriate scalar domains but not idempotent; binary normalized means are idempotent but generally not associative. For p>0 the zero input is a power-sum identity; negative powers require positive inputs or a stated continuous extension (zero absorbing, infinity identity in the extended domain). GCD and LCM are idempotent and cannot be isomorphic to non-idempotent addition. Transport by a bijection h gives the isomorphic operation h(h⁻¹(u)+h⁻¹(v)); exp/log is another example.

For positive integers A,B, at each prime q write A_q=q^α, B_q=q^β. Define normalized soft-LCM=∏_q Q_p(A_q,B_q) and normalized soft-GCD=∏_q Q_−p(A_q,B_q), p≥0. Their product is AB, their p→∞ limits are lcm and gcd, and at p=0 both are √(AB). Irrelevant primes contribute 1. Unnormalized versions using M_p depend on the explicitly chosen finite prime set; adding absent primes changes individual values. The normalized pair is determined by (g,l) and does not recover cross-prime assignments. These constructions generally produce nonintegers, fail to supply a valid uniform column count, and cannot substitute for L(N) in the Chebyshev identity. Associativity of scalar power sums does not imply associativity of an integer prime-power construction without a closed domain. [P] Diagnostic only; no implementation requested.

## 6. Physical layer [E/P]

Gravity acts throughout. Ideal vertical fall in still air with quadratic drag and release from rest satisfies m dv/dt=mg−cv², v_t=√(mg/c), v=v_t tanh(gt/v_t), y=(v_t²/g)log cosh(gt/v_t). The path is straight under these assumptions; distance is approximately quadratic at first and linear near terminal speed. General detachment can have nonzero initial velocity. A straight spatial path is not a linear time-position graph.

For a drop on an inclined surface at angle α to horizontal, downhill gravity is F_g=ρVg sin α. Approximate maximum static contact-line retention is F_r,max=kγw(cos θ_r−cos θ_a), with surface tension γ, transverse footprint width w, and advancing/receding angles θ_a,θ_r. This is a conditional retention approximation. Define Γ=F_g/F_r,max for a nonzero drop with nonzero retention. At zero volume Γ=0 is only a mathematical continuous extension of the ideal model. Γ≈1 marks marginal balance; Γ>1 exceeds maximum static retention, not necessarily the net force during sliding.

Under geometrically similar three-dimensional drops, fixed contact angles, shape factor and material properties, F_g∝V and F_r,max∝V^(1/3). Thus Γ=(V/V_c)^(2/3)=x^(2/3), where V_c is the critical volume at the fixed conditions. Adding volumes gives x_M=x_A+x_B and equivalently Γ_M=(Γ_A^(3/2)+Γ_B^(3/2))^(2/3). This is one operation in two coordinate systems. The straight boundary Σx_i=1 and curved boundary ΣΓ_i^(3/2)=1 are equivalent; subcritical pairs may become supercritical after merging. For Γ_A=Γ_B=0.7, Γ_M≈1.1112. The ideal operation is associative and commutative, but the physical sequence is path-dependent because of retention, geometry, mass loss and intermediate release. Preserve the excess above 1 if modelling it; clipping destroys it.

For constant-height, geometrically comparable puddles with V∝w² and the same retention assumptions, Γ∝V^(1/2), corresponding to p=2 rather than p=3/2 in force coordinates. No universal exponent is asserted. Around Bond number ρgR²/γ≈1, a fixed-shape approximation is especially limited.

Smoothing changes surface shape and energy, not weight at fixed mass and uniform gravity. It may alter footprint, contact angles or shape factor and thereby increase or decrease retention. It is distinct from mass accumulation, volume-conserving coalescence, threshold crossing, sliding, edge detachment and falling. Coalescence coarsens a mass partition, whereas music refinement adds boundaries. Heat-flow smoothing is injective at finite positive time under the standard heat-equation model but its inverse is unstable; this is not proof that real drop dynamics are reversible. Surface equilibrium need not be flat. A hybrid model could distinguish pinned, sliding, pendant, falling and removed states with continuous mass, position, velocity and geometry variables. Re-pinning and evaporation can prevent release or subsequent falling. No dynamics of this kind are required by the current machine.

## 7. Inflow and minimum release angle [E, conditional model]

With a fixed shape law and constant retention parameters, small-drop critical volume scales as V_c∝(sin α)^(−3/2), and the ideal constant-height puddle threshold as (sin α)^(−2). With zero initial volume, constant inflow Q and no loss, T_r=V_c/Q. For a fixed inclined patch receiving vertical uniform rain, Q=I A cos α (I is rain depth per horizontal area per time; A is physical patch area). Hence:

- Controlled angle-independent inflow: T_r∝(sin α)^(−3/2) for small drops.
- Vertical rain, fixed glass patch: T_r∝(sin α)^(−3/2)/cos α.

For the second formula, on 0<α<π/2, d log T_r/dα=−(3/2)cot α+tan α. The unique minimum is tan²α=3/2, α=arctan√(3/2)≈50.76848° from horizontal, since the model diverges at both endpoints. This is a mathematical consequence of ideal assumptions, not a verified optimum for actual windshields; it does not apply to constant syringe inflow. The large volumes predicted near horizontal may invalidate the small-drop regime. Every time-scaling statement must identify its inflow law.

## 8. Six meanings of 1 [E/P]

Normalized length, terminal coordinate, conserved normalized total, multiplicative unit, one-column common grid P(1), and physical force-balance threshold are different mathematical objects. The arithmetic unit is not a prime; a shared endpoint does not show a new physical law. The proposed shared interface consists of explicitly typed quantities and maps, not a claim that they are equal.

## 9. Empirical hypotheses and deferred work [H/P]

- H1 [H], sole next proposed experiment: compare release threshold for continuous growth and coalescence under the same controlled conditions. Future supervised benchtop study with a stable non-glass inclined surface, one fixed angle and liquid, controlled measured inflow, repeated observations and predeclared equivalence margin; compare at matched total volume. No physical trial has been performed. A difference exceeding uncertainty and the margin challenges path independence; a nonsignificant result alone does not establish equivalence.
- H2 [H], deferred: critical-volume and release-time scaling with tilt and controlled inflow, distinguishing natural-rain projection.
- H3 [P]: ideal 3/2 merger boundary follows from volume addition, similarity and path-independent retention. A re-expression of H1 data, not an independent physical law.
- H4 [H], deferred: orientation of merging may change release volume through contact geometry. Not predicted by the volume-only model.
- H5 [H/P], deferred: changing geometry may change fitted exponent toward 2 for puddles. The conditional scaling is mathematical; the empirical crossover is unverified.
- H6 [H], deferred: post-merger relaxation can shift retention in either direction. Requires measurements of geometry and dynamics.

A failed prediction challenges its own assumptions first. The theoretical framework is not validated by agreement among AI reviewers or by the existing machine regression suite. No experiment, physics implementation or research expansion is authorized here.

## 10. Closure, provenance and engineering isolation

The eight-round discussion between the Author, ChatGPT and Claude, followed by Grok's independent critique and the final replies, accepted the principal findings with corrections. Important corrections included the transported/unmapped discrepancy distinction, the Γ-coordinate caveat, the rainfall projection factor and minimum angle, the conditional nature of physical scaling, the loss of cross-prime row assignments, and the distinction between mathematical proof and empirical validation. The final review also retained the original hypotheses rather than rewriting them as established findings.

References for established number-theory results: Franel and Landau (1924), Farey discrepancy equivalences; von Koch (1901), prime-number error estimates equivalent to RH; classical unique factorization and the von Mangoldt/Chebyshev identity. Physical context: Newtonian motion, surface tension and the Furmidge contact-angle-hysteresis retention approximation. This appendix is a consolidated record of the dialogue, not a claim of a fresh literature review or original theorem.

**Final status: MATHEMATICAL PHASE CLOSED — ACCEPTED WITH CORRECTIONS IN THE CHATGPT, CLAUDE AND GROK REVIEW RECORD. PHYSICAL VERIFICATION PENDING.**

No proof of RH, new gravitational law, physical connection between primes and gravity, or demonstrated dynamic unification of the three layers has been established. Known mathematics can establish valid links without novelty; an original mathematical contribution requires a genuinely new result. A physical connection to RH would require a rigorous derivation, not merely normalization to 1. Hilbert–Pólya is one possible research route, not the only one.

Continue the existing Mathematical Machine engineering work only from its existing authorized checkpoint and under the existing review gates. Do not reopen the historical 24 jobs, replace any merger, force prime column counts, add projects, or alter accepted source, tests, artifacts or the original Music Project on the basis of this appendix. Any future change must be separately proposed, reviewed and explicitly authorized by the Author. The complete independent archive and regression review required by the active README remains applicable to any later repository adoption of this documentation draft.
