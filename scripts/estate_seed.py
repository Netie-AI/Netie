#!/usr/bin/env python3
"""Seed the company database: taxonomy, products, and this repo's own governed documents.

    python3 scripts/estate_seed.py summary     # what the seed contains, by label
    python3 scripts/estate_seed.py sql         # idempotent SQL for PostgreSQL or SQLite

The first content of the knowledge base is the estate itself: the constitution, the PRDs,
the decision records, the handbook. Those are already public, so they go into the
collection `netie-public`. The collection `netie` (internal floor) starts empty.

Labels here are decided by path rules, not by a model: the folder a governed document
lives in already says what it is. Each rule label still goes through `decide_labels`, so
the seed and a model follow the same contract. No model is called.
"""

from __future__ import annotations

import re
import sqlite3
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_handbook as hb  # noqa: E402
import estate_ontology as eo  # noqa: E402

REPO = "https://github.com/Netie-AI/Netie"
SOURCE = "repo-netie"
DECIDER = f"rule:auto>={eo.AUTO_APPLY:.2f}"
SEED_AT = "seed"  # the seed is not an event in time. Real arrivals carry a timestamp.

COLLECTIONS = (
    ("netie-public", "Netie published documents", "founder", "public"),
    ("netie", "Netie company records", "founder", "internal"),
)

# facet -> (name, description). Names are data: a person adds to this list, a model cannot.
TAXONOMY: dict[str, tuple[tuple[str, str], ...]] = {
    "doc_type": (
        ("constitution", "The one file everything else is downstream of"),
        ("status", "What is true in a repo now"),
        ("white-paper", "Why the world needs this"),
        ("prd", "Press release, questions, out of scope, success assertion"),
        ("tas", "Technical architecture of one product"),
        ("decision-record", "One irreversible choice and why"),
        ("operating-rule", "How the estate works: documents, agents, workflow"),
        ("handbook-page", "How the company sells, delivers and stays legal"),
        ("research-snapshot", "Dated research. Provenance, not current truth"),
        ("generated-reference", "Written by a script from another source"),
        ("readme", "Front door of a package"),
        ("contract", "Signed agreement"),
        ("proposal", "Offer to a buyer"),
        ("statement-of-work", "Scope, acceptance and fee for one phase"),
        ("meeting-minutes", "What was said and decided"),
        ("invoice", "Request for payment"),
        ("runbook", "Steps to operate or recover a system"),
        ("policy", "A rule people must follow"),
    ),
    "domain": tuple((n, f"The {n} part of the company") for n in
                    ("governance", "product", "sales", "delivery", "finance", "legal", "security", "people")),
    "process": tuple((n, f"The {n.replace('-', ' ')} process in PROCESS-MAP") for n in
                     ("market-to-lead", "lead-to-cash", "idea-to-release", "issue-to-resolution")),
    "industry": tuple((n, f"The {n} playbook") for n in
                      ("electronics", "banking", "public-sector", "data-centre", "logistics")),
    "sensitivity": tuple((n, f"Visible at the {n} level") for n in eo.SENSITIVITY),
    "lifecycle": (
        ("draft", "Written, not yet relied on"),
        ("in-use", "Relied on"),
        ("superseded", "Replaced. Kept for history"),
        ("archived", "Kept for provenance only"),
    ),
}

# name -> (plane, repo). Planes and names from NETIE.md and CLAUDE.md "Product boundaries".
PRODUCTS: dict[str, tuple[int, str]] = {
    "OpenVault": (2, "https://github.com/Netie-AI/OpenVault"),
    "Cortex": (3, "https://github.com/Netie-AI/Cortex"),
    "DMS": (4, "https://github.com/Netie-AI/dms"),
    "Space": (4, "https://github.com/Netie-AI/Space"),
    "AirGPT": (4, ""),
    "Pointer": (4, "https://github.com/Netie-AI/Pointer"),
    "Crew": (4, ""),
    "Control": (4, "https://github.com/Netie-AI/netie-control"),
    "Constructor": (4, "https://github.com/Netie-AI/constructor"),
    "Exposure": (4, f"{REPO}/tree/main/exposure"),
}

# docs/company page -> domain. A page not listed here fails the seed test.
HANDBOOK_DOMAIN = {
    "README.md": "governance", "ORGANISATION.md": "governance", "PROCESS-MAP.md": "governance",
    "SIMULATIONS.md": "governance", "GLOSSARY.md": "governance", "KNOWLEDGE-BASE.md": "governance",
    "SERVICE-CATALOGUE.md": "sales", "SALES-PLAYBOOK.md": "sales", "MARKETING-PLAN.md": "sales",
    "OUTBOUND-PIPELINES.md": "sales", "INDUSTRY-PLAYBOOKS.md": "sales",
    "DELIVERY-METHOD.md": "delivery", "DEPLOYMENT-GUIDES.md": "delivery",
    "SAFETY-AND-SECURITY.md": "security", "COMPLIANCE-ROADMAP.md": "security",
    "FINANCE-AND-ADMIN.md": "finance", "LEGAL-PACK.md": "legal",
}
HANDBOOK_PROCESS = {
    "MARKETING-PLAN.md": "market-to-lead", "OUTBOUND-PIPELINES.md": "market-to-lead",
    "SALES-PLAYBOOK.md": "lead-to-cash", "LEGAL-PACK.md": "lead-to-cash", "FINANCE-AND-ADMIN.md": "lead-to-cash",
    "DELIVERY-METHOD.md": "issue-to-resolution",
}


def classify_path(rel: str, text: str) -> tuple[list[dict[str, Any]], list[str]]:
    """Labels and product links for one governed document, from where it lives."""
    name = rel.rsplit("/", 1)[-1]
    labels: list[tuple[str, str]] = [("sensitivity", "public")]
    products: list[str] = []
    if rel == "NETIE.md":
        labels += [("doc_type", "constitution"), ("domain", "governance")]
    elif rel == "STATUS.md":
        labels += [("doc_type", "status"), ("domain", "governance")]
    elif rel.startswith("White Paper - Why/"):
        labels += [("doc_type", "white-paper"), ("domain", "governance")]
    elif rel.startswith("Software Blueprint/"):
        labels += [("doc_type", "prd"), ("domain", "product"), ("process", "idea-to-release")]
        products.append(rel.split("/")[1])
    elif rel.startswith("TAS/"):
        labels += [("doc_type", "tas"), ("domain", "product"), ("process", "idea-to-release")]
        match = re.match(r"TAS-([A-Z]+)\.md", name)
        if match:
            products.append(match.group(1))
    elif rel.startswith("docs/decisions/"):
        labels += [("doc_type", "decision-record"), ("domain", "governance")]
    elif rel.startswith("Internal/"):
        labels += [("doc_type", "operating-rule"), ("domain", "governance")]
    elif rel.startswith(hb.COMPANY + "/"):
        labels += [("doc_type", "handbook-page")]
        if name in HANDBOOK_DOMAIN:
            labels.append(("domain", HANDBOOK_DOMAIN[name]))
        if name in HANDBOOK_PROCESS:
            labels.append(("process", HANDBOOK_PROCESS[name]))
    elif rel.startswith("docs/bin/"):
        labels += [("doc_type", "research-snapshot"), ("domain", "governance"), ("lifecycle", "archived")]
    elif rel.startswith("ecosystem/"):
        labels += [("doc_type", "generated-reference"), ("domain", "product")]
    elif rel.startswith("exposure/"):
        labels += [("doc_type", "readme"), ("domain", "sales"), ("process", "market-to-lead")]
        products.append("Exposure")
    if not any(facet == "lifecycle" for facet, _ in labels):
        proposed = re.search(r"^(?:status|Status|\*\*Status:\*\*):?\s*(proposed|draft)\b", text, re.M)
        labels.append(("lifecycle", "draft" if proposed else "in-use"))
    by_lower = {p.lower(): p for p in PRODUCTS}
    linked = sorted({by_lower[p.lower()] for p in products if p.lower() in by_lower})
    return [{"facet": f, "name": n, "confidence": 1.0} for f, n in labels], linked


def build(conn: sqlite3.Connection | None = None) -> sqlite3.Connection:
    """Fill a database through the same contracts every backend uses."""
    conn = conn or eo.connect()
    taxonomy = {facet: [name for name, _ in rows] for facet, rows in TAXONOMY.items()}
    with conn:
        conn.executemany("INSERT INTO collection VALUES (?,?,?,?)", COLLECTIONS)
        conn.execute("INSERT INTO source_system VALUES (?,?,?)", (SOURCE, "Netie-AI/Netie repository", "import"))
        for facet, rows in TAXONOMY.items():
            for name, description in rows:
                conn.execute("INSERT INTO label VALUES (?,?,?,?,?)", (f"{facet}:{name}", facet, name, None, description))
        conn.execute("INSERT INTO organisation VALUES ('org-netie', 'netie-public', 'Netie', 'MY', 'self')")
        for name, (plane, repo) in PRODUCTS.items():
            conn.execute("INSERT INTO product VALUES (?,?,?,?,?)",
                         (f"product-{name.lower()}", "netie-public", name, plane, repo or None))
        conn.execute("INSERT INTO project VALUES ('project-handbook', 'netie-public', 'org-netie',"
                     " 'Company handbook', 'internal', 'active')")
    for _section, files in hb.sources():
        for path in files:
            rel = path.relative_to(hb.ROOT).as_posix()
            text = path.read_text(encoding="utf-8")
            got = eo.ingest_document(
                conn, collection_id="netie-public", source_system_id=SOURCE, title=hb.page_title(path),
                content=text.encode("utf-8"), blob_key=f"git:Netie-AI/Netie:{rel}", mime="text/markdown",
                language="en", origin_uri=f"{REPO}/blob/main/{rel.replace(' ', '%20')}",
            )
            if got["outcome"] != "stored":
                continue  # the same bytes under two paths are one document
            doc = got["document_id"]
            proposals, products = classify_path(rel, text)
            verdict = eo.decide_labels(proposals, taxonomy, collection_floor="public")
            with conn:
                for d in verdict["decisions"]:
                    conn.execute(
                        "INSERT INTO document_label VALUES (?,?,?,?,?,?,?,?)",
                        ("netie-public", doc, f"{d['facet']}:{d['name']}", d["confidence"], "rule:path", d["status"],
                         DECIDER if d["status"] != "proposed" else None,
                         SEED_AT if d["status"] != "proposed" else None),
                    )
                for product in products:
                    conn.execute("INSERT INTO document_product VALUES ('netie-public', ?, ?)",
                                 (doc, f"product-{product.lower()}"))
                if rel.startswith(hb.COMPANY + "/"):
                    conn.execute("INSERT INTO document_project VALUES ('netie-public', ?, 'project-handbook')", (doc,))
    with conn:  # seed arrivals are not timed events. Give them stable values so a reload is identical.
        conn.execute("UPDATE document SET ingested_at = ?", (SEED_AT,))
        conn.execute("UPDATE ingest_event SET received_at = ?, ingest_event_id = 'seed-' || content_sha256", (SEED_AT,))
    return conn


def summary(conn: sqlite3.Connection) -> dict[str, Any]:
    count = lambda sql: conn.execute(sql).fetchone()[0]  # noqa: E731
    by_type = dict(conn.execute(
        "SELECT l.name, COUNT(*) FROM document_label dl JOIN label l ON l.label_id = dl.label_id"
        " WHERE l.facet='doc_type' AND dl.status='applied' GROUP BY l.name ORDER BY l.name"))
    untyped = count(
        "SELECT COUNT(*) FROM document d WHERE NOT EXISTS (SELECT 1 FROM document_label dl JOIN label l"
        " ON l.label_id = dl.label_id WHERE dl.document_id = d.document_id AND l.facet='doc_type' AND dl.status='applied')")
    return {
        "documents": count("SELECT COUNT(*) FROM document"),
        "labels_in_taxonomy": count("SELECT COUNT(*) FROM label"),
        "labels_applied": count("SELECT COUNT(*) FROM document_label WHERE status='applied'"),
        "labels_waiting": count("SELECT COUNT(*) FROM document_label WHERE status='proposed'"),
        "unclassified": untyped,
        "product_links": count("SELECT COUNT(*) FROM document_product"),
        "by_doc_type": by_type,
    }


ORDER = ("collection", "source_system", "label", "organisation", "product", "project", "document",
         "document_label", "document_product", "document_project", "ingest_event")


def _lit(value: Any) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, (int, float)):
        return repr(value)
    return "'" + str(value).replace("'", "''") + "'"


def to_sql(conn: sqlite3.Connection) -> str:
    """Idempotent inserts in foreign-key order. Runs on PostgreSQL and SQLite alike."""
    out = ["-- Generated by scripts/estate_seed.py sql. Load as a role that may write both collections."]
    for table in ORDER:
        for row in conn.execute(f"SELECT * FROM {table} ORDER BY 1, 2"):
            values = ", ".join(_lit(v) for v in tuple(row))
            out.append(f"INSERT INTO {table} VALUES ({values}) ON CONFLICT DO NOTHING;")
    return "\n".join(out) + "\n"


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else "summary"
    conn = build()
    if cmd == "summary":
        import json

        print(json.dumps(summary(conn), indent=2))
        return 0
    if cmd == "sql":
        sys.stdout.write(to_sql(conn))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
