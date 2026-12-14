"""The machine-path gate rejects an absolute machine path in tracked code."""

from __future__ import annotations

from pathlib import Path

import yaml

import check_machine_paths as scanner

# built from parts so this file does not itself carry a machine path
MACHINE = "/" + "srv/shared-data/gep/ws4/dataset"


def write(root: Path, relative: str, text: str) -> None:
    """Write a file under ``root`` and return nothing."""

    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def rules(findings: list[dict]) -> set[str]:
    """Return the rules a set of findings carries."""

    return {finding["rule"] for finding in findings}


def test_a_machine_path_is_rejected(tmp_path: Path) -> None:
    """A file that carries a machine path is a finding."""

    write(tmp_path, "scripts/build_thing.py", f'DEFAULT = "{MACHINE}"\n')
    findings = scanner.check_files(tmp_path, ["scripts/build_thing.py"], {})
    assert rules(findings) == {"path.machine_path"}


def test_an_allowlisted_file_is_accepted(tmp_path: Path) -> None:
    """The allowlist is the only way a file may carry one."""

    write(tmp_path, "scripts/build_thing.py", f'DEFAULT = "{MACHINE}"\n')
    findings = scanner.check_files(
        tmp_path, ["scripts/build_thing.py"], {"scripts/build_thing.py": "the reason"}
    )
    assert findings == []


def test_a_stale_allowlist_entry_is_rejected(tmp_path: Path) -> None:
    """An entry whose file no longer carries a path has to come off."""

    write(tmp_path, "scripts/build_thing.py", "DEFAULT = 1\n")
    findings = scanner.check_files(
        tmp_path, ["scripts/build_thing.py"], {"scripts/build_thing.py": "the reason"}
    )
    assert rules(findings) == {"allowlist.stale"}


def test_an_unknown_allowlist_entry_is_rejected(tmp_path: Path) -> None:
    """An entry for a file that is not scanned is a finding."""

    findings = scanner.check_files(tmp_path, [], {"scripts/gone.py": "the reason"})
    assert rules(findings) == {"allowlist.unknown_file"}


def test_an_entry_without_a_reason_is_rejected(tmp_path: Path) -> None:
    """An exception has to say why."""

    allowlist = tmp_path / "allowlist.yaml"
    allowlist.write_text(
        yaml.safe_dump({"allowlist": [{"path": "scripts/build_thing.py"}]}), encoding="utf-8"
    )
    allowed, problems = scanner.load_allowlist(allowlist)
    assert allowed == {}
    assert rules(problems) == {"allowlist.missing_reason"}


def test_a_pattern_that_looks_for_machine_paths_is_not_a_path() -> None:
    """The gate's own patterns, and the validator's, are not findings."""

    text = (
        'PERSONAL = (re.compile(r"/Users/(?![<${])[A-Za-z0-9._-]+/"), "macOS home")\n'
        'HOME = re.compile(r"/home/(?![<${])[A-Za-z0-9._-]+/")\n'
    )
    assert scanner.find_machine_paths(text) == []


def test_a_relative_path_and_a_url_are_not_findings() -> None:
    """A fragment of a relative path, or of a URL, is not a machine path."""

    text = (
        'BUNDLE = f"full-builds/{slug}/data/model_input_bundle_btc"\n'
        'ROOT = "${INSTANCE_ROOT}/data/external"\n'
        'URL = "https://example.com/data/payloads"\n'
    )
    assert scanner.find_machine_paths(text) == []


def test_the_repository_allowlist_is_empty_and_the_tree_is_clean() -> None:
    """The gate passes on this repository, so the list has nothing on it."""

    allowed, problems = scanner.load_allowlist(scanner.DEFAULT_ALLOWLIST)
    assert problems == []
    assert allowed == {}
