# Verification

Run from `fresh-tsa-portal/`.

## Coverage

The consistent DataLad bundle contains all **37/37** catalog TSAs.

```text
37 full, 0 full_sample, 0 screening
6,311,207 WS4 blocks
47,317,944 ha modelled fragment area
12,897,910 ha modelled managed fragment area (after Proxy THLB split)
15,155,509,475 m3 standing volume
4,269,825,001 m3 scheduled over 100 years
44,372,144 m3/yr catalog AAC
```

- **37/37** instances use the Provincial Proxy THLB.
- **37/37** have a volume-paced even-flow schedule with a 70% managed-inventory floor.
- **6** are AAC-capped at that floor: TSA 03, 10, 14, 26, 41, 43.
- **TSA 26** is the only robust cap at the 50% floor.
- **37/37** datasets pass `ws4 validate`.

The original lab-archive instances (TSA 08, 16, 24, 27, 29, 40, 41, 46,
47, 48) remain preserved in `fresh-tsa-portal/instances/` and are not modified
by the consistent bundle.

## Build pipeline

```text
VRI → FEMIC → VDYP → TIPSY → Patchworks → WS4 → Proxy THLB → even-flow schedule → portal
```

All 37 consistent instances were rebuilt from public full VRI with the same
species-proxy, THLB, and schedule code. The seven original archive instances
that were not part of the consistent rebuild remain in the portal repository
for provenance.

Required FEMIC patches:

- `patches/femic-export-filter.patch` — drops degenerate point fragments before
  the Patchworks shapefile export.
- `patches/femic-au-mapping.patch` — fills AU site-index gaps and tolerates orphan
  VDYP curves without a selected AU.

## DataLad bundle

```text
/srv/shared-data/gep/ws4/tsa-instances-consistent
```

- 37 instance directories, large files in git-annex.
- `BUILD_INFO.json` records the pipeline, counts, and calibration summary.
- The portal is served from this bundle with `TSA_INSTANCES_ROOT`.

## Instance verification

```text
code  TSA                          tier    blocks     scheduled m3  FHOPS rows  page  frag
  01  Arrow                        full     99060       50,125,554         259   200   200
  02  Boundary                     full    155579       62,049,031         259   200   200
  03  Bulkley                      full     73355       75,519,238         259   200   200
  04  Cassiar                      full    283798       12,134,690         259   200   200
  05  Cranbrook                    full    155103       80,850,060         259   200   200
  07  Golden                       full     77069       48,599,217         259   200   200
  08  Fort Nelson                  full    500510      258,548,984         259   200   200
  09  Invermere                    full     80212       42,582,507         259   200   200
  10  Kalum                        full     52613       30,169,041         259   200   200
  11  Kamloops                     full    226352      210,064,230         259   200   200
  12  Kispiox                      full     62359       49,977,786         259   200   200
  13  Kootenay Lake                full     91419       55,073,506         259   200   200
  14  Lakes                        full    149117       79,854,303         259   200   200
  15  Lillooet                     full    126699       37,571,526         259   200   200
  16  Mackenzie                    full    364834      232,251,322         259   200   200
  17  Robson Valley                full     53375       33,919,232         259   200   200
  18  Merritt                      full    137928      120,065,622         259   200   200
  20  Morice                       full    110519      135,175,850         259   200   200
  22  Okanagan                     full    299215      246,300,370         259   200   200
  23  100 Mile House               full    137579       96,831,057         259   200   200
  24  Prince George                full    731354      691,773,675         259   200   200
  25  Haida Gwaii                  full     87213       27,423,361         259   200   200
  26  Quesnel                      full    174006      166,619,951         259   200   200
  27  Revelstoke                   full     46515       22,719,071         259   200   200
  29  Williams Lake                full    325870      293,884,471         259   200   200
  30  Fraser                       full    130741      122,213,452         259   200   200
  31  Soo                          full     55715       36,988,819         259   200   200
  38  Arrowsmith                   full     92953       27,639,095         259   200   200
  39  Sunshine Coast               full     91119      105,059,049         259   200   200
  40  Fort St. John                full    543529      211,522,167         259   200   200
  41  Dawson Creek                 full    199120      144,619,227         259   200   200
  43  Nass                         full     37596       68,734,826         259   200   200
  44  Pacific                      full     57479       84,622,251         259   200   200
  45  Cascadia                     full     27992       34,892,975         259   200   200
  46  GBR North                    full    223223       80,590,482         259   200   200
  47  GBR South                    full    106308       83,153,653         259   200   200
  48  North Island                 full    143779      109,705,352         259   200   200
```

## End-to-end check

```bash
TSA_INSTANCES_ROOT=/srv/shared-data/gep/ws4/tsa-instances-consistent \
  python scripts/verify.py
```

```text
catalog: 37 TSAs, 44,372,144 m3/yr
tiers: 37 full
health: 200 {'status': 'ok', 'tsa_count': 37, 'ready_count': 37, 'full_count': 37, 'full_sample_count': 0, 'screening_count': 0}
OK: all 37 instances and portal routes verified
```

QA summary: **37 valid**, **37 optimized**, **9 flagged** for review. See
`docs/QA.md` and `docs/CALIBRATION.md`.

## Network deployment

```text
http://10.232.253.210:8080/api/health
http://10.232.253.210:8080/qa
http://10.232.253.210:8080/calibration
```

The portal is bound on `0.0.0.0:8080` and serves the DataLad consistent bundle.
Port 8000 is occupied by JupyterHub in this environment.

## Validation scope

What is checked automatically:

- **Dataset schema:** `ws4 validate` on all 37 compiled datasets.
- **Simulation reconciliation:** every instance is re-simulated with its exact
  schedule; harvest is read from `product.HarvestedVolume.managed.Total.CC` and
  reconciled with the instance total and schedule summary.
- **Schedule integrity:** block ids are unique, period counts and period lengths
  are explicit, and harvest is checked against standing volume.
- **Contract:** every portal page, GeoJSON endpoint, and FHOPS artifact is
  exercised by `scripts/verify.py`.
- **Calibration:** maximum 100-year even-flow is recomputed at 50% and 70%
  managed-inventory floors and compared with the AAC (`scripts/calibration_audit.py`).
- **QA flags:** volume per managed hectare, harvest/AAC ratio, final standing
  change, managed fraction, and dataset validity (`scripts/qa_report.py`).
- **Official TSR cross-check:** FEMIC TSR index/fetch/extract, candidate facts,
  and a normalised metadata index. Quesnel is the pilot (`docs/TSR_QUESNEL.md`).
- **DataLad:** `git annex fsck` and a clean `datalad status`.

What is **not** independently validated:

- Modelled volume against official TSA inventory, TSR yield tables, or ground
  plots, except for the Quesnel TSR cross-check. That check found the official
  2017 THLB is 1,020,699 ha while the instance carries only 402,276 ha (39.4%).
  The main cause is FEMIC's legacy checkpoint-2 filter dropping young and
  low-volume stands that remain in the THLB; the Proxy THLB layer itself is 71%
  of the official area. TSA 26 is therefore a known calibration gap, not an AAC
  conclusion.
- The Proxy THLB and species proxies are strategic approximations.
- Harvest schedules are volume-paced even-flow, not spatially optimized.

Portal harvest tables now report **volume per period** and **annualized volume**.
A 10-year event of 16.7M m3 is 1.67M m3/yr, not a single-year harvest.

## Tests and lint

```bash
python -m pytest -q
ruff check scripts portal tests
```

- `pytest`: 15 passed
- `ruff`: all checks passed

## Runtime data

- DataLad bundle: about 1.8 GB working tree plus annex.
- Release package: `dist/instances-consistent-20261128.tar.gz` (249 MB,
  SHA-256 `d82ef59847bb925c315267db262851837f3a673f7b57bcf16af0e6ee255eae7b`).

## Screenshots

- `docs/screenshots/index.png` — full-coverage catalog.
- `docs/screenshots/qa.png` — QA report.
- `docs/screenshots/calibration.png` — calibration audit.
- `docs/screenshots/tsa-26.png`, `tsa-29.png` — capped/feasible examples.
- `docs/screenshots/about.png` — methods and limits.
