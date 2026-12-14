"""The harvest-level scenario scales the AAC on the instance's own horizon."""

from __future__ import annotations

import pandas as pd

import run_harvest_level_scenario as scenario


def test_a_level_scales_the_aac_on_every_offset() -> None:
    """The profile keeps the horizon and sets the level times the AAC."""

    base = pd.DataFrame({"offset": [0, 1, 2], "annual_m3": [506000.0, 506000.0, 506000.0]})
    profile = scenario.level_profile(base, 500000.0, 0.5)
    assert list(profile["offset"]) == [0, 1, 2]
    assert set(profile["annual_m3"]) == {250000.0}


def test_a_level_leaves_the_base_profile_untouched() -> None:
    """Scaling does not modify the profile it was given."""

    base = pd.DataFrame({"offset": [0], "annual_m3": [506000.0]})
    scenario.level_profile(base, 500000.0, 0.75)
    assert base["annual_m3"].iloc[0] == 506000.0


def test_a_zero_level_is_a_zero_profile() -> None:
    """A level of zero harvests nothing."""

    base = pd.DataFrame({"offset": [0, 1], "annual_m3": [506000.0, 506000.0]})
    profile = scenario.level_profile(base, 500000.0, 0.0)
    assert set(profile["annual_m3"]) == {0.0}
