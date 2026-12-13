#!/usr/bin/env python3
"""Capture the portal catalog, dashboard, release and all 37 TSA pages."""
from __future__ import annotations

import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "screenshots"
BASE = os.environ.get("PORTAL_BASE_URL", "http://127.0.0.1:8794")


def main() -> int:
    catalog = json.loads((ROOT / "data" / "catalog" / "tsa_catalog.json").read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    targets = [
        ("index", "/"),
        ("dashboard", "/dashboard"),
        ("release", "/release"),
        ("qa", "/qa"),
        ("calibration", "/calibration"),
        ("about", "/about"),
    ] + [(row["slug"], f"/tsa/{row['slug']}") for row in catalog["tsas"]]
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 1200})
        for name, path in targets:
            page.goto(f"{BASE}{path}", wait_until="domcontentloaded", timeout=60_000)
            page.wait_for_timeout(1400)
            target = OUT / f"{name}.png"
            page.screenshot(path=str(target), full_page=True)
            print(name, target.stat().st_size)
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
