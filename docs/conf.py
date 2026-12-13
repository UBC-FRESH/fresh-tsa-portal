"""Sphinx configuration for the BC open wood supply portal."""

from __future__ import annotations

import sys
from pathlib import Path

project = "BC open wood supply portal"
author = "UBC-FRESH"
copyright = "2026, UBC-FRESH"

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

extensions: list[str] = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "myst_parser",
]

# The portal's written record is markdown. Only the pages listed in ``index.rst``
# are built; every other markdown file is excluded so the build stays
# warning-free while the files stay in the repository.
CURATED: frozenset[str] = frozenset(
    {
        "TSA_BUILD_RUNBOOK.md",
        "QA.md",
        "NDY_STOCK_ROLLOUT.md",
        "CONSTRAINT_PAYLOADS.md",
    }
)

exclude_patterns: list[str] = ["_build", "Thumbs.db", ".DS_Store", "screenshots/*"]
for path in sorted((ROOT / "docs").rglob("*.md")):
    relative = path.relative_to(ROOT / "docs").as_posix()
    if relative not in CURATED:
        exclude_patterns.append(relative)

autodoc_member_order = "bysource"
napoleon_numpy_docstring = True
napoleon_google_docstring = False
napoleon_use_param = True
napoleon_use_rtype = False

html_theme = "sphinx_rtd_theme"
html_title = "BC open wood supply portal"
