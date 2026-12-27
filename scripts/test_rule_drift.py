#!/usr/bin/env python3
"""Generated rule blocks are compared, never rewritten. python3 scripts/test_rule_drift.py"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from netie_init import stamp
from rule_drift import PUBLIC, check_dir, compare, expected, extract_block


class RuleDriftTests(unittest.TestCase):
    def test_fresh_stamp_matches(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "AGENTS.md").write_text("# Agents\n", encoding="utf-8")
            (repo / "README.md").write_text("# Readme\n", encoding="utf-8")
            stamp(repo, "DMS")
            self.assertEqual(check_dir(repo, "DMS"), [])

    def test_stale_five_files_is_drift(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "AGENTS.md").write_text("# Agents\n", encoding="utf-8")
            (repo / "README.md").write_text("# Readme\n", encoding="utf-8")
            stamp(repo, "DMS")
            path = repo / "CLAUDE.md"
            path.write_text(
                path.read_text(encoding="utf-8").replace(
                    "Six files, no seventh",
                    "File law - five files per repo, no sixth",
                ),
                encoding="utf-8",
            )
            rows = check_dir(repo, "DMS")
            self.assertTrue(any("CLAUDE.md" in r and "drifted" in r for r in rows))

    def test_missing_block_is_reported(self) -> None:
        self.assertEqual(
            compare("Pointer", "CLAUDE.md", "block", "# Pointer\n"),
            "Pointer CLAUDE.md: no generated block",
        )
        self.assertEqual(
            compare("Pointer", "CLAUDE.md", "block", None),
            "Pointer CLAUDE.md: missing",
        )

    def test_extract_round_trips_expected_block(self) -> None:
        block = expected("OpenVault", "block")
        wrapped = "# OpenVault\n\n" + block + "\n"
        self.assertEqual(extract_block(wrapped), block)

    def test_public_map_skips_private_remotes(self) -> None:
        blob = " ".join(PUBLIC.values()).lower()
        self.assertNotIn("netie-kb", blob)
        self.assertNotIn("netie-crew", blob)
        self.assertIn("Netie-AI/dms", PUBLIC.values())
        self.assertIn("Netie-AI/Cortex", PUBLIC.values())
        self.assertIn("Netie-AI/netie-control", PUBLIC.values())

    def test_script_does_not_write_and_exits_zero(self) -> None:
        src = (HERE / "rule_drift.py").read_text(encoding="utf-8")
        self.assertNotIn("write_text", src)
        self.assertIn("return 0", src)
        self.assertIn("report only", src.lower())

    def test_shared_rules_is_not_a_seventh_file(self) -> None:
        root = HERE.parent
        law = (root / "docs/decisions/DR-0007-shared-rules-checked-in-ci.md").read_text(
            encoding="utf-8"
        )
        claude = (root / "CLAUDE.md").read_text(encoding="utf-8")
        ops = (root / "Internal/Workflow/OPERATING_MODEL.md").read_text(encoding="utf-8")
        self.assertIn("not a seventh governed file type", law)
        self.assertIn("not a seventh governed file", claude)
        self.assertIn("Six file types exist per repo. There is no seventh.", ops)
        self.assertIn("rules/SHARED_RULES.md", ops)


if __name__ == "__main__":
    unittest.main()
