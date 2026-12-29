# Handoff

The state of the work for the next session. Read `AGENTS.md` first.

## Where the repository is

- The current release bundle is `bc-scale-v1.7`, built against dataset
  `4300f2aa` after the P19 TSR/BTC curve rebuild. `bc-scale-v1.6` and earlier
  bundles remain in `releases/` as historical snapshots.
- Phase 19 is complete: 35/35 contract-governed instances meet every active
  published target exactly (objective 0.0, exact replay), with 35 validated /
  0 review provenance. Dataset Phase 3 is complete at `4300f2aa`.
- The gates are green: the validator reports 0 errors and 0 warnings, and the
  dashboard is GREEN on validator, tests, recipes, paths, contracts, provenance,
  release and verify.

## Phases

| Phase | Parent issue | Branch | Status |
| --- | --- | --- | --- |
| P1 Instances repository hygiene | #1 | `feature/p1-instances-hygiene` | complete |
| P2 Constraint-payload acquisition | #2 | `feature/p2-constraint-payloads` | active |
| P3 Release and workflow housekeeping | #3 | `feature/p3-release-housekeeping` | complete |
| P4 Committed-tree parity | #4 | `feature/p4-committed-parity` | active |
| P5 Release surface and repository hygiene | #6 | `feature/p5-release-surface` | active |
| P19 Make the instance curves TSR/BTC-faithful | #47 | `feature/p19-tsr-faithful-curves` | complete |

## What is outstanding

- P5.2 (issue #8): the tag `bc-scale-v1.6` and the GitHub Release were created
  without the approval the workflow requires. Approve them or remove them.
- P2.2 (issue #9): the acquired layers are not yet recorded in the constraint
  registers.
- P2.3 (issue #10): no acquired layer has been applied in a WS4 instance.
- P4.3 (issue #11): the deferred `F401` and `F841` findings are still ignored by
  the lint policy.

## Outside the repository

- The acquired payloads live beside the repository, under
  `constraint-payloads/<layer>/tsa-01/`, with `payload.geojson`,
  `block_assignment.parquet` and `provenance.json`. The recorded request
  reproduces them.
- The maintainer's working tree carries in-flight edits that are not committed.
  Do not revert or commit them.
