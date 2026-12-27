#!/usr/bin/env python3
"""pattern_gate - says when a pull request adds more of a bad pattern than it takes away.

    python3 -I scripts/pattern_gate.py --base HEAD^1 --head HEAD packages apps

Agents copy the pattern a repo shows them most. This compares two commits and stops when a
pattern grew. Old code stops nobody, code moved inside the given folders stops nobody, and no
list is stored. It reads the code itself and needs nothing installed. Two patterns stop a pull
request:

BLE001, an error that nobody hears about. A handler that catches everything (`except:`,
`except Exception`, a list of six or more general errors, `contextlib.suppress(Exception)`) and
neither always raises nor always reports. Reporting is `log.exception(...)`, or an error, a
warning or a critical with `exc_info`, on any logger. An exit that says all is well is no raise.

PLR0915, a new giant. A function that had 100 statements or fewer, or did not exist, may not end
at 110 or more. An old giant may grow by 100 in one go and its growth is printed, because a fix
often has to land inside one. Under a new name it is still the old giant, so splitting, moving
and renaming pass, as long as it does not more than double what it was over. The routes in a
router count on their own, a plain function inside another one is part of it.

`global` is counted and printed, and stops nobody.

A site that is right says why, in at least two words. A ticket number is not a reason. The words
may also stand between the `except` line and the first statement:

    except Exception:  # noqa: BLE001 - one bad file must not stop the other files

Those are counted too. More than 5 new ones need a line in the pull request text, which the
caller passes in the environment variable PR_BODY:

    LINT-EXCUSES: 7 every plugin runs in its own guard

Known limits: it cannot tell a true reason from an empty one, it does not follow an error into
another function, and one bad site may take the place of an old one (new ones are printed). It
follows a name for `Exception` only inside its own file, reads only files that end in .py, and
counts no statements outside functions.

Exit 0 is a pass, 1 is a pattern that grew, 2 means the gate could not judge. 2 is not a pass.
With --advise it says the same things as advice, marks the lines as warnings, and always exits 0.
"""

from __future__ import annotations

import argparse
import ast
import io
import os
import re
import subprocess
import sys
import tokenize
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

MAX_STATEMENTS = 100
#: How far past the limit a function may slip, so that three lines of guard pass.
SLACK = 10
#: How much an old giant may grow in one pull request.
MAX_GROWTH = 100
MAX_NEW_EXCUSES = 5
#: Naming this many general errors is `except Exception` in other words.
MANY = 6
QUIET, SIZE = "BLE001", "PLR0915"
#: ruff has four names for a quiet handler. A reason given for one is a reason for the place.
SAME = {QUIET: (QUIET, "E722", "S110", "S112"), SIZE: (SIZE,)}
GENERAL = {
    "ArithmeticError", "AssertionError", "AttributeError", "EnvironmentError", "ImportError", "IOError", "IndexError",
    "KeyError", "LookupError", "NameError", "NotImplementedError", "OSError", "RuntimeError", "TypeError", "ValueError",
}  # fmt: skip
NOQA = re.compile(r"#\s*noqa(?P<codes>\s*:\s*[A-Z]+[0-9]*(?:[\s,]+[A-Z]+[0-9]+)*)?", re.IGNORECASE)
#: Comments for tools. They are not a reason.
FOR_TOOLS = re.compile(
    r"\b(?:(?:type|ty):\s*ignore|(?:mypy|pyright|fmt|yapf|isort|ruff|flake8|pylint):\s*[\w-]+)(?:\[[^\]]*\]|[=:]\s*\S+)?"
    r"|pragma:\s*no\s*(?:cover|branch)|noinspection\s+\w+|nosec(?:\s+B\d+)*|nosemgrep\S*",
    re.IGNORECASE,
)
TICKET = re.compile(r"\w*[-#][\w#-]*\d[\w#-]*|\w*\d[\w]*[-#][\w#-]*|[A-Z]{2,}(?:-[A-Z0-9]+)+")
CJK = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]")
EXCUSES = re.compile(r"^[ \t>*`-]*LINT-EXCUSES:[ \t]*(\d{1,6})[ \t]+(\S.*)$", re.MULTILINE)
HUNK = re.compile(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@")

FUNCTION = (ast.FunctionDef, ast.AsyncFunctionDef)
SCOPE = (*FUNCTION, ast.ClassDef, ast.Lambda)
LOOP = (ast.For, ast.AsyncFor, ast.While)


class CannotJudge(Exception):
    """The gate has no answer. The caller must not read this as a pass."""


@dataclass(frozen=True)
class Site:
    path: str
    line: int
    code: str
    #: "plain", "bare" (an excuse without a reason) or "excused".
    state: str
    #: For a function: its name, and how many statements it is over the limit.
    name: str = ""
    over: int = 0

    @property
    def place(self) -> str:
        return f"{''.join(c if c.isprintable() else '?' for c in self.path)}:{self.line}"


# ---- what a reason is


def words(text: str) -> int:
    """How many words of a person are in this comment."""
    text = FOR_TOOLS.sub(" ", NOQA.sub(" ", text))
    count = 0
    for token in text.split():
        token = token.strip("#.,;:()[]{}<>\"'`!?/\\-\u2013\u2014")
        chinese = len(CJK.findall(token))
        if chinese:
            count += (chinese + 1) // 2
        elif not TICKET.fullmatch(token) and re.search(r"[^\W\d_]{2,}", token):
            count += 1
    return count


def state(comments: dict[int, str], header: range, first: int, code: str) -> str:
    """How a place answers for itself: the noqa on its header, and the words there or below it."""
    hits = [hit for line in header for hit in NOQA.finditer(comments.get(line, ""))]
    codes = [c for hit in hits for c in re.findall(r"[A-Z]+[0-9]*", (hit["codes"] or "").upper())]
    if not hits or (codes and not any(rule.startswith(c) for c in codes for rule in SAME[code])):
        return "plain"
    said = " ".join(comments.get(line, "") for line in range(header.start, max(header.stop, first)))
    return "excused" if codes and words(said) >= 2 else "bare"


# ---- what the code does with an error


def inside(body: Iterable[ast.AST], loops: bool = True) -> Iterator[tuple[ast.AST, bool]]:
    """Every node that runs here, and whether it sits in a loop of its own. Not inner functions."""
    todo = [(node, False) for node in body]
    while todo:
        node, in_loop = todo.pop()
        yield node, in_loop
        if not isinstance(node, SCOPE):
            todo += [(child, in_loop or isinstance(node, LOOP)) for child in ast.iter_child_nodes(node)]


def leaves(body: list[ast.stmt]) -> bool:
    """Some way through these statements goes on with the program, past whatever follows them."""
    return any(isinstance(node, ast.Return) or (isinstance(node, (ast.Continue, ast.Break)) and not in_loop)
               for node, in_loop in inside(body))  # fmt: skip


def all_is_well(leaving: ast.expr) -> bool:
    """An exit without a value, or with 0, tells the caller that nothing went wrong."""
    args = leaving.args if isinstance(leaving, ast.Call) else []
    return not args or (isinstance(args[0], ast.Constant) and not args[0].value)


def ends_in_raise(body: list[ast.stmt]) -> bool:
    last = body[-1]
    if isinstance(last, ast.If):
        return bool(last.orelse) and ends_in_raise(last.body) and ends_in_raise(last.orelse)
    if isinstance(last, (ast.With, ast.AsyncWith)):
        return ends_in_raise(last.body)
    if isinstance(last, ast.Try):
        if last.finalbody and ends_in_raise(last.finalbody):
            return True
        return ends_in_raise(last.orelse or last.body) and all(ends_in_raise(h.body) for h in last.handlers)
    if isinstance(last, ast.Expr) and isinstance(last.value, ast.Call):
        return ast.unparse(last.value.func) == "sys.exit" and not all_is_well(last.value)
    if isinstance(last, ast.Raise):
        what = last.exc.func if isinstance(last.exc, ast.Call) else last.exc
        return not (isinstance(what, ast.Name) and what.id == "SystemExit" and all_is_well(last.exc))
    return False


def always_raises(body: list[ast.stmt]) -> bool:
    return not leaves(body) and ends_in_raise(body)


def reports(body: list[ast.stmt]) -> bool:
    """One of these statements, whatever happens, tells somebody with the error attached."""
    for node in body:
        if leaves([node]):
            return False
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            call = node.value
            does = call.func.attr if isinstance(call.func, ast.Attribute) else ""
            info = any(k.arg == "exc_info" and not (isinstance(k.value, ast.Constant) and not k.value.value)
                       for k in call.keywords)  # fmt: skip
            if does in {"exception", "set_exception"} or (does in {"error", "warning", "critical"} and info):
                return True
    return False


class Names:
    """Which names in this file mean every error, and which mean contextlib.suppress."""

    def __init__(self, tree: ast.AST) -> None:
        self.every = {"Exception", "BaseException"}
        self.modules: set[str] = set()
        self.suppress: set[str] = set()
        assigned: list[tuple[str, ast.expr]] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                self.modules |= {a.asname or a.name for a in node.names if a.name == "contextlib"}
            elif isinstance(node, ast.ImportFrom) and node.module == "contextlib":
                self.suppress |= {a.asname or a.name for a in node.names if a.name == "suppress"}
            elif isinstance(node, (ast.Assign, ast.AnnAssign)) and node.value:
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                assigned += [(t.id, node.value) for t in targets if isinstance(t, ast.Name)]
        for _ in range(2):  # a name for a name
            for name, value in assigned:
                if isinstance(value, (ast.Name, ast.Attribute, ast.Tuple)) and self.catches_all(value):
                    self.every.add(name)
                if self.is_suppress(value):
                    self.suppress.add(name)

    def catches_all(self, node: ast.expr | None) -> bool:
        if node is None:
            return True
        parts = node.elts if isinstance(node, (ast.Tuple, ast.List)) else [node]
        parts = [p.value if isinstance(p, ast.Starred) else p for p in parts]
        if any(isinstance(p, (ast.Tuple, ast.List)) and self.catches_all(p) for p in parts):
            return True
        named = {p.attr if isinstance(p, ast.Attribute) and ast.unparse(p.value) == "builtins" else ast.unparse(p)
                 for p in parts}  # fmt: skip
        return bool(named & self.every) or len(named & GENERAL) >= MANY

    def is_suppress(self, node: ast.expr) -> bool:
        if isinstance(node, ast.Name):
            return node.id in self.suppress
        return isinstance(node, ast.Attribute) and node.attr == "suppress" and ast.unparse(node.value) in self.modules


# ---- how long a function is


def is_router(fn: ast.AST) -> bool:
    """It holds decorated functions, so it is a list of them and not one long job."""
    return isinstance(fn, FUNCTION) and any(isinstance(n, FUNCTION) and n.decorator_list for n, _ in inside(fn.body))


def functions(tree: ast.AST) -> Iterator[tuple[str, ast.FunctionDef | ast.AsyncFunctionDef]]:
    """Every function that counts on its own."""
    todo: list[tuple[str, ast.AST, bool]] = [("", tree, True)]
    while todo:
        prefix, node, alone = todo.pop()
        for child in ast.iter_child_nodes(node):
            name = f"{prefix}{getattr(child, 'name', '')}"
            if isinstance(child, FUNCTION):
                if alone:
                    yield name, child
                todo.append((name + ".", child, is_router(child)))
            elif isinstance(child, ast.ClassDef):
                todo.append((name + ".", child, True))
            else:
                todo.append((prefix, child, alone))


def statements(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> int:
    """Statements in this function, with those of the plain functions inside it."""
    router = is_router(fn)
    count, todo = 0, list(fn.body)
    while todo:
        node = todo.pop()
        count += 1
        if isinstance(node, FUNCTION):
            count += 0 if router else statements(node)
        elif not isinstance(node, ast.ClassDef):
            for name in ("body", "orelse", "finalbody", "handlers", "cases"):
                todo += getattr(node, name, [])
    return count


# ---- one file


def read(path: str, content: bytes) -> tuple[list[Site], int]:
    """Every site in one file, and how many names it makes global."""
    try:
        encoding = tokenize.detect_encoding(io.BytesIO(content).readline)[0]
        text = content.decode(encoding).replace("\r\n", "\n").replace("\r", "\n")
        tree = ast.parse(text)
        comments = {
            t.start[0]: t.string for t in tokenize.generate_tokens(io.StringIO(text).readline) if t.type == tokenize.COMMENT
        }
    except (SyntaxError, ValueError, LookupError, tokenize.TokenError, RecursionError) as exc:
        raise CannotJudge(f"{path} is not readable Python: {exc}") from exc
    names, sites = Names(tree), []
    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and names.catches_all(node.type):
            if always_raises(node.body) or reports(node.body):
                continue
            header = range(node.lineno, (node.type.end_lineno if node.type else node.lineno) + 1)
            sites.append(Site(path, node.lineno, QUIET, state(comments, header, node.body[0].lineno, QUIET)))
        elif isinstance(node, ast.Call) and names.is_suppress(node.func):
            if any(names.catches_all(a.value if isinstance(a, ast.Starred) else a) for a in node.args):
                header = range(node.lineno, node.end_lineno + 1)
                sites.append(Site(path, node.lineno, QUIET, state(comments, header, node.end_lineno, QUIET)))
    for name, fn in functions(tree):
        over = statements(fn) - MAX_STATEMENTS
        if over > 0:
            header = range(fn.lineno, max(fn.lineno, fn.body[0].lineno - 1) + 1)
            sites.append(Site(path, fn.lineno, SIZE, state(comments, header, fn.lineno, SIZE), name, over))
    return sorted(sites, key=lambda s: s.line), sum(len(n.names) for n in ast.walk(tree) if isinstance(n, ast.Global))


# ---- two commits


def git(repo: Path, *argv: str, given: bytes = b"") -> bytes:
    proc = subprocess.run(["git", "-C", str(repo), *argv], input=given, capture_output=True)
    if proc.returncode:
        raise CannotJudge(f"git {argv[0]}: {proc.stderr.decode('utf-8', 'replace').strip()}")
    return proc.stdout


def changed(repo: Path, base: str, head: str, paths: list[str], skip: list[str]) -> Iterator[tuple[str, str, str]]:
    """Every changed Python file with its content id on both sides, empty where there is none."""
    raw = git(repo, "diff", "--raw", "-z", "--no-renames", "--no-abbrev", base, head, "--", *paths)
    parts = raw.decode("utf-8", "surrogateescape").split("\0")
    for meta, path in zip(parts[::2], parts[1::2], strict=False):
        old_mode, new_mode, old, new, _ = meta.lstrip(":").split(" ")
        if path.endswith(".py") and not any(path == s or path.startswith(s.rstrip("/") + "/") for s in skip):
            # 100 is a plain file. A link or a submodule has no Python of its own.
            yield path, old if old_mode.startswith("100") else "", new if new_mode.startswith("100") else ""


def contents(repo: Path, ids: set[str]) -> dict[str, bytes]:
    """The files with these content ids, from one git process."""
    out, found = io.BytesIO(git(repo, "cat-file", "--batch", given="".join(f"{i}\n" for i in ids).encode())), {}
    while head := out.readline().split():
        if len(head) != 3:
            raise CannotJudge(f"git cat-file: {b' '.join(head).decode()}")
        found[head[0].decode()] = out.read(int(head[2]))
        out.read(1)
    return found


def added_lines(repo: Path, base: str, head: str, path: str) -> set[int]:
    out = git(repo, "diff", "-U0", "--text", "--no-renames", "--no-ext-diff", base, head, "--", path)
    lines: set[int] = set()
    for hit in filter(None, map(HUNK.match, out.decode("utf-8", "replace").split("\n"))):
        lines |= set(range(int(hit[1]), int(hit[1]) + int(hit[2] or 1)))
    return lines


def say(site: Site, text: str, advise: bool) -> None:
    print(f"{site.place} {site.code}: {text}")
    if os.environ.get("GITHUB_ACTIONS") == "true":
        esc = str.maketrans({"%": "%25", ",": "%2C", ":": "%3A"})
        print(f"::{'warning' if advise else 'error'} file={site.place.rpartition(':')[0].translate(esc)},line={site.line}::{site.code}: {text.replace('%', '%25')}")


def told(body: str) -> int:
    """The number in the LINT-EXCUSES line, if a reader can see it and it says why."""
    seen = re.sub(r"<!--.*?(?:-->|\Z)", " ", body.replace("\r", ""), flags=re.DOTALL)
    return max((int(n) for n, why in EXCUSES.findall(seen) if words(re.sub(r"<[^>]*>?", " ", why)) >= 2), default=0)


def judge(
    repo: Path, base: str, head: str, paths: list[str], skip: list[str], body: str, advise: bool = False
) -> int:
    stops = "ADVICE" if advise else "STOP"
    for path in paths:
        if not git(repo, "ls-tree", head, "--", path) and not git(repo, "ls-tree", base, "--", path):
            raise CannotJudge(f"there is no {path} in either commit")
    before: list[Site] = []
    after: list[Site] = []
    fresh: set[tuple[str, int]] = set()
    made_global = was_global = 0
    files = [(path, old.strip("0") and old, new.strip("0") and new) for path, old, new in changed(repo, base, head, paths, skip)]
    content = contents(repo, {i for _, old, new in files for i in (old, new) if i})
    for path, old, new in files:
        now: list[Site] = []
        added: set[int] = set()
        if new:
            now, n = read(path, content[new])
            made_global += n
        if now:
            added = added_lines(repo, base, head, path)
            fresh |= {(path, line) for line in added}
        after += now
        if old:
            try:
                was, n = read(path, content[old])
                was_global += n
            except CannotJudge as exc:
                print(f"note: {exc}. That is the old side, so only the changed lines are judged")
                was = [s for s in now if s.line not in added]
            before += was

    def places(sites: list[Site], *states: str) -> list[Site]:
        return [s for s in sites if s.state in states]

    quiet = [[s for s in places(side, "plain", "bare") if s.code == QUIET] for side in (before, after)]
    long = [[s for s in places(side, "plain", "bare") if s.code == SIZE] for side in (before, after)]
    over = [sum(s.over for s in side) for side in long]
    print(f"pattern gate: {len(files)} changed Python files in {' '.join(paths)}")
    print(f"  {QUIET} errors that nobody hears about: {len(quiet[0])} before, {len(quiet[1])} after")
    print(f"  {SIZE} statements over {MAX_STATEMENTS} in one function: {over[0]} before, {over[1]} after")
    print(f"  names made global: {was_global} before, {made_global} after (counted only)")
    stop = False

    new_quiet = [s for s in quiet[1] if (s.path, s.line) in fresh]
    if len(quiet[1]) > len(quiet[0]):
        stop = True
        print(f"{stops} {QUIET} grew by {len(quiet[1]) - len(quiet[0])}:")
        for s in new_quiet or quiet[1]:
            if s.state == "bare":
                say(s, f"the excuse gives no reason. Write it in words: # noqa: {QUIET} - ...", advise)
            else:
                say(s, "catches every error and nobody hears about it. Name the error you expect, let it reach the "
                       f"caller, or use log.exception(...). If it is right, say why: # noqa: {QUIET} - ...", advise)  # fmt: skip
    elif new_quiet:
        print("new ones, in the place of old ones:")
        for s in new_quiet:
            print(f"  {s.place} {QUIET}")

    # Where two giants share a name, the larger one stands for it.
    was_over, now_over = (
        {(s.path, s.name): s.over for s in sorted(side, key=lambda s: s.over) if s.code == SIZE} for side in (before, after)
    )
    grown = [(s, s.over - was_over[s.path, s.name]) for s in after if s.over > was_over.get((s.path, s.name), s.over)]
    giants = [s for s, more in grown if more > MAX_GROWTH and s.state != "excused"]
    # What old giants gave up. A giant with a new name may take that place, and grow like an old one.
    room = sorted((s.over - now_over.get((s.path, s.name), 0) for s in long[0]), reverse=True)
    for s in sorted((s for s in long[1] if (s.path, s.name) not in was_over), key=lambda s: -s.over):
        fits = (i for i, free in enumerate(room) if 0 < free and s.over <= free + min(max(free, SLACK), MAX_GROWTH))
        place = next(fits, None)
        if place is not None:
            room[place] = max(0, room[place] - s.over)
        elif s.over >= SLACK:
            giants.append(s)
    if giants:
        stop = True
        print(f"{stops} {SIZE} new giants, or an old one that grew by more than {MAX_GROWTH}:")
        for s in giants:
            say(s, f"{s.name} has {s.over + MAX_STATEMENTS} statements. Move one step out into its own function. "
                   f"If it is right, say why: # noqa: {SIZE} - ...", advise)  # fmt: skip
    for s, more in grown:
        if s not in giants:
            print(f"  old giant, counted only: {s.place} {s.name} has {s.over + MAX_STATEMENTS} statements, {more} more")

    # Giving a reason to an old bare excuse is an improvement, not a new site.
    settled = max(0, len(places(before, "bare")) - len(places(after, "bare")))
    excuses = len(places(after, "excused")) - len(places(before, "excused")) - settled
    if excuses > 0:
        print(f"{excuses} new excused, {MAX_NEW_EXCUSES} are free:")
        for s in places(after, "excused"):
            if (s.path, s.line) in fresh:
                print(f"  {s.place} {s.code}")
        if excuses > MAX_NEW_EXCUSES and told(body) < excuses:
            stop = True
            print(f"{stops} {excuses} new excused. Handle some of them, or say in the pull request text why there are so "
                  f"many, on a line that starts with LINT-EXCUSES: {excuses}")  # fmt: skip
    if stop:
        return 1
    print("ok: no pattern grew")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--base", default="HEAD^1")
    ap.add_argument("--head", default="HEAD")
    ap.add_argument("--skip", action="append", default=[], help="a folder that is generated")
    ap.add_argument("--advise", action="store_true", help="say it, and exit 0 all the same")
    ap.add_argument("paths", nargs="+")
    a = ap.parse_args(argv)
    try:
        code = judge(Path(a.repo), a.base, a.head, a.paths, a.skip, os.environ.get("PR_BODY", ""), a.advise)
    except CannotJudge as exc:
        print(f"{'ADVICE' if a.advise else 'STOP'} the gate could not judge: {exc}")
        code = 2
    if code and a.advise:
        print("Advice only. This check stops nobody.")
        return 0
    return code


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="backslashreplace")
    sys.exit(main())
