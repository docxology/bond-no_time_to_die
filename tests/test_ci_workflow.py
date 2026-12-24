"""Bind the CI workflow's action pins to immutable commit SHAs.

A mutable major tag (``actions/checkout@v4``) lets a retagged or compromised
release execute in this repository's CI context with no code change here. The
workflow must therefore pin every ``uses:`` entry to a full 40-character commit
SHA, with Dependabot configured to propose updates.
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml

_PKG = Path(__file__).resolve().parents[1]
_WORKFLOW = _PKG / ".github" / "workflows" / "ci.yml"
_DEPENDABOT = _PKG / ".github" / "dependabot.yml"
_SHA_PIN = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+@[0-9a-f]{40}$")


def _steps() -> list[dict[str, object]]:
    workflow = yaml.safe_load(_WORKFLOW.read_text(encoding="utf-8"))
    return list(workflow["jobs"]["gates"]["steps"])


def _uses_entries() -> list[str]:
    entries: list[str] = []
    for step in _steps():
        if "uses" in step:
            entries.append(str(step["uses"]))
    return entries


class TestCIPinsActions:
    def test_every_uses_entry_pins_a_full_commit_sha(self) -> None:
        entries = _uses_entries()
        assert entries, "no uses: entries found; the scan has gone blind"
        unpinned = [entry for entry in entries if not _SHA_PIN.match(entry)]
        assert unpinned == [], f"mutable action pins: {unpinned}"

    def test_pattern_rejects_mutable_tags_and_short_shas(self) -> None:
        # Positive control: the pattern is load-bearing, not vacuous.
        for bad in ("actions/checkout@v4", "actions/checkout@11d5960", "actions/checkout"):
            assert not _SHA_PIN.match(bad)
        assert _SHA_PIN.match("actions/checkout@" + "a" * 40)

    def test_dependabot_tracks_github_actions(self) -> None:
        config = yaml.safe_load(_DEPENDABOT.read_text(encoding="utf-8"))
        ecosystems = [update["package-ecosystem"] for update in config["updates"]]
        assert "github-actions" in ecosystems
