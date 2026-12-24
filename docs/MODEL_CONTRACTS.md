# Model contracts

Every TSA model is pinned by a machine-readable contract in
`workflows/freshforge/model_contracts/<slug>.yaml`. The contract is the single
source of truth for:

- the canonical dataset, run, summary, targets and profile;
- the curve source bundle or compiled dataset and its SHA-256 fingerprint;
- the analysis-unit count/IDs, block count, THLB area and profile total;
- documented TSA-specific rules (for example TSA 03: 35 AUs, Table 26 managed
  curves with OAF1 5% / OAF2 5%, Table 27 net genetic worth Pli 7% / Sx 8%,
  Table 28 regeneration assumptions, and the 802,470/752,400/881,290 profile).

## Enforcement

- `scripts/build_known_curve_bundle.py` loads the contract and refuses any
  missing contract, changed source fingerprint, lane analysis-unit mismatch, or
  `lane_generated_unverified` source. There is no generic curve fallback.
- `scripts/check_model_contracts.py` runs as the `contracts` dashboard gate and
  fails when an instance, dataset, run, profile, targets or curve source drifts
  from its contract, or when a source is still marked `lane_generated_unverified`.
- `scripts/build_full_batch.py` no longer invokes generic lane-input BatchTIPSY;
  curve generation must use the contract-declared workflow.
- The TSA 03 canonical workflow is the FreshForge workflow
  `workflows/freshforge/contracts/tsa-03_35au_gw.yaml`; it verifies the contract
  before solving the published scenario. The obsolete 21-AU / OAF1 ~0.61 TSA 03
  model is explicitly rejected.
- Other fresh lane-BTC TSAs (02, 04, 17, 22, 25, 30) are flagged
  `lane_generated_unverified` pending verification of their TSR regeneration
  inputs; see `notes/reports/model-contract-audit.md`.
