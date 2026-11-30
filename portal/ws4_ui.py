"""Mount the real WS4 web UI for instances that have a base-case setup."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from fastapi import FastAPI

from .provenance import provenance

# The public demo tree carries the state-watch WS4 build. Prefer it over an
# older installed ws4 package so the UI uses the single-core state engine.
_WS4_SOURCE = Path(__file__).resolve().parents[2] / "ws4-public-demo"
if _WS4_SOURCE.is_dir():
    sys.path.insert(0, str(_WS4_SOURCE))

try:
    from ws4.web.app import create_app
except Exception:  # pragma: no cover - optional UI dependency
    create_app = None


def mount_ws4_instances(app: FastAPI, instances_root: Path) -> list[str]:
    if create_app is None:
        return []
    mounted: list[str] = []
    cache_root = Path(os.environ.get("TSA_WS4_CACHE", instances_root.parent / ".ws4-cache"))
    for instance_dir in sorted(instances_root.glob("tsa-*")):
        ws4 = instance_dir / "ws4"
        dataset = ws4 / "build" / "compiled-reconstructed"
        targets = ws4 / "targets" / "base_case.yaml"
        geometry = ws4 / "geometry" / "blocks.geojson"
        if not (dataset.is_dir() and targets.is_file() and geometry.is_file()):
            continue
        seed_summary = ws4 / "schedules" / "base_case_seed.summary.json"
        if not (ws4 / "runs" / "base_case_seed" / "account_values.csv").is_file():
            continue
        if seed_summary.is_file():
            try:
                if not json.loads(seed_summary.read_text()).get("feasible"):
                    continue
            except (OSError, json.JSONDecodeError):
                continue
        slug = instance_dir.name
        audit = provenance(slug)
        if audit.get("quarantined"):
            continue
        runs = ws4 / "runs"
        runs.mkdir(parents=True, exist_ok=True)
        cache = cache_root / slug
        cache.mkdir(parents=True, exist_ok=True)
        seed = ws4 / "schedules" / "base_case_seed.csv"
        state_config = None
        if seed.is_file():
            state_config = {
                "candidate_index": str(cache / "candidates.npz"),
                "initial_schedule": str(seed),
                "period_width": 10,
                "years": 200,
                "default_iterations": 1_000_000_000,
                "max_seconds": 180,
                "lns_weight": 0.2,
                "lns_destroy": 0.1,
                "lns_max_destroy": 64,
            }
        try:
            app.mount(
                f"/tsa/{slug}/model",
                create_app(
                    dataset=dataset,
                    runs=runs,
                    targets=targets,
                    geometry=geometry,
                    allow_runs=True,
                    allow_agent=False,
                    initial_schedule=seed if seed.is_file() else None,
                    state_config=state_config,
                    tile_cache_dir=cache,
                    crs="EPSG:4326",
                ),
            )
        except Exception:
            continue
        mounted.append(slug)
    return mounted
