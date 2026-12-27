#!/usr/bin/env python3
"""Report generated-rule drift vs netie_init.py. Report only; never writes a product repo.

Public HTTPS only. Private remotes are skipped. Re-stamping waits until dms#1142,
Cortex#627 and netie-control#30 are decided.

    python3 scripts/rule_drift.py
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from netie_init import BEGIN, END, _block, _cursor_rule, _readme_block

#: Product name -> public GitHub slug. Private remotes are omitted on purpose.
PUBLIC = {
    "Cortex": "Netie-AI/Cortex",
    "DMS": "Netie-AI/dms",
    "OpenVault": "Netie-AI/OpenVault",
    "Space": "Netie-AI/Space",
    "Pointer": "Netie-AI/Pointer",
    "Constructor": "Netie-AI/constructor",
    "Control": "Netie-AI/netie-control",
}

TARGETS = (
    ("CLAUDE.md", "block"),
    ("AGENTS.md", "block"),
    ("README.md", "readme"),
    (".cursor/rules/netie-system.mdc", "mdc"),
)


def _norm(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def expected(product: str, kind: str) -> str:
    if kind == "block":
        return _block(product)
    if kind == "readme":
        return _readme_block(product)
    return _cursor_rule(product)


def extract_block(text: str) -> str | None:
    if BEGIN not in text or END not in text:
        return None
    _, _, rest = text.partition(BEGIN)
    body, _, _ = rest.partition(END)
    return BEGIN + body + END


def compare(product: str, rel: str, kind: str, got: str | None) -> str | None:
    want = _norm(expected(product, kind))
    if got is None:
        return f"{product} {rel}: missing"
    got = _norm(got)
    sample = extract_block(got) if kind != "mdc" else got
    if kind != "mdc" and sample is None:
        return f"{product} {rel}: no generated block"
    if _norm(sample or "") != want:
        return f"{product} {rel}: drifted from netie_init.py"
    return None


def check_dir(repo: Path, product: str) -> list[str]:
    """Compare a local tree. Does not write."""
    rows: list[str] = []
    for rel, kind in TARGETS:
        path = repo / rel
        got = path.read_text(encoding="utf-8") if path.is_file() else None
        hit = compare(product, rel, kind, got)
        if hit:
            rows.append(hit)
    return rows


def raw_url(slug: str, branch: str, rel: str) -> str:
    return f"https://raw.githubusercontent.com/{slug}/{branch}/{rel}"


def default_branch(slug: str) -> str | None:
    url = f"https://api.github.com/repos/{slug}"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Netie-rule-drift", "Accept": "application/vnd.github+json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, json.JSONDecodeError, TimeoutError, ValueError):
        return None
    branch = data.get("default_branch") if isinstance(data, dict) else None
    return branch if isinstance(branch, str) and branch else None


def fetch(slug: str, rel: str, branch: str) -> tuple[int, str | None]:
    req = urllib.request.Request(raw_url(slug, branch, rel), headers={"User-Agent": "Netie-rule-drift"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        return exc.code, None
    except urllib.error.URLError as exc:
        return 0, str(exc.reason)


def check_public() -> list[str]:
    rows: list[str] = []
    for product, slug in PUBLIC.items():
        branch = default_branch(slug)
        if not branch:
            rows.append(f"{product}: default branch unknown, skipped")
            continue
        for rel, kind in TARGETS:
            status, body = fetch(slug, rel, branch)
            if status in (401, 403):
                rows.append(f"{product} {rel}: not public, skipped")
                continue
            if status == 0:
                rows.append(f"{product} {rel}: unreachable, skipped")
                continue
            if status == 404:
                rows.append(f"{product} {rel}: missing")
                continue
            if status != 200 or body is None:
                rows.append(f"{product} {rel}: HTTP {status}, skipped")
                continue
            hit = compare(product, rel, kind, body)
            if hit:
                rows.append(hit)
    return rows


def _emit(rows: list[str]) -> None:
    on_ci = os.environ.get("GITHUB_ACTIONS") == "true"
    if not rows:
        print("ok no generated-rule drift on public remotes")
        return
    print(f"{len(rows)} drift reports (report only; do not re-stamp)")
    for row in rows:
        print(row)
        if on_ci:
            print(f"::warning title=rule drift::{row}")


def main(argv: list[str] | None = None) -> int:
    del argv
    _emit(check_public())
    return 0


if __name__ == "__main__":
    sys.exit(main())
