#!/usr/bin/env python3
"""The pattern gate stops new copies, and lets honest work through. python3 scripts/test_pattern_gate.py"""

from __future__ import annotations

import io
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from pattern_gate import excuse, main

BLIND = "def f{n}():\n    try:\n        g()\n    except Exception:{note}\n        return {n}\n\n\n"
CLEAN = "def g():\n    return 1\n\n\n"


def blind(count: int, note: str = "", start: int = 0) -> str:
    return "".join(BLIND.format(n=n, note=note) for n in range(start, start + count))


def long_function(statements: int) -> str:
    return "def big():\n" + "".join(f"    x{n} = {n}\n" for n in range(statements)) + "\n\n"


class PatternGateTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.git("init", "-q", "-b", "main")

    def git(self, *argv: str) -> None:
        who = ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "core.autocrlf=false"]
        subprocess.run(["git", "-C", str(self.repo), *who, *argv], check=True, capture_output=True)

    def commit(self, files: dict[str, str | None]) -> None:
        for name, text in files.items():
            path = self.repo / name
            if text is None:
                path.unlink()
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", "x")

    def gate(self, before: dict[str, str], after: dict[str, str | None], body: str = "", **env: str) -> tuple[int, str]:
        self.commit(before)
        self.commit(after)
        out = io.StringIO()
        with mock.patch.dict(os.environ, {"PR_BODY": body, "GITHUB_ACTIONS": "", **env}), redirect_stdout(out):
            code = main(["--repo", str(self.repo), "--skip", "app/generated", "app"])
        return code, out.getvalue()

    # What must be stopped

    def test_a_new_blind_except_is_stopped_and_named(self) -> None:
        code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": CLEAN + blind(1)})
        self.assertEqual(code, 1, out)
        self.assertIn("app/a.py:8 BLE001: catches every error", out)

    def test_only_the_new_site_is_named(self) -> None:
        code, out = self.gate({"app/a.py": blind(1)}, {"app/a.py": blind(1) + blind(1, start=1)})
        self.assertEqual(code, 1, out)
        self.assertIn("app/a.py:11 BLE001", out)
        self.assertNotIn("app/a.py:4 BLE001", out)

    def test_an_error_that_is_caught_and_dropped_is_stopped(self) -> None:
        for body, rule in (("pass", "S110"), ("continue", "S112")):
            with self.subTest(rule):
                text = f"def f(xs):\n    for x in xs:\n        try:\n            x()\n        except ValueError:\n            {body}\n"
                code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": text})
                # A named error that is dropped is not in the rule. A blind one is.
                self.assertEqual(code, 0, out)
                code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": text.replace("ValueError", "Exception")})
                self.assertEqual(code, 1, out)
                self.assertIn(f"STOP {rule} grew by 1", out)

    def test_an_excuse_without_a_reason_is_stopped(self) -> None:
        for note in ("  # noqa", "  # noqa: BLE001", "  # noqa: BLE001 - #412", "  # noqa: BLE001 dms#412",
                     "  # pragma: no cover  # noqa: BLE001"):  # fmt: skip
            with self.subTest(note):
                code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": CLEAN + blind(1, note)})
                self.assertEqual(code, 1, out)
                self.assertIn("the excuse gives no reason", out)

    def test_an_excuse_for_another_rule_does_not_count(self) -> None:
        code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": CLEAN + blind(1, "  # noqa: S110 - one bad file")})
        self.assertEqual(code, 1, out)

    def test_an_excuse_for_the_whole_file_does_not_count(self) -> None:
        code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": "# ruff: noqa: BLE001\n" + CLEAN + blind(1)})
        self.assertEqual(code, 1, out)

    def test_the_other_ways_to_catch_everything_are_stopped(self) -> None:
        ways = {
            "suppress": "import contextlib\n\n\ndef f():\n    with contextlib.suppress(Exception):\n        g()\n",
            "suppress, renamed": "from contextlib import suppress as quiet\n\n\ndef f():\n    with quiet(ValueError, Exception):\n        g()\n",
            "suppress a tuple": "import contextlib as c\n\n\ndef f():\n    with c.suppress(*(OSError, BaseException)):\n        g()\n",
            "bare except": "def f():\n    try:\n        g()\n    except:\n        return 1\n",
            "in a tuple": "def f():\n    try:\n        g()\n    except (ValueError, Exception):\n        return 1\n",
        }
        for name, text in ways.items():
            with self.subTest(name):
                code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": text})
                self.assertEqual(code, 1, out)

    def test_a_function_that_passes_100_statements_is_stopped(self) -> None:
        code, out = self.gate({"app/a.py": long_function(90)}, {"app/a.py": long_function(110)})
        self.assertEqual(code, 1, out)
        self.assertIn("app/a.py:1 PLR0915", out)

    def test_a_long_function_inside_another_is_stopped(self) -> None:
        inner = "def outer():\n" + "".join("    " + row + "\n" for row in long_function(110).splitlines() if row)
        code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": inner})
        self.assertEqual(code, 1, out)
        self.assertIn("app/a.py:2 PLR0915", out)
        self.assertIn("PLR0915 grew by 1", out)

    def test_a_handler_that_can_also_go_on_is_stopped(self) -> None:
        for name, rest in {
            "returns first": "        if x:\n            return None\n        raise RuntimeError('no')\n",
            "raises in one branch": "        if x:\n            raise RuntimeError('no')\n",
            "raises in a function it never calls": "        def h():\n            raise RuntimeError('no')\n",
        }.items():
            with self.subTest(name):
                text = "def f(x):\n    try:\n        g()\n    except Exception:\n" + rest
                code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": text})
                self.assertEqual(code, 1, out)

    def test_six_excused_sites_need_a_line_in_the_pull_request(self) -> None:
        note = "  # noqa: BLE001 - one bad file must not stop the rest"
        before, after = {"app/a.py": CLEAN}, {"app/a.py": CLEAN + blind(6, note)}
        code, out = self.gate(before, after)
        self.assertEqual(code, 1, out)
        self.assertIn("LINT-EXCUSES: 6", out)
        for body in ("LINT-EXCUSES: 5 every plugin has a guard", "LINT-EXCUSES: 6", "LINT-EXCUSES: 6 plugins"):
            with self.subTest(body):
                self.assertEqual(self.gate(before, after, body)[0], 1)
        code, out = self.gate(before, after, "Why\r\n\r\nLINT-EXCUSES: 6 every plugin has a guard\r\n")
        self.assertEqual(code, 0, out)

    # What must be let through

    def test_old_sites_stop_nobody(self) -> None:
        code, out = self.gate({"app/a.py": blind(9)}, {"app/a.py": blind(9) + CLEAN})
        self.assertEqual(code, 0, out)

    def test_a_reason_is_accepted(self) -> None:
        for note in ("  # noqa: BLE001 - the cache may be down", "  # noqa: BLE001, S110 the cache may be down",
                     "  # the cache may be down  # noqa: BLE001", "  # noqa: BLE001 - \u7f13\u5b58 \u4e0d\u53ef\u7528"):  # fmt: skip
            with self.subTest(note):
                code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": CLEAN + blind(1, note)})
                self.assertEqual(code, 0, out)
                self.assertIn("1 new excused sites", out)

    def test_one_place_that_breaks_two_rules_is_one_excuse(self) -> None:
        text = blind(5, "  # noqa: BLE001, S110 - the cache may be down").replace("return", "pass  #")
        code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": text})
        self.assertEqual(code, 0, out)
        self.assertIn("5 new excused sites", out)

    def test_honest_handlers_pass(self) -> None:
        text = (
            "import logging\n\nlog = logging.getLogger(__name__)\n\n\n"
            "def f():\n    try:\n        g()\n    except Exception:\n        log.exception('g failed')\n\n\n"
            "def h():\n    try:\n        g()\n    except Exception:\n        g()\n        raise\n"
        )
        code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": text})
        self.assertEqual(code, 0, out)

    def test_a_handler_that_always_raises_passes(self) -> None:
        for name, rest in {
            "another error": "        raise RuntimeError('the vault did not answer') from None\n",
            "both branches": "        if x:\n            raise ValueError('a')\n        else:\n            raise KeyError('b')\n",
        }.items():
            with self.subTest(name):
                text = "def f(x):\n    try:\n        g()\n    except Exception:\n" + rest
                code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": text})
                self.assertEqual(code, 0, out)

    def test_a_router_that_holds_many_short_routes_passes(self) -> None:
        routes = "".join(f"    @r.get('/{n}')\n    def route{n}():\n        a = {n}\n        return a\n\n" for n in range(60))
        code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": "def build_router(r):\n" + routes + "    return r\n"})
        self.assertEqual(code, 0, out)

    def test_moving_a_file_passes(self) -> None:
        code, out = self.gate({"app/a.py": blind(4)}, {"app/a.py": None, "app/new/b.py": blind(4)})
        self.assertEqual(code, 0, out)

    def test_one_out_and_one_in_passes(self) -> None:
        code, out = self.gate({"app/a.py": blind(1), "app/b.py": CLEAN}, {"app/a.py": CLEAN, "app/b.py": blind(1)})
        self.assertEqual(code, 0, out)

    def test_giving_reasons_to_old_excuses_passes(self) -> None:
        code, out = self.gate(
            {"app/a.py": blind(9, "  # noqa: BLE001")}, {"app/a.py": blind(9, "  # noqa: BLE001 - the cache may be down")}
        )
        self.assertEqual(code, 0, out)

    def test_a_function_that_grows_below_100_passes(self) -> None:
        code, out = self.gate({"app/a.py": long_function(49)}, {"app/a.py": long_function(52)})
        self.assertEqual(code, 0, out)

    def test_a_global_is_counted_and_stops_nobody(self) -> None:
        code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": "n = 0\n\n\ndef f():\n    global n\n    n = 1\n"})
        self.assertEqual(code, 0, out)
        self.assertIn("PLW0603: 0 before, 1 after (counted only)", out)

    def test_generated_code_and_other_folders_are_left_alone(self) -> None:
        code, out = self.gate(
            {"app/a.py": CLEAN, "tests/t.py": CLEAN}, {"app/generated/c.py": blind(3), "tests/t.py": blind(3)}
        )
        self.assertEqual(code, 0, out)

    # When it cannot judge, it does not pass

    def test_no_ruff_is_not_a_pass(self) -> None:
        code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": CLEAN + CLEAN}, RUFF="ruff-that-is-not-there")
        self.assertEqual(code, 2, out)

    def test_another_ruff_is_not_a_pass(self) -> None:
        with mock.patch("pattern_gate.RUFF_VERSION", "0.0.1"):
            code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": CLEAN + CLEAN})
        self.assertEqual(code, 2, out)

    def test_broken_python_is_not_a_pass(self) -> None:
        code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": "def f(:\n"})
        self.assertEqual(code, 2, out)

    def test_a_folder_that_is_gone_is_not_a_pass(self) -> None:
        self.commit({"app/a.py": CLEAN})
        self.commit({"app/a.py": CLEAN + CLEAN})
        with redirect_stdout(io.StringIO()) as out:
            code = main(["--repo", str(self.repo), "ap"])
        self.assertEqual(code, 2, out.getvalue())

    def test_a_missing_commit_is_not_a_pass(self) -> None:
        self.commit({"app/a.py": CLEAN})
        with redirect_stdout(io.StringIO()) as out:
            code = main(["--repo", str(self.repo), "app"])
        self.assertEqual(code, 2, out.getvalue())

    def test_what_is_a_reason(self) -> None:
        self.assertEqual(excuse("except Exception:", "BLE001"), "plain")
        self.assertEqual(excuse("except Exception:  # noqa: BLE - the cache may be down", "BLE001"), "excused")
        self.assertEqual(excuse("except Exception:  # noqa - the cache may be down", "BLE001"), "bare")


if __name__ == "__main__":
    unittest.main()
