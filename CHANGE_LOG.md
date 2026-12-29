# Change Log

Newest entries last. Each milestone gets a dated entry.

## 2026-12-13

- Added the workflow planning surfaces: `AGENTS.md`, `ROADMAP.md`, and this
  changelog. The roadmap carries P1 (instances repository hygiene, complete),
  P2 (constraint-payload acquisition, active), and P3 (release and workflow
  housekeeping, planned). Parent issues stay `TBD` until the repository has a
  remote.
- Committed the session's instance artifacts in `tsa-instances-consistent` as
  `47ffab3`: the stock-NDY targets and runs for all 37 TSAs, the lane artifacts
  and repaired bundles for TSA 12/13/41/43, the rebuilt base cases, and the
  repaired compiled curves. Pre-existing uncommitted work was left untouched.
- Added `scripts/build_constraint_payload_queue.py` and the derived
  `docs/CONSTRAINT_PAYLOADS.md`: 304 deferred spatial constraints across 214
  required layers, with the TSAs waiting for each.
- The BatchTIPSY lane in this repository is a thin driver over `fresh_tipsy.btc`;
  the lane rules, the FreshForge provider, and the workflow document live in
  `fresh-tipsy` (phase 7, merged as `44db886`).
- Completed P3.1: committed `releases/bc-scale-v1.2` and refreshed the runbook's
  QA numbers, which now match the report (`flagged: 6`, `ndy_scenarios: 37`,
  `ndy_satisfied: 36`).
- Completed P3.2: adopted the UBC-FRESH workflow validator and a portal
  dashboard. The validator reports 0 errors and 0 warnings; the hygiene work
  removed 14,080 findings by ignoring local TIPSY scratch, parameterising the
  interpreter paths, normalising generated CSV line endings, and rebuilding the
  release bundles with an LF writer.
- Completed P3.3: published the repository at
  `https://github.com/UBC-FRESH/fresh-tsa-portal` (public) and created parent
  issues #1, #2, and #3 for the roadmap phases. Six oversized generated
  road-network tables were dropped from history to satisfy the 100 MB file
  limit; they stay on disk and are rebuilt by the supply-chain scripts.
- Added the workflow surfaces the validator expects: `notes/README.md`,
  `docs/llms.txt`, a Sphinx site that builds the runbook, QA, rollout, and
  payload queue plus API pages, `requirements-dev.txt`,
  `.pre-commit-config.yaml`, issue templates, a docs workflow, and the test
  modules for the validator, the planning surfaces, the dashboard, the scripts,
  their docstrings, and the QA report's invariants.
- Made the hosted CI run the repository's own gates on a clean checkout: the dev
  requirements now carry the parquet engine and pin `fresh-tipsy` at the commit
  that ships the BTC lane (the 0.1.0 PyPI release predates it), the compiled
  curve scan honours `TSA_INSTANCES_ROOT` and skips when the sibling instance
  bundle is absent, and the workflow runs the validator and verifies the current
  release bundle.
- Completed P3.4: FEMIC merged the optional `fresh-tipsy` adoption to its `main`
  as `58dd34b` (pull request UBC-FRESH/femic#614, parent issue #613). The portal
  lane already ran on `fresh_tipsy.btc`; FEMIC now carries the same package as an
  optional extra with the import-safe adapter `femic.fresh_tipsy`. The merge is
  recorded in `fresh-tipsy` at `a6929ec`.
- Hosted CI is green on `main`: lint, the workflow validator, the test suite, and
  the release check run on a clean checkout, and the docs site deploys from
  `main`.
- Landed P4.1 and P4.2: `scripts/verify.py` now resolves the consistent instance
  bundle by default and falls back to the archive `instances/` directory, and the
  TSA 46 cross-check test accepts either the `GBR spatial THLB cross-check` or the
  `Official TSR cross-check` label. A clean checkout of `main` next to the bundle
  now passes `make ci`, `make verify`, and the dashboard with no environment
  variable set.
## 2026-12-14

- P7.1: `scripts/build_catalog.py` now reads each instance's model status and
  note, so the catalog stops describing validated instances as screening. The
  regenerated catalog reports 35 full and 2 screening instances, with the
  instances' own notes. The boundary files are unchanged.
- Dashboard: GREEN on validator, tests, provenance, release and verify.




- Recorded the work that landed directly on `main` outside any phase: the
  release convergence on one bundle and the relabel to `bc-scale-v1.6`
  (`97d4a90`, `ef1bf12`, `f1f32d5`); `scripts/acquire_constraint_payload.py` and
  the three TSA 01 payloads (`7f443b4`); the tracking of the 37 constraint
  registers, their builders, the per-TSA documents and the screenshots
  (`7371654`); and the parking of the derived runs, the per-TSA tactical
  builders and the experiment artefacts (`160f06a`).
- Created the scaffold the workflow requires: parent issue #6 with child issues
  #7 and #8, child issues #9, #10 and #11 under the active phases, and the
  branches `feature/p2-constraint-payloads`, `feature/p4-committed-parity` and
  `feature/p5-release-surface`.
- Aligned `AGENTS.md` with the mandatory contract and added `HANDOFF.md`.
- The tag `bc-scale-v1.6` and the GitHub Release were created without the
  approval the workflow requires; the decision is P5.2, issue #8.
- Dashboard: GREEN on validator, tests, provenance, release and verify.
\n
- Wrote `notes/plan/0001-target-state.md`: the path from the repository as it
  stands to a portal that can simulate a harvest-level directive for all 37
  TSAs. It records the four compilation lineages, the base-case targets that run
  from 0.81 to 1.97 times the AAC, the FHOPS pilot that is identical in all 37
  instances, the economics prototype that exists for one TSA, and the phases
  (7 to 13) that close those gaps.
- P9.1: `scripts/parse_tsr_base_case.py` parses the base-case harvest projection
  from the extracted TSR rationales and writes one record per TSA with its source
  page and sentence. Of 34 rationales, 24 yield an initial harvest level and 20
  assemble a step profile; the rest are reported with the reason. The parsed
  profile is compared with the instance's profile: TSA 01 and TSA 02 match, TSA
  03 differs by 5.8 percent in the first year and does not carry the parsed
  long-term level.
- P8.1: `scripts/validate_dataset_consistency.py` states the single dataset
  contract and checks all 37 instances against it. All 37 datasets match the ws4
  schema, the track grammar and the account groups. The validator currently
  reports 8 violations across 8 instances: six datasets carry accounts that name
  attributes the dataset does not have (tsa-13, 16, 24, 31, 41, 48), and the two
  Great Bear Rainforest screening instances declare no curve source (tsa-46, 47).
  TSA 03 is the one instance whose feature vocabulary differs from the others.
  The validator is not yet a dashboard gate, because it fails until those
  violations are fixed.
- Dashboard: GREEN on validator, tests, provenance, release and verify.
- P8.1 follow-up: the eight violations are repaired in the instance bundle. Six
  datasets carried accounts added after compilation that name attributes with no
  rows in their own dataset; no target references them and they are removed. The
  two Great Bear Rainforest instances now declare the curve source their
  provenance already recorded. The validator reports 0 violations across 37
  instances and exits zero; one instance (tsa-03) still differs from the others in
  its feature vocabulary, which is the remaining lineage work.
- P9.1 follow-up: the parser now reads levels written in millions, the "was set
  at" and "initial harvest of" phrasings, durations stated as "the first
  decade", "a decade", "through the entire forecast" or "over the N-year
  forecast", and later steps that start "after an additional N decades", "in
  decade N", "N years into the forecast" or "beginning in the Nth decade". A
  figure per hectare is not taken for a level, and the horizon is the longest
  forecast period the rationale names. 33 of 34 rationales now yield an initial
  harvest level and 31 assemble a profile; tsa-18 states no initial level in the
  extracted text, and tsa-09 and tsa-40 state no duration. Eleven tests cover the
  parser.
- Dashboard: GREEN on validator, tests, provenance, release and verify.
- P9.1 follow-up: `scripts/rebuild_from_tsr_profile.py` builds a TSA's schedule
  from its parsed TSR base-case profile and compares it with the base case the
  instance carries. TSA 01 already follows the parsed profile: the rebuilt
  schedule totals 125,652,640 m3, the same as the instance, and meets every
  period. TSA 03 does not: its instance profile totals 162,580,800 m3 against
  the TSR's 167,587,800 m3, and the schedule rebuilt to the TSR profile totals
  163,889,008 m3 and is not feasible, so the dataset cannot meet the published
  base case in every period.
- Dashboard: GREEN on validator, tests, provenance, release and verify.
- P10.1: `scripts/build_fhops_scenario.py` builds an FHOPS operational scenario
  from a TSA's own strategic schedule. For TSA 01 and the first period it takes
  the scheduled blocks in schedule order up to the annual target, reads their
  volumes and species from the compiled dataset, splits them into operational
  units of at most 15,000 m3, sizes a fleet for the four jobs the harvest system
  requires, assigns every unit to the nearest operating facility, and solves the
  plan. The plan completes all 40 units and delivers 528,781 m3 against an annual
  target of 506,890 m3: 282,920 m3 to MILL-626, 155,395 m3 to MILL-390 and
  90,466 m3 to MILL-188, with a species mix of 437,715 m3 BL, 205,574 m3 SE and
  53,883 m3 PLI. The first run exposed that the pilot's three machine roles
  cannot complete a block: the default harvest system needs a loader as its
  fourth job.
- P9.1 follow-up: the parsed-profile rebuild ran over every TSA whose profile is
  assembled. Of 31 profiles, 6 reproduce the base case the instance carries
  (tsa-01, 02, 05, 08, 16, 30), 25 differ, and 8 cannot be met by the dataset at
  all (tsa-03, 07, 14, 15, 25, 27, 29, 31). The differences run from -34 percent
  (tsa-23) to +21 percent (tsa-12).
- The parsed profiles are still incomplete for some TSAs: the parser places the
  levels it can and extends the last step, so a missing later step shows up as a
  difference. TSA 12 and TSA 23 are examples. Each difference therefore needs a
  per-TSA review before it is read as an instance defect.
- Dashboard: GREEN on validator, tests, provenance, release and verify.
- P9.1 follow-up: the parser now places a later step stated in the same sentence
  ("maintained for 50 years before declining by 10 percent to an annual rate of
  903 000 cubic metres, maintained for ten years"), reads a duration or a start
  marker only from the sentence that states the level, and lets a step with its
  own duration move the cursor. Ten parsed profiles changed: seven moved closer
  to the instance's own base case, and tsa-04 now reproduces it exactly; three
  moved further (tsa-13, tsa-17, tsa-44) and tsa-24 is no longer assembled,
  because the duration it carried had been read from the following sentence.
- The rebuild was re-run over every assembled profile: 30 profiles,
  7 reproduce the base case the instance carries (tsa-01, tsa-02, tsa-04, tsa-05, tsa-08, tsa-16, tsa-30),
  23 differ and 9 cannot be met by the dataset
  (tsa-03, tsa-07, tsa-13, tsa-15, tsa-20, tsa-25, tsa-27, tsa-29, tsa-31). A result for a TSA that is no longer
  assembled is removed, so the evidence always describes the profiles in use.
- Dashboard: GREEN on validator, tests, provenance, release and verify.
- P11.1: `scripts/build_cash_flows.py` turns an operational plan into cash
  flows. For the TSA 01 plan it reports 4,691,716 CAD of harvesting cost at the
  FHOPS default machine rates, 4,350,159 CAD of hauling cost from the committed
  route table and 32,976,828 CAD of mill-gate revenue from the committed mill
  economics and willingness-to-pay tables. Stumpage has no source in the
  repository and is reported unavailable. Only 282,920 of the 528,781 m3 the
  plan delivers has both a route and a mill value, so no net is reported; the
  covered portion nets 23,934,953 CAD and is labelled as such. `--check` fails
  when a component carries a number without a source.
- P9.1 follow-up: the parser now reads a projection the way the rationale states
  it. A level counts only when it is an annual harvest level, so a growing-stock
  figure is not one; the text between two levels is split at the phrase that
  introduces the next level, so a duration or a start marker belongs to the level
  it describes; a projection is a passage, the sentence that states the initial
  level and the sentences that follow it on the same page; a level's timing is
  read from any mention that states it; the projection the rationale itself names
  as the base case is preferred; and a level that is only compared with the base
  case is left out.
- Twelve parsed profiles changed. Five now reproduce their instance's base case
  exactly (tsa-09, tsa-13, tsa-20, tsa-24, tsa-44) and nine moved closer to it.
  One moved further, tsa-15, where the step the parser had been reading was a
  comparison phrase - "a long-term level 100 000 cubic metres lower than in the
  base case" - and the instance still differs.
- The rebuild was re-run over every assembled profile: 32 profiles, 12 reproduce
  the base case the instance carries (tsa-01, tsa-02, tsa-04, tsa-05, tsa-08,
  tsa-09, tsa-13, tsa-16, tsa-20, tsa-24, tsa-30, tsa-44), 20 differ and 6 cannot
  be met by the dataset (tsa-03, tsa-07, tsa-15, tsa-25, tsa-27, tsa-29). The
  differences run from -68.7 percent (tsa-45) to +14.0 percent (tsa-12). Two
  rationales still cannot be assembled: tsa-18 states no initial level and tsa-40
  states no duration and no later step.
- Dashboard: GREEN on validator, tests, provenance, release and verify.
- P12.1: `scripts/run_harvest_level_scenario.py` adds a harvest-level axis. It
  writes a profile of the AAC times the level on the instance's own horizon,
  builds the schedule, plans the first period operationally and computes the cash
  flows, then reports the scenarios side by side. For TSA 01 the base case
  schedules 125,652,640 m3 and delivers 528,781 m3 in the first-period slice;
  50 percent of the AAC schedules 50,202,678 m3 and delivers 299,281 m3; 75
  percent schedules 75,152,156 m3 and delivers 377,903 m3. All three are feasible
  at the strategic level. The net is unavailable for every scenario, because the
  cash flow covers only the mills that have both a route and a value.
- The operational builder now takes an external schedule and takes the period's
  volume from the schedule it plans, so a scenario schedule and the instance's
  own run are treated the same way.
- P12.1 follow-up: the cash flow now covers the whole delivered volume. The
  operational plan assigns each block to the nearest facility in the TSA's own
  route table, where every facility carries a road distance, a haul cost and a
  mill value, instead of the nearest facility in the province-wide table. The
  cash-flow builder reads that facility directly. For TSA 01 the coverage is
  528,781 of 528,781 m3 and the net is reported for every scenario.
- P12.1 follow-up: the harvest-level run covers three TSAs. Net cash flow for
  the first-period slice: TSA 01 47,384,415 CAD at the base case, 27,014,288 CAD
  at 50 percent and 34,252,902 CAD at 75 percent; TSA 02 67,530,418, 30,296,297
  and 44,933,322 CAD; TSA 05 58,080,508, 32,234,435 and 42,214,601 CAD. Every
  scenario is feasible at the strategic level and every delivered cubic metre is
  covered by a route and a mill value.
- P12.1 follow-up: TSA 08 (1,131,884 blocks) completes its base case — 632,662,250 m3
  scheduled over 170,385 blocks and 3,243,721 m3 delivered in the first-period
  slice — but the 50 and 75 percent scenarios did not finish inside a 28-minute
  run budget, so the TSA is not published. The largest TSAs need a longer budget
  or a coarser operational slice; that is a limit of the current increment, not
  of the model.
- P12.2: the operational slice now covers the year's target with operational
  units rather than whole stands, so a stand larger than the year is not carried
  whole into the plan and two harvest levels do not collapse onto the same slice.
  A landing's machines are sized against that landing's own volume, so the fleet
  grows with the work and not with the number of landings. A scheduled block with
  no centroid is left out of the plan and reported instead of crashing the build.
  `scripts/summarise_harvest_level.py` reads every run and writes the
  province-wide table.
- P12.2: the base case, 50 percent and 75 percent runs now cover 34 of the 37
  TSAs in the bundle, each with its schedule, operational plan and cash flows,
  and `scenarios/harvest_level/SUMMARY.md` carries the province-wide table. Over
  those 34 TSAs the first-year slice delivers 42,287,721 m3 and nets
  3,208,628,465 CAD at the base case, 18,223,499 m3 and 1,378,249,288 CAD at 50
  percent, and 27,151,249 m3 and 2,029,519,301 CAD at 75 percent. Stumpage has no
  source in the repository, so the nets are before stumpage.
- Three TSAs are reported rather than published: tsa-24's heuristic solve did not
  finish inside a 60-minute budget, and tsa-46 and tsa-47 carry no base-case
  profile in the instance. tsa-27's plan leaves out one block with no centroid
  and reports it.
- P12.2 follow-up: `scripts/run_harvest_level_scenario.py` now passes the
  instance root to the operational builder. A run against another bundle built
  its schedule on that bundle and then planned it against the default bundle's
  dataset and geometry, which delivered 654 m3 instead of 657,535 m3 when the
  rebuilt TSA 13 was checked.
- Dashboard: GREEN on validator, tests, provenance, release and verify.
- P14.1: `workflows/freshforge/stages.yaml` is the build-stage contract, and the
  five recipes were rewritten to it. Every node now declares the stage it
  implements, the artifacts it produces, the invariants that must hold and the
  evidence it leaves. Purged: the "generic" recipe that hard-coded TSA 38, the
  seed schedules written inside compiled dataset directories, the recipe that
  wrote its dataset and run into the shared instance bundle, and the absolute
  machine paths in two recipes.
- P14.2: `scripts/apply_faib_thlb.py` no longer rasterises the layer at 20 m and
  scales the totals to the targets. It maps each FAIB polygon onto the stand
  fragments by exact intersection, so the land base totals the layer's own AFLB
  and THLB; it carries the source fragment on every row, writes the stand
  geometry beside the fragments, and reports the allocated area against the
  published targets. A recipe that accepts a shortfall declares it with
  `--max-shortfall-pct`.
- P14.3: `scripts/check_workflow_recipes.py` rejects a recipe that runs a stage
  without declaring it, declares an artifact its command does not write, writes
  into a dataset directory or the shared bundle, carries an absolute path, points
  at another TSA, or compiles or imports a dataset without building the geometry
  that belongs to it. The dashboard runs it as a gate, and ten tests cover the
  rules. `scripts/import_built_full_instance.py` no longer invents a diagnostic
  sample schedule or an 8-block FHOPS pilot: both are opt-in, and the import
  takes the base-case run the workflow produced.
- Dashboard: GREEN on validator, tests, recipes, provenance, release and verify.
- P14.3 follow-up: the rewritten recipes were loaded by the FreshForge engine
  itself, not only by the portal checker. All five load, validate against the
  FEMIC provider registry and plan with no errors.
- The import was exercised against the rebuilt TSA 13 instance: with `--run` it
  copies the base-case run into the instance and points the record at it, copies
  the block centroids, writes no FHOPS pilot and records which placeholders were
  written. Without `--run` or `--allow-diagnostic-schedule`, and without
  `--geometry` or `--allow-missing-geometry`, it refuses to publish.
- The import record no longer lies: it points at the run it imported, takes the
  scheduled volume from that run, and its note says whether a pilot or a
  diagnostic schedule was written.
- `scripts/build_full_batch.py` is covered by two tests: the default build stops
  at the Patchworks export and runs neither a second dataset nor an import, and
  `--legacy` still reaches the old lineage.
- Dashboard: GREEN on validator, tests, recipes, provenance, release and verify.
- P14.3 follow-up: the TSA 27 recipe's chain was run end to end through the
  FreshForge engine on the lane's own fragments. `thlb_overlay`,
  `compile_dataset`, `validate_dataset`, `base_case_seed`, `base_case_simulate`,
  `base_case_summary`, `instance_geometry` and `import_instance` all succeeded in
  38 seconds, and the imported instance carries the run, the geometry and no
  placeholder.
- The run exposed two things the old pipeline hid. The TSA 27 FAIB layer totals
  236,125 ha AFLB and 57,908 ha THLB against the recipe's published targets of
  216,217 and 51,454, so the overlay now fails on a two-sided tolerance instead
  of scaling the difference away. And the land base cannot meet the published
  base case: the run schedules 35,974,778 of 42,388,000 m3 with a minimum period
  ratio of 0.353, which the old diagnostic sample schedule never tested.
- `scripts/summarise_base_case_run.py` writes the run summary the instance, the
  release and the TSR comparison read, from the seed schedule and the
  simulation, and the four recipes gained a `base_case_summary` stage for it.
- Dashboard: GREEN on validator, tests, recipes, provenance, release and verify.
- P14.3 follow-up: `fresh-community-forests/scripts/tipsy_bridge.py`, the one
  script the upstream stage runs that had not been read, was reviewed. It writes
  only under the instance root and records the table, its digest and the
  requested and used site index per feature, but it also borrowed a site index
  from another species when the feature's own was missing, and clamped a feature
  with no site index into the selected table's range. Both were silent. The
  bridge now records the column each site index came from, counts the borrowed
  and clamped features in its sidecar and reports them on the console; on the
  TSA 13 lane input that is 9 borrowed and 1 clamped of 30 features.
- The bridge is now a declared stage: `tipsy_bridge` in the stage contract, with
  its invariants and evidence, covered by the TSA 38 recipe's upstream node.
- `scripts/build_full_batch.py` no longer carries the absolute path of a TIPSY
  database in another user's directory; the location comes from
  `FRESH_TIPSY_SOURCE` or `--tipsy-source`, and the driver refuses to run
  without it.
- Dashboard: GREEN on validator, tests, recipes, provenance, release and verify.
- P14.3 follow-up: the five bespoke scripts the recipes call were read in full.
  `reconstruct_tsa07_young_thlb.py` gave every young stand the middle site-index
  level and filled a missing ecozone with 14, and carried an absolute machine path
  as the default THLB layer that the recipe relied on.
  `prepare_tsa07_existing_managed.py` gave every stand it moved to an
  existing-managed analysis unit the middle site-index level, silently.
  `fix_tsa07_existing_managed_xml.py` recorded its edits only on the console.
  `replace_curves_with_btc.py` skipped a track whose analysis unit was missing
  from the bundle and a bundle curve with no points, and left the dataset manifest
  untouched. `prepare_tsa08_thlb.py` filled `area_ha` from the geometry silently
  and carried the same absolute default.
- All five now write a summary beside their output that counts what they imputed
  or filled, the two machine defaults are gone (`--thlb` is required), and the
  curve replacement fails when the bundle does not cover every managed track
  unless `--allow-partial` is passed, and records the replacement in the dataset
  manifest.
- `reconstruct_young_cohort` and `prepare_existing_managed` are declared stages
  with their invariants and evidence, the TSA 07, 08 and 01 recipes name the new
  evidence, and the checker now scans every script a recipe calls for absolute
  machine paths.
- Dashboard: GREEN on validator, tests, recipes, provenance, release and verify.
- P14.3 follow-up: a scan of the build path for block caps and sample shortcuts
  (`MAX_BLOCKS`, `max_blocks`, `max-blocks`, "40 blocks", `sample_schedule`,
  "linkage sample") was read against the recipes. No recipe calls any of the
  scripts that carry those patterns: they build the supply-chain and road layers,
  not the instances. The only hits inside the build path were the helpers
  `import_built_full_instance.py` pulls from `promote_full_instances.py`:
  `_sample_schedule` is reachable only through `--allow-diagnostic-schedule`,
  `_parse_run`'s account fallbacks run only on the legacy import path, and
  `_full_map`'s boundary fallback is guarded.
- The upstream stage depends on `data/catalog/tsa_boundaries.gpkg`, which is
  generated and untracked, so a clean clone cannot run it. `build_full_batch.py`
  and `build_screening_instance.py` now stop with the command that builds the
  layer, and the stage contract names the catalogue and the invariant.
- Dashboard: GREEN on validator, tests, recipes, provenance, release and verify.
- P14.3 follow-up: the upstream stage was run end to end against a scratch lane.
  `build_full_batch.py --only tsa-13 --force --instance-root <scratch>` ran the
  VRI clip, `femic run`, the TIPSY bridge, `femic tsa post-tipsy` and the
  Patchworks export and stopped there, as the purge intends. It produced 65,532
  stands in the checkpoint, 30 analysis units in the bundle and 65,532 exported
  fragments with the recipe XML - the same counts the lane carries - and the
  bridge recorded 9 borrowed and 1 clamped site index in its sidecar. The
  upstream stage therefore runs with the purged driver.
- Dashboard: GREEN on validator, tests, recipes, provenance, release and verify.
- P14.3 follow-up: the TSA 27 and TSA 08 recipes build into
  `femic/external/femic-tsa27-instance` (22 GB) and
  `femic/external/femic-tsa08-instance` (21 GB) - another repository's tree, in
  an area that repository ignores, and a checkout that carries uncommitted work.
  The checker now refuses a write into another repository unless the workflow
  declares it as an external lane with a reason, and both recipes declare it.
- Dashboard: GREEN on validator, tests, recipes, provenance, release and verify.
- P14.3 follow-up: the five bespoke scripts were executed against their lanes,
  into scratch roots. `reconstruct_tsa07_young_thlb.py` added 2,454 young stands
  carrying 23,529 ha of THLB, imputed the middle site-index level for all of them
  and left 227 columns empty, all recorded. `prepare_tsa07_existing_managed.py`
  built a 34-analysis-unit bundle and moved 4,352 stands onto existing-managed
  units, recording the level it imputed. `fix_tsa07_existing_managed_xml.py`
  made 68 minimum-age changes and 7 analysis-unit transitions and wrote its
  summary. `prepare_tsa08_thlb.py` filled the AFLB field on 266,147 polygons and
  recorded it. `replace_curves_with_btc.py` replaced the managed curves from the
  BTC bundle, which covers every managed track, and recorded the replacement in
  the dataset manifest.
- Dashboard: GREEN on validator, tests, recipes, provenance, release and verify.
- P14 close-out: `notes/reports/phase-14-report.md` records what the review
  found - 168 findings against the recipes as they were on `main`, 0 against the
  rewritten ones - what changed, what was executed, and what the phase does not
  claim. `apply_faib_thlb.py`'s docstring named the flag `--max-shortfall-pct`,
  which no longer exists; it names `--max-deviation-pct`.
- Dashboard: GREEN on validator, tests, recipes, provenance, release and verify.
- P14 close-out, recorded limit: the machine-path rule covers the recipes and
  the scripts they call, not the whole repository. 503 tracked files still carry
  an absolute machine path (59 under `scripts/`, 4 under `data/`, 440 generated
  scenario and instance records); none is in the build path. The report proposes
  ratcheting the rule to every tracked script in the next phase.
- P15: the machine-path rule now covers every tracked script, not only the ones
  a recipe calls. `scripts/check_machine_paths.py` scans `scripts`, `workflows`,
  `portal` and `tests` and refuses a file that carries an absolute machine path
  unless `workflows/machine_path_allowlist.yaml` lists it with a reason; an
  entry whose file no longer carries a path is itself a finding, so the list can
  only shrink. The dashboard runs it as the `paths` gate and eight tests cover
  it. The allowlist is empty.
- P15: the 61 files under `scripts/` that carried a machine path no longer do -
  the 59 that were there when the phase started and the two the P2 merge brought
  in. The 50 that wrote the workspace root out in full derive it from their own
  location, the four that pointed at a sibling directory derive it from the
  repository, the three shell scripts resolve it from `BASH_SOURCE`, and the
  three that read the CLEWs project take `CLEWS_ROOT` or `--clews-root` and stop
  when it is not set. `rebuild_tsa07_existing_managed.sh` now passes the THLB
  layer the reconstruction requires, and the README examples are relative.
- Dashboard: GREEN on validator, tests, recipes, paths, provenance, release and
  verify.
- The ten stacked pull requests merged into `main`, bottom-up: #22, #12, #16,
  #19, #20, #26, #28, #30, #34 and #13. The first merge squashed P7 and rewrote
  the history the later branches were stacked on, so every later branch was
  updated from `main` first and the append-only files were resolved to the newer
  side. Each merge was checked: the files that differ between `main` and the
  merged branch are exactly the files that branch changed relative to the phase
  below it, and `main`'s checks passed after every one. `main` differs from the
  P14 tip only by the six files P2 added, and by the generic recipe P14 replaced.
- P15 merged: no tracked file under `scripts`, `workflows`, `portal` or `tests`
  carries an absolute machine path, the allowlist is empty, and the dashboard
  runs the gate as `paths`.
- The release was rebuilt and published. The bundle in the repository had been
  built on the P5 branch, so its recorded portal commit was not reachable from
  `main`; it was rebuilt from `main` at `4185e3c` and records that commit. Every
  pin, digest, stock figure and provincial total is unchanged, the gate report no
  longer carries the worktree path, and the verifier passes with the instance
  files checked. The tag `bc-scale-v1.6` and the GitHub Release were deleted and
  recreated at `main` `1b0c5ca`.
- Issues closed: #7, #8, #14, #6, #15, #17, #18, #27, #33 and #35. The phases
  whose children are still open (#2, #21, #25, #29) stay open, with a comment
  recording what merged and what is left.
- Dashboard: GREEN on validator, tests, recipes, paths, provenance, release and
  verify.
- P16: the instance dataset is now a dev-workflow repository. `tsa-instances-consistent`
  carries `AGENTS.md`, `ROADMAP.md`, `CHANGE_LOG.md` and `scripts/check_bundle.py`,
  a gate that fails on a missing or inconsistent planning surface, on a phase
  marked complete with an open task, on an instance whose pinned dataset is
  absent, and on a machine path in the planning surfaces or in scripts. The 154
  datasets, runs, targets and scripts that were sitting untracked are committed
  (`fc84045`); the dataset now has 7,420 tracked files and no untracked entries.
- P16: the TSA 08 and TSA 27 recipes now build into `fresh-tsa-portal/full-builds/`
  and no longer declare an external lane. Both instances are being rebuilt in
  those lanes by the same driver the other 35 use.
- P17: the base-case seed builder now values each ten-year accounting period at
  its middle harvest year (the schedule may harvest at any year inside the bin,
  and the run summary aggregates by year bin) and harvests the stands with the
  lowest ratio of next-period volume to current volume first, preserving the
  faster-growing stands for later periods. The base-case stages and import were
  re-run for all 35 validated instances against the rebuilt datasets. All 35 are
  feasible and simulation-feasible (minimum period ratio 1.000000, maximum
  1.025187; TSA 10 0.540425 -> 1.000005, TSA 48 0.489953 -> 1.000018). The
  three-instance check (TSA 11, 15, 20) and the full run were done through the
  generated recipes and the shared bundle.
- Release `bc-scale-v1.6` was rebuilt against dataset `5943096e`: 35 validated
  instances, 0 review, 2 screening-only, 0 problems, 35/35 feasible; the
  verifier passes with no errors or warnings. Dashboard: GREEN on validator,
  tests, recipes, paths, provenance, release and verify.
- P18: the maintainer approved publishing the repaired set. PR #45 is merged
  into `main`; the dataset history was rewritten to remove blobs over 1 MiB
  after moving larger tracked files to git-annex, and `master` + `git-annex`
  were pushed to `tsa-instances-consistent` at `5943096e` with `master` as the
  default branch. `bc-scale-v1.6` was rebuilt against `5943096e`. The tag and
  GitHub Release are republished from the new `main`, and a fresh clone runs
  the full dashboard green.
- P18: the compiled-tsr tables are now tracked directly instead of through
  git-annex, so a fresh clone can run the release verifier against the pinned
  dataset digest. The release bundle is pinned to the final dataset commit
  `5943096e`; a fresh portal clone beside a fresh dataset clone verifies with
  no errors or warnings.
- P19: the legacy TIPSY bridge was removed from the workspace. The
  `fresh-community-forests` bridge script and its two callers are deleted, the
  portal build path no longer references the bridge, and the daily upstream
  path now runs `scripts/run_btc_curves.py` (the known-valid BatchTIPSY BTC
  lane). The generated recipes gained a `known_curve_bundle` stage that builds
  `data/model_input_bundle_tsr` from validated TSR/BTC curves; all 35 instances
  were rebuilt with the clean bundles and their `curve_source` now records the
  actual known-valid source. No compiled dataset carries a 3,488 m3/ha curve
  (max across all managed curves is 2,283 m3/ha).
- P19 result: 25 of the 35 instances meet their published base-case profile on
  the honest TSR/BTC curves; 10 are infeasible or short: TSA 03, 10, 14, 15, 20,
  22, 25, 27, 38 and 43 (minimum period ratios 0.096 to 0.767). This is a real
  TSR target/data gap, not a scheduler fallback. The release `bc-scale-v1.6`
  was NOT republished against the new dataset and its release gate remains red
  until the profile/AAC or rebuilt-landbase decision is made. No bridge curves
  were reintroduced.
- P19 provenance correction: every `provenance/instance_provenance.json` now
  carries the actual known-valid curve source and the new base-case result.
  The provenance audit records 25 instances validated and 10 explicitly
  dispositioned review instances (`infeasible_on_known_valid_curves`) instead
  of falsely keeping 35 validated; the dataset manifest is committed at
  `5816b9b3`.


## 2026-12-20

- P19 scenario-solve correction: the previous "10 infeasible" conclusion was
  produced by simulating a greedy seed schedule, not by solving. That claim is
  retracted. Added `scripts/run_scenario_solve.py`, the FreshForge workflow
  `workflows/freshforge/scenario_solve/` (matrix for all 35 lanes), and the
  `scenario_solve` stage in every generated model-build recipe. The solve node
  rebuilds stale candidate indexes, runs the resident `ws4-public-demo`
  `state-watch` SA from the explicit seed against published targets, simulates
  the solved schedule, reports targets and verifies exact replay.
- All 35 clean-curve lanes were run through the workflow. **24/35 meet every
  active published target exactly** (objective 0.0, exact replay). **11/35 are
  `targets_short`** after the solver budget: TSA 03, 10, 14, 15, 20, 22, 25, 27,
  31, 38 and 43 (objective 0.0228 to 5.5306; TSA 31 is within 0.8% of the exact
  levels). `targets_short` is a solver result, not an infeasibility proof.
  Dataset manifests record 24 validated and 11 review dispositions
  (`targets_short_under_state_watch_sa`).
- TSA 15's target file was stale (old 2009 200-year profile, 20 periods). It was
  regenerated from the published 2023 100-year profile (10 periods); the valid
  rerun is `targets_short` with objective 2.4619 at 100,000 iterations.
- `scripts/check_workflow_recipes.py`: 35 recipes, 0 findings; fresh tests cover
  the scenario-solve workflow matrix, recipe stage and exact-match summary
  guards. Release `bc-scale-v1.6` was not republished.

## 2026-12-24

- P19.4 model-contract correction: every TSA now has a machine-readable
  contract in `workflows/freshforge/model_contracts/<slug>.yaml` and a
  `contracts` dashboard gate (`scripts/check_model_contracts.py`). The contract
  pins the canonical dataset/run/targets/profile, curve source fingerprint,
  analysis units, land base and documented special rules.
- TSA 03 is restored to its documented canonical model: 35 Table 2 AUs on the
  official 45,627-block / 283,510 ha THLB universe, Table 26 managed curves
  with OAF1 5% / OAF2 5% and Table 27 net genetic worth (Pli 7%, Sx 8%),
  `compiled-35au-gw` and `base_case_tsr_35au_gw`. State-watch SA from the
  explicit seed met all 20 targets (162,617,002 m3 vs 162,580,800 m3,
  objective 0.0, exact replay, min ratio 1.000015, MAI 2.868). The obsolete
  21-AU / OAF1 ~0.61 lane input and its `targets_short` result are rejected.
- Removed the generic lane-input shortcut `scripts/run_btc_curves.py` and its
  caller in `scripts/build_full_batch.py`. `scripts/build_known_curve_bundle.py`
  now requires the TSA contract, verifies the exact source fingerprint, refuses
  `lane_generated_unverified` sources and supports the canonical full-bundle
  mode for TSA 03. Added the TSA 03 canonical FreshForge workflow
  `workflows/freshforge/contracts/tsa-03_35au_gw.yaml`.
- Contract audit recorded 27 canonical provenance bundles/compiled sources,
  2 documented special workflows (TSA 01, TSA 07), TSA 03 restored, and **6
  `lane_generated_unverified`** instances (TSA 02, 04, 17, 22, 25, 30) flagged
  by the contracts gate pending verification against their TSR regeneration
  inputs. Provenance audit now records 25 validated and 10 review dispositions.

- P19.5 curve regeneration source rebuild: added `scripts/extract_tsr_regeneration_assumptions.py` and
  `data/tsr_regeneration_assumptions/` for TSA 02, 04, 17, 22, 25 and 30:
  Boundary Table 21/22, Cassiar Table 29, Robson Valley Appendix A, Okanagan
  TSR 2022 rationale/2017 DP defaults plus provincial site-productivity samples,
  Haida Gwaii Table 19 plus provincial site-productivity samples, and Fraser
  Table 17.
- Added `scripts/rebuild_tsr_regeneration_bundle.py` and the FreshForge
  workflow `workflows/freshforge/contracts/tsa-regeneration-rebuild.yaml`.
  The builder reads the contract's `regeneration_rebuild` declaration, runs
  BatchTIPSY per model AU, validates and aggregates multi-method regimes,
  preserves VDYP natural curves and installs canonical
  `provenance/model_input_bundle_tsr` bundles. It refuses contracts without the
  declaration and does not read the old generic lane `03_input`/`tipsy_params`.
- Rebuilt all six bundles and synced their compiled-tsr feature/product curves
  with `scripts/sync_compiled_curves.py --allow-full-rewrite`; all six contracts
  are now `canonical` with explicit residual caveats and the `contracts` gate
  passes all 35 (no `lane_generated_unverified` findings). The old generic
  lane files remain unused scratch only.
- P19.5 results: rebuilt six lanes re-solved through the FreshForge scenario-solve workflow with new compiled curves (the lane mirror was synced to the instance dataset before solving). TSA 04 (33,178,082 / 33,120,000 m3), TSA 17 (84,973,101 / 68,350,000 m3; over-performance free) and TSA 30 (254,046,322 / 252,000,000 m3) meet active targets; TSA 02 (139,306,721 / 145,440,000 m3, objective 0.7623), TSA 22 (466,307,079 / 496,966,000 m3, objective 1.1394) and TSA 25 (103,715,711 / 96,061,000 m3, objective 0.1320) remain `targets_short` after continuation (TSA 02 improved to 0.5441). Overall **24/35 meet all active targets exactly; 11/35 `targets_short`** (TSA 02, 10, 14, 15, 20, 22, 25, 27, 31, 38, 43). Continuation results and required TSR target/AAC/landbase/curve dispositions are recorded in `notes/reports/phase-19-shortfall-dispositions.md` and each provenance manifest; provenance audit is **24 validated / 11 review dispositioned**. Dashboard gates are GREEN except `release`, which stays pinned to the previous dataset until maintainer approval.

## 2026-12-27

- P19.6 correction: the P19.5 `targets_short` results for rebuilt TSA 02, 22 and
  25 were caused by `scripts/sync_compiled_curves.py` replacing compiled yield
  curves without refreshing the curve-derived CC minimum harvest ages. The
  Patchworks export sets each CC treatment `begin = CMAI age - 20` from the
  managed total curve; the six synced datasets still carried the previous
  curves' ages (TSA 02: 42/48 AUs stale, mean +27 years, max +90 years), which
  delayed the managed-stand transition and produced the 55.8% minimum period
  ratio at TSA 02 despite the corrected TSR regeneration curves.
- `scripts/sync_compiled_curves.py` now recomputes `treatments.begin` from each
  rebuilt treated curve, writes `treatments.parquet`, and records per-AU
  updates in the dataset manifest `curve_sync` history; tests assert the
  rebuilt six datasets match the Patchworks CMAI rule. The script also now
  defaults its AU table and curve points to the canonical
  `provenance/model_input_bundle_tsr` bundle (falling back only when absent).
- Re-synced TSA 02, 04, 17, 22, 25 and 30 in both the instance bundle and the
  FreshForge lane mirror, regenerated their seed schedules and re-ran the
  scenario solve. All six meet their active targets exactly (objective 0.0,
  exact replay): TSA 02 145,482,584 / 145,440,000 m3; TSA 04 33,148,102 /
  33,120,000 m3; TSA 17 68,551,095 / 68,350,000 m3; TSA 22 497,087,796 /
  496,966,000 m3; TSA 25 96,101,752 / 96,061,000 m3; TSA 30 252,101,181 /
  252,000,000 m3. Overall **27/35 meet every active target; 8/35 are
  `targets_short`** (TSA 10, 14, 15, 20, 27, 31, 38, 43), all dispositioned.
  Provenance audit: **27 validated / 8 review dispositioned**. The contracts
  gate remains 35 checked, 0 findings. Release `bc-scale-v1.6` remains pinned
  pending maintainer approval; no release/tag was created.

## 2026-12-28

- P19.7 remaining-eight TSR regeneration rebuild: added
  `scripts/extract_remaining_tsr_regeneration_assumptions.py` and recorded the
  published assumptions for TSA 10 (updated March 2010 DP Table 23), 14 (Tables
  21/22 and 4/5), 15 (2021 DP documented defaults, Table 38/42), 20 (July 2013
  DP Table 16), 27 (Tables 32/38/40), 31 (Table 17 plus 2011 SIA), 38 (Tables
  27/28 and Table 5), and 43 (2001 analysis report Table A-9) in
  `data/tsr_regeneration_assumptions/`, with species-band provincial
  site-productivity samples for TSA 14/15/20/38.
- Added eight contract-declared builders to `scripts/rebuild_tsr_regeneration_bundle.py`,
  contract `regeneration_rebuild` declarations/caveats, and workflow nodes;
  rebuilt canonical `model_input_bundle_tsr` bundles for all eight and synced
  compiled-tsr curves/treatments. Added untreated-curve reuse for TSA 10
  cottonwood/low-site AUs, TIPSY 4500 -> 4444 stem cap recording, TSA 31
  UNK_SX AU 3103007 remapping to Cw/Sx Good/Medium, TSA 38 planted regeneration
  method correction, TSA 15 SX band fallback, and published TSA 15 Table 38 /
  TSA 27 Table 40 minimum harvest ages recorded in crosswalk and sync updates.
- Re-solved all eight lanes through the FreshForge state-watch scenario solve:
  all eight `targets_met` with objective 0.0 and exact replay. Overall 35/35 meet
  every active target; provenance 35 validated / 0 review; contracts gate 35
  checked / 0 findings. Full pytest, ruff, machine-path, workflow and recipe
  checks pass. Release `bc-scale-v1.6` remains pinned pending maintainer
  approval; no release or tag was created.

## 2026-12-29

- P19.8 Phase 19 close-out and `bc-scale-v1.7` release: the maintainer approved
  closing Phase 19 and updating the dashboard to the v1.7 release. The release
  bundle `releases/bc-scale-v1.7` is built against dataset `4300f2aa` with
  `ws4_simulate` stock metrics and 35 validated, 0 review, 2 screening-only,
  zero problems and 35/35 feasible instance rows; the verifier reports no errors
  and no warnings. Provincial totals: AAC 42,757,376 m3/yr, AFLB 39,125,116 ha,
  THLB 18,180,525 ha, scheduled/simulated 200-year harvest 9.2247B m3
  (46,123,554 m3/yr), initial managed stock 2.850B m3 and ending managed stock
  3.042B m3.
- Updated `scripts/dashboard.py`, `Makefile`, `.github/workflows/ci.yml`,
  `portal/app.py`, the release page, `scripts/build_portal_dashboard.py`,
  `data/portal_dashboard.json` and the release/verification/dashboard/status
  docs to read `bc-scale-v1.7`. Dataset-dependent contract and regeneration
  tests skip when the sibling dataset is absent so hosted CI passes on a
  portal-only checkout. Full `python scripts/dashboard.py` is GREEN on
  validator, tests, recipes, paths, contracts, provenance, release and verify.
  Phase 19 is complete in `ROADMAP.md`; dataset Phase 3 is complete in
  `tsa-instances-consistent` at `4300f2aa`.
