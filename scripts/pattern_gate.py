#!/usr/bin/env python3
"""pattern_gate - a pull request may not add more of a bad pattern than it takes away.

    python3 scripts/pattern_gate.py --base HEAD^1 --head HEAD packages apps

Agents copy the pattern a repo shows them most. This compares two commits and fails when a
pattern grew. Old sites never fail anybody, moving code never fails, and no list is stored.

What stops a pull request:

    BLE001        catches every error (also `contextlib.suppress(Exception)`, which ruff misses)
    E722          the bare `except:`
    S110 S112     catches an error and does nothing
    PLR0915       a function of more than 100 statements. Functions inside it count on their own,
                  so a router that holds forty short routes is a short function

PLW0603 (`global`) is counted and printed, and never stops anything.

A handler that always raises passes: the caller hears about it. A site that is right says why,
on its own line. At least two words, a ticket number is not one:

    except Exception:  # noqa: BLE001 - one bad file must not stop the other files

Such sites are counted too. More than 5 new ones need a line in the pull request text, which
the caller passes in the PR_BODY environment variable:

    LINT-EXCUSES: 7 every plugin runs in its own guard

Exit 0 is a pass, 1 is a pattern that grew, 2 means the gate could not judge. 2 is not a pass.
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

#: One version everywhere. Another one counts differently.
RUFF_VERSION = "0.17.6"
MAX_STATEMENTS = 100
MAX_NEW_EXCUSES = 5
COUNTED_ONLY = {"PLW0603"}
ADVICE = {
    "BLE001": "catches every error. Name the error you expect, raise it again, or use log.exception(...)",
    "E722": "catches every error, also Ctrl-C. Name the error you expect",
    "S110": "catches an error and hides it. Handle it, or let it reach the caller",
    "S112": "catches an error and skips the item without a word. Count it or report it",
    "PLR0915": f"has more than {MAX_STATEMENTS} statements. Move one step out into its own function",
    "PLW0603": "changes a global",
}
BROAD = {"Exception", "BaseException"}
NOQA = re.compile(
    r"#\s*noqa(?P<codes>\s*:\s*[A-Z]+[0-9]*(?:[\s,]+[A-Z]+[0-9]+)*)?(?P<rest>.*)$", re.IGNORECASE
)
#: Comments for tools. They are not a reason.
FOR_TOOLS = re.compile(
    r"#\s*(?:type:\s*ignore(?:\[[^\]]*\])?|pragma:\s*no\s*(?:cover|branch)|pylint:\s*\S+)", re.IGNORECASE
)
WORD = re.compile(r"[^\W\d_]{2,}")
EXCUSES = re.compile(r"^[ \t]*LINT-EXCUSES:[ \t]*(\d+)[ \t]+(\S.*)$", re.MULTILINE)
HUNK = re.compile(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@")


class CannotJudge(Exception):
    """The gate has no answer. The caller must not read this as a pass."""


@dataclass(frozen=True)
class Site:
    path: str
    line: int
    code: str
    #: "plain", "bare" (an excuse without a reason) or "excused".
    state: str


@dataclass
class Side:
    sites: list[Site] = field(default_factory=list)

    def stopped(self) -> Counter[str]:
        return Counter(s.code for s in self.sites if s.state != "excused")

    def places(self, state: str) -> set[tuple[str, int]]:
        """One `except` can break two rules. It is still one place."""
        return {(s.path, s.line) for s in self.sites if s.state == state and s.code not in COUNTED_ONLY}


def has_reason(text: str) -> bool:
    return len(WORD.findall(text)) >= 2


def excuse(line: str, code: str) -> str:
    """How this source line answers for `code`: plain, bare or excused."""
    hit = NOQA.search(line)
    if not hit:
        return "plain"
    codes = re.findall(r"[A-Z]+[0-9]*", (hit["codes"] or "").upper())
    if codes and not any(code.startswith(c) for c in codes):
        return "plain"
    before = FOR_TOOLS.sub("", line[: hit.start()])
    before = before[before.index("#") :] if "#" in before else ""
    return "excused" if codes and (has_reason(hit["rest"]) or has_reason(before)) else "bare"


def git(repo: Path, *argv: str, data: bytes | None = None) -> bytes:
    proc = subprocess.run(["git", "-C", str(repo), *argv], input=data, capture_output=True)
    if proc.returncode:
        raise CannotJudge(f"git {argv[0]}: {proc.stderr.decode('utf-8', 'replace').strip()}")
    return proc.stdout


def changed(repo: Path, base: str, head: str, paths: list[str], skip: list[str]) -> list[dict[str, str]]:
    """Every changed Python file with its content id on both sides."""
    raw = git(repo, "diff", "--raw", "-z", "--no-renames", "--no-abbrev", base, head, "--", *paths)
    parts = raw.decode("utf-8", "surrogateescape").split("\0")
    rows = []
    for meta, path in zip(parts[::2], parts[1::2], strict=False):
        old_mode, new_mode, old, new, _ = meta.lstrip(":").split(" ")
        if not path.endswith(".py") or any(path == s or path.startswith(s.rstrip("/") + "/") for s in skip):
            continue
        # 100 is a plain file. A link or a submodule has no Python of its own.
        old, new = old if old_mode.startswith("100") else "", new if new_mode.startswith("100") else ""
        rows.append({"path": path, "old": old, "new": new})
    return rows


def blob(repo: Path, sha: str) -> bytes:
    return git(repo, "cat-file", "blob", sha)


def statements(fn: ast.AST) -> int:
    """Statements of this function alone. ruff adds those of the functions inside it."""
    count, todo = 0, list(fn.body)
    while todo:
        node = todo.pop()
        count += 1
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        for name in ("body", "orelse", "finalbody", "handlers", "cases"):
            todo += getattr(node, name, [])
    return count


def long_functions(tree: ast.AST) -> list[int]:
    defs = (n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)))
    return [n.lineno for n in defs if statements(n) > MAX_STATEMENTS]


def always_raises(body: list[ast.stmt]) -> bool:
    """No way through these statements but an error."""
    todo: list[ast.AST] = list(body)
    while todo:
        node = todo.pop()
        if isinstance(node, (ast.Return, ast.Continue, ast.Break)):
            return False
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            todo += ast.iter_child_nodes(node)
    last = body[-1]
    if isinstance(last, ast.If):
        return bool(last.orelse) and always_raises(last.body) and always_raises(last.orelse)
    return isinstance(last, ast.Raise)


def loud_handlers(tree: ast.AST) -> set[int]:
    """Lines on which a handler starts that always raises."""
    lines: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and always_raises(node.body):
            lines |= set(range(node.lineno, (node.type.end_lineno if node.type else node.lineno) + 1))
    return lines


def blind_suppress(tree: ast.AST) -> list[int]:
    """Lines of `contextlib.suppress(Exception)`, under any name it was imported as."""
    modules, names = set(), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules |= {a.asname or a.name for a in node.names if a.name == "contextlib"}
        elif isinstance(node, ast.ImportFrom) and node.module == "contextlib":
            names |= {a.asname or a.name for a in node.names if a.name == "suppress"}
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        ours = (isinstance(f, ast.Name) and f.id in names) or (
            isinstance(f, ast.Attribute)
            and f.attr == "suppress"
            and isinstance(f.value, ast.Name)
            and f.value.id in modules
        )
        if ours and any(isinstance(n, ast.Name) and n.id in BROAD for a in node.args for n in ast.walk(a)):
            found.append(node.lineno)
    return found


def lint(ruff: str, files: dict[str, bytes]) -> Side:
    """Every site in these files, excused or not."""
    side = Side()
    if not files:
        return side
    with tempfile.TemporaryDirectory(prefix="pattern-gate-") as tmp:
        root = Path(tmp).resolve()
        for path, content in files.items():
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        proc = subprocess.run(
            [ruff, "check", ".", "--isolated", "--no-cache", "--ignore-noqa", "--no-respect-gitignore",
             "--target-version", "py313", "--select", ",".join(c for c in ADVICE if c != "PLR0915"),
             "--output-format", "json"],
            cwd=root, capture_output=True,
        )  # fmt: skip
        if proc.returncode not in (0, 1):
            raise CannotJudge(f"ruff stopped: {proc.stderr.decode('utf-8', 'replace').strip()}")
        try:
            rows = json.loads(proc.stdout)
        except ValueError as exc:
            raise CannotJudge(f"ruff gave no readable answer: {exc}") from exc
        hits: list[tuple[str, int, str]] = []
        for row in rows:
            path = Path(row["filename"]).resolve().relative_to(root).as_posix()
            if row["code"] not in ADVICE:
                raise CannotJudge(f"{path}:{row['location']['row']} is not readable Python: {row['message']}")
            hits.append((path, row["noqa_row"] or row["location"]["row"], row["code"]))
    for path, content in files.items():
        try:
            tree = ast.parse(content)
        except (SyntaxError, ValueError) as exc:
            raise CannotJudge(f"{path} is not readable Python: {exc}") from exc
        loud = loud_handlers(tree)
        hits = [h for h in hits if not (h[0] == path and h[1] in loud and h[2] in ("BLE001", "E722"))]
        hits += [(path, n, "BLE001") for n in blind_suppress(tree)]
        hits += [(path, n, "PLR0915") for n in long_functions(tree)]
    lines = {p: c.decode("utf-8", "replace").split("\n") for p, c in files.items()}
    for path, n, code in sorted(hits):
        side.sites.append(Site(path, n, code, excuse(lines[path][n - 1], code)))
    return side


def added_lines(repo: Path, base: str, head: str, path: str) -> set[int]:
    out = git(repo, "diff", "-U0", "--no-renames", "--no-ext-diff", base, head, "--", path)
    lines: set[int] = set()
    for row in out.decode("utf-8", "replace").splitlines():
        hit = HUNK.match(row)
        if hit:
            start, count = int(hit[1]), int(hit[2] or 1)
            lines |= set(range(start, start + count))
    return lines


def find_ruff() -> str:
    ruff = os.environ.get("RUFF", "ruff")
    try:
        out = subprocess.run([ruff, "--version"], capture_output=True, text=True)
    except OSError as exc:
        raise CannotJudge(f"ruff is missing: pip install ruff=={RUFF_VERSION}") from exc
    if out.returncode or out.stdout.split()[1:2] != [RUFF_VERSION]:
        raise CannotJudge(f"needs ruff {RUFF_VERSION}, found {out.stdout.strip() or 'nothing'}")
    return ruff


def say(site: Site, text: str, level: str) -> None:
    print(f"{site.path}:{site.line} {site.code}: {text}")
    if os.environ.get("GITHUB_ACTIONS") == "true":
        esc = str.maketrans({"%": "%25", "\r": "%0D", "\n": "%0A"})
        where = site.path.translate(esc).replace(",", "%2C").replace(":", "%3A")
        print(f"::{level} file={where},line={site.line}::{(site.code + ': ' + text).translate(esc)}")


def judge(repo: Path, base: str, head: str, paths: list[str], skip: list[str], body: str) -> int:
    ruff = find_ruff()
    for rev in (base, head):
        git(repo, "rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}")
    for path in paths:
        if not git(repo, "ls-tree", head, "--", path) and not git(repo, "ls-tree", base, "--", path):
            raise CannotJudge(f"there is no {path} in either commit")
    rows = changed(repo, base, head, paths, skip)
    before = lint(ruff, {r["path"]: blob(repo, r["old"]) for r in rows if r["old"].strip("0")})
    after = lint(ruff, {r["path"]: blob(repo, r["new"]) for r in rows if r["new"].strip("0")})
    old, new = before.stopped(), after.stopped()
    grew = {c: new[c] - old[c] for c in ADVICE if new[c] > old[c]}
    stops = {c: n for c, n in grew.items() if c not in COUNTED_ONLY}

    print(f"pattern gate: {len(rows)} changed Python files in {' '.join(paths)}")
    for code in ADVICE:
        if old[code] or new[code]:
            note = " (counted only)" if code in COUNTED_ONLY else ""
            print(f"  {code}: {old[code]} before, {new[code]} after{note}")

    touched = {r["path"]: added_lines(repo, base, head, r["path"]) for r in rows if r["new"].strip("0")}
    fresh = [s for s in after.sites if s.line in touched[s.path]]
    old_per_file = Counter((s.path, s.code) for s in before.sites)
    new_per_file = Counter((s.path, s.code) for s in after.sites)
    for code, n in stops.items():
        print(f"STOP {code} grew by {n}:")
        mine = [s for s in fresh if s.code == code and s.state != "excused"]
        # A function can cross the limit while its first line stays as it was.
        mine = mine or [
            s for s in after.sites
            if s.code == code and s.state != "excused" and new_per_file[s.path, code] > old_per_file[s.path, code]
        ]  # fmt: skip
        for s in mine:
            why = "the excuse gives no reason" if s.state == "bare" else ADVICE[code]
            say(s, f"{why}. If it is right: # noqa: {code} - why", "error")

    # Giving a reason to an old bare excuse is an improvement, not a new site.
    settled = max(0, len(before.places("bare")) - len(after.places("bare")))
    excuses = len(after.places("excused")) - len(before.places("excused")) - settled
    too_many = False
    if excuses > 0:
        print(f"{excuses} new excused sites, {MAX_NEW_EXCUSES} are free:")
        for s in fresh:
            if s.state == "excused" and s.code not in COUNTED_ONLY:
                print(f"  {s.path}:{s.line} {s.code}")
        told = max((int(n) for n, why in EXCUSES.findall(body.replace("\r", "")) if has_reason(why)), default=0)
        too_many = excuses > MAX_NEW_EXCUSES and told < excuses
        if too_many:
            print(
                f"STOP {excuses} new excused sites. Handle some, or add this line to the pull request text: "
                f"LINT-EXCUSES: {excuses} <why so many>"
            )
    if stops or too_many:
        return 1
    print("ok: no pattern grew")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--base", default="HEAD^1")
    ap.add_argument("--head", default="HEAD")
    ap.add_argument("--skip", action="append", default=[], help="a folder that is generated")
    ap.add_argument("paths", nargs="+")
    a = ap.parse_args(argv)
    try:
        return judge(Path(a.repo), a.base, a.head, a.paths, a.skip, os.environ.get("PR_BODY", ""))
    except CannotJudge as exc:
        print(f"STOP the gate could not judge: {exc}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
