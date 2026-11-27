# Verification

Run from `fresh-tsa-portal/`.

## Coverage

All **37/37** catalog TSAs are full public-data instances.

```text
37 full, 0 full_sample, 0 screening
4,445,313 blocks
22,057,811,248 m3 standing volume
44,372,144 m3/yr catalog AAC
```

## Build pipeline

Every new instance was built through the full public-data path:

```text
VRI → FEMIC → VDYP → TIPSY → Patchworks → WS4 → portal import
```

Ten instances (TSA 08, 16, 24, 27, 29, 40, 41, 46, 47, 48) come from the lab
archive. The other 27 were rebuilt from full VRI at TSA scale. TSA 01, 02, 11,
and 22 are the largest new builds, at 75,885–186,442 blocks each.

Required FEMIC patches:

- `patches/femic-export-filter.patch` — drops degenerate point fragments before
  the Patchworks shapefile export.
- `patches/femic-au-mapping.patch` — fills AU site-index gaps when an AU table
  carries only a subset of SI levels, and tolerates a few orphan VDYP curves
  that have no selected AU.

## Instance verification

```text
code  TSA                          tier    blocks     scheduled m3  FHOPS rows  page  frag
  01  Arrow                        full     75885        9,215,751         259   200   200
  02  Boundary                     full    101811        3,852,880         259   200   200
  03  Bulkley                      full     45587        7,267,222         259   200   200
  04  Cassiar                      full    204973       15,201,181         259   200   200
  05  Cranbrook                    full    102159        6,506,236         259   200   200
  07  Golden                       full     55573        8,859,027         259   200   200
  08  Fort Nelson                  full    371565        2,311,861         259   200   200
  09  Invermere                    full     58055        6,816,058         259   200   200
  10  Kalum                        full     45097       12,719,178         259   200   200
  11  Kamloops                     full    132917        8,508,491         259   200   200
  12  Kispiox                      full     38961       16,194,832         259   200   200
  13  Kootenay Lake                full     65531        9,330,261         259   200   200
  14  Lakes                        full    106042        5,059,598         259   200   200
  15  Lillooet                     full     78778        5,135,862         259   200   200
  16  Mackenzie                    full    234794        2,133,753         259   200   200
  17  Robson Valley                full     36583       11,865,783         259   200   200
  18  Merritt                      full     76910        6,619,741         259   200   200
  20  Morice                       full     68812        7,456,539         259   200   200
  22  Okanagan                     full    186442        7,665,290         259   200   200
  23  100 Mile House               full     79947        6,484,976         259   200   200
  24  Prince George                full    458708    1,074,513,901         259   200   200
  25  Haida Gwaii                  full     68844       27,811,621         259   200   200
  26  Quesnel                      full    110079        6,198,447         259   200   200
  27  Revelstoke                   full     37461       13,660,939         259   200   200
  29  Williams Lake                full    421945      250,920,310         259   200   200
  30  Fraser                       full     87129       11,770,495         259   200   200
  31  Soo                          full     41337       11,280,777         259   200   200
  38  Arrowsmith                   full     81390       16,381,126         259   200   200
  39  Sunshine Coast               full     59995       13,927,125         259   200   200
  40  Fort St. John                full    336862        1,505,186         259   200   200
  41  Dawson Creek                 full    148828        2,621,830         259   200   200
  43  Nass                         full     23789       23,532,760         259   200   200
  44  Pacific                      full     32026       19,158,145         259   200   200
  45  Cascadia                     full     16557        9,753,196         259   200   200
  46  GBR North                    full    169554        6,150,011         259   200   200
  47  GBR South                    full     73659        5,040,841         259   200   200
  48  North Island                 full    110728        8,767,518         259   200   200
```

## End-to-end check

```bash
python scripts/verify.py
```

```text
catalog: 37 TSAs, 44,372,144 m3/yr
tiers: 37 full
health: 200 {'status': 'ok', 'tsa_count': 37, 'ready_count': 37, 'full_count': 37, 'full_sample_count': 0, 'screening_count': 0}
OK: all 37 instances and portal routes verified
```

## Tests and lint

```bash
python -m pytest -q
ruff check scripts portal tests
```

- `pytest`: 13 passed
- `ruff`: all checks passed

## Screenshots

- `docs/screenshots/index.png` — full-coverage catalog.
- `docs/screenshots/tsa-01.png` — TSA 01 full-scale page.
- `docs/screenshots/tsa-02.png` — TSA 02 full-scale page.
- `docs/screenshots/tsa-22.png` — TSA 22 full-scale page.
- `docs/screenshots/tsa-24.png` — TSA 24 archive full-model page.
- `docs/screenshots/about.png` — methods and limits.
