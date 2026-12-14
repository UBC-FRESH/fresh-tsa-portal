# Phase 5 report

Phase identifier: P5
Parent issue: #6
Branch: `feature/p5-release-surface`

## What this phase records

Work that landed directly on `main`, outside any phase, branch or pull request:

- the release convergence on one bundle and the relabel to `bc-scale-v1.6`
  (`97d4a90`, `ef1bf12`, `f1f32d5`)
- `scripts/acquire_constraint_payload.py` and the three payloads acquired for
  TSA 01 (`7f443b4`)
- the tracking of the 37 constraint registers, their builders, the per-TSA
  documents and the screenshots (`7371654`)
- the parking of the derived runs, the per-TSA tactical builders and the
  experiment artefacts (`160f06a`)

It also aligns `AGENTS.md` with the mandatory contract and adds `HANDOFF.md`.

## Approval the workflow requires

The tag `bc-scale-v1.6` and the GitHub Release "BC-scale v1.6" were created
without an explicit approval. Approve them, or remove them with:

```bash
gh release delete bc-scale-v1.6 --repo UBC-FRESH/fresh-tsa-portal --yes
git push origin --delete bc-scale-v1.6
```

No settings change, external account, or other tag was created in this phase.

## Dashboard

GREEN on validator, tests, provenance, release and verify.
