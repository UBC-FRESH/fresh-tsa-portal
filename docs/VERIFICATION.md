# Verification

Run from `fresh-tsa-portal/`.

## Current gate

```bash
TSA_INSTANCES_ROOT=/srv/shared-data/gep/ws4/tsa-instances-consistent \
  python scripts/verify.py
```

```text
code  TSA                          tier    blocks     scheduled m3  FHOPS rows  spatial  page  frag
  01  Arrow                        full     84520      125,652,640         259        -   200   200
  02  Boundary                     full     72190      145,457,072         259        -   200   200
  03  Bulkley                      full     89346      162,617,002         259        -   200   200
  04  Cassiar                      full    112285       33,174,243         259        -   200   200
  05  Cranbrook                    full    309698      164,950,601         259        -   200   200
  07  Golden                       full     67528      102,600,000         259        -   200   200
  08  Fort Nelson                  full   1131884      632,662,250         259        -   200   200
  09  Invermere                    full    199062       89,455,370         259        -   200   200
  10  Kalum                        full     11735       80,370,119         259        -   200   200
  11  Kamloops                     full    305481      408,431,545         259        -   200   200
  12  Kispiox                      full     61186      161,813,955         259        -   200   200
  13  Kootenay Lake                full    194930      111,415,788         259        -   200   200
  14  Lakes                        full    326241      157,803,894         259        -   200   200
  15  Lillooet                     full    210795       31,144,306         259        -   200   200
  16  Mackenzie                    full    387170      585,764,060         259        -   200   200
  17  Robson Valley                full     53778       69,036,911         259        -   200   200
  18  Merritt                      full    100446      278,248,640         259        -   200   200
  20  Morice                       full    157159      373,259,300         259        -   200   200
  22  Okanagan                     full    329943      497,058,513         259        -   200   200
  23  100 Mile House               full    213750      281,657,983         259        -   200   200
  24  Prince George                full    530080    1,759,582,641         259        -   200   200
  25  Haida Gwaii                  full    405882       96,082,155         259        -   200   200
  26  Quesnel                      full    247448      403,225,772         259        -   200   200
  27  Revelstoke                   full     35683       42,436,285         259        -   200   200
  29  Williams Lake                full    672635      524,224,214         259        -   200   200
  30  Fraser                       full    103735      252,045,333         259        -   200   200
  31  Soo                          full     27232      113,601,197         259        -   200   200
  38  Arrowsmith                   full    178778       79,104,244         259        -   200   200
  39  Sunshine Coast               full     45311      275,764,878         259        -   200   200
  40  Fort St. John                full    557446      375,789,728         259        -   200   200
  41  Dawson Creek                 full     73981      292,902,601         259        -   200   200
  43  Nass                         full     35995       95,954,458         259        -   200   200
  44  Pacific                      full     84599      123,398,570         259        -   200   200
  45  Cascadia                     full     74873       60,443,315         259        -   200   200
  46  GBR North               screening    169554       80,375,444         259  spatial   200   200
  47  GBR South               screening     73659       83,151,433         259  spatial   200   200
  48  North Island                 full    270013      237,110,792         259        -   200   200

catalog: 37 TSAs, 44,372,144 m3/yr
tiers: 35 full, 2 screening
health: 200 {'status': 'ok', 'tsa_count': 37, 'ready_count': 37, 'full_count': 35, 'full_sample_count': 0, 'screening_count': 2}
OK: all 37 instances and portal routes verified
```

The catalog has **37/37** TSAs; **35** are full validated TSR base cases and
**2** are the GBR spatial THLB screening plans (TSA 46/47). Every portal page
and GeoJSON endpoint returns 200.

## Tests and provenance

```bash
python -m pytest -q          # 68 tests collected, exit 0
make check-provenance        # exit 0
```

Provenance ledger:

```text
Instances audited: 37
Documented curve-source manifests: 37
Base cases validated: 35
Geometry status: spatial_thlb_reconstructed 2, validated 35
Base-case status: screening_only 2, validated 35
```

The GBR rows are:

```text
tsa-46  vri_stands_spatial_thlb  spatial_thlb_reconstructed  documented  screening_only
tsa-47  vri_stands_spatial_thlb  spatial_thlb_reconstructed  documented  screening_only
```

## QA report

```bash
python scripts/qa_report.py
```

```text
instances: 37
valid: 37
validated: 35
screening: 2
optimized: 6
even_flow: 29
flagged: 7
aac_mismatch: 0
```

The repaired audit uses the consistent instance bundle by default, reads the
200-year base-case run horizon for validated instances, and uses
`compiled-spatial` plus the 10-year spatial plan for TSA 46/47. It no longer
flags even-flow base cases as "not optimized". The remaining flags are three harvest-above-horizon cases, two even-flow
variability cases and the two GBR coastal old-growth volume flags. Ending
inventory is reported as a formulation, not scored: every instance carries the stock NDY
target over the final five periods of its own base-case horizon (`p16-20` for the 200-year
base cases, `p6-10` for the 100-year ones), and the legacy 90% final-stock floor is retired.
Five instances (12, 13, 41, 43 on the TSR lane and 30 on the BTC lane) used to carry
tracks with no yield: the raw TIPSY input wrote VRI genus-level species codes (`B`, `H`,
`S`, `Ac`, `Mb`) that the BTC input template has no site-index column for and that
BatchTIPSY refuses, so those rows reached the model with an all-zero site index and came
back empty; deciduous analysis units were also integrated from the coniferous volume
column alone. The lane now remaps every species code to a BTC template code, computes the
site index from the Provincial Site Productivity raster over the analysis unit's stands
(falling back to the inventory site index where the raster has no coverage), re-runs
BatchTIPSY, integrates coniferous **and** deciduous merchantable volume, and syncs the
compiled curves (`scripts/rebuild_tsr_btc_lane.py`, `scripts/sync_compiled_curves.py`,
`scripts/rebuild_tsr_base_case.py`). Tests fail if a published dataset carries a
non-finite, all-zero or one-point managed yield curve. Per-instance results and method:
`docs/NDY_STOCK_ROLLOUT.md`. The 50%/70% capacity probe in `docs/CALIBRATION.md` is a
diagnostic, not a gate.

## Release v1.2

```bash
python scripts/verify_bc_scale_release.py --release releases/bc-scale-v1.6
```

```text
{
  "release": "bc-scale-v1.6",
  "gate_passed": true,
  "validated": 35,
  "review": 0,
  "screening_only": 2,
  "instances": 35,
  "screening_instances": 2,
  "aac_total_m3_per_year": 42738644.0,
  "aflb_total_ha": 41143217.355,
  "thlb_total_ha": 18193231.621,
  "initial_managed_stock_m3": 4657072036.956,
  "ending_managed_stock_m3": 5060822533.934,
  "errors": [],
  "warnings": []
}
```

The release includes 35 validated rows in `validated_instances.csv` and the two
GBR screening plans in `screening_instances.csv`. Both are pinned in
`release_manifest.json`; `SHA256SUMS` covers the release files.

## Screenshots

All 37 TSA pages plus the catalog, dashboard, release, QA, calibration and
methods pages were captured at 1440×1200:

- `docs/screenshots/index.png`
- `docs/screenshots/dashboard.png`
- `docs/screenshots/release.png`
- `docs/screenshots/qa.png`
- `docs/screenshots/calibration.png`
- `docs/screenshots/about.png`
- `docs/screenshots/tsa-01.png` … `tsa-48.png` (37 TSA pages)

The TSA 46/47 pages show the spatial THLB card, 100% geometry coverage, the
10-year plan totals and the THLB surface map.

## What is checked

- `scripts/verify.py`: every instance contract, portal page and GeoJSON endpoint.
- Spatial artifacts for TSA 46/47: `compiled-spatial`, spatial plan summary,
  route summary, spatial THLB reconstruction, block geometry and THLB surface.
- `pytest`: portal, catalog, release, scenario-lab, instance-contract and QA-contract tests.
- `make check-provenance`: 37-instance ledger; 35 validated, 2 screening-only.
- `verify_bc_scale_release.py`: v1.2 manifest, gate report, screening rows,
  instance pin checksums and release `SHA256SUMS`.

## Limits

- The 35 validated instances are 200-year base-case reproductions, not AAC
  determinations or operational plans.
- TSA 46/47 are **screening-only** spatial THLB plans. Their THLB is a public
  FEMIC/VRI pattern calibrated to the AAC/MAI target, not an official TSR THLB.
  The official FAIB GDB is Access Only and comparison-only. The GBR partitions
  and zoning/EBM/OGMA/riparian/wildlife/cultural layers are not enforced.
- The GBR plans use 8,738/3,201 nearest-polygon THLB matches; TSA 47 has 6,838
  saturated blocks. Origin/silv-state is approximated from `OPENING_IND`.
- The release carries validated stock metrics forward from v1.1 because the 35
  validated instances are unchanged.
