# Verification

Run from `fresh-tsa-portal/`.

## Build

```text
built tsa-20: 185 blocks, 140,821,989 m3 scheduled, 259 FHOPS assignments
[19/37] tsa-22 Okanagan
built tsa-22: 179 blocks, 247,143,506 m3 scheduled, 259 FHOPS assignments
[20/37] tsa-23 100 Mile House
built tsa-23: 179 blocks, 95,237,818 m3 scheduled, 259 FHOPS assignments
[21/37] tsa-24 Prince George
built tsa-24: 190 blocks, 685,649,767 m3 scheduled, 259 FHOPS assignments
[22/37] tsa-25 Haida Gwaii
built tsa-25: 179 blocks, 19,647,893 m3 scheduled, 259 FHOPS assignments
[23/37] tsa-26 Quesnel
built tsa-26: 182 blocks, 253,301,839 m3 scheduled, 259 FHOPS assignments
[24/37] tsa-27 Revelstoke
built tsa-27: 182 blocks, 22,310,996 m3 scheduled, 259 FHOPS assignments
[25/37] tsa-29 Williams Lake
built tsa-29: 183 blocks, 292,346,795 m3 scheduled, 259 FHOPS assignments
[26/37] tsa-30 Fraser
built tsa-30: 185 blocks, 121,112,123 m3 scheduled, 259 FHOPS assignments
[27/37] tsa-31 Soo
built tsa-31: 186 blocks, 35,456,136 m3 scheduled, 259 FHOPS assignments
[28/37] tsa-38 Arrowsmith
built tsa-38: 187 blocks, 23,445,119 m3 scheduled, 259 FHOPS assignments
[29/37] tsa-39 Sunshine Coast
built tsa-39: 181 blocks, 104,750,180 m3 scheduled, 259 FHOPS assignments
[30/37] tsa-40 Fort St. John
built tsa-40: 180 blocks, 211,699,745 m3 scheduled, 259 FHOPS assignments
[31/37] tsa-41 Dawson Creek
built tsa-41: 182 blocks, 180,198,263 m3 scheduled, 259 FHOPS assignments
[32/37] tsa-43 Nass
built tsa-43: 180 blocks, 86,148,782 m3 scheduled, 259 FHOPS assignments
[33/37] tsa-44 Pacific
built tsa-44: 229 blocks, 85,124,166 m3 scheduled, 259 FHOPS assignments
[34/37] tsa-45 Cascadia
built tsa-45: 221 blocks, 34,954,574 m3 scheduled, 259 FHOPS assignments
[35/37] tsa-46 GBR North
built tsa-46: 187 blocks, 69,341,664 m3 scheduled, 259 FHOPS assignments
[36/37] tsa-47 GBR South
built tsa-47: 185 blocks, 81,648,206 m3 scheduled, 259 FHOPS assignments
[37/37] tsa-48 North Island
built tsa-48: 188 blocks, 108,726,053 m3 scheduled, 259 FHOPS assignments
Built 37 instances; 0 failed
```

## End-to-end verification

```bash
python scripts/verify.py
```

```text
code  TSA                     blocks     scheduled m3  FHOPS rows  page  frag
  01  Arrow                      187       49,547,097         259   200   200
  02  Boundary                   178       62,444,988         259   200   200
  03  Bulkley                    189       83,005,862         259   200   200
  04  Cassiar                    186        5,587,902         259   200   200
  05  Cranbrook                  184       81,175,407         259   200   200
  07  Golden                     188       46,403,751         259   200   200
  08  Fort Nelson                184      243,979,855         259   200   200
  09  Invermere                  186       42,300,785         259   200   200
  10  Kalum                      198       33,042,140         259   200   200
  11  Kamloops                   183      206,776,654         259   200   200
  12  Kispiox                    180       49,534,664         259   200   200
  13  Kootenay Lake              196       53,355,833         259   200   200
  14  Lakes                      182       95,000,832         259   200   200
  15  Lillooet                   182       36,511,787         259   200   200
  16  Mackenzie                  180      233,395,247         259   200   200
  17  Robson Valley              183       31,908,197         259   200   200
  18  Merritt                    179      121,127,466         259   200   200
  20  Morice                     185      140,821,989         259   200   200
  22  Okanagan                   179      247,143,506         259   200   200
  23  100 Mile House             179       95,237,818         259   200   200
  24  Prince George              190      685,649,767         259   200   200
  25  Haida Gwaii                179       19,647,893         259   200   200
  26  Quesnel                    182      253,301,839         259   200   200
  27  Revelstoke                 182       22,310,996         259   200   200
  29  Williams Lake              183      292,346,795         259   200   200
  30  Fraser                     185      121,112,123         259   200   200
  31  Soo                        186       35,456,136         259   200   200
  38  Arrowsmith                 187       23,445,119         259   200   200
  39  Sunshine Coast             181      104,750,180         259   200   200
  40  Fort St. John              180      211,699,745         259   200   200
  41  Dawson Creek               182      180,198,263         259   200   200
  43  Nass                       180       86,148,782         259   200   200
  44  Pacific                    229       85,124,166         259   200   200
  45  Cascadia                   221       34,954,574         259   200   200
  46  GBR North                  187       69,341,664         259   200   200
  47  GBR South                  185       81,648,206         259   200   200
  48  North Island               188      108,726,053         259   200   200

catalog: 37 TSAs, 44,372,144 m3/yr
health: 200 {'status': 'ok', 'tsa_count': 37, 'ready_count': 37}
OK: all 37 instances and portal routes verified
```

## Tests and lint

```bash
python -m pytest -q
ruff check scripts portal tests
```

- `pytest`: 11 passed
- `ruff`: all checks passed

## Screenshots

- `docs/screenshots/index.png` — province catalog with 37/37 instances.
- `docs/screenshots/tsa-24.png` — TSA 24 model page.
- `docs/screenshots/about.png` — methods and limits.
