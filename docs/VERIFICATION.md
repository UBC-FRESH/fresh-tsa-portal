# Verification

Run from `fresh-tsa-portal/`.

## Coverage

All **37/37** catalog TSAs are full public-data instances.

```text
37 full, 0 full_sample, 0 screening
5,699,891 WS4 blocks
47,359,742 ha modelled fragment area
21,370,139 ha managed (Proxy THLB or archive land base)
12,995,104,797 m3 standing volume
4,187,200,119 m3 scheduled over 100 years
44,372,144 m3/yr catalog AAC
```

- **30/37** instances use the Provincial Proxy THLB split.
- **37/37** have a volume-paced even-flow schedule with a 70% managed-inventory floor.
- **7** are AAC-capped at that floor: TSA 03, 10, 14, 26, 40, 41, 43.
- **TSA 26** is the only robust cap at the 50% floor.
- **37/37** datasets pass `ws4 validate`.

## Build pipeline

```text
VRI → FEMIC → VDYP → TIPSY → Patchworks → WS4 → Proxy THLB → even-flow schedule → portal
```

Seven instances (TSA 08, 16, 27, 40, 41, 46, 47) still use lab-archive
datasets. TSA 24, 29, and 48 were rebuilt from full VRI during calibration, as
were the other new builds; the new builds use the raster-based Proxy THLB split.

Required FEMIC patches:

- `patches/femic-export-filter.patch` — drops degenerate point fragments before
  the Patchworks shapefile export.
- `patches/femic-au-mapping.patch` — fills AU site-index gaps and tolerates orphan
  VDYP curves without a selected AU.

## Instance verification

```text
code  TSA                          tier    blocks     scheduled m3  FHOPS rows  page  frag
  01  Arrow                        full     99060       50,125,554         259   200   200
  02  Boundary                     full    155579       62,049,031         259   200   200
  03  Bulkley                      full     73355       75,519,238         259   200   200
  04  Cassiar                      full    283798       12,134,690         259   200   200
  05  Cranbrook                    full    155103       80,850,060         259   200   200
  07  Golden                       full     77069       48,599,217         259   200   200
  08  Fort Nelson                  full    371565      258,295,411         259   200   200
  09  Invermere                    full     80212       42,582,507         259   200   200
  10  Kalum                        full     52613       30,169,041         259   200   200
  11  Kamloops                     full    226352      210,064,230         259   200   200
  12  Kispiox                      full     62359       49,977,786         259   200   200
  13  Kootenay Lake                full     91419       55,073,506         259   200   200
  14  Lakes                        full    149117       79,854,303         259   200   200
  15  Lillooet                     full    126699       37,571,526         259   200   200
  16  Mackenzie                    full    234794      232,174,877         259   200   200
  17  Robson Valley                full     53375       33,919,232         259   200   200
  18  Merritt                      full    137928      120,065,622         259   200   200
  20  Morice                       full    110519      135,175,850         259   200   200
  22  Okanagan                     full    299215      246,300,370         259   200   200
  23  100 Mile House               full    137579       96,831,057         259   200   200
  24  Prince George                full    731354      691,773,675         259   200   200
  25  Haida Gwaii                  full     87213       27,423,361         259   200   200
  26  Quesnel                      full    174006      166,619,951         259   200   200
  27  Revelstoke                   full     37461       22,555,675         259   200   200
  29  Williams Lake                full    325870      293,884,471         259   200   200
  30  Fraser                       full    130741      122,213,452         259   200   200
  31  Soo                          full     55715       36,988,819         259   200   200
  38  Arrowsmith                   full     92953       27,639,095         259   200   200
  39  Sunshine Coast               full     91119      105,059,049         259   200   200
  40  Fort St. John                full    336862      170,599,585         259   200   200
  41  Dawson Creek                 full    148828      107,212,241         259   200   200
  43  Nass                         full     37596       68,734,826         259   200   200
  44  Pacific                      full     57479       84,622,251         259   200   200
  45  Cascadia                     full     27992       34,892,975         259   200   200
  46  GBR North                    full    169554       80,437,519         259   200   200
  47  GBR South                    full     73659       79,504,715         259   200   200
  48  North Island                 full    143779      109,705,352         259   200   200
```

## End-to-end check

```bash
python scripts/verify.py
python scripts/qa_report.py
```

```text
catalog: 37 TSAs, 44,372,144 m3/yr
tiers: 37 full
health: 200 {'status': 'ok', 'tsa_count': 37, 'ready_count': 37, 'full_count': 37, 'full_sample_count': 0, 'screening_count': 0}
OK: all 37 instances and portal routes verified
```

QA summary: **37 valid**, **37 optimized**, **10 flagged** for review. See
`docs/QA.md` for the instance-level table and `data/qa_report.json` for the
machine-readable report. Calibration results are in `docs/CALIBRATION.md` and
`data/calibration_report.json`.

## Network deployment

The portal was bound on all IPv4 interfaces and verified from the container's
non-loopback address (`10.232.253.210`). Port 8000 is already occupied by
JupyterHub in this environment, so the deployment uses 8080.

```bash
HOST=0.0.0.0 PORT=8080 ./scripts/run_portal.sh
./scripts/check_deployment.sh http://10.232.253.210:8080
```

```text
OK   /api/health (HTTP 200, contains "full_count":37)
OK   /api/qa (HTTP 200, contains "optimized":37)
OK   /qa (HTTP 200, contains Instance metrics)
OK   /tsa/tsa-22 (HTTP 200, contains Okanagan)
OK   /   (HTTP 200, contains All 37 TSAs)
```

```text
INFO:     Uvicorn running on http://0.0.0.0:8080 (Press CTRL+C to quit)
INFO:     10.232.253.210:49612 - "GET /api/health HTTP/1.1" 200 OK
INFO:     10.232.253.210:49616 - "GET /qa HTTP/1.1" 200 OK
INFO:     10.232.253.210:49618 - "GET /tsa/tsa-22 HTTP/1.1" 200 OK
```

A hardened systemd unit is provided at `deploy/fresh-tsa-portal.service`, and
`deploy/nginx.conf` is a reverse-proxy starting point. Docker files are present
but were not built in this environment because the Docker CLI is unavailable.

## Tests and lint

```bash
python -m pytest -q
ruff check scripts portal tests
```

- `pytest`: 15 passed
- `ruff`: all checks passed

## Runtime data

`full-builds/` was removed after localizing each dataset into its instance.
Each instance now carries `ws4/build/compiled-full` and a compact
`provenance/` directory (model XML, bundle tables, THLB summary, run profile).

- Portal instances: about 1.3 GB.
- Release package: `dist/instances-20261128.tar.gz` (359 MB,
  SHA-256 `fa9387145c6a8e8b5d93edbf1ad70d579c482aa54f254b0a8d99fded22da4ba3`).

## Screenshots

- `docs/screenshots/index.png` — full-coverage catalog with THLB/optimized model counts.
- `docs/screenshots/tsa-01.png` — TSA 01 full-scale page.
- `docs/screenshots/tsa-02.png` — TSA 02 full-scale page.
- `docs/screenshots/tsa-22.png` — TSA 22 full-scale page.
- `docs/screenshots/tsa-24.png` — TSA 24 archive full-model page.
- `docs/screenshots/qa.png` — QA report.
- `docs/screenshots/calibration.png` — calibration audit.
- `docs/screenshots/about.png` — methods and limits.
