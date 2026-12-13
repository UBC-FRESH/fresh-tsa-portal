# AGENTS.md

This file is the working contract for coding agents in the BC open wood supply
portal. It follows the UBC-FRESH dev workflow; the project-specific rules are at
the end, each with its reason.

## Session start

Before you change anything, read in this order:

1. This file.
2. `ROADMAP.md`: the active phase and its tasks.
3. The newest entries in `CHANGE_LOG.md`.
4. `docs/TSA_BUILD_RUNBOOK.md`: the build record and the QA contract.
5. The notes your task names: `docs/TSA*_SETUP.md`,
   `runtime/industrial/tsa*_setup/constraint_register.json`, and
   `docs/CONSTRAINT_PAYLOADS.md`.

Cite the pages you relied on in your report.

## Working principles

- **Evidence over trust.** Cite command output, diffs, commit hashes, and URLs.
- **One bounded move at a time.** Stop and report after each one.
- **No oracle, no capability.** A new agent-facing capability needs a validator
  that can fail.
- **Workflow as scaffold.** Create the parent issue, the branch, and the roadmap
  entry before the work.
- **Preserve uncertainty.** Say what you did not verify, and why.
- **Scope discipline.** Stay inside the active phase and task.
- **Sanitized output.** Keep credentials, raw transcripts, and personal paths
  out of tracked files.

## Gates

```bash
make ci      # tests, provenance check, and release verification
make verify  # every instance and portal route
```

Both must pass before a change is reported as done. The seed's dashboard and
workflow validator are not adopted yet; that is a roadmap task, because the
repository carries absolute paths and generated artifacts its hygiene scan
rejects.

## Planning workflow

- One phase is one parent issue and one feature branch, `feature/p<n>-<slug>`.
- One task is one child issue, linked to the parent as a sub-issue.
- The repository has no remote yet, so parent issues stay `TBD` until it does.
- Keep `ROADMAP.md`, `CHANGE_LOG.md`, the notes, and the docs in step.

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
