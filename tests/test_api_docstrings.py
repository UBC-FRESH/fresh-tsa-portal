"""The repository's own scripts document their public surface."""

from __future__ import annotations

import importlib
import inspect

import pytest

MODULES = [
    "rollout_ndy_stock",
    "publish_ndy_stock",
    "check_ndy_rollout",
    "write_ndy_rollout_doc",
    "rebuild_tsr_btc_lane",
    "rebuild_tsr_base_case",
    "sync_compiled_curves",
    "build_constraint_payload_queue",
    "dashboard",
    "check_workflow",
]


@pytest.mark.parametrize("name", MODULES)
def test_module_has_a_docstring(name: str) -> None:
    """A module explains what it is for."""

    module = importlib.import_module(name)
    assert inspect.getdoc(module)


@pytest.mark.parametrize("name", MODULES)
def test_public_callables_have_docstrings(name: str) -> None:
    """Every public function and class documents itself."""

    module = importlib.import_module(name)
    missing = [
        member.__qualname__
        for member_name, member in vars(module).items()
        if not member_name.startswith("_")
        and (inspect.isfunction(member) or inspect.isclass(member))
        and getattr(member, "__module__", None) == name
        and not inspect.getdoc(member)
    ]
    assert not missing, f"{name}: undocumented {missing}"
