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

from pattern_gate import main, told, words

BLIND = "def f{n}():\n    try:\n        g()\n    except Exception:{note}\n        return {n}\n\n\n"
HANDLER = "def f(x):\n    try:\n        g()\n    except Exception:{note}\n{body}"
CLEAN = "def g():\n    return 1\n\n\n"


def blind(count: int, note: str = "", start: int = 0) -> str:
    return "".join(BLIND.format(n=n, note=note) for n in range(start, start + count))


def long_function(statements: int) -> str:
    return "def big():\n" + "".join(f"    x{n} = {n}\n" for n in range(statements)) + "\n\n"


class PatternGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.repo, cls.count = tmp.name, 0
        subprocess.run(["git", "init", "-q", tmp.name], check=True, capture_output=True)

    def commits(self, *steps: dict[str, str | bytes | None]) -> str:
        """One new branch with a commit for each step, written by one git process. No checkout."""
        type(self).count += 1
        branch, script = f"refs/heads/t{self.count}", b""
        for step in steps:
            script += f"commit {branch}\ncommitter t <t@example.invalid> 1 +0000\ndata 0\n".encode()
            for name, text in step.items():
                if text is None:
                    script += f"D {name}\n".encode()
                    continue
                data = text if isinstance(text, bytes) else text.encode()
                script += f"M 100644 inline {name}\ndata {len(data)}\n".encode() + data + b"\n"
        argv = ["git", "-C", self.repo, "-c", "fastimport.unpackLimit=0", "fast-import", "--quiet"]
        subprocess.run(argv, input=script, check=True, capture_output=True)
        return branch

    def run_gate(self, branch: str, *paths: str, **env: str) -> tuple[int, str]:
        out = io.StringIO()
        with mock.patch.dict(os.environ, {"PR_BODY": "", "GITHUB_ACTIONS": "", **env}), redirect_stdout(out):
            code = main(["--repo", self.repo, "--base", f"{branch}^1", "--head", branch, *paths])
        return code, out.getvalue()

    def gate(self, before: dict, after: dict, body: str = "", **env: str) -> tuple[int, str]:
        return self.run_gate(self.commits(before, after), "--skip", "app/generated", "app", PR_BODY=body, **env)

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

    def handler(self, body: str, note: str = "") -> tuple[int, str]:
        return self.gate({"app/a.py": CLEAN}, {"app/a.py": HANDLER.format(note=note, body=body)})

    def test_an_error_that_is_dropped_is_stopped(self) -> None:
        self.assertEqual(self.handler("        pass\n")[0], 1)
        # A named error that is dropped is a choice, and not in the rule.
        named = HANDLER.format(note="", body="        pass\n").replace("Exception", "(OSError, ValueError)")
        self.assertEqual(self.gate({"app/a.py": CLEAN}, {"app/a.py": named})[0], 0)

    def test_an_excuse_without_a_reason_is_stopped(self) -> None:
        for note in ("  # noqa", "  # noqa: BLE001", "  # noqa: BLE001 - #412", "  # noqa: BLE001 dms#412",
                     "  # pragma: no cover  # noqa: BLE001", "  # noqa: BLE001  # pragma: no cover",
                     "  # noqa: BLE001  # type: ignore[misc]", "  # noqa: BLE001  # pylint: disable=broad-except",
                     "  # noqa: BLE001, broad-except", "  # noqa: BLE001 # nosec B110 nosemgrep",
                     "  # noqa: BLE001 - CONNECT-ASK-05", "  # noqa: BLE001 - see DMS-412", "  # noqa: BLE001 - why",
                     "  # noqa: BLE001 (F-TBD-104 PR-b)", "  # noqa: BLE001 - ...",
                     "  # noqa: BLE001  # noinspection PyBroadException", "  # noqa: BLE001  # isort: skip",
                     "  # noqa: BLE001  # ty: ignore[a-rule, other-rule]", "  # noqa: BLE001  # flake8: noqa"):  # fmt: skip
            with self.subTest(note):
                code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": CLEAN + blind(1, note)})
                self.assertEqual(code, 1, out)
                self.assertIn("the excuse gives no reason", out)

    def test_a_comment_on_or_after_the_first_statement_is_not_a_reason(self) -> None:
        for body in ("        return None  # type of the row\n", "        x = 1\n        # the cache may be down\n"):
            with self.subTest(body):
                self.assertEqual(self.handler(body, "  # noqa: BLE001")[0], 1)

    def test_an_excuse_for_another_rule_does_not_count(self) -> None:
        code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": CLEAN + blind(1, "  # noqa: F841 - one bad file")})
        self.assertEqual(code, 1, out)

    def test_an_excuse_for_the_whole_file_does_not_count(self) -> None:
        code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": "# ruff: noqa: BLE001\n" + CLEAN + blind(1)})
        self.assertEqual(code, 1, out)

    def test_the_other_ways_to_catch_everything_are_stopped(self) -> None:
        ways = {
            "suppress": "import contextlib\n\n\ndef f():\n    with contextlib.suppress(Exception):\n        g()\n",
            "suppress, renamed": "from contextlib import suppress as quiet\n\n\ndef f():\n    with quiet(ValueError, Exception):\n        g()\n",
            "suppress a tuple": "import contextlib as c\n\n\ndef f():\n    with c.suppress(*(OSError, BaseException)):\n        g()\n",
            "suppress a named list": "import contextlib\n\nERRS = (OSError, Exception)\n\n\ndef f():\n    with contextlib.suppress(*ERRS):\n        g()\n",
            "suppress under a new name": "import contextlib\n\nquiet = contextlib.suppress\n\n\ndef f():\n    with quiet(Exception):\n        g()\n",
            "a name for it": "ANY = Exception\n\n\ndef f():\n    try:\n        g()\n    except ANY:\n        return 1\n",
            "a name with a type": "E: tuple[type[BaseException], ...] = (Exception,)\n\n\ndef f():\n    try:\n        g()\n    except E:\n        return 1\n",
            "two names at once": "A = B = Exception\n\n\ndef f():\n    try:\n        g()\n    except B:\n        return 1\n",
            "a group": "def f():\n    try:\n        g()\n    except* Exception:\n        x = 1\n",
            "builtins": "import builtins\n\n\ndef f():\n    try:\n        g()\n    except builtins.Exception:\n        return 1\n",
            "all of them by name": "def f():\n    try:\n        g()\n    except (RuntimeError, ValueError, TypeError, OSError, LookupError, AttributeError):\n        return 1\n",
            "bare except": "def f():\n    try:\n        g()\n    except:\n        return 1\n",
            "in a tuple": "def f():\n    try:\n        g()\n    except (ValueError, Exception):\n        return 1\n",
        }
        for name, text in ways.items():
            with self.subTest(name):
                code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": text})
                self.assertEqual(code, 1, out)

    def size(self, before: str, after: str) -> tuple[int, str]:
        return self.gate({"app/a.py": before}, {"app/a.py": after})

    def test_a_function_that_goes_well_over_100_statements_is_stopped(self) -> None:
        code, out = self.size(long_function(90), long_function(110))
        self.assertEqual(code, 1, out)
        self.assertIn("app/a.py:1 PLR0915: big has 110 statements", out)

    def test_an_old_giant_may_not_take_in_another_one(self) -> None:
        self.assertEqual(self.size(long_function(101), long_function(202))[0], 1)
        self.assertEqual(self.size(long_function(101), long_function(201))[0], 0)

    def test_an_old_giant_that_shrinks_a_little_makes_no_room_for_a_new_one(self) -> None:
        old = long_function(300).replace("big", "old")
        for size in (300, 131):
            with self.subTest(size):
                after = {"app/a.py": old.replace("    x0 = 0\n" + "".join(f"    x{n} = {n}\n" for n in range(1, 15)), ""),
                         "app/b.py": long_function(size)}  # fmt: skip
                code, out = self.gate({"app/a.py": old}, after)
                self.assertEqual(code, 1, out)
                self.assertIn(f"big has {size} statements", out)

    def test_one_old_giant_makes_room_for_one_new_one(self) -> None:
        twins = long_function(300).replace("big", "one") + long_function(300).replace("big", "two")
        code, out = self.size(long_function(300), twins)
        self.assertEqual(code, 1, out)
        self.assertEqual(out.count("has 300 statements"), 1, out)

    def test_giving_a_giant_a_reason_makes_no_room_for_a_new_one(self) -> None:
        old = long_function(300).replace("big", "old")
        code, out = self.size(old, old.replace(":", ":  # noqa: PLR0915 - one long table", 1) + long_function(300))
        self.assertEqual(code, 1, out)

    def test_every_kind_of_function_is_counted(self) -> None:
        method = "class A:\n" + "".join("    " + row + "\n" for row in long_function(110).splitlines() if row)
        for name, text in {"async": "async " + long_function(110), "method": method}.items():
            with self.subTest(name):
                self.assertEqual(self.size(CLEAN, text)[0], 1)

    def test_a_fix_inside_an_old_giant_passes_and_is_printed(self) -> None:
        code, out = self.size(long_function(478), long_function(569))
        self.assertEqual(code, 0, out)
        self.assertIn("big has 569 statements, 91 more", out)

    def test_only_the_function_that_grew_is_named(self) -> None:
        old = long_function(300).replace("big", "old")
        code, out = self.size(old + long_function(90), "\n" + old + long_function(190))
        self.assertEqual(code, 1, out)
        self.assertIn("big has 190 statements", out)
        self.assertNotIn("old has", out)

    def test_hiding_a_giant_in_plain_inner_functions_is_stopped(self) -> None:
        steps = "".join(f"    def s{k}():\n" + "".join(f"        x{n} = {n}\n" for n in range(90)) for k in range(6))
        self.assertEqual(self.size(CLEAN, "def big():\n" + steps)[0], 1)

    def test_a_long_route_inside_a_router_is_stopped(self) -> None:
        inner = "".join("    " + row + "\n" for row in long_function(110).splitlines() if row)
        code, out = self.size(CLEAN, "def router(r):\n    @r.get('/')\n" + inner)
        self.assertEqual(code, 1, out)
        self.assertIn("app/a.py:3 PLR0915: router.big has 110 statements", out)

    def test_a_handler_that_can_also_go_on_is_stopped(self) -> None:
        for name, rest in {
            "returns first": "        if x:\n            return None\n        raise RuntimeError('no')\n",
            "raises in one branch": "        if x:\n            raise RuntimeError('no')\n",
            "raises in a function it never calls": "        def h():\n            raise RuntimeError('no')\n",
            "a plain raise in one branch": "        if x:\n            raise\n        return None\n",
            "a raise nobody reaches": "        return None\n        raise\n",
            "leaves by a loop": "        while x:\n            return None\n        raise\n",
            "says all is well": "        import sys\n        sys.exit(0)\n",
            "says nothing": "        import sys\n        sys.exit()\n",
            "an exit that is a success": "        raise SystemExit(0)\n",
            "an exit without a word": "        raise SystemExit\n",
            "a method called exit": "        x.exit(1)\n",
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
        for body in ("LINT-EXCUSES: 5 every plugin has a guard", "LINT-EXCUSES: 6", "LINT-EXCUSES: 6 plugins",
                     "LINT-EXCUSES: 30 <why so many>", "<!-- LINT-EXCUSES: 6 every plugin has a guard -->",
                     "<!-- open\nLINT-EXCUSES: 6 every plugin has a guard"):  # fmt: skip
            with self.subTest(body):
                self.assertEqual(self.gate(before, after, body)[0], 1)
        # Five are free.
        self.assertEqual(self.gate(before, {"app/a.py": CLEAN + blind(5, note)})[0], 0)
        code, out = self.gate(before, after, "Why\r\n\r\nLINT-EXCUSES: 6 every plugin has a guard\r\n")
        self.assertEqual(code, 0, out)

    # What must be let through

    def test_old_sites_stop_nobody(self) -> None:
        code, out = self.gate({"app/a.py": blind(9)}, {"app/a.py": blind(9) + CLEAN})
        self.assertEqual(code, 0, out)

    def test_a_reason_is_accepted(self) -> None:
        for note in ("  # noqa: BLE001 - the cache may be down", "  # noqa: BLE001, S110 the cache may be down",
                     "  # the cache may be down  # noqa: BLE001", "  # noqa: S110 - the cache may be down",
                     "  # noqa: BLE001\n        # the cache may be down", "  # noqa: BLE001 - \u7f13\u5b58\u4e0d\u53ef\u7528",
                     "  # noqa: BLE001 - why: CONNECT-ASK-05 needs it", "  # noqa: BLE001 - HTTP-only cookie", "  # noqa: BLE001 - unknown type: skip", "  # noqa: BLE001 - \u7f13\u5b58 \u4e0d\u53ef\u7528"):  # fmt: skip
            with self.subTest(note):
                code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": CLEAN + blind(1, note)})
                self.assertEqual(code, 0, out)
                self.assertIn("1 new excused", out)

    def test_one_reason_is_enough_for_an_error_that_is_dropped(self) -> None:
        for body in ("        pass\n", "        return None\n"):
            code, out = self.handler(body, "  # noqa: BLE001 - close must not mask the real error")
            self.assertEqual(code, 0, out)
            self.assertIn("1 new excused", out)

    def test_a_noqa_in_a_text_is_not_an_excuse(self) -> None:
        text = "def f():\n    try:\n        g()\n    except Exception: x = '# noqa: BLE001 - one bad file'\n"
        self.assertEqual(self.gate({"app/a.py": CLEAN}, {"app/a.py": text})[0], 1)

    def test_a_report_counts_on_any_logger(self) -> None:
        for call in ("_LOG.exception('x')", "log.critical('x', exc_info=True)", "if x:\n            y = 1\n        log.exception('x')",
                     "for y in x:\n            if y:\n                continue\n        log.exception('x')", "self._log.error('x', exc_info=True)", "audit.warning('x', exc_info=exc)",
                     "future.set_exception(exc)"):  # fmt: skip
            with self.subTest(call):
                code, out = self.handler(f"        {call}\n        return None\n")
                self.assertEqual(code, 0, out)

    def test_half_a_report_is_stopped(self) -> None:
        for body in ("log.warning('x')", "log.error('x', exc_info=False)", "log.debug('x', exc_info=True)",
                     "log.info('x', exc_info=True)", "if x:\n            log.exception('x')",
                     "return None\n        log.exception('x')", "if x:\n            return None\n        log.exception('x')",
                     "with x:\n            return None\n        log.exception('x')"):  # fmt: skip
            with self.subTest(body):
                self.assertEqual(self.handler(f"        {body}\n")[0], 1)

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
            "inside a with": "        with x:\n            raise ValueError('a')\n",
            "after a loop of its own": "        for y in x:\n            if y:\n                continue\n        raise\n",
            "the program ends": "        import sys\n        sys.exit(1)\n",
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

    def test_a_helper_inside_a_router_is_not_part_of_it(self) -> None:
        parts = "".join(f"    def h{k}():\n" + "".join(f"        x{n} = {n}\n" for n in range(40)) for k in range(4))
        code, out = self.size(CLEAN, "def build_router(r):\n    @r.get('/')\n    def a():\n        return 1\n" + parts)
        self.assertEqual(code, 0, out)

    def test_moving_a_giant_passes(self) -> None:
        code, out = self.gate({"app/a.py": long_function(300)}, {"app/a.py": None, "app/b.py": long_function(305)})
        self.assertEqual(code, 0, out)

    def test_a_giant_with_a_new_name_passes_while_another_one_grows(self) -> None:
        old, other = long_function(300).replace("big", "old"), long_function(150).replace("big", "other")
        grown = long_function(190).replace("big", "other")
        for name, after in {
            "renamed": {"app/a.py": old.replace("old", "new"), "app/b.py": grown},
            "moved": {"app/a.py": None, "app/b.py": grown + old},
            "wrapped": {"app/a.py": "def old():\n    return _old()\n\n\n" + long_function(320).replace("big", "_old"),
                        "app/b.py": grown},
        }.items():  # fmt: skip
            with self.subTest(name):
                code, out = self.gate({"app/a.py": old, "app/b.py": other}, after)
                self.assertEqual(code, 0, out)
        self.assertEqual(self.size(long_function(104), long_function(110).replace("big", "new"))[0], 0)

    def test_two_old_giants_with_one_name_stop_nobody(self) -> None:
        def branch(size: int) -> str:
            return "".join("    " + row + "\n" for row in long_function(size).splitlines() if row)

        for sizes in ((400, 150), (150, 400)):
            with self.subTest(sizes):
                text = "if x:\n" + branch(sizes[0]) + "else:\n" + branch(sizes[1])
                code, out = self.size(text, "y = 1\n" + text)
                self.assertEqual(code, 0, out)

    def test_five_general_errors_by_name_pass(self) -> None:
        named = HANDLER.format(note="", body="        pass\n")
        named = named.replace("Exception", "(OSError, ValueError, KeyError, TypeError, RuntimeError)")
        self.assertEqual(self.size(CLEAN, named)[0], 0)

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

    def test_ordinary_growth_passes(self) -> None:
        for before, after in ((49, 52), (89, 102), (99, 101), (98, 105), (100, 109)):
            with self.subTest(after):
                code, out = self.size(long_function(before), long_function(after))
                self.assertEqual(code, 0, out)

    def test_splitting_a_giant_passes(self) -> None:
        halves = long_function(150).replace("big", "one") + long_function(150).replace("big", "two")
        code, out = self.size(long_function(300), halves)
        self.assertEqual(code, 0, out)

    def test_repairing_a_file_that_could_not_be_read_passes(self) -> None:
        code, out = self.size("def f(:\n" + blind(2), "def f():\n    pass\n\n\n" + blind(2))
        self.assertEqual(code, 0, out)
        self.assertIn("only the changed lines are judged", out)
        self.assertEqual(self.size("def f(:\n" + blind(2), "def f():\n    pass\n\n\n" + blind(3))[0], 1)

    def test_a_file_with_other_line_ends_and_letters_is_read(self) -> None:
        for name, data in {"crlf": blind(1).replace("\n", "\r\n").encode(), "bom": b"\xef\xbb\xbf" + blind(1).encode(),
                           "latin": b"# coding: latin-1\n# \xe9\n" + blind(1).encode()}.items():  # fmt: skip
            with self.subTest(name):
                self.assertEqual(self.gate({"app/a.py": CLEAN}, {"app/a.py": data})[0], 1)

    def test_what_is_not_python_is_not_read(self) -> None:
        code, out = self.gate({"app/a.py": CLEAN}, {"app/readme.md": "def f(:\n", "app/data.json": "{"})
        self.assertEqual(code, 0, out)

    def test_a_folder_with_a_longer_name_is_not_skipped(self) -> None:
        self.assertEqual(self.gate({"app/a.py": CLEAN}, {"app/generated_by_hand/b.py": blind(1)})[0], 1)

    def test_github_shows_the_place(self) -> None:
        code, out = self.gate({"app/a.py": CLEAN}, {"app/a,b.py": blind(1)}, GITHUB_ACTIONS="true")
        self.assertEqual(code, 1, out)
        self.assertIn("\n::error file=app/a%2Cb.py,line=4::BLE001: catches every error", out)

    def test_one_out_and_one_in_is_still_printed(self) -> None:
        code, out = self.gate({"app/a.py": blind(1), "app/b.py": CLEAN}, {"app/a.py": CLEAN, "app/b.py": blind(1)})
        self.assertEqual(code, 0, out)
        self.assertIn("app/b.py:4 BLE001", out)

    def test_a_global_is_counted_and_stops_nobody(self) -> None:
        code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": "n = 0\n\n\ndef f():\n    global n\n    n = 1\n"})
        self.assertEqual(code, 0, out)
        self.assertIn("made global: 0 before, 1 after (counted only)", out)

    def test_generated_code_and_other_folders_are_left_alone(self) -> None:
        code, out = self.gate(
            {"app/a.py": CLEAN, "tests/t.py": CLEAN}, {"app/generated/c.py": blind(3), "tests/t.py": blind(3)}
        )
        self.assertEqual(code, 0, out)

    # When it cannot judge, it does not pass

    def test_folders_that_linters_skip_are_read(self) -> None:
        self.assertEqual(self.gate({"app/a.py": CLEAN}, {"app/dist/b.py": blind(1)})[0], 1)

    def test_broken_python_is_not_a_pass(self) -> None:
        code, out = self.gate({"app/a.py": CLEAN}, {"app/a.py": "def f(:\n"})
        self.assertEqual(code, 2, out)

    def test_advice_says_the_same_and_stops_nobody(self) -> None:
        note = "  # noqa: BLE001 - one bad file must not stop the rest"
        for name, after in {"quiet": blind(1), "long": long_function(300), "excused": blind(6, note), "broken": "def f(:\n"}.items():
            with self.subTest(name):
                branch = self.commits({"app/a.py": CLEAN}, {"app/a.py": after})
                self.assertNotEqual(self.run_gate(branch, "app")[0], 0)
                code, out = self.run_gate(branch, "--advise", "app", GITHUB_ACTIONS="true")
                self.assertEqual(code, 0, out)
                self.assertIn("ADVICE ", out)
                self.assertNotIn("STOP", out)
                self.assertNotIn("::error", out)
                if name in ("quiet", "long"):
                    self.assertIn("::warning file=app/a.py", out)

    def test_a_folder_that_is_gone_is_not_a_pass(self) -> None:
        code, out = self.run_gate(self.commits({"app/a.py": CLEAN}, {"app/a.py": CLEAN + CLEAN}), "ap")
        self.assertEqual(code, 2, out)

    def test_a_missing_commit_is_not_a_pass(self) -> None:
        code, out = self.run_gate(self.commits({"app/a.py": CLEAN}), "app")
        self.assertEqual(code, 2, out)

    def test_what_is_a_reason(self) -> None:
        for text, n in {"- the cache may be down": 5, "CONNECT-ASK-05": 0, "dms#412": 0, "- fail-soft": 1, "- ...": 0,
                        "# type: ignore[misc]": 0, "\u7f13\u5b58\u4e0d\u53ef\u7528": 3}.items():  # fmt: skip
            self.assertEqual(words(text), n, text)

    def test_the_line_in_the_pull_request_may_be_a_bullet(self) -> None:
        for body in ("- LINT-EXCUSES: 6 every plugin has a guard", "`LINT-EXCUSES: 6 every plugin has a guard`"):
            self.assertEqual(told(body), 6, body)
        self.assertEqual(told("LINT-EXCUSES: " + "9" * 5000 + " every plugin has a guard"), 0)


if __name__ == "__main__":
    unittest.main()
