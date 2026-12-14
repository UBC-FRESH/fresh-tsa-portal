"""The harvest-level scenario scales the AAC on the instance's own horizon."""

from __future__ import annotations

from pathlib import Path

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


def test_the_plan_command_carries_the_instance_root() -> None:
    """A run against another bundle plans against that bundle's dataset."""

    command = scenario.plan_command(
        "13", 0, Path("schedule.csv"), Path("plan"), Path("/somewhere/tsa-13-bundle")
    )
    assert "--instances" in command
    index = command.index("--instances")
    assert command[index + 1] == "/somewhere/tsa-13-bundle"
    assert command[command.index("--schedule") + 1] == "schedule.csv"
