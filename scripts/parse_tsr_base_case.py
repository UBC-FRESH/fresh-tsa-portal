#!/usr/bin/env python3
"""Parse the TSR base-case harvest projection from the extracted rationales.

The rationales state the base case in prose, for example "maintains a harvest
level of 506 000 cubic metres per year for the first six decades, and then
increases to 680 000 cubic metres per year for the remainder of the 100-year
forecast period". This script turns those sentences into a machine-readable
record per TSA, with the page and the sentence it came from, and compares the
parsed projection with the profile the instance currently carries.

A level counts only when it is an annual harvest level: a growing-stock figure
or a volume per hectare is not one. The text between two levels is split at the
phrase that introduces the next level, so a duration or a start marker belongs
to the level it describes. A projection is a passage: the sentence that states
the initial level and the sentences that follow it on the same page.

A TSA whose initial harvest level cannot be parsed is reported, not guessed.

Usage:
    python scripts/parse_tsr_base_case.py
    python scripts/parse_tsr_base_case.py --check
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANDIDATES = ROOT / "data" / "tsr" / "base_case_candidates"
OUT = ROOT / "data" / "tsr" / "base_case"
DEFAULT_INSTANCES = ROOT.parent / "tsa-instances-consistent"
DEFAULT_HORIZON = 200

VOLUME = (
    r"(?P<volume>\d[\d\s\u00a0,]*(?:\.\d+)?(?:\s*(?:million|billion))?|\d(?:\.\d+)?(?:\s*(?:million|billion))?)"
    r"\s*cubic[\s-]metres?(?P<annual>\s+per\s+year)?"
)
CONNECTOR = r"(?:of|is|was|at|was\s+set\s+at|set\s+at|equalled|equals)"
ROLE_WORDS = r"initial|first|mid-term|mid term|long-term|long term|short-term|even-flow|stable"
ROLE_LEVEL_RE = re.compile(
    r"(?P<role>" + ROLE_WORDS + r")[\s,]+(?:the\s+)?(?:stable,?\s+)?(?:sustainable\s+)?(?:annual\s+)?"
    r"(?:long-term\s+)?(?:harvest\s+)?(?:level|flow|rate)\s+" + CONNECTOR + r"\s*" + VOLUME,
    re.IGNORECASE,
)
ROLE_HARVEST_RE = re.compile(
    r"(?P<role>" + ROLE_WORDS + r")[\s,]+(?:the\s+)?harvest\s+" + CONNECTOR + r"\s*" + VOLUME,
    re.IGNORECASE,
)
LEVEL_RE = re.compile(
    r"(?:a|an|the)\s+(?:stable\s+)?(?:annual\s+)?harvest\s+(?:level|flow|rate)\s+"
    + CONNECTOR
    + r"\s*"
    + VOLUME,
    re.IGNORECASE,
)
STEP_RE = re.compile(
    r"(?:increas(?:es?|ing)|decreas(?:es?|ing)|declin(?:es?|ing)|ris(?:es?|ing)|fall(?:s|ing)?)"
    r"(?:\s+by\s+[\d.]+\s*(?:percent|%)?)?"
    r"\s+to\s+(?:the\s+|an\s+|a\s+)?(?:stable,?\s+)?(?:annual\s+)?"
    r"(?:(?P<role>mid-term|mid term|long-term|long term)\s+)?"
    r"(?:harvest\s+)?(?:level|flow|rate)?\s*(?:of\s+)?"
    + VOLUME,
    re.IGNORECASE,
)
NUMBER = r"(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|\d+)"
DURATION_RE = re.compile(r"\b(?:for\s+)?(?:the\s+first\s+)?" + NUMBER + r"\s+(decades?|years?)\b", re.IGNORECASE)
FIRST_DECADE_RE = re.compile(r"\b(?:for\s+)?(?:the\s+)?first\s+decade\b", re.IGNORECASE)
A_DECADE_RE = re.compile(r"\b(?:for\s+)?a\s+decade\b", re.IGNORECASE)
THROUGH_RE = re.compile(
    r"\b(?:through|throughout)\s+the\s+(?:entire\s+)?forecast(?:\s+period)?\b", re.IGNORECASE
)
OVER_RE = re.compile(
    r"\bover\s+the\s+(\d{2,3})[- ]year\s+(?:forecast(?:\s+period)?|projection(?:\s+period)?|time\s+horizon)\b",
    re.IGNORECASE,
)
AFTER_RE = re.compile(
    r"\bafter\s+(?:an\s+additional\s+|the\s+first\s+)?" + NUMBER + r"\s+(decades?|years?)\b",
    re.IGNORECASE,
)
IN_DECADE_RE = re.compile(r"\bin\s+decade\s+(\d+)\b", re.IGNORECASE)
INTO_RE = re.compile(r"\b" + NUMBER + r"\s+(decades?|years?)\s+into\s+the\s+forecast\b", re.IGNORECASE)
ORDINALS = {
    "first": 1,
    "second": 2,
    "third": 3,
    "fourth": 4,
    "fifth": 5,
    "sixth": 6,
    "seventh": 7,
    "eighth": 8,
    "ninth": 9,
    "tenth": 10,
}
ORDINAL_DECADE_RE = re.compile(
    r"\bbeginning\s+in\s+the\s+(first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth)\s+decade\b",
    re.IGNORECASE,
)
HORIZON_RE = re.compile(r"\b(\d{2,3})[- ]year\s+(?:forecast|projection|period)", re.IGNORECASE)
ENTIRE_YEAR_RE = re.compile(
    r"\b(?:through|throughout|for|over)\s+the\s+(?:entire|whole)\s+(\d{2,3})[- ]year\s+"
    r"(?:forecast|projection)",
    re.IGNORECASE,
)
YEARS_RANGE_RE = re.compile(r"\bin\s+years?\s+(\d+)\s*(?:-|–|to)\s*(\d+)\b", re.IGNORECASE)
FROM_YEARS_ON_RE = re.compile(r"\bfrom\s+(\d+)\s+years?\s+on\b", re.IGNORECASE)
AT_YEAR_RE = re.compile(r"\b(?:at|in)\s+year\s+(\d+)\b", re.IGNORECASE)
# A level is annual when the volume is followed by "per year" or introduced as an
# annual rate or level.
ANNUAL_AFTER_RE = re.compile(r"^\s*(?:per\s+year|per\s+annum|annually|a\s+year)\b", re.IGNORECASE)
ANNUAL_BEFORE_RE = re.compile(r"\bannual\b[^.]{0,40}$", re.IGNORECASE)
ANNUAL_IN_RE = re.compile(r"\bannual\b", re.IGNORECASE)
# "an initial harvest level of 436 884 cubic metres" is an annual level even
# when the sentence does not repeat "per year".
HARVEST_LEVEL_RE = re.compile(r"harvest\s+(?:level|flow|rate)", re.IGNORECASE)
# The text between two levels is split at the first phrase that introduces a
# level: a step verb or a start marker. What precedes it describes the level
# before; what follows it introduces the level after.
STEP_VERB_RE = re.compile(
    r"\b(?:increas\w*|decreas\w*|declin\w*|ris(?:es?|ing)|fall\w*|mov\w*|chang\w*|step\w*|"
    r"shift\w*|reduc\w*)\b",
    re.IGNORECASE,
)
INTRODUCING_RE = re.compile(
    "|".join(
        pattern.pattern
        for pattern in (STEP_VERB_RE, AFTER_RE, AT_YEAR_RE, INTO_RE, IN_DECADE_RE, ORDINAL_DECADE_RE)
    ),
    re.IGNORECASE,
)
# The rationale sometimes says which projection it will call the base case.
DEFINITIVE_RE = re.compile(
    r"referred\s+to\s+as\s+the\s+[\u2018\u2019'\"]?base\s+case"
    r"|for\s+the\s+remainder\s+of\s+this\s+document",
    re.IGNORECASE,
)
START_PATTERNS = (
    YEARS_RANGE_RE,
    FROM_YEARS_ON_RE,
    AT_YEAR_RE,
    AFTER_RE,
    INTO_RE,
    ORDINAL_DECADE_RE,
    IN_DECADE_RE,
)
BASE_CASE_MARKERS = ("base case", "projection begins", "maintains a harvest")
EXCLUSION_MARKERS = (
    "alternative",
    "sensitivity",
    "previous determination",
    "maximum even-flow",
    "when the harvest is initiated",
    "contribut",
)
# A sentence that compares a level with the base case does not state the base
# case, wherever in the sentence the comparison sits.
COMPARISON_MARKERS = ("than in the base case", "than the base case")
WORD_NUMBERS = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
}
MULTIPLIERS = {"million": 1_000_000, "billion": 1_000_000_000}


def normalise(text: str) -> str:
    """Return the text with its whitespace collapsed.

    Parameters
    ----------
    text : str
        Extracted text, which may carry line breaks from the PDF.

    Returns
    -------
    str
        The text on one line.
    """

    return re.sub(r"\s+", " ", text.replace("\u00a0", " ")).strip()


def _years(word: str, unit: str) -> int:
    """Return a duration in years."""

    count = WORD_NUMBERS.get(word.lower(), int(word) if word.isdigit() else 0)
    return count * 10 if unit.lower().startswith("decade") else count


def _volume(text: str) -> int | None:
    """Return a volume written with separators and an optional multiplier."""

    digits = re.sub(r"[^\d.]", "", text)
    if not digits:
        return None
    value = float(digits)
    for word, factor in MULTIPLIERS.items():
        if word in text.lower():
            value *= factor
    return int(round(value))


def pages(record: dict) -> list[tuple[int | None, str]]:
    """Return the record's text page by page.

    Parameters
    ----------
    record : dict
        One ``data/tsr/base_case_candidates`` record.

    Returns
    -------
    list of tuple
        ``(page number, page text)`` for each candidate page.
    """

    return [
        (candidate.get("page"), normalise(" ".join(candidate.get("sentences", []))))
        for candidate in record.get("candidates", [])
    ]


def _without_starts(text: str) -> str:
    """Return the text with every phrase that states a start removed.

    Parameters
    ----------
    text : str
        The text that follows a level in its sentence.

    Returns
    -------
    str
        The text without its start phrases, so a duration cannot be read from
        one.
    """

    for pattern in START_PATTERNS:
        text = pattern.sub(" ", text)
    return text


def _duration_after(text: str, horizon: int, range_years: int | None = None) -> int | None:
    """Return the duration that follows a level, in years.

    Parameters
    ----------
    text : str
        The text that follows the level in the sentence that states it.
    horizon : int
        The forecast horizon, used for "through the entire forecast".
    range_years : int or None
        The length of a year range the sentence names for the level, such as
        "in years 20-30".

    Returns
    -------
    int or None
        The duration in years, or ``None`` when the sentence states none.
    """

    through = THROUGH_RE.search(text)
    if through:
        return horizon
    entire = ENTIRE_YEAR_RE.search(text)
    if entire:
        return int(entire.group(1))
    over = OVER_RE.search(text)
    if over:
        return int(over.group(1))
    first = FIRST_DECADE_RE.search(text)
    if first:
        return 10
    if range_years:
        return range_years
    stripped = _without_starts(text)
    for match in DURATION_RE.finditer(stripped):
        return _years(match.group(1), match.group(2))
    if A_DECADE_RE.search(stripped):
        return 10
    return None


def _start_before(text: str) -> int | None:
    """Return the point at which a later level starts, in years."""

    for match in AFTER_RE.finditer(text):
        return _years(match.group(1), match.group(2))
    into = INTO_RE.search(text)
    if into:
        return _years(into.group(1), into.group(2))
    ordinal = ORDINAL_DECADE_RE.search(text)
    if ordinal:
        return (ORDINALS[ordinal.group(1).lower()] - 1) * 10
    decade = IN_DECADE_RE.search(text)
    if decade:
        return max(int(decade.group(1)) - 1, 0) * 10
    named = AT_YEAR_RE.search(text)
    if named:
        return max(int(named.group(1)) - 1, 0)
    return None


def _split_between(text: str) -> tuple[str, str]:
    """Return the text before and from the phrase that introduces a level.

    Parameters
    ----------
    text : str
        The text between two levels in the same sentence.

    Returns
    -------
    tuple
        ``(head, tail)``. The head describes the level before; the tail
        introduces the level after and is empty when the text introduces none.
    """

    marker = INTRODUCING_RE.search(text)
    if marker is None:
        return text, ""
    return text[: marker.start()], text[marker.start() :]


def _start_after(text: str) -> tuple[int | None, int | None]:
    """Return the start a level states after it, and the length of its range.

    Parameters
    ----------
    text : str
        The text that follows the level in the sentence that states it.

    Returns
    -------
    tuple
        ``(start, range_years)``. A named year counts from one, so "at year 21"
        is offset 20; a count of years counts from zero, so "from 30 years on"
        is offset 30.
    """

    years = YEARS_RANGE_RE.search(text)
    if years:
        first, last = int(years.group(1)), int(years.group(2))
        return first, max(last - first, 0)
    on = FROM_YEARS_ON_RE.search(text)
    if on:
        return int(on.group(1)), None
    named = AT_YEAR_RE.search(text)
    if named:
        return max(int(named.group(1)) - 1, 0), None
    return _start_before(text), None


def mentions(record: dict, horizon_years: int) -> list[dict]:
    """Return every base-case harvest level the rationale states.

    Parameters
    ----------
    record : dict
        One ``data/tsr/base_case_candidates`` record.
    horizon_years : int
        The forecast horizon, used for "through the entire forecast".

    Returns
    -------
    list of dict
        One entry per level, with its role, volume, page, sentence, the
        duration that follows it and the point at which it starts.
    """

    found: list[dict] = []
    for page, text in pages(record):
        if "base case" not in text.lower() and "projection begins" not in text.lower():
            continue
        matches: list[tuple[int, re.Match[str], str]] = []
        for match in ROLE_LEVEL_RE.finditer(text):
            matches.append((match.start(), match, (match.group("role") or "").lower()))
        for match in ROLE_HARVEST_RE.finditer(text):
            matches.append((match.start(), match, (match.group("role") or "").lower()))
        for match in STEP_RE.finditer(text):
            role = (match.groupdict().get("role") or "long-term").lower()
            matches.append((match.start(), match, role))
        for match in LEVEL_RE.finditer(text):
            matches.append((match.start(), match, "initial"))
        matches.sort(key=lambda entry: entry[0])

        page_items: list[dict] = []
        previous_context = "other"
        for index, (_start, match, raw_role) in enumerate(matches):
            role = raw_role.replace(" ", "-")
            if role in {"first", "stable"}:
                role = "initial" if role == "first" else "long-term"
            value = _volume(match.group("volume"))
            if value is None:
                continue
            sentence_start = text.rfind(". ", 0, match.start()) + 2
            sentence_end = text.find(". ", match.end())
            sentence = text[sentence_start : sentence_end + 1 if sentence_end != -1 else len(text)]
            offset = match.start() - sentence_start
            # A duration or a start marker is read from the text between this
            # level and its neighbours in the same sentence, split at the phrase
            # that introduces the next level, so neither a following sentence
            # nor a following level can be mistaken for one.
            match_end = offset + (match.end() - match.start())
            lower = 0
            if index > 0 and matches[index - 1][0] >= sentence_start:
                lower = min(matches[index - 1][1].end() - sentence_start, offset)
            upper = len(sentence)
            if index + 1 < len(matches) and matches[index + 1][0] < sentence_start + len(sentence):
                upper = max(matches[index + 1][0] - sentence_start, match_end)
            # The head of the text before this level belongs to the level before
            # it, which reads the same text as its own "after".
            after, _tail = _split_between(sentence[match_end:upper])
            _head, before = _split_between(sentence[max(lower, 0) : offset])
            clause = text[max(0, match.start() - 150) : match.end() + 150].lower()
            if any(marker in clause for marker in EXCLUSION_MARKERS):
                continue
            if any(marker in sentence.lower() for marker in COMPARISON_MARKERS):
                continue
            # A level stated without a qualifier continues the projection the page
            # was describing when the level before it was stated.
            context = (
                "base-case"
                if any(marker in clause for marker in BASE_CASE_MARKERS)
                else previous_context
            )
            previous_context = context
            after_start, range_years = _start_after(after) if role != "initial" else (None, None)
            page_items.append(
                {
                    "page": page,
                    "sentence": sentence.strip(),
                    "context": context,
                    "role": role,
                    # A harvest level is an annual volume: a figure without "per
                    # year", or per hectare, is not one.
                    "annual": (
                        (
                            match.group("annual") is not None
                            or ANNUAL_AFTER_RE.match(after) is not None
                            or ANNUAL_BEFORE_RE.search(before) is not None
                            or ANNUAL_IN_RE.search(match.group(0)) is not None
                            or HARVEST_LEVEL_RE.search(match.group(0)) is not None
                        )
                        and "per hectare" not in clause
                        and "per ha" not in clause
                    ),
                    "annual_m3": value,
                    "duration_years": _duration_after(after, horizon_years, range_years),
                    "starts_after_years": _start_before(before) or after_start,
                    "definitive": DEFINITIVE_RE.search(clause) is not None,
                    "projection_initial_m3": None,
                }
            )

        # A sentence that states an initial level defines a projection, and the
        # later levels in the same sentence belong to it.
        initials: dict[str, int] = {}
        for item in page_items:
            if item["role"] == "initial" and item["annual"]:
                initials.setdefault(item["sentence"], item["annual_m3"])
        for item in page_items:
            item["projection_initial_m3"] = initials.get(item["sentence"])
        found.extend(page_items)
    return found


def horizon(record: dict) -> int:
    """Return the forecast horizon the rationale states.

    Parameters
    ----------
    record : dict
        One ``data/tsr/base_case_candidates`` record.

    Returns
    -------
    int
        The stated horizon in years, or the default when none is stated.
    """

    horizons = [
        int(match.group(1))
        for _page, text in pages(record)
        for match in HORIZON_RE.finditer(text)
        if int(match.group(1)) >= 50
    ]
    return max(horizons) if horizons else DEFAULT_HORIZON


def _initial_key(item: dict) -> tuple:
    """Return the sort key that picks the projection's initial level."""

    return (
        item.get("context") != "base-case",
        not item.get("definitive", False),
        item.get("duration_years") is None,
        item.get("page") or 0,
    )


def assemble(found: list[dict], years: int) -> dict:
    """Assemble a step profile from the parsed mentions.

    One mid-term and one long-term level are chosen, preferring the passage of
    the initial level, and the other levels stated in a sentence already in use
    are added. Two mentions of the same level are merged, and the timing one
    leaves out is read from the other.

    Parameters
    ----------
    found : list of dict
        The mentions returned by :func:`mentions`.
    years : int
        The forecast horizon in years.

    Returns
    -------
    dict
        ``profile`` (a list of steps), ``assembled`` and, when the profile could
        not be assembled, ``reason``.
    """

    annual = [item for item in found if item.get("annual", True)]
    initial = [item for item in annual if item["role"] == "initial"]
    if not initial:
        return {"profile": [], "assembled": False, "reason": "no initial harvest level found"}
    initial_indices = [index for index, item in enumerate(annual) if item["role"] == "initial"]
    first_index = sorted(initial_indices, key=lambda index: _initial_key(annual[index]))[0]
    first = dict(annual[first_index])
    # Two mentions of one level in a passage can state different parts of its
    # timing; the parts one leaves out are read from the other.
    passage_items = [item for item in annual[first_index:] if item.get("page") == first.get("page")]
    for other in passage_items:
        if other["annual_m3"] != first["annual_m3"]:
            continue
        if first.get("duration_years") is None and other.get("duration_years") is not None:
            first["duration_years"] = other["duration_years"]

    # A projection is a passage: the sentence that states the initial level and
    # the sentences that follow it on the same page. A level stated elsewhere is
    # used only when the passage states none for that role.
    passage = {id(item) for item in passage_items}
    later: list[dict] = []
    for role in ("mid-term", "long-term"):
        candidates = [item for item in annual if item["role"] == role]
        # The passage of the initial level is better evidence than the document.
        preferred = [
            item
            for item in candidates
            if id(item) in passage and item.get("context") == "base-case"
        ]
        if not preferred:
            preferred = [item for item in candidates if item.get("context") == "base-case"]
        chosen = preferred[0] if preferred else (candidates[0] if candidates else None)
        if chosen is not None:
            later.append(chosen)

    # A projection often states several levels in one sentence; the other levels
    # of a sentence that is already in use belong to the same projection.
    sentences = {(first.get("page"), first.get("sentence"))}
    sentences |= {(item.get("page"), item.get("sentence")) for item in later}
    levels = {item["annual_m3"] for item in later}
    for item in annual:
        if item["role"] not in {"mid-term", "long-term"}:
            continue
        if (item.get("page"), item.get("sentence")) not in sentences:
            continue
        if item["annual_m3"] in levels:
            continue
        if item.get("projection_initial_m3") not in (None, first["annual_m3"]):
            continue
        later.append(item)
        levels.add(item["annual_m3"])

    merged: dict[int, dict] = {}
    for item in later:
        merged.setdefault(item["annual_m3"], dict(item))
    # A level is often stated twice, once with its timing and once without; the
    # timing is read from the mention that states it, the passage first.
    fill_order = passage_items + [item for item in annual if id(item) not in passage]
    for level, entry in merged.items():
        for other in fill_order:
            if other["annual_m3"] != level:
                continue
            if entry.get("starts_after_years") is None and other.get("starts_after_years") is not None:
                entry["starts_after_years"] = other["starts_after_years"]
            if entry.get("duration_years") is None and other.get("duration_years") is not None:
                entry["duration_years"] = other["duration_years"]
    steps = list(merged.values())

    starts = [item["starts_after_years"] for item in steps if item.get("starts_after_years")]
    first_end = first.get("duration_years") or (min(starts) if starts else None)
    if not first_end:
        return {
            "profile": [],
            "assembled": False,
            "reason": "the initial level has no stated duration and no later step starts",
        }

    points: list[tuple[int, int]] = [(0, first["annual_m3"])]
    cursor = first_end
    for item in steps:
        start = item.get("starts_after_years")
        if start is None or start < cursor:
            start = cursor
        if start >= years:
            continue
        if points[-1][1] == item["annual_m3"]:
            # A restatement of the level already in place.
            continue
        points.append((start, item["annual_m3"]))
        # A step that states its own duration moves the cursor to its end, so a
        # later step with no stated start follows it.
        duration = item.get("duration_years")
        cursor = start + duration if duration else start

    points.sort(key=lambda point: point[0])
    collapsed: list[tuple[int, int]] = []
    for start, level in points:
        if collapsed and collapsed[-1][0] == start:
            collapsed[-1] = (start, level)
        else:
            collapsed.append((start, level))
    points = collapsed
    steps_out: list[dict] = []
    for index, (start, level) in enumerate(points):
        end = points[index + 1][0] if index + 1 < len(points) else years
        if end <= start:
            continue
        steps_out.append({"from_year": start, "to_year": end, "annual_m3": level})

    if not steps_out or steps_out[-1]["to_year"] != years:
        return {
            "profile": steps_out,
            "assembled": False,
            "reason": "the parsed levels do not cover the horizon",
        }
    return {"profile": steps_out, "assembled": True, "reason": ""}


def instance_profile(instances: Path, slug: str) -> list[dict]:
    """Return the profile the instance currently carries.

    Parameters
    ----------
    instances : Path
        Root of the consistent instance bundle.
    slug : str
        Instance slug, for example ``tsa-01``.

    Returns
    -------
    list of dict
        One entry per year, or an empty list when the instance has no profile.
    """

    import csv

    path = instances / slug / "ws4" / "targets" / "base_case_profile.csv"
    if not path.is_file():
        return []
    with path.open(newline="", encoding="utf-8") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def compare(profile: list[dict], current: list[dict]) -> dict:
    """Compare a parsed profile with the profile the instance carries.

    Parameters
    ----------
    profile : list of dict
        The parsed steps.
    current : list of dict
        The instance's annual profile.

    Returns
    -------
    dict
        The first-year levels, their difference, and whether the instance
        carries the parsed steps.
    """

    if not profile or not current:
        return {"compared": False}
    parsed_first = float(profile[0]["annual_m3"])
    instance_first = float(current[0]["annual_m3"])
    difference = 0.0 if parsed_first == 0 else (instance_first - parsed_first) / parsed_first
    instance_levels = {round(float(row["annual_m3"])) for row in current}
    parsed_levels = {round(float(step["annual_m3"])) for step in profile}
    return {
        "compared": True,
        "parsed_first_year_m3": parsed_first,
        "instance_first_year_m3": instance_first,
        "first_year_difference": round(difference, 4),
        "instance_carries_every_parsed_level": parsed_levels <= instance_levels,
    }


def main() -> int:
    """Parse every rationale, write the records and the summary."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail when a TSA has no parsed profile")
    parser.add_argument("--instances", type=Path, default=None)
    args = parser.parse_args()

    instances = args.instances or Path(os.environ.get("TSA_INSTANCES_ROOT", DEFAULT_INSTANCES))
    OUT.mkdir(parents=True, exist_ok=True)

    rows: list[dict] = []
    for path in sorted(CANDIDATES.glob("*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        code = str(record.get("tsa_code") or path.stem.split("-")[-1])
        slug = f"tsa-{code}"
        years = horizon(record)
        found = mentions(record, years)
        result = assemble(found, years)
        current = instance_profile(instances, slug)
        parsed = {
            "tsa_code": code,
            "tsa_name": record.get("tsa_name"),
            "cycle": record.get("cycle"),
            "source_file": record.get("file_name"),
            "source_url": record.get("url"),
            "horizon_years": years,
            "statements": found,
            "profile": result["profile"],
            "assembled": result["assembled"],
            "reason": result["reason"],
            "comparison": compare(result["profile"], current),
        }
        (OUT / f"{slug}.json").write_text(json.dumps(parsed, indent=2) + "\n", encoding="utf-8")
        rows.append(parsed)

    assembled = [row for row in rows if row["assembled"]]
    with_initial = [row for row in rows if any(s["role"] == "initial" for s in row["statements"])]
    lines = [
        "# TSR base-case projections",
        "",
        "Generated by `python scripts/parse_tsr_base_case.py` from",
        "`data/tsr/base_case_candidates/`.",
        "",
        f"- Rationales read: **{len(rows)}**",
        f"- With a parsed initial harvest level: **{len(with_initial)}**",
        f"- With an assembled step profile: **{len(assembled)}**",
        "",
        "| TSA | Initial m3/yr | Instance first year m3/yr | Difference | Assembled | Reason |",
        "|---|---:|---:|---:|---|---|",
    ]
    for row in rows:
        comparison = row["comparison"]
        initial = next(
            (s["annual_m3"] for s in row["statements"] if s["role"] == "initial"),
            None,
        )
        lines.append(
            f"| {row['tsa_code']} {row['tsa_name']} | "
            f"{initial if initial is not None else '-'} | "
            f"{comparison.get('instance_first_year_m3', '-')} | "
            f"{comparison.get('first_year_difference', '-')} | "
            f"{'yes' if row['assembled'] else 'no'} | {row['reason'] or ''} |"
        )
    (OUT / "SUMMARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"rationales read: {len(rows)}")
    print(f"with a parsed initial level: {len(with_initial)}")
    print(f"with an assembled profile: {len(assembled)}")
    for row in rows:
        if not row["assembled"]:
            print(f"  {row['tsa_code']}: {row['reason']}")
    print(f"wrote {OUT}")

    if args.check and len(with_initial) != len(rows):
        print("check failed: every TSA must have a parsed initial harvest level")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
