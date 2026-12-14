# Phase 14 report

Phase identifier: P14
Parent issue: #33
Branch: `feature/p14-build-workflow-hygiene`
Pull request: #34, base `feature/p12-harvest-level-directive`
Plan: `notes/plan/0001-target-state.md`

## What this phase did

The instance-build recipes now declare, for every stage, what it consumes, what
it produces, the invariants that must hold and the evidence it leaves. A
checker refuses a recipe that hides any of it, and the dashboard runs the
checker as a gate. The garbage the review found in the build path is purged, and
every script the purge touched has been executed against its lane.

Nothing has merged. `main` is `160f06a`; #34 is stacked on #30, the tenth of
ten open pull requests.

## What the review found

Measured with the checker as it stands at the end of the phase, against the
recipes as they were on `main`:

```
python scripts/check_workflow_recipes.py --recipes <main's workflows/freshforge>
recipes checked: 5
findings: 168
```

| Rule | Findings | What it means |
|---|---:|---|
| `node.stage` | 28 | a node declared no stage, or one the contract does not have |
| `node.description` | 28 | a node said nothing about what it does |
| `node.invariants` | 28 | no invariant was declared |
| `node.evidence` | 28 | the stage left no evidence |
| `node.artifacts` | 25 | the node produced nothing that could be checked |
| `path.other_repository_write` | 13 | the recipe wrote into another repository's tree without saying so |
| `path.dataset_write` | 11 | the recipe wrote inside a compiled dataset directory |
| `path.bundle_write` | 4 | the recipe wrote into the shared instance bundle outside the import stage |
| `path.absolute` | 3 | an absolute machine path in a tracked recipe |

The same checker reports 0 findings against the five rewritten recipes.

Behind the counts:

- The recipe named "generic" hard-coded TSA 38 in every path and target, and its
  own description told you to copy the file. It is now `tsa38_model_build.yaml`.
- `apply_faib_thlb.py` renumbered `BLOCK`, dropped the source stand id,
  rasterised the FAIB layer at 20 m and then scaled the totals to the published
  targets with factors as large as 1.32. The land base could not be traced to
  stands, which is how 30 of the 37 instances ended up with blocks that have no
  centroid.
- No recipe built the instance geometry or checked it against the dataset.
- `import_built_full_instance.py` invented a diagnostic sample schedule and an
  8-block FHOPS pilot for every instance it imported, and fell back to a
  boundary map that a clean checkout does not have.
- `build_full_batch.py` carried
  `/srv/shared-data/gep/iversen-jamie-msc-thesis/btc_install_wine/Database` as
  the TIPSY location.
- `tipsy_bridge.py`, in `fresh-community-forests`, borrowed site indices without
  saying so.
- The upstream stage reads `data/catalog/tsa_boundaries.gpkg`, which
  `scripts/build_catalog.py` generates and git does not track, so a clean clone
  could not run the first stage and failed with a raw pyogrio error.
- The TSA 27 and TSA 08 lanes (22 GB and 21 GB) live inside the FEMIC
  repository's tree, in an area that repository ignores, and nothing said so.

The five bespoke scripts the recipes call were read in full:

| Script | Silent behaviour |
|---|---|
| `reconstruct_tsa07_young_thlb.py` | gave every young stand the middle site-index level, filled a missing ecozone with 14, left 227 columns empty, and defaulted `--thlb` to an absolute machine path the recipe relied on |
| `prepare_tsa07_existing_managed.py` | gave every stand it moved to an existing-managed analysis unit the middle site-index level |
| `fix_tsa07_existing_managed_xml.py` | recorded its edits only on the console |
| `replace_curves_with_btc.py` | skipped a track the bundle did not cover, and left the dataset manifest untouched |
| `prepare_tsa08_thlb.py` | filled `area_ha` and `aflb_ha` silently, and carried the same absolute default |

## What changed

- `workflows/freshforge/stages.yaml` is the stage contract: 15 stages, each with
  what it consumes, what it produces, its invariants and its evidence.
- The five recipes were rewritten to it. Every node declares
  `provenance.stage`, its artifacts, its invariants and its evidence.
- `scripts/apply_faib_thlb.py` allocates each FAIB polygon's own `aflb_ha` and
  `thlb_area_ha` to the stands inside it by exact intersection. Nothing is
  scaled, every row keeps its source stand, the stand geometry is written beside
  the fragments, and a recipe that accepts a land base above or below a target
  declares it with `--max-deviation-pct`.
- `scripts/build_instance_geometry.py` writes the block centroids from that
  stand geometry and fails when a block has none.
- `scripts/build_full_batch.py` stops at the Patchworks export by default and
  takes the TIPSY location from `FRESH_TIPSY_SOURCE` or `--tipsy-source`.
- `scripts/import_built_full_instance.py` takes the base-case run the workflow
  produced; a diagnostic schedule and an FHOPS pilot are opt-in and recorded in
  `placeholders`.
- `scripts/summarise_base_case_run.py` writes the base-case summary.
- The five bespoke scripts now write a summary beside their output that counts
  what they imputed or filled; `--thlb` is required where it had a machine
  default; the curve replacement fails when the bundle does not cover every
  managed track unless `--allow-partial` is passed, and records the replacement
  in the dataset manifest.
- `scripts/check_workflow_recipes.py` enforces the contract, scans every script
  a recipe calls for absolute machine paths, and refuses a write into another
  repository's tree unless the workflow declares it as an external lane with a
  reason. Both lanes inside the FEMIC tree are declared.

## Verification

| Check | Result |
|---|---|
| Checker, recipes as they were on `main` | 168 findings |
| Checker, rewritten recipes | 0 findings |
| Checker tests | 14 pass |
| FreshForge engine, five recipes | 0 structural, 0 provider, 0 plan errors |
| TSA 27 chain through the engine | 8 stages succeeded; the imported instance has no placeholders and `boundary_map: false` |
| Upstream stage, TSA 13, scratch lane | exit 0; 65,532 stands in the checkpoint, 30 analysis units, 65,532 exported fragments and the recipe XML |
| TIPSY bridge, in that run | 30 features, 9 borrowed site indices, 1 clamped, all recorded in the sidecar |
| `reconstruct_tsa07_young_thlb.py` | 2,454 young stands, 23,529.374 ha of THLB, 2,454 levels imputed, 0 ecozones filled, 227 columns left empty |
| `prepare_tsa07_existing_managed.py` | 34 analysis units, 58,027 stands, 4,352 levels imputed |
| `fix_tsa07_existing_managed_xml.py` | 68 minimum-age changes, 7 analysis-unit transitions, summary written |
| `prepare_tsa08_thlb.py` | 266,147 polygons, 719,534.0 ha AFLB, 630,562.836 ha THLB, the fill recorded |
| `replace_curves_with_btc.py` | 30 curve ids replaced, the manifest's `curve_replacement` block records the source and the mapping |
| Test suite | green, with and without the generated boundary catalogue |
| Dashboard | GREEN on validator, tests, recipes, provenance, release and verify |
| CI on #34 | both checks pass at the branch tip |

## What this phase does not claim

- Only TSA 13 has been rebuilt on real VRI stands. 30 of the 37 instances still
  have blocks with no centroid, because their geometry comes from a different
  lane than their dataset; that is recorded, not fixed.
- TSA 27's land base cannot meet its published base case (35.97 M of 42.39 M
  m³, minimum period ratio 0.353), and its FAIB layer disagrees with the
  recipe's targets by 7.4% and 7.7%. The old pipeline hid both; the new one
  reports them.
- The five bespoke scripts were executed into scratch roots, not through the
  engine. The TSA 07 and TSA 08 chains have not been run end to end.
- The upstream run covered TSA 13 only.
- The road and route scripts carry block caps and sample shortcuts. No recipe
  calls them, so they are outside the build path and untouched.
- The machine-path rule covers the recipes and the scripts they call. It does
  not cover the rest of the repository: 503 tracked files still carry an
  absolute machine path - 59 under `scripts/`, 4 under `data/` and 440
  generated scenario and instance records.

  ```bash
  git ls-files -z | xargs -0 grep -lI -E "/srv/shared-data|/home/gep|/Users/" | wc -l
  ```

  Most of the 59 are one-off scripts from earlier phases that open with
  `ROOT = Path("/srv/shared-data/gep/ws4")`; the rest point at data outside the
  repository. None is in the build path, and changing them without running them
  would be an unverified edit to tools that still work.

## What the next phase should do

- Ratchet the machine-path rule to every tracked script: the checker scans
  `scripts/` and `workflows/`, and a file that carries an absolute path has to
  be listed in an explicit allowlist with a reason, so the list can only shrink.
  Then work the 59 files off it.
- Rebuild the other 36 instances on real VRI stands, the way TSA 13 was rebuilt,
  and add a geometry/dataset alignment check to the dataset validator, so an
  instance whose blocks have no centroid cannot be published.

## Approval the workflow requires

The stack lands bottom-up; #34 is the last of ten. Issue #8 carries the order.
Deleting a base branch retargets the pull requests stacked on it, so the base
and CI of each one are re-checked before it merges.

```bash
gh pr merge 22 --repo UBC-FRESH/fresh-tsa-portal --squash --delete-branch
gh pr merge 12 --repo UBC-FRESH/fresh-tsa-portal --squash --delete-branch
gh pr merge 13 --repo UBC-FRESH/fresh-tsa-portal --squash --delete-branch
gh pr merge 16 --repo UBC-FRESH/fresh-tsa-portal --squash --delete-branch
gh pr merge 19 --repo UBC-FRESH/fresh-tsa-portal --squash --delete-branch
gh pr merge 20 --repo UBC-FRESH/fresh-tsa-portal --squash --delete-branch
gh pr merge 26 --repo UBC-FRESH/fresh-tsa-portal --squash --delete-branch
gh pr merge 28 --repo UBC-FRESH/fresh-tsa-portal --squash --delete-branch
gh pr merge 30 --repo UBC-FRESH/fresh-tsa-portal --squash --delete-branch
gh pr merge 34 --repo UBC-FRESH/fresh-tsa-portal --squash --delete-branch
```

Decisions that are not the build path's to make:

- The tag `bc-scale-v1.6` (at `f1f32d5`, an ancestor of `main`) and the GitHub
  Release "BC-scale v1.6" were created without the approval the workflow
  requires. Issue #8 offers ratify or remove; issue #14 records that the release
  needs rebuilding with correct dataset pins. Removing them is:

  ```bash
  gh release delete bc-scale-v1.6 --repo UBC-FRESH/fresh-tsa-portal --yes
  git push origin --delete bc-scale-v1.6
  ```

- Whether the TSA 27 and TSA 08 lanes move out of the FEMIC tree into
  `fresh-tsa-portal/full-builds`. The recipes declare the lanes; they do not
  move them.
- Issues #23 and #24: the stale `femic` branch, and whether
  `tsa-instances-consistent` joins the workflow. The rebuilt TSA 13 sits in
  `/srv/shared-data/gep/ws4/tsa13-vri-rebuild/` until #24 is decided.

No settings change, external account, tag or release was created in this phase.

## Dashboard

GREEN on validator, tests, recipes, provenance, release and verify.

## Correction

This report says the TSA 27 and TSA 08 lanes "live inside the FEMIC repository's
tree, in an area that repository ignores". That is wrong: each lane is its own
repository, which FEMIC declares as a submodule and checks out inside its working
tree. The recipes' `external_lanes` reason was corrected in P15; the rest of the
report stands.
