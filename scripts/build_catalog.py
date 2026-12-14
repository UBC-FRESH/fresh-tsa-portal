#!/usr/bin/env python3
"""Build the 37-TSA catalog and web boundary layer.

The AAC table is curated in ``config/tsa_aac.csv`` from the Province of BC
Allowable Annual Cut - Timber Supply Areas page. The geometry comes from the
public FADM_TSA layer.

Outputs
-------
data/catalog/tsa_catalog.json
data/catalog/tsa_catalog.csv
data/catalog/tsa_boundaries.gpkg
data/catalog/tsa_boundaries.geojson
"""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

import geopandas as gpd
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BOUNDARY = (
    REPO_ROOT.parent
    / "femic"
    / "external"
    / "femic-public-data"
    / "data"
    / "bc"
    / "tsa"
    / "FADM_TSA.gdb"
)
EXPECTED_TSAS = 37
EXPECTED_AAC = 44_372_144


def _code(value: object) -> str:
    return str(value).strip().split(".")[0].zfill(2)


def instance_status(instances: Path) -> dict[str, tuple[str, str]]:
    """Return each TSA's model status and note from the instance bundle.

    Parameters
    ----------
    instances : Path
        Root of the consistent instance bundle.

    Returns
    -------
    dict of str to tuple of str
        TSA code to ``(model status, model note)``. Empty when the bundle is not
        available, so the catalog can still be built from the AAC table alone.
    """

    statuses: dict[str, tuple[str, str]] = {}
    if not instances.is_dir():
        return statuses
    for path in sorted(instances.glob("tsa-*/instance.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        code = _code(payload.get("tsa_code") or path.parent.name.split("-")[-1])
        statuses[code] = (str(payload.get("model_status") or "screening"), str(payload.get("model_note") or ""))
    return statuses


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--aac", type=Path, default=REPO_ROOT / "config" / "tsa_aac.csv")
    parser.add_argument("--boundary", type=Path, default=DEFAULT_BOUNDARY)
    parser.add_argument("--out", type=Path, default=REPO_ROOT / "data" / "catalog")
    parser.add_argument("--simplify-m", type=float, default=1000.0)
    parser.add_argument(
        "--instances",
        type=Path,
        default=REPO_ROOT.parent / "tsa-instances-consistent",
        help="consistent instance bundle; its status and note replace the defaults",
    )
    args = parser.parse_args(argv)

    aac = pd.read_csv(args.aac, dtype={"tsa_code": str})
    aac["tsa_code"] = aac["tsa_code"].map(_code)
    aac["aac_m3"] = pd.to_numeric(aac["aac_m3"], errors="raise")
    if len(aac) != EXPECTED_TSAS:
        raise SystemExit(f"expected {EXPECTED_TSAS} AAC rows, found {len(aac)}")
    if int(aac["aac_m3"].sum()) != EXPECTED_AAC:
        raise SystemExit(
            f"AAC sum {int(aac['aac_m3'].sum()):,} != expected {EXPECTED_AAC:,}"
        )
    if aac["tsa_code"].duplicated().any():
        raise SystemExit("duplicate TSA codes in AAC table")

    boundary = gpd.read_file(args.boundary)
    if "TSA_NUMBER" not in boundary.columns:
        raise SystemExit("FADM_TSA layer has no TSA_NUMBER field")
    boundary["tsa_code"] = boundary["TSA_NUMBER"].map(_code)
    boundary = boundary[boundary["tsa_code"].isin(set(aac["tsa_code"]))].copy()
    boundary["geometry"] = boundary.geometry.make_valid()
    dissolved = boundary[["tsa_code", "geometry"]].dissolve(by="tsa_code").reset_index()
    if len(dissolved) != EXPECTED_TSAS:
        raise SystemExit(f"expected {EXPECTED_TSAS} dissolved TSAs, found {len(dissolved)}")

    dissolved["area_ha"] = dissolved.geometry.area / 10_000.0
    centroids = dissolved.geometry.centroid.to_crs("EPSG:4326")
    dissolved["centroid_lon"] = centroids.x
    dissolved["centroid_lat"] = centroids.y

    catalog = aac.merge(
        dissolved[
            ["tsa_code", "area_ha", "centroid_lon", "centroid_lat"]
        ],
        on="tsa_code",
        how="left",
        validate="one_to_one",
    )
    if catalog["area_ha"].isna().any():
        missing = catalog.loc[catalog["area_ha"].isna(), "tsa_code"].tolist()
        raise SystemExit(f"missing boundaries for TSAs: {missing}")

    catalog["slug"] = catalog["tsa_code"].map(lambda code: f"tsa-{code}")
    catalog["aac_m3"] = catalog["aac_m3"].astype(int)
    catalog["area_ha"] = catalog["area_ha"].round(2)
    catalog["centroid_lon"] = catalog["centroid_lon"].round(6)
    catalog["centroid_lat"] = catalog["centroid_lat"].round(6)
    catalog["model_status"] = "screening"
    catalog["model_note"] = (
        "Screening instance: real TSA boundary, generic yield curve, "
        "deterministic grid. Not a calibrated timber supply analysis."
    )
    statuses = instance_status(args.instances)
    for code, (status, note) in statuses.items():
        mask = catalog["tsa_code"] == code
        if not mask.any():
            continue
        catalog.loc[mask, "model_status"] = status
        if note:
            catalog.loc[mask, "model_note"] = note

    catalog = catalog.sort_values("tsa_code").reset_index(drop=True)

    args.out.mkdir(parents=True, exist_ok=True)
    catalog_path = args.out / "tsa_catalog.csv"
    catalog.to_csv(catalog_path, index=False)

    payload = {
        "generated_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "tsa_count": len(catalog),
        "aac_total_m3": int(catalog["aac_m3"].sum()),
        "area_total_ha": round(float(catalog["area_ha"].sum()), 2),
        "source": {
            "boundary": str(args.boundary),
            "aac": str(args.aac),
            "aac_page": (
                "https://www2.gov.bc.ca/gov/content/industry/forestry/"
                "managing-our-forest-resources/timber-supply-review-and-"
                "allowable-annual-cut/allowable-annual-cut-timber-supply-areas"
            ),
        },
        "tsas": catalog.to_dict(orient="records"),
    }
    (args.out / "tsa_catalog.json").write_text(
        json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8"
    )

    gpkg_path = args.out / "tsa_boundaries.gpkg"
    if gpkg_path.exists():
        gpkg_path.unlink()
    dissolved.to_file(gpkg_path, layer="tsa", driver="GPKG")

    web = dissolved[["tsa_code", "geometry"]].to_crs("EPSG:4326").copy()
    web["geometry"] = web.geometry.simplify(args.simplify_m / 111_000.0, preserve_topology=True)
    geojson_path = args.out / "tsa_boundaries.geojson"
    if geojson_path.exists():
        geojson_path.unlink()
    web.to_file(geojson_path, driver="GeoJSON")

    print(
        f"Wrote {len(catalog)} TSAs, "
        f"{int(catalog['aac_m3'].sum()):,} m3/yr, "
        f"{catalog['area_ha'].sum():,.0f} ha"
    )
    print(f"  {catalog_path}")
    print(f"  {gpkg_path}")
    print(f"  {geojson_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
