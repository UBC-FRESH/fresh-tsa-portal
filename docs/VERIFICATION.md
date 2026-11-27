# Verification

Run from `fresh-tsa-portal/`.

## Build and promotion

```text
Screening: python scripts/build_all.py --target-cells 160
Full:      python scripts/promote_full_instances.py
```

Screening build ended with:

```text
Built 37 instances; 0 failed
```

Full-instance promotion output:

```text
promoted tsa-08: 371,565 blocks, standing 611,461,450 m3, harvest sample 2,311,861 m3, map 5000 features
promoted tsa-16: 234,794 blocks, standing 401,343,887 m3, harvest sample 2,133,753 m3, map 5000 features
promoted tsa-24: 458,708 blocks, standing 824,922,560 m3, harvest sample 1,074,513,901 m3, map 5000 features
promoted tsa-27: 37,461 blocks, standing 86,011,969 m3, harvest sample 13,660,939 m3, map 5000 features
promoted tsa-29: 421,945 blocks, standing 353,533,306 m3, harvest sample 250,920,310 m3, map 5000 features
promoted tsa-40: 336,862 blocks, standing 367,562,964 m3, harvest sample 1,505,186 m3, map 5000 features
promoted tsa-41: 148,828 blocks, standing 334,112,374 m3, harvest sample 2,621,830 m3, map 5000 features
promoted tsa-46: 169,554 blocks, standing 691,399,733 m3, harvest sample 6,150,011 m3, map 5000 features
promoted tsa-47: 73,659 blocks, standing 280,452,856 m3, harvest sample 5,040,841 m3, map 5000 features
promoted tsa-48: 110,728 blocks, standing 459,838,011 m3, harvest sample 8,767,518 m3, map 5000 features
```

## End-to-end verification

```bash
python scripts/verify.py
```

```text
code  TSA                          tier    blocks     scheduled m3  FHOPS rows  page  frag
  01  Arrow                   screening       187       49,547,097         259   200   200
  02  Boundary                screening       178       62,444,988         259   200   200
  03  Bulkley                 screening       189       83,005,862         259   200   200
  04  Cassiar                 screening       186        5,587,902         259   200   200
  05  Cranbrook               screening       184       81,175,407         259   200   200
  07  Golden                  screening       188       46,403,751         259   200   200
  08  Fort Nelson                  full    371565        2,311,861         259   200   200
  09  Invermere               screening       186       42,300,785         259   200   200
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
tiers: 10 full, 27 screening
health: 200 {'status': 'ok', 'tsa_count': 37, 'ready_count': 37, 'full_count': 10, 'screening_count': 27}
OK: all 37 instances and portal routes verified
```

## Tests and lint

```bash
python -m pytest -q
ruff check scripts portal tests
```

- `pytest`: 12 passed
- `ruff`: all checks passed

## Screenshots

- `docs/screenshots/index.png` — province catalog with full and screening tiers.
- `docs/screenshots/tsa-24.png` — TSA 24 full-model page.
- `docs/screenshots/about.png` — methods and limits.
