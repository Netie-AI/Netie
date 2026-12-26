"""The /hire page taught every agent the wrong company. Nothing an agent loads may bring it back."""

from __future__ import annotations

import re
from pathlib import Path

from netie_exposure.catalog import load_facts
from netie_exposure.drafts import KINDS, render_queue

PACK = Path(__file__).resolve().parents[1]
OLD = re.compile(r"netie\.ai/hire|/hire/|MYR ?(500|1500)|buy\.stripe\.com|\+60\d{8,}|oojianhongg@", re.I)


def test_no_draft_carries_the_old_pitch() -> None:
    facts = load_facts()
    assert "offer" in KINDS and "hire" not in KINDS
    for rotate in range(4):
        for draft in render_queue(facts, day="2026-12-26", rotate=rotate):
            assert not OLD.search(draft["text"]), draft["id"]


def test_pattern_catches_the_old_pitch() -> None:
    assert OLD.search("One-page site: MYR 500, https://netie.ai/hire/")


def test_files_agents_load_do_not_point_at_hire() -> None:
    paths = [*PACK.glob("src/**/*.py"), *PACK.glob("src/**/*.json")]
    paths += [PACK / "crew.yaml", PACK / "README.md", PACK / "github-profile/README.md"]
    assert len(paths) > 10  # an empty list would pass without checking anything
    # The estate skills sit beside the pack in Netie-AI/Netie and are absent when the pack stands alone.
    paths += [p for p in PACK.parent.glob(".cursor/skills/*/SKILL.md") if p.parent.name in ("customer-chat", "proposal")]
    hits = [f"{p}: {m.group()}" for p in paths if (m := re.search(r"netie\.ai/hire|MYR ?(500|1500)", p.read_text()))]
    assert not hits, hits
