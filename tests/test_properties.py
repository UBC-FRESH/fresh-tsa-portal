"""Property tests over the published QA report."""

from __future__ import annotations

import json
import math
from pathlib import Path

from hypothesis import given
from hypothesis import strategies as st

ROOT = Path(__file__).resolve().parents[1]
ROWS = json.loads((ROOT / "data" / "qa_report.json").read_text(encoding="utf-8"))["instances"]
INDEXES = st.integers(min_value=0, max_value=len(ROWS) - 1)


@given(INDEXES)
def test_harvest_ratio_is_a_finite_non_negative_number(index: int) -> None:
    """Harvest over AAC is a ratio, never negative or infinite."""

    ratio = ROWS[index].get("harvest_aac_ratio")
    if ratio is None:
        return
    assert math.isfinite(float(ratio))
    assert float(ratio) >= 0.0


@given(INDEXES)
def test_managed_fraction_is_a_share(index: int) -> None:
    """Managed area is a share of the modelled area."""

    fraction = ROWS[index].get("managed_fraction")
    if fraction is None:
        return
    assert 0.0 <= float(fraction) <= 1.0


@given(INDEXES)
def test_block_counts_are_non_negative(index: int) -> None:
    """Every instance reports a block count that is not negative."""

    blocks = ROWS[index].get("blocks")
    assert blocks is None or int(blocks) >= 0


@given(INDEXES)
def test_every_instance_states_its_ending_inventory_formulation(index: int) -> None:
    """The formulation is reported, not scored."""

    ending = ROWS[index].get("ending_inventory") or {}
    assert ending.get("formulation") in {"stock_ndy", "final_stock_floor", "none"}
