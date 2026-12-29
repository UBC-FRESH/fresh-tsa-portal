#!/usr/bin/env python3
"""Run the portal's quality gates and report them as one dashboard.

The gates are the ones the repository already runs: the workflow validator, the
test suite, the build-recipe checker, the machine-path gate, the provenance
audit, the release verification, and the instance and route verification. A gate that fails makes
the dashboard fail.

Usage:
    python scripts/dashboard.py
    python scripts/dashboard.py --json runtime/dashboard.json
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASE = "releases/bc-scale-v1.7"


@dataclass(frozen=True)
class Gate:
    """One quality gate.

    Parameters
    ----------
    name : str
        Short gate name.
    command : tuple of str
        Command to run from the repository root.
    description : str
        What a passing gate proves.
    """

    name: str
    command: tuple[str, ...]
    description: str


@dataclass(frozen=True)
class GateResult:
    """The outcome of one gate.

    Parameters
    ----------
    gate : Gate
        The gate that ran.
    passed : bool
        Whether the command exited zero.
    seconds : float
        Wall-clock seconds.
    tail : str
        Last lines of the command output.
    """

    gate: Gate
    passed: bool
    seconds: float
    tail: str


def gates(python: str) -> tuple[Gate, ...]:
    """Return the dashboard's gates.

    Parameters
    ----------
    python : str
        Interpreter to run the gates with.

    Returns
    -------
    tuple of Gate
        The gates, in the order they run.
    """

    return (
        Gate(
            "validator",
            (python, "scripts/check_workflow.py"),
            "the planning surfaces and text hygiene are consistent",
        ),
        Gate("tests", (python, "-m", "pytest", "-q"), "the test suite passes"),
        Gate(
            "recipes",
            (python, "scripts/check_workflow_recipes.py"),
            "every build recipe declares its stages, artifacts and invariants",
        ),
        Gate(
            "paths",
            (python, "scripts/check_machine_paths.py"),
            "no tracked code carries an absolute machine path",
        ),
        Gate(
            "contracts",
            (python, "scripts/check_model_contracts.py"),
            "every instance matches its documented canonical model contract",
        ),
        Gate(
            "provenance",
            (python, "scripts/audit_instance_provenance.py", "--check"),
            "every instance is validated or screening",
        ),
        Gate(
            "release",
            (python, "scripts/verify_bc_scale_release.py", "--release", RELEASE),
            "the release bundle verifies",
        ),
        Gate(
            "verify",
            (python, "scripts/verify.py"),
            "every instance and portal route responds",
        ),
    )


def run_gate(gate: Gate) -> GateResult:
    """Run one gate and capture its outcome.

    Parameters
    ----------
    gate : Gate
        The gate to run.

    Returns
    -------
    GateResult
        Whether it passed, how long it took, and the tail of its output.
    """

    import time

    started = time.monotonic()
    result = subprocess.run(list(gate.command), cwd=ROOT, capture_output=True, text=True)
    elapsed = time.monotonic() - started
    tail = (result.stdout + result.stderr).strip().splitlines()[-5:]
    return GateResult(gate=gate, passed=result.returncode == 0, seconds=elapsed, tail="\n".join(tail))


def main() -> int:
    """Run every gate and report the dashboard."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path, default=None, help="write the results as JSON")
    args = parser.parse_args()

    results = [run_gate(gate) for gate in gates(sys.executable)]
    width = max(len(result.gate.name) for result in results)
    print(f"{'GATE'.ljust(width)}  STATUS  SECONDS")
    for result in results:
        status = "GREEN" if result.passed else "RED"
        print(f"{result.gate.name.ljust(width)}  {status:6}  {result.seconds:7.2f}")
    failed = [result for result in results if not result.passed]
    for result in failed:
        print(f"\n{result.gate.name}: {result.gate.description}\n{result.tail}")

    payload = {
        "gates": [
            {
                "name": result.gate.name,
                "description": result.gate.description,
                "passed": result.passed,
                "seconds": round(result.seconds, 2),
            }
            for result in results
        ],
        "overall": "GREEN" if not failed else "RED",
    }
    if args.json is not None:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"\nOVERALL: {payload['overall']}.")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
