"""The parsed TSR steps become an annual profile on the instance's horizon."""

from __future__ import annotations

import rebuild_from_tsr_profile as rebuild


def test_steps_become_one_row_per_year() -> None:
    """Each year carries the level of the step it falls in."""

    steps = [
        {"from_year": 0, "to_year": 2, "annual_m3": 100.0},
        {"from_year": 2, "to_year": 4, "annual_m3": 200.0},
    ]
    profile = rebuild.profile_from_steps(steps, 4)
    assert list(profile["offset"]) == [0, 1, 2, 3]
    assert list(profile["annual_m3"]) == [100.0, 100.0, 200.0, 200.0]


def test_the_last_step_extends_to_the_horizon() -> None:
    """A parsed profile shorter than the horizon keeps its last level."""

    steps = [{"from_year": 0, "to_year": 2, "annual_m3": 100.0}]
    profile = rebuild.profile_from_steps(steps, 5)
    assert list(profile["annual_m3"]) == [100.0] * 5


def test_an_empty_profile_stays_empty() -> None:
    """No steps give no profile."""

    assert rebuild.profile_from_steps([], 10).empty
