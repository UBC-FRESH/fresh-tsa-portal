# Roadmap

The plan of record for the portal. `docs/TSA_BUILD_RUNBOOK.md` is the build
record; this file carries the phases.

## Issue Tracker Map

| Phase | Parent issue | Branch | Status |
| --- | --- | --- | --- |
| P1 Instances repository hygiene | #1 | `feature/p1-instances-hygiene` | complete |
| P2 Constraint-payload acquisition | #2 | `feature/p2-constraint-payloads` | active |
| P3 Release and workflow housekeeping | #3 | `feature/p3-release-housekeeping` | complete |
| P4 Committed-tree parity | #4 | `feature/p4-committed-parity` | active |
| P5 Release surface and repository hygiene | #6 | `feature/p5-release-surface` | complete |
| P6 Target-state plan | #15 | `feature/p6-target-state-plan` | complete |
| P7 Cleanup and release repair | #21 | `feature/p7-cleanup-and-release-repair` | active |
| P8 One compilation lineage | #17 | `feature/p8-one-compilation-lineage` | complete |
| P9 TSR base-case reproduction | #18 | `feature/p9-tsr-base-case` | complete |
| P10 Operational layer at TSA scale | #25 | `feature/p10-operational-layer` | active |
| P11 Cost and revenue cash flows | #27 | `feature/p11-cash-flows` | complete |
| P12 The harvest-level directive | #29 | `feature/p12-harvest-level-directive` | active |
| P14 Build workflow hygiene | #33 | `feature/p14-build-workflow-hygiene` | complete |
| P15 Machine-path ratchet | #35 | `feature/p15-machine-path-ratchet` | complete |
| P16 One consistent instance set, tracked | #40 | `feature/p16-consistent-instance-set` | active |
| P19 Make the instance curves TSR/BTC-faithful | #47 | `feature/p19-tsr-faithful-curves` | complete |

## Phase 1: Instances repository hygiene

Parent issue: #1
Branch: `feature/p1-instances-hygiene`
Status: complete

Goal: record the published scenario and the repaired yield curves in the
instances repository without sweeping in earlier uncommitted work.

- [x] P1.1 Stage and commit the session's instance artifacts - the stock-NDY
  targets and runs, the lane artifacts, and the repaired bundles and datasets
- [x] P1.2 Verify the committed tree against the curve guards and the portal gates

Acceptance criteria:

- Every session artifact is committed and every pre-existing uncommitted entry
  is untouched.
- No published dataset carries an all-zero, one-point, or non-finite managed
  yield curve.

## Phase 2: Constraint-payload acquisition

Parent issue: #2
Branch: `feature/p2-constraint-payloads`
Status: active

Goal: turn the deferred constraints into an acquisition queue and work it.

- [x] P2.1 Derive the acquisition queue from the constraint registers
- [ ] P2.2 Acquire and record the highest-demand layers - VQO, riparian and ESA,
  WTP, landscape units, WHA and UWR, OGMA (`#9`)
- [ ] P2.3 Apply an acquired layer in the WS4 instance and re-run it (`#10`)

Acceptance criteria:

- The queue is derived from the registers, never edited by hand.
- An acquired layer is recorded with its source and vintage before it is applied.
- Applying a layer changes the register and the plan together.

## Phase 3: Release and workflow housekeeping

Parent issue: #3
Branch: `feature/p3-release-housekeeping`
Status: complete

Goal: close the small gaps between the repository and the workflow it follows.

- [x] P3.1 Commit `releases/bc-scale-v1.2` and refresh the runbook's QA numbers
- [x] P3.2 Adopt the UBC-FRESH workflow validator and dashboard, after cleaning
  the absolute paths its hygiene scan rejects
- [x] P3.3 Give the repository a remote so phases can carry parent issues
- [x] P3.4 Land the FEMIC adapter adoption and record the merge in
  `fresh-tipsy`

Acceptance criteria:

- The release directory and the runbook match what the gates report.
- The validator and dashboard run green, or the remaining findings are recorded
  with their cause.

## Phase 4: Committed-tree parity

Parent issue: #4
Branch: `feature/p4-committed-parity`
Status: active

Goal: make the published tree pass the gates it documents, without sweeping in
in-flight work that is still uncommitted in a working tree.

- [x] P4.1 Land the instance-root default in `scripts/verify.py`, so a clean
  checkout resolves the consistent bundle the way the working tree already does
- [x] P4.2 Land the TSA 46 cross-check assertion that accepts either label, so
  the committed test matches the data the instances repository now publishes
- [ ] P4.3 Clear the deferred `F401`/`F841` findings the lint policy ignores (`#11`)

Acceptance criteria:

- `make ci` and `make verify` pass on a clean checkout of `main` next to the
  consistent instance bundle, with no environment variable set.
- The lint policy selects `F401` and `F841` again with no findings.

Evidence for P4.1 and P4.2: on a clean checkout of `adfb9f4` next to the bundle,
`make verify` reported every instance `MISSING` and
`tests/test_portal.py::test_tsr_cross_check_is_exposed` failed. Both fixes are
landed here as the minimal equivalent change; the wider in-flight edits in a
working tree stay uncommitted.


## Phase 5: Release surface and repository hygiene

Parent issue: #6
Branch: `feature/p5-release-surface`
Status: complete

Goal: bring the planning surfaces back in line with the repository, and carry the
approval the release work skipped.

- [x] P5.1 Record the out-of-workflow release and repository work (`#7`)
  - [x] Record the release convergence and the `bc-scale-v1.6` relabel
  - [x] Record `scripts/acquire_constraint_payload.py` and the TSA 01 payloads
  - [x] Record the tracking of the registers, builders, documents and screenshots
  - [x] Record the parking of the derived runs, tactical builders and artefacts
  - [x] Align `AGENTS.md` with the mandatory contract and add `HANDOFF.md`
- [x] P5.2 Ratify or undo the `bc-scale-v1.6` tag and GitHub Release (`#8`)
- [x] P5.3 Rebuild the release with correct dataset pins and simulated stock (`#14`)
  - [x] Resolve each instance's dataset from `instance.json` in the builder
  - [x] Check the pinned dataset and its manifest digest in the verifier
  - [x] Rebuild `bc-scale-v1.6` with simulation so the stock metrics come from
    the pinned data

Acceptance criteria:

- `ROADMAP.md`, `CHANGE_LOG.md`, `notes/` and the issues describe the repository
  as it is.
- `AGENTS.md` carries the mandatory planning, merge and approval rules.
- The tag and the release are either approved or removed, and the decision is
  recorded.
- The dashboard is green and the result is recorded in the changelog.

## Phase 6: Target-state plan

Parent issue: #15
Branch: `feature/p6-target-state-plan`
Status: complete

Goal: write the plan that maps the path from the repository as it stands to a
portal that can simulate a harvest-level directive for all 37 TSAs, and name the
phases that path needs.

- [x] P6.1 Write `notes/plan/0001-target-state.md`
  - [x] Record what exists and what is wrong, with evidence
  - [x] State the target so that it can fail
  - [x] Name the phases, their acceptance and their stop conditions
  - [x] Name the data the plan depends on and the fallback for each

Acceptance criteria:

- The plan exists, cites the repository state it starts from, and every phase in
  it has an acceptance test that can fail.
- The phases are queued as roadmap entries with parent issues when each launches.

Detailed plan: `notes/plan/0001-target-state.md`.
## Phase 7: Cleanup and release repair

Parent issue: #21
Branch: `feature/p7-cleanup-and-release-repair`
Status: active

Goal: the repository says what it is. The catalog matches the instances, the
published release is the corrected bundle, and the queue is mergeable in order.

- [ ] P7.1 Regenerate the catalog from the instances
  - [x] Read each instance's model status and note in `scripts/build_catalog.py`
  - [x] Regenerate `data/catalog/tsa_catalog.csv` and `.json`
- [ ] P7.2 Merge the queued pull requests in order
- [ ] P7.3 Re-point or replace the `bc-scale-v1.6` tag and GitHub Release
- [ ] P7.4 Record the stale femic branch and the instances repository's planning
  surfaces as decisions

Acceptance criteria:

- The catalog's model status and note come from the instances.
- The release verifies with the dataset pins checked.
- The roadmap matches the repository.

Detailed plan: `notes/plan/0001-target-state.md`, phase 7.

## Phase 8: One compilation lineage

Parent issue: #17
Branch: `feature/p8-one-compilation-lineage`
Status: complete

Goal: one recipe schema, one track grammar and one feature and account
vocabulary for all 37 datasets, with a validator that fails on drift.

- [x] P8.1 Build the dataset consistency validator and run it over all 37
  - [x] Check the manifest, the tables and their columns against the ws4 schema
  - [x] Check the track grammar, the feature vocabulary and the accounts
  - [x] Check that the instance declares its curve source
  - [x] Report vocabulary drift between instances
  - [x] Add tests that fail on a real deviation

Acceptance criteria:

- The validator runs over all 37 datasets and fails on a real deviation.
- Its report lists, per instance, every deviation from the single contract.
- The dashboard is green and the result is recorded in the changelog.

Detailed plan: `notes/plan/0001-target-state.md`, phase 8.
## Phase 9: TSR base-case reproduction

Parent issue: #18
Branch: `feature/p9-tsr-base-case`
Status: complete

Goal: parse the base-case harvest projection from each TSR rationale so the
instance's target profile can be compared with the published base case.

- [x] P9.1 Parse the base-case projections from the extracted rationales
  - [x] Parse the harvest levels, their roles and their durations
  - [x] Assemble a step profile and compare it with the instance's profile
  - [x] Report every TSA that could not be parsed, with the reason
  - [x] Add tests that fail on a wrong parse

Acceptance criteria:

- Every TSA with an extracted rationale has a parsed record with its source page
  and sentence, or a stated reason it could not be parsed.
- A check fails when a TSA has no parsed initial harvest level.
- The parsed profile is compared with the instance's current profile.

Detailed plan: `notes/plan/0001-target-state.md`, phase 9.

## Phase 10: Operational layer at TSA scale

Parent issue: #25
Branch: `feature/p10-operational-layer`
Status: active

Goal: each TSA gets an FHOPS operational plan built from its own strategic
schedule, replacing the 8-block pilot that all 37 instances carry.

- [ ] P10.1 Build an FHOPS scenario for one TSA from its strategic schedule
  - [x] Take the scheduled blocks in schedule order up to the annual target
  - [x] Read volumes and species from the instance's compiled dataset
  - [x] Split the strategic blocks into operational units of at most 15,000 m3
  - [x] Size a fleet for the four jobs the harvest system requires
  - [x] Assign every unit to a mill and solve the plan
  - [x] Report delivered volume by mill against the strategic schedule

Acceptance criteria:

- The scenario is generated from the instance's own schedule, with volumes and
  species from its dataset.
- The solver produces a plan, and the delivered volume is reported by mill
  against the strategic schedule.
- The dashboard is green and the result is recorded in the changelog.

Detailed plan: `notes/plan/0001-target-state.md`, phase 10.

## Phase 11: Cost and revenue cash flows

Parent issue: #27
Branch: `feature/p11-cash-flows`
Status: complete

Goal: each TSA gets a cash-flow model with every unit cost carrying a source.

- [x] P11.1 Compute the cash flows one operational plan induces
  - [x] Harvesting cost from the machines the plan schedules, at the FHOPS
    default machine rates
  - [x] Hauling cost from the committed route table
  - [x] Mill-gate revenue from the committed mill economics and
    willingness-to-pay tables
  - [x] Report what cannot be sourced instead of filling it in
  - [x] A check that fails when a component carries a number without a source

Acceptance criteria:

- Every cost and revenue component carries its source, or is reported
  unavailable with a reason.
- A check fails when a component carries a number without a source.
- The dashboard is green and the result is recorded in the changelog.

Detailed plan: `notes/plan/0001-target-state.md`, phase 11.

## Phase 12: The harvest-level directive

Parent issue: #29
Branch: `feature/p12-harvest-level-directive`
Status: active

Goal: for every TSA the portal publishes three runs — the TSR base case, 50
percent of the AAC and 75 percent of the AAC — each carried through the
strategic schedule, the operational plan and the cash flows.

- [ ] P12.1 Add a harvest-level axis and run one TSA at 50 and 75 percent
  - [x] Scale the AAC on the instance's own horizon
  - [x] Build the schedule, plan the first period and compute the cash flows
  - [x] Report the three scenarios side by side with their inputs

Acceptance criteria:

- The scenario profile is the AAC scaled by the level, on the instance's own
  horizon.
- Each level is carried through the schedule, the operational plan and the cash
  flows.
- The three scenarios are reported side by side with their inputs.
- The dashboard is green and the result is recorded in the changelog.

Detailed plan: `notes/plan/0001-target-state.md`, phase 12.

## Phase 14: Build workflow hygiene

Parent issue: #33
Branch: `feature/p14-build-workflow-hygiene`
Status: complete

Goal: the instance-build recipes say what each stage consumes, produces and must
satisfy, and a checker refuses a recipe that hides it.

- [x] P14.1 Define the build stages and rewrite the recipes to them
  - [x] Publish the stage contract in `workflows/freshforge/stages.yaml`
  - [x] Rewrite the five recipes with declared stages, artifacts, invariants and evidence
  - [x] Purge the writes into a compiled dataset directory, the writes into the shared bundle, the absolute machine paths and the generic recipe that hard-coded one TSA
- [x] P14.2 Keep the source stand identity through the THLB overlay
  - [x] Replace the raster fractions and the scale factors with an exact area-weighted allocation
  - [x] Carry the source fragment and write the stand geometry beside the fragments
  - [x] Report the allocated land base against the published targets and fail on a declared shortfall
- [x] P14.3 Add a checker that enforces the stage metadata
  - [x] `scripts/check_workflow_recipes.py` checks stages, artifacts, invariants, paths and the geometry stage
  - [x] The dashboard runs it as a gate
  - [x] The import no longer invents a diagnostic schedule or an FHOPS pilot

Acceptance criteria:

- Every recipe declares, for every stage, what it consumes, what it produces,
  the invariants that must hold and the evidence it leaves.
- No recipe writes into a compiled dataset directory or into the shared instance
  bundle outside the import stage, and none carries an absolute machine path.
- The THLB overlay keeps the source stand id, so a block can be traced to its
  stand and the geometry can be built from the same fragments.
- A checker fails on a recipe that breaks any of the above, and the dashboard
  runs it.

## Phase 15: Machine-path ratchet

Parent issue: #35
Branch: `feature/p15-machine-path-ratchet`
Status: complete

Goal: no tracked code carries an absolute machine path, and a gate refuses a new
one.

- [x] P15.1 Derive every workspace path from the repository's own location
  - [x] The 50 scripts that wrote the workspace root out in full derive it from their own location
  - [x] The four scripts and three shell scripts that pointed at a sibling directory derive it from the repository
  - [x] The three scripts that read the CLEWs project take `CLEWS_ROOT` or `--clews-root` and stop when it is not set
- [x] P15.2 Add a gate over every tracked script, with an allowlist that can only shrink
  - [x] `scripts/check_machine_paths.py` scans `scripts`, `workflows`, `portal` and `tests`
  - [x] `workflows/machine_path_allowlist.yaml` records an exception with a reason, and a stale entry is a finding
  - [x] The dashboard runs it as the `paths` gate and eight tests cover it

Acceptance criteria:

- No tracked file under `scripts`, `workflows`, `portal` or `tests` carries an
  absolute machine path.
- A file that has to carry one is listed in `workflows/machine_path_allowlist.yaml`
  with a reason, and an entry whose file no longer carries a path is a finding.
- The dashboard runs the gate and the test suite covers it.

## Phase 16: One consistent instance set, tracked

Parent issue: #40
Branch: `feature/p16-consistent-instance-set`
Status: active

Goal: every instance the portal serves is built the same way, in the portal's own
lanes, and every instance is tracked in a DataLad dataset that follows the dev
workflow.

- [ ] P16.1 Rebuild TSA 08 and TSA 27 in the portal's lanes
  - [x] Run the upstream driver into `full-builds/tsa-27` and `full-builds/tsa-08`
  - [x] Point both recipes at the portal lanes and drop the external-lane declarations
  - [ ] Run the recipe stages and import both instances
- [ ] P16.2 Track the instance dataset
  - [x] Add `AGENTS.md`, `ROADMAP.md`, `CHANGE_LOG.md` and `scripts/check_bundle.py` to `tsa-instances-consistent`
  - [x] Commit the 154 datasets, runs, targets and scripts that were untracked
  - [ ] Give the dataset a remote so its issues and pull requests exist
- [ ] P16.3 Import both instances and rebuild the release
  - [ ] Rebuild `bc-scale-v1.6` against the dataset's new commit and republish it

Acceptance criteria:

- Both instances are built by the same driver and the same recipe as the other
  35, and imported the same way.
- The instance dataset carries `AGENTS.md`, `ROADMAP.md`, `CHANGE_LOG.md` and a
  gate that can fail, and holds no untracked work.
- The release pins the dataset's new commit and its verifier passes.

## Phase 19: Make the instance curves TSR/BTC-faithful

Parent issue: #47
Branch: `feature/p19-tsr-faithful-curves`
Status: complete

Goal: remove the legacy TIPSY bridge from the build path and replace every
instance's managed yield curves with known-valid TSR/BTC curves, recording the
actual curve source in every instance.

- [x] P19.1 Remove the bridge from the build path
  - [x] Delete `fresh-community-forests/scripts/tipsy_bridge.py` and its callers
  - [x] Add `scripts/run_btc_curves.py` and `scripts/build_known_curve_bundle.py`
  - [x] Add the `known_curve_bundle` stage to the recipe contract and recipes
- [x] P19.2 Rebuild all 35 instances with the known-valid curves
  - [x] Build `data/model_input_bundle_tsr` for all 35 from validated TSR/BTC sources
  - [x] Record the actual curve source in every `instance.json`
- [x] P19.3 Resolve the published-profile gaps under honest BTC/TSR curves
  - [x] Add the FreshForge scenario-solve workflow and the `scenario_solve` stage
  - [x] Run the resident state-watch SA from the explicit seed on all 35 instances
  - [x] After P19.7: 35/35 meet every active published target exactly (objective 0.0, exact replay); 0 `targets_short`
  - [x] Run continuations from the solved schedules and record the required TSR target/AAC/landbase/curve or continuation decisions for every shortfall in `notes/reports/phase-19-shortfall-dispositions.md` and the provenance manifests; no bridge fallback
- [x] P19.4 Enforce canonical TSA model contracts and remove the generic lane shortcut
  - [x] Add machine-readable contracts for all 35 TSAs and the `contracts` dashboard gate
  - [x] Restore TSA 03 to the documented 35-AU OAF1-5%/genetic-worth model (`compiled-35au-gw`)
  - [x] Remove `scripts/run_btc_curves.py` and generic lane-input curve generation; encode TSA 03's canonical FreshForge workflow
- [x] P19.5 Rebuild the six flagged lane-generated curve sources from published TSR regeneration assumptions
  - [x] Extract the published TSR regeneration tables into `data/tsr_regeneration_assumptions/` (plus TSA 22/25 provincial site-productivity AU samples)
  - [x] Add the contract-declared builder `scripts/rebuild_tsr_regeneration_bundle.py`, the FreshForge workflow `workflows/freshforge/contracts/tsa-regeneration-rebuild.yaml`, and contract `regeneration_rebuild` declarations with residual caveats
  - [x] Rebuild canonical `provenance/model_input_bundle_tsr` bundles for TSA 02, 04, 17, 22, 25 and 30, sync their compiled-tsr curves, and clear all `lane_generated_unverified` statuses
  - [x] Re-solve the six rebuilt lanes via FreshForge: initially TSA 04, 17 and 30 met targets while TSA 02, 22 and 25 were `targets_short` (the P19.5 curve sync left stale curve-derived treatment ages); after P19.6 all six meet active targets and contracts gate green
- [x] P19.6 Refresh curve-derived CC minimum harvest ages after the six-lane curve sync
  - [x] Fix `scripts/sync_compiled_curves.py` to recompute `treatments.begin = CMAI age - 20` from each rebuilt treated curve and record per-AU updates in the dataset manifest
  - [x] Re-sync the six datasets, regenerate seed schedules and re-solve through the scenario-solve workflow: TSA 02, 04, 17, 22, 25 and 30 all `targets_met` (objective 0.0, exact replay)
- [x] P19.7 Rebuild the remaining eight generic fallback lanes
  - [x] Add `scripts/extract_remaining_tsr_regeneration_assumptions.py` and published assumptions/defaults for TSA 10, 14, 15, 20, 27, 31, 38 and 43 plus species-band provincial site-productivity samples
  - [x] Add eight contract-declared builders, `regeneration_rebuild` declarations/caveats, and workflow nodes
  - [x] Rebuild canonical bundles, sync compiled-tsr curves/treatments, apply published TSA 15/27 minimum harvest ages, correct TSA 38 planted method and TSA 31 UNK_SX mapping, and re-solve all eight
  - [x] All eight `targets_met` (objective 0.0, exact replay); overall 35/35 `targets_met`, provenance 35 validated / 0 review

- [x] P19.8 Close out Phase 19 and rebuild the release for the dashboard
  - [x] Rebuild `bc-scale-v1.7` against dataset `4300f2aa` with 35 validated, 0 review, 2 screening-only and no problems
  - [x] Point `scripts/dashboard.py`, the Makefile, CI, the portal release page and the analytics dashboard inputs at `bc-scale-v1.7`
  - [x] Record the close-out, regenerate the dashboard payload and verify every portal gate GREEN
