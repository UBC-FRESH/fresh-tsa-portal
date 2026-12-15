#!/usr/bin/env python3
"""Run one workflow through the FreshForge engine and report every node.

Usage:
    python scripts/run_workflow.py workflows/freshforge/tsa-01_model_build.yaml
"""

from __future__ import annotations

import sys
from pathlib import Path

from freshforge import execution, loading, validation


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    recipe = Path(sys.argv[1])
    spec, diagnostics = loading.load_workflow(recipe)
    errors = [d for d in diagnostics if d.severity.value == "error"]
    if errors:
        for diagnostic in errors:
            print(f"load error: {diagnostic}")
        return 1

    registry, _ = validation.default_provider_registry()
    result = execution.run_workflow(spec, diagnostics=diagnostics, registry=registry, workdir=".")
    print(f"workflow: {result.workflow_id} status: {result.status}")
    failed = str(result.status).upper().endswith("FAILED")
    for node in result.nodes:
        print(f"  {node.id}: {node.status}")
        for diagnostic in node.diagnostics or []:
            print(f"      {diagnostic.severity.value}: {str(diagnostic)[:400]}")
            if diagnostic.severity.value == "error":
                failed = True
        if str(node.status).upper().endswith("FAILED"):
            failed = True
    for diagnostic in result.diagnostics or []:
        print(f"  {diagnostic.severity.value}: {str(diagnostic)[:400]}")
        if diagnostic.severity.value == "error":
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
