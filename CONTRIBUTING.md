# Contributing

## Before you change anything

Read `AGENTS.md`, then `ROADMAP.md`, then the newest entries in `CHANGE_LOG.md`.
The written record lives in `docs/`; the per-TSA machine records live in
`runtime/industrial/tsa<NN>_setup/`.

## Workflow

- One phase is one parent issue and one feature branch, `feature/p<n>-<slug>`.
- One task is one child issue linked to its phase.
- Commit messages start with the task id, for example `P2.1 add the acquisition
  queue`.

## Gates

```bash
python scripts/dashboard.py   # validator, tests, provenance, release, verify
```

Every change leaves the dashboard green. A gate changes only with a changelog
entry that says why.

## Data

- The consistent instance bundle is the default; `TSA_INSTANCES_ROOT` overrides it.
- Generated artifacts are committed with the change that produced them.
- Constraint payloads are acquired through the register and appear in
  `docs/CONSTRAINT_PAYLOADS.md`.
