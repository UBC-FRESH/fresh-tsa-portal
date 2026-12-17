# Phase 17 report

Phase identifier: P17
Parent issue: TBD
Branch: `feature/p17-uniform-instances`
Pull request: #45, base `main`

## What this phase did

The instance-building workflow was taken from a broken set of hand-written
recipes to one generated recipe per validated TSA, a restore of the age 1-29
managed cohort in every instance, a land-base overlay that reaches the
published AFLB/THLB in both directions, and a base-case seed schedule that works
on the rebuilt datasets. The 35 validated instances were rebuilt and imported
into `tsa-instances-consistent`; the release bundle `releases/bc-scale-v1.6`
was rebuilt against dataset commit `91eba74e`.

## Fixes landed on the branch

- **Age 1-29 cohort.** `scripts/reconstruct_young_thlb.py` reads the full VRI,
  keeps productive treed stands aged 1-29 inside the FAIB THLB, assigns each
  to the analysis unit its BEC zone and leading species match at the middle
  site-index level through the checkpoint stratum map, and appends them to the
  checkpoint. Every generated recipe runs it before the Patchworks export and
  records the imputation and unplaced stands in a summary. The FEMIC age filter
  is unchanged; the checkpoint still trains the strata, curves and AUs on the
  mature resource.
- **Overlay.** `scripts/apply_faib_thlb.py` caps every stand at its own area,
  reaches the published land base in either direction, and its calibrated mode
  is chosen only when the direct overlay fails the deviation guard. The layer
  is cut into single-part polygons before the spatial join so large multi-part
  layer polygons do not make the join crawl, and invalid rings are repaired
  before they are cut.
- **Driver safety.** `scripts/build_full_batch.py` moves a `--force` lane aside
  to `<slug>.superseded-<utc>` instead of deleting it.
- **Base-case scheduler.** `scripts/build_profile_schedule.py` values each
  ten-year accounting period at its middle harvest year (the schedule may
  harvest at any year in the bin, and the run summary aggregates by bin) and
  chooses blocks by the ratio of next-period volume to current volume, so the
  slowest-growing stands are harvested first and faster-growing stands remain
  for later periods. This resolved the middle-period shortfalls on the rebuilt
  universe:
  - TSA 10: minimum period ratio 0.540425 -> 1.000005.
  - TSA 48: minimum period ratio 0.489953 -> 1.000018.
- **Release.** `releases/bc-scale-v1.6` was rebuilt against dataset
  `91eba74e`, with 35 validated instances, 0 review, 2 screening-only, 0
  problems, and all 35 base cases feasible.

## Verification

Dataset gate (`scripts/check_bundle.py` in `tsa-instances-consistent`):

```
instances: 37
errors: 0
```

Release build and verifier:

```
"gate_passed": true,
"validated": 35,
"review": 0,
"screening_only": 2,
"problems": [],
"all_feasible": true
verify: errors [], warnings []
```

Dashboard (run in the portal worktree, after committing the release):

```
GATE        STATUS  SECONDS
validator   GREEN      9.15
tests       GREEN     72.44
recipes     GREEN      0.71
paths       GREEN      0.18
provenance  GREEN      1.05
release     GREEN      0.79
verify      GREEN      9.25

OVERALL: GREEN.
```

## Publication (P18, approved 2026-12-17)

- PR #45 is merged into `main`.
- The dataset history was rewritten to drop blobs over 1 MiB after the older
  tracked files were moved to git-annex; `master` at `91eba74e` and
  `git-annex` are pushed to `tsa-instances-consistent`, whose default branch is
  now `master`.
- `bc-scale-v1.6` was rebuilt against `91eba74e`; the tag and GitHub Release
  are republished from the new `main`.
- The full dashboard is GREEN from a fresh clone of the new `main`.
