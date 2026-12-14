"""The TSR base-case parser turns rationale prose into a step profile."""

from __future__ import annotations

import parse_tsr_base_case as parser


def record(sentences: list[str], page: int = 11) -> dict:
    """Return a candidate record with one page of sentences."""

    return {
        "tsa_code": "01",
        "tsa_name": "Test",
        "cycle": "TSR_2016",
        "file_name": "test.pdf",
        "url": "https://example.invalid/test.pdf",
        "candidates": [{"page": page, "sentences": sentences}],
    }


def test_a_two_step_projection_is_assembled() -> None:
    """An initial level with a duration and a later level becomes two steps."""

    source = record(
        [
            "The projection begins in 2015 and maintains a harvest level of 506 000 "
            "cubic metres per year for the first six decades, and then increases to "
            "680 000 cubic metres per year for the remainder of the 100-year forecast "
            "period."
        ]
    )
    found = parser.mentions(source, parser.horizon(source))
    result = parser.assemble(found, parser.horizon(source))
    assert result["assembled"] is True
    assert result["profile"] == [
        {"from_year": 0, "to_year": 60, "annual_m3": 506000},
        {"from_year": 60, "to_year": 100, "annual_m3": 680000},
    ]


def test_a_three_step_projection_uses_the_stated_starts() -> None:
    """A mid-term level and a long-term level that starts later become three steps."""

    sentences = [
        "In the base case an initial harvest flow of 700 000 cubic metres per year "
        "could be maintained for one decade before decreasing in two steps to a "
        "mid-term harvest level of 596 000 cubic metres per year.",
        "After eight decades, the harvest level starts to increase to the long-term "
        "harvest level of 806 000 cubic metres per year.",
    ]
    found = parser.mentions(record(sentences, page=12), 200)
    result = parser.assemble(found, 200)
    assert result["assembled"] is True
    assert result["profile"] == [
        {"from_year": 0, "to_year": 10, "annual_m3": 700000},
        {"from_year": 10, "to_year": 80, "annual_m3": 596000},
        {"from_year": 80, "to_year": 200, "annual_m3": 806000},
    ]


def test_a_level_without_a_duration_is_not_assembled() -> None:
    """A level with no duration and no later step cannot be placed."""

    found = parser.mentions(
        record(
            [
                "In the base case the initial harvest level of 500 000 cubic metres per "
                "year is reported."
            ]
        ),
        200,
    )
    result = parser.assemble(found, 200)
    assert result["assembled"] is False
    assert "duration" in result["reason"]


def test_an_alternative_rate_is_not_taken_for_the_base_case() -> None:
    """A level stated inside an alternatives discussion is ignored."""

    found = parser.mentions(
        record(
            [
                "When the harvest is initiated at the previous determination level of "
                "550 000 cubic metres per year, the initial harvest level after 10 years "
                "decreased to a mid-term harvest level of 480 000 cubic metres per year."
            ],
            page=28,
        ),
        200,
    )
    assert found == []


def test_a_sentence_without_a_volume_yields_nothing() -> None:
    """Prose that names no level produces no mention."""

    assert parser.mentions(record(["The base case reflects current management."]), 200) == []


def test_the_horizon_is_read_from_the_text() -> None:
    """A stated forecast period sets the horizon."""

    assert parser.horizon(record(["... for the remainder of the 100-year forecast period."])) == 100
    assert parser.horizon(record(["no horizon here"])) == parser.DEFAULT_HORIZON


def test_volumes_keep_their_thousands_separators() -> None:
    """A volume written with spaces is read as one number."""

    found = parser.mentions(
        record(["In the base case the initial harvest level of 1 234 567 cubic metres per year."]),
        200,
    )
    assert [item["annual_m3"] for item in found] == [1234567]


def test_a_per_hectare_figure_is_not_a_level() -> None:
    """A volume per hectare is not a harvest level."""

    found = parser.mentions(
        record(
            [
                "In the long term the mean harvest age decreases to 85 years; the average "
                "volume of harvested stands increases to 301 cubic metres per hectare."
            ]
        ),
        200,
    )
    assert all(item["annual"] for item in found)


def test_a_volume_in_millions_is_read() -> None:
    """A volume written in millions keeps its scale."""

    found = parser.mentions(
        record(
            [
                "In the base case, an initial harvest level of 2.5 million cubic metres "
                "per year could be maintained for one decade."
            ]
        ),
        200,
    )
    assert [item["annual_m3"] for item in found] == [2_500_000]


def test_a_level_that_was_set_at_is_read() -> None:
    """The "was set at" phrasing is parsed."""

    found = parser.mentions(
        record(
            [
                "In the base case, the initial harvest level was set at 2 117 000 cubic "
                "metres per year."
            ]
        ),
        200,
    )
    assert [item["annual_m3"] for item in found] == [2_117_000]


def test_through_the_forecast_covers_the_horizon() -> None:
    """A level held through the forecast runs to the horizon."""

    source = record(
        [
            "The base case begins in 2014 and maintains a harvest level of 824 700 cubic "
            "metres per year through the entire forecast."
        ]
    )
    found = parser.mentions(source, 200)
    result = parser.assemble(found, 200)
    assert result["assembled"] is True
    assert result["profile"] == [{"from_year": 0, "to_year": 200, "annual_m3": 824700}]


def test_a_later_step_in_the_same_sentence_is_placed() -> None:
    """A decline stated in the same sentence becomes a step with its own duration."""

    source = record(
        [
            "The base case projected an initial harvest level of 977 000 cubic metres "
            "per year, which was maintained for 50 years before declining by 10 percent "
            "to an annual rate of 903 000 cubic metres, maintained for ten years."
        ]
    )
    found = parser.mentions(source, 200)
    result = parser.assemble(found, 200)
    assert result["assembled"] is True
    assert result["profile"] == [
        {"from_year": 0, "to_year": 50, "annual_m3": 977000},
        {"from_year": 50, "to_year": 200, "annual_m3": 903000},
    ]


def test_a_duration_in_the_next_sentence_is_not_attributed() -> None:
    """Only the sentence that states a level can state its duration."""

    source = record(
        [
            "In the base case, the initial harvest level of 500 000 cubic metres per year "
            "is reported.",
            "The forecast then runs for 30 years.",
        ]
    )
    found = parser.mentions(source, 200)
    assert [item["duration_years"] for item in found] == [None]


def test_a_step_with_a_duration_moves_the_cursor() -> None:
    """A later step with no stated start follows the end of the step before it."""

    sentences = [
        "In the base case an initial harvest level of 700 000 cubic metres per year "
        "could be maintained for one decade before decreasing to a mid-term harvest "
        "level of 596 000 cubic metres per year for five decades.",
        "The harvest level then increases to a long-term harvest level of 806 000 cubic "
        "metres per year.",
    ]
    found = parser.mentions(record(sentences, page=12), 200)
    result = parser.assemble(found, 200)
    assert result["assembled"] is True
    assert result["profile"] == [
        {"from_year": 0, "to_year": 10, "annual_m3": 700000},
        {"from_year": 10, "to_year": 60, "annual_m3": 596000},
        {"from_year": 60, "to_year": 200, "annual_m3": 806000},
    ]
