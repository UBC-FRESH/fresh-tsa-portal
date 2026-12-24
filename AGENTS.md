# AGENTS.md

This file is the working contract for coding agents in the BC open wood supply
portal. The workflow rules come from the UBC-FRESH dev workflow; the
project-specific rules are at the end, each with its reason.

Keep this file short. Each rule below either checks itself or points to the page
that explains it.

## Session start

Before you change anything, read in this order:

1. This file.
2. `HANDOFF.md`.
3. `ROADMAP.md`: the active phase and its tasks.
4. The newest entries in `CHANGE_LOG.md`.
5. The notes your task names, in `notes/`.
6. The docs pages that govern your task, in `docs/`.

Cite the pages you relied on in your report.

## Working principles

- **Evidence over trust.** Cite command output, diffs, commit hashes, and URLs.
- **One bounded move at a time.** Stop and report after each one.
- **No oracle, no capability.** A new agent-facing capability needs a validator
  that can fail.
- **Workflow as scaffold.** Create the parent issue, the branch, and the roadmap
  entry before the work.
- **Structured handoff.** Issues, the roadmap, notes, and the changelog carry the
  state.
- **Preserve uncertainty.** Say what you did not verify, and why.
- **Scope discipline.** Stay inside the active phase and task.
- **Sanitized output.** Keep private data, credentials, raw transcripts, and
  personal paths out of tracked files.

## The green dashboard rule

`python scripts/dashboard.py` runs every quality gate: the workflow validator,
the test suite, the provenance audit, the release verification, and the instance
and route verification. `make ci` and `make verify` remain the individual gates
the dashboard runs.

- Every commit leaves the dashboard green.
- Any change from green is investigated and fixed immediately. There are no
  exceptions.
- A failure you did not cause is still yours to fix, or to report with evidence
  before you continue.
- Do not weaken a gate to make it pass. A gate changes only with a changelog
  entry that explains why.
- Record the dashboard result in the changelog entry for each task that you
  close.

## Planning workflow

- One phase is one GitHub parent issue and one feature branch,
  `feature/p<n>-<slug>`.
- One task is one child issue, linked to the parent as a sub-issue.
- A subtask is a checklist item in the child issue body. Three levels at most.
- Keep `ROADMAP.md`, `CHANGE_LOG.md`, `notes/`, issue bodies, and pull-request
  descriptions in step.

## CI and merges

- CI runs every gate on every pull request, and on every push to `main`.
- No pull request merges while CI is red.
- A merge happens only as part of an approved phase close-out. Queue the pull
  request, write the report in `notes/reports/`, and wait for the maintainer's
  approval.

## Approval gates

You may, within the active phase: create and commit to its branch, push that
branch, open and update its issues and pull requests, and run local checks.

After the maintainer approves a phase close-out, carry out what the report
recommends: squash-merge the pull request, delete its branch, close the parent
issue, and launch the next phase. Name every settings change, tag, release, or
external account in the report, with its exact command, and wait for approval of
each one.

You must wait for an explicit approval before you: create a tag or a release;
change repository visibility, settings, or branch protection; create an external
account, repository, or server; touch private data or credentials; or delete
anything beyond the branch that an approved report names.

## GitHub hygiene

- Audit read-only first: `gh issue list`, `gh issue view <n>`, `gh pr list`.
- Write bodies and comments to files, and post them with `--body-file`. Never
  build them from escaped strings.
- Read back every comment or edit with `gh issue view` before you report it as
  posted.
- Post a progress comment when a task or phase milestone completes, and a
  closeout comment before you close an issue.

## Formatting

- Put section labels on their own lines, such as `Phase identifier: P5`.
- Use real task-list syntax, one item per line.
- Wrap branch names, paths, commands, and commit hashes in backticks.
- Start commit messages with the task ID, for example `P5.1 record the
  out-of-workflow work`.

## Verification

Run the dashboard before you report a change as done:

```bash
python scripts/dashboard.py
```

Record the result in the changelog entry for the milestone.

## Public safety

- No private data, credentials, raw transcripts, unpublished documents, or
  machine-specific paths in tracked files.
- Use placeholders, repository-relative paths, or environment variables in
  examples.

## Project-specific rules

- **The consistent instance bundle is the default.** `TSA_INSTANCES_ROOT`
  overrides it. Reason: the portal, the QA report, and the release must read the
  same instances.
- **TIPSY and BatchTIPSY rules live in `fresh-tipsy`.** Species-code mapping,
  site-index resolution, output validation, and curve integration come from
  `fresh_tipsy.btc`; this repository supplies data and runs the model. Reason:
  one tested implementation, and the lane must never skip a unit it cannot
  price.
- **Ending inventory is a formulation, not a gate.** It is a non-declining-yield
  flow target on managed growing stock over the final five periods of the
  instance's own horizon. Reason: the constraint exists to mitigate deterministic
  end-of-horizon drawdown, not to score a plan.
- **Do not invent gates.** Report what the data says, including when a scenario
  does not meet a target.
- **Constraint payloads are acquired through the register.** A fetched layer is
  recorded in `runtime/industrial/tsa*_setup/constraint_register.json` and shows
  up in `docs/CONSTRAINT_PAYLOADS.md`; it is never applied as an ad-hoc filter.
- **The WS4 instance is the model of record.** A constraint is applied by adding
  a feature attribute and a target to the instance's recipe, not by a separate
  planning model.
- **The model contract is the source of truth.** Each TSA's canonical dataset,
  curves, targets and profile are pinned in
  `workflows/freshforge/model_contracts/<slug>.yaml` and checked by the
  `contracts` gate. A curve or dataset change must update the contract and pass
  its fingerprint/AU/OAF/genetic-worth checks; no generic lane fallback.
