#!/usr/bin/env python3
"""Parse the TSR base-case harvest projection from the extracted rationales.

The rationales state the base case in prose, for example "maintains a harvest
level of 506 000 cubic metres per year for the first six decades, and then
increases to 680 000 cubic metres per year for the remainder of the 100-year
forecast period". This script turns those sentences into a machine-readable
record per TSA, with the page and the sentence it came from, and compares the
parsed projection with the profile the instance currently carries.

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
    r"(?P<role>" + ROLE_WORDS + r")[\s,]+(?:the\s+)?(?:stable,?\s+)?(?:sustainable\s+)?(?:long-term\s+)?"
    r"(?:harvest\s+)?(?:level|flow|rate)\s+" + CONNECTOR + r"\s*" + VOLUME,
    re.IGNORECASE,
)
ROLE_HARVEST_RE = re.compile(
    r"(?P<role>" + ROLE_WORDS + r")[\s,]+(?:the\s+)?harvest\s+" + CONNECTOR + r"\s*" + VOLUME,
    re.IGNORECASE,
)
LEVEL_RE = re.compile(
    r"(?:a|an|the)\s+(?:stable\s+)?harvest\s+(?:level|flow|rate)\s+" + CONNECTOR + r"\s*" + VOLUME,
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


def _duration_after(text: str, horizon: int) -> int | None:
    """Return the duration that follows a level, in years."""

    through = THROUGH_RE.search(text)
    if through:
        return horizon
    over = OVER_RE.search(text)
    if over:
        return int(over.group(1))
    first = FIRST_DECADE_RE.search(text)
    if first:
        return 10
    for match in DURATION_RE.finditer(text):
        return _years(match.group(1), match.group(2))
    if A_DECADE_RE.search(text):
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
    return None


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

        for _start, match, raw_role in matches:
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
            # Durations and start markers are read from the sentence that states
            # the level, so a following sentence cannot be mistaken for one.
            after = sentence[offset + (match.end() - match.start()) :]
            before = sentence[:offset]
            clause = text[max(0, match.start() - 150) : match.end() + 150].lower()
            if any(
                marker in clause
                for marker in (
                    "alternative",
                    "sensitivity",
                    "previous determination",
                    "maximum even-flow",
                    "when the harvest is initiated",
                )
            ):
                continue
            context = (
                "base-case"
                if any(
                    marker in clause
                    for marker in ("base case", "projection begins", "maintains a harvest")
                )
                else "other"
            )
            found.append(
                {
                    "page": page,
                    "sentence": sentence.strip(),
                    "context": context,
                    "role": role,
                    "annual": "per hectare" not in clause and "per ha" not in clause,
                    "annual_m3": value,
                    "duration_years": _duration_after(after, horizon_years),
                    "starts_after_years": _start_before(before),
                }
            )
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


def assemble(found: list[dict], years: int) -> dict:
    """Assemble a step profile from the parsed mentions.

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
    first = sorted(
        initial,
        key=lambda item: (
            item.get("context") != "base-case",
            item.get("duration_years") is None,
            item.get("page") or 0,
        ),
    )[0]

    later: list[dict] = []
    for role in ("mid-term", "long-term"):
        candidates = [item for item in annual if item["role"] == role]
        preferred = [item for item in candidates if item.get("context") == "base-case"]
        chosen = preferred[0] if preferred else (candidates[0] if candidates else None)
        if chosen is not None:
            later.append(chosen)
    starts = [item["starts_after_years"] for item in later if item.get("starts_after_years")]
    first_end = first.get("duration_years") or (min(starts) if starts else None)
    if not first_end:
        return {
            "profile": [],
            "assembled": False,
            "reason": "the initial level has no stated duration and no later step starts",
        }

    points: list[tuple[int, int]] = [(0, first["annual_m3"])]
    cursor = first_end
    for item in later:
        start = item.get("starts_after_years") or cursor
        if start < cursor:
            start = cursor
        if start >= years:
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
    steps: list[dict] = []
    for index, (start, level) in enumerate(points):
        end = points[index + 1][0] if index + 1 < len(points) else years
        if end <= start:
            continue
        steps.append({"from_year": start, "to_year": end, "annual_m3": level})

    if not steps or steps[-1]["to_year"] != years:
        return {
            "profile": steps,
            "assembled": False,
            "reason": "the parsed levels do not cover the horizon",
        }
    return {"profile": steps, "assembled": True, "reason": ""}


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
