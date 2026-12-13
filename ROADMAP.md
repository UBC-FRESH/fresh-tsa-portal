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
  WTP, landscape units, WHA and UWR, OGMA
- [ ] P2.3 Apply each acquired layer through the TSA's constraint register and
  re-run that TSA's tactical plan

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
- [ ] P4.3 Clear the deferred `F401`/`F841` findings the lint policy ignores

Acceptance criteria:

- `make ci` and `make verify` pass on a clean checkout of `main` next to the
  consistent instance bundle, with no environment variable set.
- The lint policy selects `F401` and `F841` again with no findings.

Evidence for P4.1 and P4.2: on a clean checkout of `adfb9f4` next to the bundle,
`make verify` reported every instance `MISSING` and
`tests/test_portal.py::test_tsr_cross_check_is_exposed` failed. Both fixes are
landed here as the minimal equivalent change; the wider in-flight edits in a
working tree stay uncommitted.
