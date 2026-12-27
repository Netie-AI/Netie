#!/usr/bin/env python3
"""BUGS.md groups by cause and cannot claim a fix without a guard. python3 scripts/test_bug_log.py"""

from __future__ import annotations

import io
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from bug_log import check, due, main, parse
from netie_init import SEEDS, stamp


def line(n: int, cause: str = "empty-input", state: str = "open") -> str:
    return f"- [{state}] 2026-12-27 src/a.py:{n} | {cause} | case {n} breaks, should work"


class BugLogTests(unittest.TestCase):
    def run_cli(self, *argv: str) -> tuple[int, str]:
        out = io.StringIO()
        with redirect_stdout(out):
            code = main(list(argv))
        return code, out.getvalue()

    def test_two_wait_three_are_one_job(self) -> None:
        two = "\n".join(line(n) for n in (1, 2))
        self.assertEqual(due(parse(two)[0]), {})
        three = "\n".join(line(n) for n in (1, 2, 3))
        self.assertIn("empty-input", due(parse(three)[0]))

    def test_three_different_causes_are_not_a_pattern(self) -> None:
        text = "\n".join(line(n, cause) for n, cause in enumerate(("a", "b", "c"), 1))
        self.assertEqual(due(parse(text)[0]), {})

    def test_one_ticket_for_the_cause_clears_it(self) -> None:
        text = "\n".join(line(n, state="#412") for n in (1, 2, 3))
        self.assertEqual(due(parse(text)[0]), {})

    def test_a_cause_that_comes_back_is_due_at_once(self) -> None:
        text = line(1, state="fixed: tests/test_a.py") + "\n" + line(2)
        self.assertIn("came back", due(parse(text)[0])["empty-input"])

    def test_fixed_needs_a_guard_that_exists(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            bugs, bad = parse(line(1, state="fixed: tests/test_a.py"))
            self.assertEqual(len(check(repo, bugs, bad)), 1)
            (repo / "tests").mkdir()
            target = repo / "tests" / "test_a.py"
            target.write_text("", encoding="utf-8")
            rows = check(repo, bugs, bad)
            self.assertEqual(len(rows), 1)
            self.assertIn("is empty", rows[0])
            target.write_text("def test_a():\n    return 1\n", encoding="utf-8")
            self.assertEqual(check(repo, bugs, bad), [])

    def test_check_fails_on_a_broken_line_and_not_on_open_work(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "BUGS.md"
            path.write_text("\n".join(line(n) for n in (1, 2, 3)), encoding="utf-8")
            err = io.StringIO()
            with redirect_stderr(err):
                code, out = self.run_cli("--repo", tmp, "check")
            self.assertEqual(code, 0)
            self.assertIn("WARNING: FIX THE CAUSE NOW  empty-input: 3 open with one cause", err.getvalue())
            self.assertEqual(out, "ok 3 lines\n")
            path.write_text("- [open] the export is broken\n", encoding="utf-8")
            self.assertEqual(self.run_cli("--repo", tmp, "check")[0], 1)

    def test_check_fails_when_the_named_guard_is_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "BUGS.md").write_text(
                line(1, state="fixed: tests/test_a.py") + "\n", encoding="utf-8"
            )
            self.assertEqual(self.run_cli("--repo", tmp, "check")[0], 1)
            (repo / "tests").mkdir()
            (repo / "tests" / "test_a.py").write_text("def test_a():\n    return 1\n", encoding="utf-8")
            self.assertEqual(self.run_cli("--repo", tmp, "check")[0], 0)

    def test_fixed_path_node_accepts_a_defined_function(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "tests").mkdir()
            (repo / "tests" / "test_a.py").write_text(
                "def _other_tests_do_not_pause_the_clock():\n    return 1\n",
                encoding="utf-8",
            )
            bugs, bad = parse(
                line(1, state="fixed: tests/test_a.py::_other_tests_do_not_pause_the_clock")
            )
            self.assertEqual(check(repo, bugs, bad), [])

    def test_fixed_path_node_fails_when_the_function_is_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "tests").mkdir()
            (repo / "tests" / "test_a.py").write_text(
                "def test_something_else():\n    return 1\n", encoding="utf-8"
            )
            bugs, bad = parse(
                line(1, state="fixed: tests/test_a.py::_other_tests_do_not_pause_the_clock")
            )
            rows = check(repo, bugs, bad)
            self.assertEqual(len(rows), 1)
            self.assertIn("has no _other_tests_do_not_pause_the_clock", rows[0])
            self.assertIn("Define that test or function", rows[0])

    def test_list_entries_include_indent_and_star_bullets(self) -> None:
        indented = "  " + line(1)
        bugs, bad = parse(indented)
        self.assertEqual((len(bugs), bad), (1, []))
        star = "* not a canonical bug line\n"
        bugs, bad = parse(star)
        self.assertEqual(bugs, [])
        self.assertEqual(len(bad), 1)
        self.assertIn("is a list entry that is not", bad[0])
        self.assertIn("or write it as prose", bad[0])
        prose = "# heading\nA sentence about bugs.\n"
        self.assertEqual(parse(prose), ([], []))
        fenced = "```\n- [#412] ...\n* also inside the fence\n```\n"
        self.assertEqual(parse(fenced), ([], []))

    def test_fixed_guard_must_stay_inside_the_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "repo"
            repo.mkdir()
            (repo / "tests").mkdir()
            (repo / "tests" / "test_a.py").write_text("def test_a():\n    return 1\n", encoding="utf-8")
            outside = root / "outside.py"
            outside.write_text("def test_a():\n    return 1\n", encoding="utf-8")
            abs_rows = check(repo, parse(line(1, state=f"fixed: {outside}"))[0], [])
            self.assertTrue(abs_rows)
            self.assertIn("must stay inside the repo", abs_rows[0])
            self.assertIn("no absolute path, no ..", abs_rows[0])
            parent_rows = check(repo, parse(line(1, state="fixed: ../outside.py"))[0], [])
            self.assertTrue(parent_rows)
            self.assertIn("must stay inside the repo", parent_rows[0])
            link = repo / "tests" / "test_link.py"
            link.symlink_to(outside)
            link_rows = check(repo, parse(line(1, state="fixed: tests/test_link.py"))[0], [])
            self.assertTrue(link_rows)
            self.assertIn("resolves outside the repo", link_rows[0])

    def test_fixed_readme_is_not_a_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "README.md").write_text("# hi\n", encoding="utf-8")
            rows = check(repo, parse(line(1, state="fixed: README.md"))[0], [])
            self.assertEqual(len(rows), 1)
            self.assertIn("is documentation, not a code or config check", rows[0])
            self.assertIn("not a .md or .txt file", rows[0])

    def test_fixed_accepts_real_ci_checks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / ".importlinter").write_text("[importlinter]\nroot_packages = dms\n", encoding="utf-8")
            (repo / "scripts" / "windows").mkdir(parents=True)
            (repo / "scripts" / "secrets_scan.py").write_text("def main():\n    return 0\n", encoding="utf-8")
            (repo / "scripts" / "windows" / "Test-GetDmsDbPassword.ps1").write_text(
                "param()\nGet-ChildItem\n", encoding="utf-8"
            )
            for rel in (
                ".importlinter",
                "scripts/secrets_scan.py",
                "scripts/windows/Test-GetDmsDbPassword.ps1",
            ):
                self.assertEqual(
                    check(repo, parse(line(1, state=f"fixed: {rel}"))[0], []),
                    [],
                    rel,
                )

    def test_check_resolves_a_backslash_guard_on_linux(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "tests").mkdir()
            (repo / "tests" / "test_a.py").write_text("def test_a():\n    return 1\n", encoding="utf-8")
            (repo / "BUGS.md").write_text(
                line(1, state=r"fixed: tests\test_a.py") + "\n", encoding="utf-8"
            )
            self.assertEqual(self.run_cli("--repo", tmp, "check")[0], 0)

    def test_ci_runs_check_and_the_seed_has_no_laptop_path(self) -> None:
        root = HERE.parent
        make = (root / "Makefile").read_text(encoding="utf-8")
        workflow = (root / ".github/workflows/docs-ci.yml").read_text(encoding="utf-8")
        self.assertIn("python3 scripts/bug_log.py check", make)
        self.assertIn("python3 scripts/bug_log.py check", workflow)
        self.assertNotIn("D:\\", SEEDS["BUGS.md"])
        self.assertNotIn("D:\\", (root / "BUGS.md").read_text(encoding="utf-8"))
        self.assertIn("python3 scripts/bug_log.py --repo .", SEEDS["BUGS.md"])

    def test_check_emits_a_github_warning_on_ci(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "BUGS.md"
            path.write_text("\n".join(line(n) for n in (1, 2, 3)), encoding="utf-8")
            err = io.StringIO()
            old = os.environ.get("GITHUB_ACTIONS")
            os.environ["GITHUB_ACTIONS"] = "true"
            try:
                with redirect_stderr(err):
                    code, out = self.run_cli("--repo", tmp, "check")
            finally:
                if old is None:
                    os.environ.pop("GITHUB_ACTIONS", None)
                else:
                    os.environ["GITHUB_ACTIONS"] = old
            self.assertEqual((code, out), (0, "ok 3 lines\n"))
            self.assertIn("::warning file=BUGS.md,title=bug log::", err.getvalue())

    def test_seed_is_valid_and_add_reports_the_third(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            stamp(repo, "DMS")
            self.assertEqual((repo / "BUGS.md").read_text(encoding="utf-8"), SEEDS["BUGS.md"])
            self.assertEqual(self.run_cli("--repo", tmp, "check"), (0, "ok 0 lines\n"))
            for n in (1, 2):
                out = self.run_cli("--repo", tmp, "add", f"src/a.py:{n}", "empty-input", "x, should y")
                self.assertNotIn("FIX THE CAUSE", out[1])
            out = self.run_cli("--repo", tmp, "add", "src/b.py", "empty-input", "x, should y")
            self.assertIn("FIX THE CAUSE NOW  empty-input", out[1])
            self.assertEqual(self.run_cli("--repo", tmp, "add", "a.py", "Not A Cause", "x")[0], 1)

    def test_two_branches_can_both_log(self) -> None:
        def git(*args: str) -> None:
            subprocess.run(
                ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
                cwd=tmp, check=True, capture_output=True,
            )

        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            stamp(repo, "DMS")
            git("init", "-q", "-b", "main")
            git("add", "-A")
            git("commit", "-qm", "seed")
            git("checkout", "-qb", "other")
            self.run_cli("--repo", tmp, "add", "a.py:1", "one", "x, should y")
            git("commit", "-qam", "one")
            git("checkout", "-q", "main")
            self.run_cli("--repo", tmp, "add", "b.py:1", "two", "x, should y")
            git("commit", "-qam", "two")
            git("merge", "-q", "other", "-m", "merge")
            self.assertEqual(self.run_cli("--repo", tmp, "check"), (0, "ok 2 lines\n"))

    def test_stamp_keeps_an_existing_gitattributes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ".gitattributes"
            path.write_text("*.png binary", encoding="utf-8")
            stamp(Path(tmp), "DMS")
            stamp(Path(tmp), "DMS")
            self.assertEqual(path.read_text(encoding="utf-8"), "*.png binary\nBUGS.md merge=union\n")

    def test_merge_that_keeps_both_states_is_caught(self) -> None:
        text = line(1) + "\n" + line(1, state="#412")
        self.assertEqual(len(parse(text)[1]), 1)

    def test_this_repo(self) -> None:
        repo = HERE.parent
        bugs, bad = parse((repo / "BUGS.md").read_text(encoding="utf-8"))
        self.assertEqual(check(repo, bugs, bad), [])


if __name__ == "__main__":
    unittest.main()
