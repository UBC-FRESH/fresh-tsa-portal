# Handoff

The state of the work for the next session. Read `AGENTS.md` first.

## Where the repository is

- `main` carries one current release bundle, `bc-scale-v1.6`, with the tag and a
  GitHub Release. `bc-scale-v1` and `bc-scale-v1.1` are in the tree and marked
  withdrawn.
- The gates are green: the validator reports 0 errors and 0 warnings, and the
  dashboard is GREEN on validator, tests, provenance, release and verify.

## Phases

| Phase | Parent issue | Branch | Status |
| --- | --- | --- | --- |
| P1 Instances repository hygiene | #1 | `feature/p1-instances-hygiene` | complete |
| P2 Constraint-payload acquisition | #2 | `feature/p2-constraint-payloads` | active |
| P3 Release and workflow housekeeping | #3 | `feature/p3-release-housekeeping` | complete |
| P4 Committed-tree parity | #4 | `feature/p4-committed-parity` | active |
| P5 Release surface and repository hygiene | #6 | `feature/p5-release-surface` | active |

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
