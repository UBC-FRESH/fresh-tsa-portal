"""FastAPI application for the BC Open Wood Supply Portal."""

from __future__ import annotations

import itertools
import json
import os
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.requests import Request

from . import scenario_lab
from .provenance import provenance
from .ws4_ui import mount_ws4_instances

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "data" / "catalog" / "tsa_catalog.json"
BOUNDARIES_PATH = ROOT / "data" / "catalog" / "tsa_boundaries.geojson"
# The repo keeps the original archive instances in ./instances for provenance.
# Prefer the live consistent bundle when it is checked out beside the portal so
# the default `scripts/run_portal.sh` serves the current models and model files.
_CONSISTENT_ROOT = ROOT.parent / "tsa-instances-consistent"
_DEFAULT_ROOT = _CONSISTENT_ROOT if _CONSISTENT_ROOT.is_dir() else ROOT / "instances"
INSTANCES_ROOT = Path(os.environ.get("TSA_INSTANCES_ROOT", _DEFAULT_ROOT))
TEMPLATES = Jinja2Templates(directory=str(ROOT / "portal" / "templates"))

app = FastAPI(
    title="BC Open Wood Supply Portal",
    description="Screening WS4 + FHOPS model instances for all 37 BC timber supply areas.",
    version="0.1.0",
)
app.mount("/static", StaticFiles(directory=str(ROOT / "portal" / "static")), name="static")
WS4_UI_SLUGS = set(mount_ws4_instances(app, INSTANCES_ROOT))


def _load_catalog() -> dict[str, Any]:
    if not CATALOG_PATH.exists():
        return {"tsa_count": 0, "aac_total_m3": 0, "area_total_ha": 0, "tsas": []}
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def _load_dashboard() -> dict[str, Any]:
    path = ROOT / "data" / "portal_dashboard.json"
    if not path.exists():
        return {"totals": {}, "tsas": [], "regions": [], "districts": [], "ladder": []}
    return json.loads(path.read_text(encoding="utf-8"))


def _load_instance(slug: str) -> dict[str, Any] | None:
    path = INSTANCES_ROOT / slug / "instance.json"
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def _catalog_rows() -> list[dict[str, Any]]:
    catalog = _load_catalog()
    rows = []
    for row in catalog.get("tsas", []):
        item = dict(row)
        instance = _load_instance(str(row["slug"]))
        item["instance"] = instance
        item["ready"] = instance is not None
        if instance:
            item["blocks"] = instance.get("grid", {}).get("blocks")
            item["scheduled_volume_m3"] = instance.get("ws4", {}).get(
                "scheduled_volume_m3"
            )
            item["model_status"] = instance.get("model_status", "screening")
        else:
            item["blocks"] = None
            item["scheduled_volume_m3"] = None
            item["model_status"] = "pending"
        rows.append(item)
    return rows


@app.get("/", response_class=HTMLResponse)
def index(request: Request) -> HTMLResponse:
    catalog = _load_catalog()
    rows = _catalog_rows()
    ready = [row for row in rows if row["ready"]]
    total_blocks = sum(int(row["blocks"] or 0) for row in ready)
    total_scheduled = sum(float(row["scheduled_volume_m3"] or 0) for row in ready)
    total_fhops = sum(
        int(((row["instance"] or {}).get("fhops") or {}).get("solution_rows", 0))
        for row in ready
    )
    full_count = sum(1 for row in ready if row["model_status"] == "full")
    full_sample_count = sum(1 for row in ready if row["model_status"] == "full_sample")
    thlb_count = sum(
        1
        for row in ready
        if str((row.get("instance") or {}).get("ws4", {}).get("dataset", "")).startswith("ws4/")
    )
    capped_count = sum(
        1
        for row in ready
        if (row.get("instance") or {}).get("ws4", {}).get("target_capped")
    )
    context = {
        "request": request,
        "catalog": catalog,
        "rows": rows,
        "ready_count": len(ready),
        "full_count": full_count,
        "full_sample_count": full_sample_count,
        "thlb_count": thlb_count,
        "capped_count": capped_count,
        "screening_count": len(ready) - full_count - full_sample_count,
        "total_blocks": total_blocks,
        "total_scheduled_m3": total_scheduled,
        "total_fhops_rows": total_fhops,
        "regions": sorted({row["region"] for row in rows}),
    }
    return TEMPLATES.TemplateResponse(request, "index.html", context)


@app.get("/tsa/{slug}", response_class=HTMLResponse)
def tsa_page(request: Request, slug: str) -> HTMLResponse:
    catalog = _load_catalog()
    row = next((item for item in catalog.get("tsas", []) if item["slug"] == slug), None)
    if row is None:
        raise HTTPException(status_code=404, detail="TSA not in catalog")
    instance = _load_instance(slug)
    if instance is None:
        raise HTTPException(status_code=404, detail="TSA instance not built yet")
    ws4_summary = {}
    summary_rel = (instance.get("ws4") or {}).get("summary") or "ws4/summary.json"
    summary_path = INSTANCES_ROOT / slug / summary_rel
    if not summary_path.exists():
        summary_path = INSTANCES_ROOT / slug / "ws4" / "summary.json"
    if summary_path.exists():
        try:
            ws4_summary = json.loads(summary_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            ws4_summary = {}
    harvest = ws4_summary.get("harvested_by_offset", [])
    period_years = 1
    if len(harvest) >= 2:
        offsets = [int(item["offset"]) for item in harvest]
        diffs = [b - a for a, b in itertools.pairwise(offsets) if b > a]
        period_years = min(diffs) if diffs else 1
    harvest_periods = [
        {
            **item,
            "period_years": period_years,
            "annual_m3": round(float(item["volume_m3"]) / period_years, 3),
        }
        for item in harvest
    ]
    audit = provenance(slug)
    context = {
        "request": request,
        "catalog": catalog,
        "row": row,
        "instance": instance,
        "ws4_summary": ws4_summary,
        "harvest": harvest_periods,
        "harvest_period_years": period_years,
        "harvest_annual_total_m3": round(
            float(ws4_summary.get("harvested_total_m3", 0.0))
            / max(1, period_years * len(harvest_periods)),
            3,
        ),
        "tsr": _load_tsr(slug),
        "provenance": audit,
        "ws4_ready": slug in WS4_UI_SLUGS and not bool(audit.get("quarantined")),
    }
    return TEMPLATES.TemplateResponse(request, "instance.html", context)


@app.get("/provenance", response_class=HTMLResponse)
def provenance_page(request: Request) -> HTMLResponse:
    path = ROOT / "docs" / "INSTANCE_PROVENANCE.md"
    text = path.read_text(encoding="utf-8") if path.is_file() else "Provenance ledger not found."
    return HTMLResponse(
        "<!doctype html><html><head><title>Instance provenance</title></head>"
        "<body style='font-family:system-ui;max-width:1100px;margin:2rem auto;'>"
        "<p><a href='/'>&larr; Portal</a></p><pre style='white-space:pre-wrap'>"
        f"{text}</pre></body></html>"
    )


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request) -> HTMLResponse:
    return TEMPLATES.TemplateResponse(
        request, "dashboard.html", {"request": request, "dashboard": _load_dashboard()}
    )


@app.get("/api/dashboard")
def api_dashboard() -> JSONResponse:
    return JSONResponse(_load_dashboard())


@app.get("/scenario-lab", response_class=HTMLResponse)
def scenario_lab_page(request: Request) -> HTMLResponse:
    return TEMPLATES.TemplateResponse(
        request, "scenario_lab.html", {"request": request, "meta": scenario_lab.meta()}
    )


@app.get("/api/scenario-lab/meta")
def api_scenario_lab_meta() -> JSONResponse:
    return JSONResponse(scenario_lab.meta())


@app.post("/api/scenario-lab/solve")
async def api_scenario_lab_solve(request: Request) -> JSONResponse:
    try:
        payload = await request.json()
        params = scenario_lab.format_params(payload or {})
        result = scenario_lab.solve(params)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover - defensive API boundary
        raise HTTPException(status_code=500, detail=f"scenario solve failed: {exc}") from exc
    return JSONResponse(result)


@app.post("/api/scenario-lab/save")
async def api_scenario_lab_save(request: Request) -> JSONResponse:
    try:
        payload = await request.json()
        params = scenario_lab.format_params(payload.get("params") or {})
        result = scenario_lab.solve(params)
        record = scenario_lab.save_scenario(str(payload.get("name") or ""), params, result)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return JSONResponse(record)


@app.get("/api/scenario-lab/saved")
def api_scenario_lab_saved() -> JSONResponse:
    return JSONResponse({"scenarios": scenario_lab.list_saved()})


@app.post("/api/scenario-lab/compare")
async def api_scenario_lab_compare(request: Request) -> JSONResponse:
    try:
        payload = await request.json()
        ids = [str(item) for item in (payload.get("ids") or [])]
        scenarios = scenario_lab.compare_saved(ids)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return JSONResponse({"scenarios": scenarios})


@app.delete("/api/scenario-lab/saved/{scenario_id}")
def api_scenario_lab_delete(scenario_id: str) -> JSONResponse:
    return JSONResponse({"removed": scenario_lab.delete_saved(scenario_id)})


@app.get("/about", response_class=HTMLResponse)
def about(request: Request) -> HTMLResponse:
    catalog = _load_catalog()
    return TEMPLATES.TemplateResponse(
        request, "about.html", {"request": request, "catalog": catalog}
    )


def _load_tsr(slug: str) -> dict[str, Any] | None:
    path = ROOT / "data" / "tsr" / f"{slug}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _load_qa() -> dict[str, Any]:
    path = ROOT / "data" / "qa_report.json"
    if not path.exists():
        return {"summary": {}, "instances": []}
    return json.loads(path.read_text(encoding="utf-8"))


@app.get("/qa", response_class=HTMLResponse)
def qa(request: Request) -> HTMLResponse:
    return TEMPLATES.TemplateResponse(
        request, "qa.html", {"request": request, "report": _load_qa()}
    )


@app.get("/api/qa")
def api_qa() -> JSONResponse:
    return JSONResponse(_load_qa())


@app.get("/api/tsr/{slug}")
def api_tsr(slug: str) -> JSONResponse:
    payload = _load_tsr(slug)
    if payload is None:
        raise HTTPException(status_code=404, detail="TSR metadata not available")
    return JSONResponse(payload)


def _load_calibration() -> dict[str, Any]:
    path = ROOT / "data" / "calibration_report.json"
    if not path.exists():
        return {"summary": {}, "instances": []}
    return json.loads(path.read_text(encoding="utf-8"))


def _load_reconciliation() -> dict[str, Any]:
    path = ROOT / "data" / "reconciliation.json"
    if not path.exists():
        return {"summary": {}, "instances": [], "method_definitions": {}}
    return json.loads(path.read_text(encoding="utf-8"))


@app.get("/reconciliation", response_class=HTMLResponse)
def reconciliation(request: Request) -> HTMLResponse:
    return TEMPLATES.TemplateResponse(
        request,
        "reconciliation.html",
        {"request": request, "report": _load_reconciliation()},
    )


@app.get("/api/reconciliation")
def api_reconciliation() -> JSONResponse:
    return JSONResponse(_load_reconciliation())


def _load_alignment() -> dict[str, Any]:
    path = ROOT / "data" / "alignment.json"
    if not path.exists():
        return {"summary": {}, "instances": []}
    return json.loads(path.read_text(encoding="utf-8"))


@app.get("/alignment", response_class=HTMLResponse)
def alignment(request: Request) -> HTMLResponse:
    return TEMPLATES.TemplateResponse(
        request,
        "alignment.html",
        {"request": request, "report": _load_alignment()},
    )


@app.get("/api/alignment")
def api_alignment() -> JSONResponse:
    return JSONResponse(_load_alignment())


@app.get("/calibration", response_class=HTMLResponse)
def calibration(request: Request) -> HTMLResponse:
    return TEMPLATES.TemplateResponse(
        request,
        "calibration.html",
        {"request": request, "report": _load_calibration()},
    )


@app.get("/api/calibration")
def api_calibration() -> JSONResponse:
    return JSONResponse(_load_calibration())


def _load_release() -> dict[str, Any]:
    path = ROOT / "releases" / "bc-scale-v1.7"
    if not (path / "release_manifest.json").is_file():
        path = ROOT / "releases" / "bc-scale-v1.6"
    if not (path / "release_manifest.json").is_file():
        path = ROOT / "releases" / "bc-scale-v1.1"
    if not (path / "release_manifest.json").is_file():
        path = ROOT / "releases" / "bc-scale-v1"
    manifest_path = path / "release_manifest.json"
    summary_path = path / "provincial_summary.json"
    if not manifest_path.is_file() or not summary_path.is_file():
        return {"available": False, "manifest": None, "summary": None}
    return {
        "available": True,
        "manifest": json.loads(manifest_path.read_text(encoding="utf-8")),
        "summary": json.loads(summary_path.read_text(encoding="utf-8")),
    }


@app.get("/release", response_class=HTMLResponse)
def release(request: Request) -> HTMLResponse:
    return TEMPLATES.TemplateResponse(
        request, "release.html", {"request": request, "release": _load_release()}
    )


@app.get("/api/release")
def api_release() -> JSONResponse:
    return JSONResponse(_load_release())


@app.get("/api/catalog")
def api_catalog() -> JSONResponse:
    return JSONResponse({"catalog": _load_catalog(), "rows": _catalog_rows()})


@app.get("/api/health")
def api_health() -> JSONResponse:
    rows = _catalog_rows()
    ready = [row for row in rows if row["ready"]]
    full_count = sum(1 for row in ready if row["model_status"] == "full")
    full_sample_count = sum(1 for row in ready if row["model_status"] == "full_sample")
    return JSONResponse(
        {
            "status": "ok",
            "tsa_count": len(rows),
            "ready_count": len(ready),
            "full_count": full_count,
            "full_sample_count": full_sample_count,
            "screening_count": len(ready) - full_count - full_sample_count,
        }
    )


@app.get("/api/boundaries")
def api_boundaries() -> FileResponse:
    if not BOUNDARIES_PATH.exists():
        raise HTTPException(status_code=404, detail="Boundary layer not built")
    return FileResponse(BOUNDARIES_PATH, media_type="application/geo+json")


@app.get("/tsa/{slug}/fragments.geojson")
def tsa_fragments(slug: str) -> FileResponse:
    path = INSTANCES_ROOT / slug / "ws4" / "fragments.geojson"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Fragments not built")
    return FileResponse(path, media_type="application/geo+json")


@app.get("/tsa/{slug}/surface.geojson")
def tsa_surface(slug: str) -> FileResponse:
    path = INSTANCES_ROOT / slug / "ws4" / "surface.geojson"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Surface not built")
    return FileResponse(path, media_type="application/geo+json")


@app.get("/tsa/{slug}/files/{path:path}")
def tsa_file(slug: str, path: str) -> FileResponse:
    root = (INSTANCES_ROOT / slug).resolve()
    target = (root / path).resolve()
    if not str(target).startswith(str(root) + str(Path("/"))) and target != root:
        raise HTTPException(status_code=404, detail="Invalid path")
    if not target.is_file():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(target)
