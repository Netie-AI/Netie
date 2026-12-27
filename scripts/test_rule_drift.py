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
from rule_drift import (
    PUBLIC,
    check_dir,
    check_public,
    compare,
    default_branch,
    expected,
    extract_block,
    raw_url,
)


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

    def test_raw_url_uses_the_repo_default_branch(self) -> None:
        self.assertEqual(
            raw_url("Netie-AI/constructor", "landing-9-first-path", "CLAUDE.md"),
            "https://raw.githubusercontent.com/Netie-AI/constructor/landing-9-first-path/CLAUDE.md",
        )
        src = (HERE / "rule_drift.py").read_text(encoding="utf-8")
        self.assertNotIn("/main/", src)
        self.assertIn("default_branch", src)

    def test_check_public_fetches_constructor_on_its_default_branch(self) -> None:
        import rule_drift as rd

        calls: list[tuple[str, str, str]] = []

        def fake_branch(slug: str) -> str:
            return "landing-9-first-path" if slug.endswith("/constructor") else "main"

        def fake_fetch(slug: str, rel: str, branch: str) -> tuple[int, None]:
            calls.append((slug, rel, branch))
            return 404, None

        orig_branch, orig_fetch = rd.default_branch, rd.fetch
        rd.default_branch, rd.fetch = fake_branch, fake_fetch
        try:
            rows = check_public()
        finally:
            rd.default_branch, rd.fetch = orig_branch, orig_fetch
        self.assertTrue(
            any(
                slug == "Netie-AI/constructor" and branch == "landing-9-first-path"
                for slug, _rel, branch in calls
            )
        )
        self.assertTrue(any(r.startswith("Constructor ") and r.endswith("missing") for r in rows))

    def test_default_branch_reads_github_field(self) -> None:
        class _Resp:
            def read(self) -> bytes:
                return b'{"default_branch": "landing-9-first-path"}'

            def __enter__(self) -> "_Resp":
                return self

            def __exit__(self, *exc: object) -> None:
                return None

        def fake_open(req: object, timeout: int = 20) -> _Resp:
            del timeout
            url = getattr(req, "full_url", "")
            self.assertIn("api.github.com/repos/Netie-AI/constructor", url)
            return _Resp()

        import urllib.request

        orig = urllib.request.urlopen
        urllib.request.urlopen = fake_open  # type: ignore[assignment]
        try:
            self.assertEqual(default_branch("Netie-AI/constructor"), "landing-9-first-path")
        finally:
            urllib.request.urlopen = orig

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
