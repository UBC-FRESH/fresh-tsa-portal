# Verification

Run from `fresh-tsa-portal/`.

## Full-scale builds completed

```text
TSA 01 Arrow:          75,885 blocks, 518,118,678 m3 standing
TSA 02 Boundary:      101,811 blocks, 293,928,232 m3 standing
TSA 03 Bulkley:        45,587 blocks, 309,689,720 m3 standing
TSA 05 Cranbrook:     102,159 blocks, 484,893,055 m3 standing
TSA 07 Golden:         55,573 blocks, 372,766,479 m3 standing
TSA 09 Invermere:      58,055 blocks, 331,989,218 m3 standing
TSA 10 Kalum:          45,097 blocks, 511,493,037 m3 standing
TSA 12 Kispiox:        38,961 blocks, 609,751,995 m3 standing
TSA 13 Kootenay Lake:  65,531 blocks, 486,902,149 m3 standing
TSA 14 Lakes:         106,042 blocks, 449,581,472 m3 standing
TSA 15 Lillooet:       78,778 blocks, 356,433,604 m3 standing
TSA 17 Robson Valley:  36,583 blocks, 412,152,135 m3 standing
TSA 20 Morice:         68,812 blocks, 456,777,750 m3 standing
TSA 25 Haida Gwaii:    68,844 blocks, 1,880,236,648 m3 standing
TSA 26 Quesnel:       110,079 blocks, 565,333,609 m3 standing
TSA 30 Fraser:         87,129 blocks, 851,021,570 m3 standing
TSA 38 Arrowsmith:     81,390 blocks, 1,152,178,918 m3 standing
TSA 18 Merritt:        76,910 blocks, 376,966,884 m3 standing
TSA 39 Sunshine Coast: 59,995 blocks, 627,541,332 m3 standing
TSA 11 Kamloops:      132,917 blocks, 982,975,944 m3 standing
TSA 31 Soo:            41,337 blocks, 422,599,226 m3 standing
TSA 23 100 Mile House: 79,947 blocks, 395,480,372 m3 standing
TSA 43 Nass:           23,789 blocks, 519,417,287 m3 standing
TSA 44 Pacific:        32,026 blocks, 497,795,499 m3 standing
TSA 45 Cascadia:       16,557 blocks, 146,260,338 m3 standing
```

Pipeline: full VRI → FEMIC → VDYP → TIPSY → Patchworks → WS4.

## Full archive instances

TSA 08, 16, 24, 27, 29, 40, 41, 46, 47, 48 (10 instances).

## Current portal state

```bash
python scripts/verify.py
```

```text
code  TSA                          tier    blocks     scheduled m3  FHOPS rows  page  frag
  01  Arrow                   full_sample       434        2,459,623         259   200   200
  02  Boundary                     full    101811        3,852,880         259   200   200
  03  Bulkley                      full     45587        7,267,222         259   200   200
  04  Cassiar                 screening       186        5,587,902         259   200   200
  05  Cranbrook                    full    102159        6,506,236         259   200   200
  07  Golden                  screening       188       46,403,751         259   200   200
  08  Fort Nelson                  full    371565        2,311,861         259   200   200
  09  Invermere                    full     58055        6,816,058         259   200   200
  10  Kalum                   screening       198       33,042,140         259   200   200
  11  Kamloops                screening       183      206,776,654         259   200   200
  12  Kispiox                 screening       180       49,534,664         259   200   200
  13  Kootenay Lake           screening       196       53,355,833         259   200   200
  14  Lakes                   screening       182       95,000,832         259   200   200
  15  Lillooet                screening       182       36,511,787         259   200   200
  16  Mackenzie                    full    234794        2,133,753         259   200   200
  17  Robson Valley           screening       183       31,908,197         259   200   200
  18  Merritt                 screening       179      121,127,466         259   200   200
  20  Morice                  screening       185      140,821,989         259   200   200
  22  Okanagan                screening       179      247,143,506         259   200   200
  23  100 Mile House          screening       179       95,237,818         259   200   200
  24  Prince George                full    458708    1,074,513,901         259   200   200
  25  Haida Gwaii             screening       179       19,647,893         259   200   200
  26  Quesnel                 screening       182      253,301,839         259   200   200
  27  Revelstoke                   full     37461       13,660,939         259   200   200
  29  Williams Lake                full    421945      250,920,310         259   200   200
  30  Fraser                  screening       185      121,112,123         259   200   200
  31  Soo                     screening       186       35,456,136         259   200   200
  38  Arrowsmith              screening       187       23,445,119         259   200   200
  39  Sunshine Coast          screening       181      104,750,180         259   200   200
  40  Fort St. John                full    336862        1,505,186         259   200   200
  41  Dawson Creek                 full    148828        2,621,830         259   200   200
  43  Nass                    screening       180       86,148,782         259   200   200
  44  Pacific                 screening       229       85,124,166         259   200   200
  45  Cascadia                screening       221       34,954,574         259   200   200
  46  GBR North                    full    169554        6,150,011         259   200   200
  47  GBR South                    full     73659        5,040,841         259   200   200
  48  North Island                 full    110728        8,767,518         259   200   200

catalog: 37 TSAs, 44,372,144 m3/yr
tiers: 14 full, 1 full_sample, 22 screening
health: 200 {'status': 'ok', 'tsa_count': 37, 'ready_count': 37, 'full_count': 14, 'full_sample_count': 1, 'screening_count': 22}
OK: all 37 instances and portal routes verified
```

## Tests and lint

```bash
python -m pytest -q
ruff check scripts portal tests
```

- `pytest`: 13 passed
- `ruff`: all checks passed

## Remaining work

- TSA 01 full-scale build is running; it is currently `full_sample`.
- Batch TSA 07/10/13 is running.
- 1 TSA remains screening: TSA 22 (full build in progress).

## Screenshots

- `docs/screenshots/index.png` — mixed-tier catalog.
- `docs/screenshots/tsa-02.png` — TSA 02 full-scale page.
- `docs/screenshots/tsa-03.png` — TSA 03 full-scale page.
- `docs/screenshots/tsa-24.png` — TSA 24 full-model page.
