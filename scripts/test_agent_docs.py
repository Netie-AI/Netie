#!/usr/bin/env python3
"""Agent docs stay a pointer plus the constitution. python3 scripts/test_agent_docs.py"""

from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class AgentDocTests(unittest.TestCase):
    def test_agents_is_a_pointer(self) -> None:
        text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        lines = [ln for ln in text.splitlines() if ln.strip()]
        self.assertLessEqual(len(lines), 12)
        self.assertIn("CLAUDE.md", text)
        self.assertIn("NETIE.md", text)
        self.assertIn("rules/SHARED_RULES.md", text)
        self.assertIn("NETIE.md` wins", text)
        self.assertIn("Do not vendor", text)
        self.assertIn("make ci", text)

    def test_claude_binds_reuse_to_the_constitution(self) -> None:
        text = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
        for needle in (
            "does not amend `NETIE.md`",
            "Classify every external project",
            "Do not copy the tree",
            "no SPDX license",
            "Constructor",
            "not n8n",
            "Control",
            "board view",
            "Deep Agents",
            "does not mean removing copyright",
            "make ci",
            "two epics",
            "rules/SHARED_RULES.md",
            "Shared rules in another repo",
            "python3 scripts/bug_log.py check",
            "short index naming the check",
            "type, lint rule or test",
            "Do not add another written rule for something a check can enforce",
            "not a seventh governed file",
        ):
            self.assertIn(needle, text, needle)

    def test_shared_rules_file_keeps_its_text(self) -> None:
        text = (ROOT / "rules/SHARED_RULES.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("# Netie shared rules\n"))
        self.assertIn("Every repo follows these rules, and CI checks the ones a machine can check.", text)
        self.assertIn("Never weaken a gate, skip a test or loosen an assertion to get green.", text)
        self.assertIn("These repos are public. No secrets, keys, customer data, private hosts", text)
        self.assertNotIn("D:\\", text)

    def test_shared_rule_index_names_real_checks(self) -> None:
        section = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
        section = section.split("## Shared rules in another repo", 1)[1]
        self.assertIn("`python3 scripts/bug_log.py check`", section)
        self.assertIn("`scripts/secrets_scan.py`", section)
        self.assertTrue((ROOT / "scripts" / "bug_log.py").is_file())
        self.assertTrue((ROOT / "scripts" / "secrets_scan.py").is_file())
        self.assertTrue((ROOT / "scripts" / "test_secrets_scan.py").is_file())

    def test_readme_matches_this_repo(self) -> None:
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        for needle in (
            "accountable enough to run a business on",
            "portable contracts",
            "does not vendor",
            "NETIE.md` wins",
            "TAS/ESTATE-GAP.md",
            "uv add git+https://github.com/Netie-AI/Netie.git",
            "Do not `uv add` this package into Cortex",
            "MIT",
            "make ci",
        ):
            self.assertIn(needle, text, needle)
        self.assertNotIn("sub-millisecond", text.lower())
        self.assertNotIn("clone and rebrand", text.lower())

    def test_docs_do_not_authorize_a_clone_program(self) -> None:
        blob = "\n".join(
            (ROOT / name).read_text(encoding="utf-8")
            for name in ("AGENTS.md", "CLAUDE.md", "README.md")
        ).lower()
        for banned in (
            "sub-millisecond",
            "clone and rebrand",
            "ready to sell",
            "slap a netie logo",
            "fork n8n",
            "vendor omnroute",
        ):
            self.assertNotIn(banned, blob, banned)


if __name__ == "__main__":
    unittest.main()
