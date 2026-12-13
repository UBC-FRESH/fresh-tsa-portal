#!/usr/bin/env python3
"""Acquire a deferred constraint payload and overlay it on a TSA's model universe.

The tactical plans defer spatial constraints because the payload is missing. This
script fetches one layer for one TSA from the BC Geographic Warehouse, records
where it came from, and writes the block-to-polygon assignment the model needs.

The payload is not committed to this repository. It is re-fetchable from the
recorded request, so the repository keeps the provenance and the assignment, and
the workspace keeps the payload.

Usage:
    python scripts/acquire_constraint_payload.py --layer vli --tsa 01
    python scripts/acquire_constraint_payload.py --layer lu --tsa 01 --out /data/payloads
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INSTANCES = ROOT.parent / "tsa-instances-consistent"
DEFAULT_OUT = ROOT.parent / "constraint-payloads"
CATALOGUE = "https://catalogue.data.gov.bc.ca/dataset/"
WFS = "https://openmaps.gov.bc.ca/geo/pub/{layer}/wfs"
BBOX_PAD_DEGREES = 0.05
PAGE_SIZE = 200
RETRIES = 8

LAYERS: dict[str, dict[str, object]] = {
    "vli": {
        "title": "Visual Landscape Inventory",
        "catalogue_id": "visual-landscape-inventory",
        "licence": "Open Government Licence - British Columbia",
        "layer": "WHSE_FOREST_VEGETATION.REC_VISUAL_LANDSCAPE_INVENTORY",
        "id_field": "VLI_POLYGON_ID",
        "class_field": "REC_EVQO_CODE",
        "class_label": "established visual quality objective",
        "extra_fields": (
            "REC_VSC_FINAL_VALUE_CODE",
            "REC_VAC_FINAL_VALUE_CODE",
            "UPDATE_DATE",
            "FEATURE_AREA_SQM",
        ),
    },
    "lu": {
        "title": "Landscape Units of British Columbia - Current",
        "catalogue_id": "landscape-units-of-british-columbia-current",
        "licence": "Open Government Licence - British Columbia",
        "layer": "WHSE_LAND_USE_PLANNING.RMP_LANDSCAPE_UNIT_SVW",
        "id_field": "LANDSCAPE_UNIT_ID",
        "class_field": "LANDSCAPE_UNIT_NAME",
        "class_label": "landscape unit",
        "extra_fields": (
            "LANDSCAPE_UNIT_NUMBER",
            "BIODIVERSITY_EMPHASIS_OPTION",
            "GIS_CHANGE_DATE",
            "FEATURE_AREA_SQM",
        ),
    },
    "watershed": {
        "title": "Community Watersheds - Current",
        "catalogue_id": "community-watersheds-current",
        "licence": "Open Government Licence - British Columbia",
        "layer": "WHSE_WATER_MANAGEMENT.WLS_COMMUNITY_WS_PUB_SVW",
        "id_field": "CW_CODE",
        "class_field": "CW_NAME",
        "class_label": "community watershed",
        "extra_fields": ("CW_STATUS", "CW_DATE_CREATED", "FEATURE_AREA_SQM"),
    },
}


def model_universe(instances: Path, code: str) -> dict[int, tuple[float, float]]:
    """Return the TSA's model-universe block centroids.

    Parameters
    ----------
    instances : Path
        Root of the consistent instance bundle.
    code : str
        Two-digit TSA code.

    Returns
    -------
    dict of int to tuple of float
        Block id to ``(longitude, latitude)``.
    """

    path = instances / f"tsa-{code}" / "ws4" / "geometry" / "blocks.geojson"
    payload = json.loads(path.read_text(encoding="utf-8"))
    return {
        int(feature["properties"]["block_id"]): tuple(feature["geometry"]["coordinates"])
        for feature in payload["features"]
    }


def block_areas(instances: Path, code: str) -> dict[int, float]:
    """Return each block's area in hectares.

    Parameters
    ----------
    instances : Path
        Root of the consistent instance bundle.
    code : str
        Two-digit TSA code.

    Returns
    -------
    dict of int to float
        Block id to area in hectares.
    """

    import pandas as pd

    path = instances / f"tsa-{code}" / "ws4" / "build" / "compiled-btc" / "blocks.parquet"
    frame = pd.read_parquet(path)
    return {int(b): float(a) for b, a in zip(frame["block_id"], frame["area_ha"])}


def _get_json(url: str) -> dict:
    """Fetch one page, retrying the warehouse's intermittent rejections."""

    last: Exception | None = None
    for attempt in range(RETRIES):
        try:
            with urllib.request.urlopen(url, timeout=600) as response:
                return json.loads(response.read())
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as error:
            # The warehouse answers 400 when its connection pool is saturated, so a
            # rejection here is usually load rather than a bad request.
            last = error
            time.sleep(min(60, 5 * (attempt + 1)))
    raise RuntimeError(f"warehouse request failed after {RETRIES} attempts: {last}")


def fetch(
    layer: str, bbox: tuple[float, float, float, float], keep: tuple[str, ...]
) -> tuple[list[dict], dict[str, str], int]:
    """Fetch one layer as reduced GeoJSON features.

    Parameters
    ----------
    layer : str
        BC Geographic Warehouse layer name.
    bbox : tuple of float
        ``(minx, miny, maxx, maxy)`` in EPSG:4326.
    keep : tuple of str
        Property names to retain.

    Returns
    -------
    tuple of list, dict and int
        The features, the request parameters, and the number the warehouse matched.
    """

    params = {
        "service": "WFS",
        "version": "2.0.0",
        "request": "GetFeature",
        "typeName": f"pub:{layer}",
        "srsName": "EPSG:4326",
        "bbox": f"{bbox[0]:.6f},{bbox[1]:.6f},{bbox[2]:.6f},{bbox[3]:.6f},EPSG:4326",
        "outputFormat": "application/json",
        "count": str(PAGE_SIZE),
        # Paging needs a deterministic order; these views have no primary key.
        "sortBy": "OBJECTID",
    }
    endpoint = WFS.format(layer=layer)
    features: list[dict] = []
    matched = 0
    start = 0
    while True:
        page = _get_json(endpoint + "?" + urllib.parse.urlencode({**params, "startIndex": str(start)}))
        matched = int(page.get("numberMatched") or matched or 0)
        got = page.get("features", [])
        for feature in got:
            properties = feature.get("properties") or {}
            features.append(
                {
                    "type": "Feature",
                    "geometry": feature.get("geometry"),
                    "properties": {name: properties.get(name) for name in keep},
                }
            )
        if not got or (matched and len(features) >= matched):
            break
        start += len(got)
    return features, params, matched


def main() -> int:
    """Acquire one payload, record its provenance, and overlay it on the model universe."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--layer", choices=sorted(LAYERS), required=True)
    parser.add_argument("--tsa", required=True, help="two-digit TSA code, for example 01")
    parser.add_argument("--instances", type=Path, default=None)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    spec = LAYERS[args.layer]
    id_field = str(spec["id_field"])
    class_field = str(spec["class_field"])
    keep = (id_field, class_field, *(str(name) for name in spec["extra_fields"]))

    instances = args.instances or Path(os.environ.get("TSA_INSTANCES_ROOT", DEFAULT_INSTANCES))
    centroids = model_universe(instances, args.tsa)
    areas = block_areas(instances, args.tsa)

    xs = [point[0] for point in centroids.values()]
    ys = [point[1] for point in centroids.values()]
    bbox = (
        min(xs) - BBOX_PAD_DEGREES,
        min(ys) - BBOX_PAD_DEGREES,
        max(xs) + BBOX_PAD_DEGREES,
        max(ys) + BBOX_PAD_DEGREES,
    )

    features, params, matched = fetch(str(spec["layer"]), bbox, keep)
    features = [feature for feature in features if feature.get("geometry")]
    if not features:
        print(f"no payload returned for {args.layer} over TSA {args.tsa}")
        return 1

    target = args.out / args.layer / f"tsa-{args.tsa}"
    target.mkdir(parents=True, exist_ok=True)
    payload = json.dumps({"type": "FeatureCollection", "features": features}).encode("utf-8")
    (target / "payload.geojson").write_bytes(payload)

    import geopandas as gpd
    import pandas as pd
    from shapely.geometry import Point
    from shapely.strtree import STRtree

    frame = gpd.GeoDataFrame.from_features(features, crs="EPSG:4326")
    tree = STRtree(list(frame.geometry))

    rows = []
    for block_id, (x, y) in centroids.items():
        hits = tree.query(Point(x, y))
        if len(hits) == 0:
            rows.append({"block_id": block_id, "polygon_id": None, "class": None})
            continue
        row = frame.iloc[int(hits[0])]
        rows.append({"block_id": block_id, "polygon_id": row[id_field], "class": row[class_field]})
    assignment = pd.DataFrame(rows)
    assignment["area_ha"] = assignment["block_id"].map(areas)
    assignment.to_parquet(target / "block_assignment.parquet", index=False)

    summary = (
        assignment.assign(class_=assignment["class"].fillna("none"))
        .groupby("class_")
        .agg(blocks=("block_id", "count"), area_ha=("area_ha", "sum"))
        .sort_values("blocks", ascending=False)
    )
    covered = int(assignment["polygon_id"].notna().sum())
    total_area = float(assignment["area_ha"].sum())

    provenance = {
        "layer_key": args.layer,
        "title": spec["title"],
        "catalogue_url": CATALOGUE + str(spec["catalogue_id"]),
        "licence": spec["licence"],
        "warehouse_layer": spec["layer"],
        "endpoint": WFS.format(layer=str(spec["layer"])),
        "request": params,
        "retrieved_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "payload_path": str(target / "payload.geojson"),
        "payload_bytes": len(payload),
        "payload_sha256": hashlib.sha256(payload).hexdigest(),
        "features": len(features),
        "features_matched": matched,
        "tsa": args.tsa,
        "bbox_epsg4326": [round(value, 6) for value in bbox],
        "model_universe_blocks": len(centroids),
        "model_universe_area_ha": round(total_area, 3),
        "blocks_in_a_polygon": covered,
        "class_label": spec["class_label"],
        "by_class": {
            str(name): {"blocks": int(row.blocks), "area_ha": round(float(row.area_ha), 3)}
            for name, row in summary.iterrows()
        },
    }
    (target / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")

    print(f"{spec['title']} for TSA {args.tsa}: {len(features)} polygons, {len(payload) / 1e6:.1f} MB")
    print(f"  model universe: {len(centroids)} blocks, {total_area:,.0f} ha")
    print(f"  blocks inside a polygon: {covered} ({100 * covered / len(centroids):.1f}%)")
    for name, row in summary.head(12).iterrows():
        print(f"  {str(name)[:28]:28s} blocks={int(row.blocks):6d}  area={float(row.area_ha):11,.0f} ha")
    if len(summary) > 12:
        print(f"  ... {len(summary) - 12} more classes")
    print(f"  wrote {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
