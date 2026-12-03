# TSA 23 c5 lattice-road scenario

This scenario attaches the validated TSA 23 first-period base case to the
existing c5-style road network in `fresh-road/examples/tsa23_c5_network`.

- Existing paved/resource roads plus the 600 m potential lattice.
- 465,263 segments, 72,299 vertices, 102,128 block linkages.
- Three 100 Mile House mill destinations: MILL_95_LBR, MILL_694_LGH, MILL_733_LGH.
- 1,240 first-period blocks, all linked in the c5 network.
- WS4 route ledger: build 29.36M, haul 235.55M, maintain 11.88M CAD.
- Delivered mill volume 16.67M m3, matching the TSA 23 first-period target.

Run:

```bash
ws4 simulate \
  --dataset ../tsa-instances-consistent/tsa-23/ws4/build/compiled-tsr \
  --schedule scenarios/industrial/tsa23/pilot_schedule.csv \
  --years 10 \
  --route-config scenarios/industrial/tsa23/route.yaml \
  --out runtime/industrial/tsa23/ws4_sim
```

The `route.yaml` paths point at the `fresh-road` example fixture; the large
route tables are not duplicated in the portal.
