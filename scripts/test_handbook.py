#!/usr/bin/env python3
"""Handbook gate (DR-0003). Run from scripts/: python3 test_handbook.py"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_handbook as hb  # noqa: E402

GOOD = "# Page\n\nOwner: founder\nStatus: draft\n\nBody.\n"


class HandbookGate(unittest.TestCase):
    def test_real_handbook_is_clean(self) -> None:
        self.assertEqual(hb.validate(), [])

    def test_real_handbook_has_the_core_pages(self) -> None:
        names = {p.name for p in (hb.ROOT / hb.COMPANY).glob("*.md")}
        for need in ("README.md", "GLOSSARY.md", "SIMULATIONS.md", "COMPLIANCE-ROADMAP.md", "DEPLOYMENT-GUIDES.md"):
            self.assertIn(need, names)

    def _problems(self, name: str, text: str) -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "README.md").write_text(GOOD, encoding="utf-8")
            (base / name).write_text(text, encoding="utf-8")
            return hb.validate(base)

    def test_gate_can_fail_on_each_rule(self) -> None:
        self.assertEqual(self._problems("OK.md", GOOD), [])
        self.assertTrue(any("Owner" in p for p in self._problems("A.md", "# A\n\nStatus: draft\n")))
        self.assertTrue(any("Status" in p for p in self._problems("B.md", "# B\n\nOwner: x\nStatus: final\n")))
        self.assertTrue(any("title" in p for p in self._problems("C.md", "Owner: x\nStatus: draft\n")))
        self.assertTrue(any("dated" in p for p in self._problems("PLAN-2026-12-10.md", GOOD)))
        self.assertTrue(any("denied claim" in p for p in self._problems("D.md", GOOD + "We are ISO 27001 certified.\n")))
        self.assertTrue(any("denied claim" in p for p in self._problems("E.md", GOOD + "Built by ex-Huawei engineers.\n")))
        self.assertEqual(self._problems("F.md", GOOD + "We are not ISO 27001 certified.\n"), [])
        bad_sim = GOOD + "## Penang factory deal\n"
        self.assertTrue(any("SIMULATION" in p for p in self._problems("SIMULATIONS.md", bad_sim)))
        self.assertEqual(self._problems("SIMULATIONS.md", GOOD + "## SIMULATION 1 - factory\n"), [])

    def test_handbook_denylist_is_a_subset_of_exposure(self) -> None:
        import json

        deny = json.loads((hb.ROOT / "exposure/src/netie_exposure/data/claims_deny.json").read_text(encoding="utf-8"))
        phrases = {p.lower() for p in deny["phrases"]}
        self.assertEqual([p for p in hb.HANDBOOK_DENY if p not in phrases], [])
        # A deployment guide may say this. The marketing list forbids it, the handbook must not.
        self.assertEqual(self._problems("G.md", GOOD + "Install the inference server on the rack.\n"), [])

    def test_missing_front_page_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(any("README.md is required" in p for p in hb.validate(Path(tmp))))

    def test_assemble_covers_every_handbook_page(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            info = hb.assemble(out)
            docs = out / "docs"
            self.assertTrue((docs / "index.md").is_file())
            self.assertTrue((out / "mkdocs.yml").is_file())
            index = (docs / "index.md").read_text(encoding="utf-8")
            for page in (hb.ROOT / hb.COMPANY).glob("*.md"):
                self.assertTrue((docs / hb.COMPANY / page.name).is_file(), page.name)
                self.assertIn(f"{hb.COMPANY}/{page.name}", index)
            self.assertTrue((docs / "NETIE.md").is_file())
            self.assertGreaterEqual(int(info["pages"]), 30)


if __name__ == "__main__":
    unittest.main()
