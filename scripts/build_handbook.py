#!/usr/bin/env python3
"""Render the estate to a static site (wiki.netie.ai). The repo is the source. Nobody edits the site.

    python3 scripts/build_handbook.py validate     # handbook page rules, no dependencies
    python3 scripts/build_handbook.py assemble     # write build/handbook/ (docs tree + mkdocs.yml)
    python3 scripts/build_handbook.py build        # assemble, then mkdocs build -> build/handbook/site

`build` needs `pip install mkdocs-material`. The other two are stdlib only.
See docs/decisions/DR-0003-services-line-handbook-and-rendered-site.md.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "handbook"
COMPANY = "docs/company"
STATUSES = ("draft", "in use")
DATED_NAME = re.compile(r"\d{4}-\d{2}-\d{2}")
# The honesty subset of exposure's claims_deny.json. The full list also blocks words a
# deployment guide needs (for example "inference server"), so the handbook uses only these.
# test_handbook.py asserts every phrase here is still in the Exposure list.
HANDBOOK_DENY = (
    "ex-huawei", "ex huawei", "former huawei",
    "iso 27001 certified", "iso 42001 certified", "soc 2 certified",
    "our clients include", "trusted by", "guaranteed roi",
    "techcorp", "zero wrong", "zero errors",
)

# Headings in SIMULATIONS.md that describe no invented deal. Every other heading must say SIMULATION.
SIM_PLAIN_HEADINGS = ("Gap register", "What is measured and what is assumed", "Sources")

# (section title, [glob relative to repo root]). Order is the site nav order.
SECTIONS: list[tuple[str, list[str]]] = [
    ("Constitution", ["NETIE.md", "STATUS.md"]),
    ("Company handbook", [f"{COMPANY}/*.md"]),
    ("Why (white papers)", ["White Paper - Why/WP-*.md"]),
    ("Products (PRDs)", ["Software Blueprint/*/PRD-*.md"]),
    ("Architecture (TAS)", ["TAS/*.md"]),
    ("Decisions", ["docs/decisions/DR-*.md"]),
    ("Operating rules", ["Internal/Rules/*.md", "Internal/Workflow/*.md", "Internal/Agents/*.md"]),
    ("Ecosystem", ["ecosystem/ECOSYSTEM.md", "ecosystem/ESTATE-ONTOLOGY.md", "exposure/README.md", "exposure/AGENTS.md"]),
    ("Research snapshots (archive)", ["docs/bin/research-*/*.md"]),
]


def sources() -> list[tuple[str, list[Path]]]:
    out: list[tuple[str, list[Path]]] = []
    for title, globs in SECTIONS:
        files: list[Path] = []
        for pattern in globs:
            found = sorted(ROOT.glob(pattern))
            # README first inside a folder, so it reads as the section front page.
            found.sort(key=lambda p: (p.name != "README.md", p.name))
            files.extend(p for p in found if p.is_file())
        out.append((title, files))
    return out


def page_title(path: Path) -> str:
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return path.stem


def _denied(text: str) -> list[str]:
    """Exposure's matcher and negation rule, narrowed to HANDBOOK_DENY."""
    sys.path.insert(0, str(ROOT / "exposure" / "src"))
    try:
        from netie_exposure.claims import find_denied
    finally:
        sys.path.pop(0)
    return [p for p in find_denied(text) if p in HANDBOOK_DENY]


def validate_page(path: Path) -> list[str]:
    """Rules for one docs/company page. Returns a list of problems, empty when clean."""
    problems: list[str] = []
    name = path.name
    lines = path.read_text(encoding="utf-8").splitlines()
    head = lines[:8]
    if DATED_NAME.search(name):
        problems.append(f"{name}: dated filename (a snapshot belongs in docs/bin/)")
    if not lines or not lines[0].startswith("# "):
        problems.append(f"{name}: first line must be a '# ' title")
    if not any(re.match(r"^Owner: \S", ln) for ln in head):
        problems.append(f"{name}: missing 'Owner: <hat>' line in the first 8 lines")
    status = [ln.split(":", 1)[1].strip().rstrip(".") for ln in head if ln.startswith("Status:")]
    if not status or status[0] not in STATUSES:
        problems.append(f"{name}: 'Status:' must be one of {STATUSES}")
    for phrase in _denied("\n".join(lines)):
        problems.append(f"{name}: denied claim {phrase!r}")
    if name == "SIMULATIONS.md":
        for ln in lines:
            if ln.startswith("## ") and "SIMULATION" not in ln and ln[3:].strip() not in SIM_PLAIN_HEADINGS:
                problems.append(f"{name}: heading {ln!r} must say SIMULATION")
    return problems


def validate(company_dir: Path | None = None) -> list[str]:
    base = company_dir or (ROOT / COMPANY)
    pages = sorted(base.glob("*.md"))
    problems: list[str] = []
    if not (base / "README.md").is_file():
        problems.append(f"{base.name}: README.md is required as the handbook front page")
    for page in pages:
        problems.extend(validate_page(page))
    return problems


def _commit() -> str:
    proc = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True)
    return proc.stdout.strip() or "unknown"


def assemble(out: Path = OUT) -> dict[str, object]:
    """Copy governed docs into out/docs (same relative paths, so relative links hold) and write mkdocs.yml."""
    docs = out / "docs"
    if docs.exists():
        shutil.rmtree(docs)
    docs.mkdir(parents=True)
    nav: list[dict[str, object]] = [{"Home": "index.md"}]
    index = [
        "# Netie",
        "",
        "This site is generated from the `Netie-AI/Netie` repository. Nobody edits it by hand.",
        "To change a page, change the file it names and merge. The next build replaces the site.",
        "",
        f"Built from commit `{_commit()}`.",
        "",
    ]
    count = 0
    for title, files in sources():
        if not files:
            continue
        entries: list[dict[str, str]] = []
        index += [f"## {title}", ""]
        for src in files:
            rel = src.relative_to(ROOT).as_posix()
            dest = docs / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest)
            label = page_title(src)
            entries.append({label: rel})
            index.append(f"- [{label}]({rel.replace(' ', '%20')})")
            count += 1
        index.append("")
        nav.append({title: entries})
    (docs / "index.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    config = {
        "site_name": "Netie",
        "site_url": "https://wiki.netie.ai/",
        "site_description": "The Netie estate, rendered from the repository.",
        "repo_url": "https://github.com/Netie-AI/Netie",
        "edit_uri": "blob/main/",
        "copyright": f"Generated from Netie-AI/Netie at {_commit()}. The repository is the source.",
        "docs_dir": "docs",
        "site_dir": "site",
        "theme": {"name": "material", "features": ["navigation.sections", "navigation.top", "search.suggest", "content.action.view"]},
        "markdown_extensions": ["tables", "admonition", {"toc": {"permalink": True}}],
        "nav": nav,
    }
    # JSON is valid YAML. No YAML library needed to write it.
    (out / "mkdocs.yml").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    return {"pages": count, "sections": len(nav) - 1, "out": str(out)}


def build(out: Path = OUT) -> int:
    info = assemble(out)
    proc = subprocess.run(
        [sys.executable, "-m", "mkdocs", "build", "--clean", "-f", str(out / "mkdocs.yml")],
        cwd=out, capture_output=True, text=True,
    )
    warnings = [ln for ln in proc.stderr.splitlines() if ln.startswith("WARNING")]
    print(f"pages={info['pages']} sections={info['sections']} mkdocs_exit={proc.returncode} warnings={len(warnings)}")
    for ln in warnings[:40]:
        print(ln)
    if proc.returncode != 0:
        print(proc.stderr[-2000:])
    return proc.returncode


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else "validate"
    if cmd == "validate":
        problems = validate()
        for row in problems:
            print(row)
        print("FAIL" if problems else f"ok {len(list((ROOT / COMPANY).glob('*.md')))} handbook pages")
        return 1 if problems else 0
    if cmd == "assemble":
        print(json.dumps(assemble()))
        return 0
    if cmd == "build":
        problems = validate()
        if problems:
            for row in problems:
                print(row)
            print("FAIL: handbook pages are not clean, site not built")
            return 1
        return build()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
