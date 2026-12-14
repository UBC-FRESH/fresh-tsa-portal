# Notes

The portal keeps its durable context in three places:

- `docs/` is the written record: the build runbook, the QA contract, the
  stock-NDY rollout, and the constraint payload queue.
- `runtime/industrial/tsa<NN>_setup/` holds the per-TSA machine records: the
  constraint register, the verification JSON, and the rollout records.
- `AGENTS.md`, `ROADMAP.md`, and `CHANGE_LOG.md` carry the working contract, the
  phases, and the dated milestones.

Read `AGENTS.md` first, then the roadmap, then the newest changelog entries.

`notes/plan/` holds the plans. `notes/plan/0001-target-state.md` maps the path
from the current repository to a portal that can simulate a harvest-level
directive for all 37 TSAs, and names the phases that path needs.
`notes/reports/` holds the phase close-out reports.

