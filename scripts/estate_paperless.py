#!/usr/bin/env python3
"""Paperless-ngx (the library, where files arrive) -> the company database (DR-0004).

    PAPERLESS_URL=http://100.95.23.108:8311 PAPERLESS_TOKEN_FILE=/path/token \
      python3 scripts/estate_paperless.py sql --collection netie > batch.sql

Reads every document from the Paperless REST API, downloads the original, and files it
through the same `ingest_document` and `decide_labels` contracts every backend uses. It
prints idempotent SQL for PostgreSQL, so the run itself needs no database driver and no
write access: the owner loads the batch with psql.

Labels: a Paperless tag named `facet:name` (for example `doc_type:contract`) is a person's
choice, so it is proposed at confidence 1.0 and applied if the name is in the taxonomy.
Every other tag is ignored. A document with no applied type is left unclassified, never
guessed. Stdlib only.
"""

from __future__ import annotations

import json
import os
import sqlite3
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable, Iterable

sys.path.insert(0, str(Path(__file__).resolve().parent))

import estate_ontology as eo  # noqa: E402
import estate_seed  # noqa: E402

SOURCE = ("paperless", "Paperless-ngx library", "app")
ORDER = ("source_system", "document", "document_label", "ingest_event")
Fetch = Callable[[str], bytes]


def http_fetch(base: str, token: str) -> Fetch:
    def fetch(path: str) -> bytes:
        req = urllib.request.Request(urllib.parse.urljoin(base.rstrip("/") + "/", path.lstrip("/")),
                                     headers={"Authorization": f"Token {token}", "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.read()
    return fetch


def _pages(fetch: Fetch, path: str) -> Iterable[dict[str, Any]]:
    url: str | None = path
    while url:
        page = json.loads(fetch(url))
        yield from page.get("results", [])
        nxt = page.get("next")
        url = urllib.parse.urlsplit(nxt)._replace(scheme="", netloc="").geturl() if nxt else None


def tag_labels(tag_names: Iterable[str]) -> list[dict[str, Any]]:
    out = []
    for name in tag_names:
        facet, sep, value = name.partition(":")
        if sep and facet in estate_seed.TAXONOMY and value:
            out.append({"facet": facet, "name": value.strip(), "confidence": 1.0})
    return out


def collect(fetch: Fetch, conn: sqlite3.Connection, *, collection: str, floor: str, decided_at: str) -> dict[str, int]:
    """File every Paperless document into `conn` (a scratch SQLite with the estate schema)."""
    tags = {t["id"]: t["name"] for t in _pages(fetch, "/api/tags/?page_size=100")}
    taxonomy = {f: [n for n, _ in rows] for f, rows in estate_seed.TAXONOMY.items()}
    counts = {"documents": 0, "stored": 0, "duplicate": 0, "refused": 0, "unclassified": 0}
    for doc in _pages(fetch, "/api/documents/?page_size=100&ordering=id"):
        counts["documents"] += 1
        content = fetch(f"/api/documents/{doc['id']}/download/?original=true")
        got = eo.ingest_document(
            conn, collection_id=collection, source_system_id=SOURCE[0], title=str(doc.get("title") or ""),
            content=content, blob_key=f"paperless:{doc['id']}", mime=str(doc.get("mime_type") or ""),
            language="", origin_uri=f"paperless:/documents/{doc['id']}/details",
        )
        counts[got["outcome"]] += 1
        if got["outcome"] != "stored":
            continue
        verdict = eo.decide_labels(tag_labels(tags.get(t, "") for t in doc.get("tags", [])), taxonomy,
                                   collection_floor=floor)
        counts["unclassified"] += int(verdict["unclassified"])
        with conn:
            for d in verdict["decisions"]:
                if d["status"] == "rejected":
                    continue
                applied = d["status"] == "applied"
                conn.execute("INSERT INTO document_label VALUES (?,?,?,?,?,?,?,?)",
                             (collection, got["document_id"], f"{d['facet']}:{d['name']}", d["confidence"],
                              "paperless:tag", d["status"], d["reason"] if applied else None,
                              decided_at if applied else None))
            if not any(d["facet"] == "sensitivity" and d["status"] == "applied" for d in verdict["decisions"]):
                conn.execute("INSERT INTO document_label VALUES (?,?,?,?,?,?,?,?)",
                             (collection, got["document_id"], f"sensitivity:{verdict['sensitivity']}", 1.0,
                              "rule:collection_floor", "applied", "rule:collection_floor", decided_at))
    return counts


def scratch(collection: str, floor: str) -> sqlite3.Connection:
    """The estate schema in memory, with just enough reference rows for the contracts to run."""
    conn = eo.connect()
    with conn:
        conn.execute("INSERT INTO collection VALUES (?,?,?,?)", (collection, collection, "loader", floor))
        conn.execute("INSERT INTO source_system VALUES (?,?,?)", SOURCE)
        for facet, rows in estate_seed.TAXONOMY.items():
            for name, description in rows:
                conn.execute("INSERT INTO label VALUES (?,?,?,?,?)", (f"{facet}:{name}", facet, name, None, description))
    return conn


def to_sql(conn: sqlite3.Connection) -> str:
    out = ["-- Generated by scripts/estate_paperless.py. Load as the owner. Idempotent."]
    for table in ORDER:
        for row in conn.execute(f"SELECT * FROM {table} ORDER BY 1, 2"):
            out.append(f"INSERT INTO {table} VALUES ({', '.join(estate_seed._lit(v) for v in tuple(row))}) ON CONFLICT DO NOTHING;")
    return "\n".join(out) + "\n"


def main(argv: list[str]) -> int:
    import argparse

    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cmd", choices=["sql", "summary"])
    ap.add_argument("--collection", default="netie")
    ap.add_argument("--floor", default="internal", choices=eo.SENSITIVITY)
    ap.add_argument("--decided-at", default="paperless-sync")
    args = ap.parse_args(argv[1:])
    base = os.environ.get("PAPERLESS_URL", "")
    token_file = os.environ.get("PAPERLESS_TOKEN_FILE", "")
    if not base or not token_file:
        print("FAIL: set PAPERLESS_URL and PAPERLESS_TOKEN_FILE (a file holding the API token)", file=sys.stderr)
        return 2
    token = Path(token_file).read_text(encoding="utf-8").strip()
    conn = scratch(args.collection, args.floor)
    counts = collect(http_fetch(base, token), conn, collection=args.collection, floor=args.floor,
                     decided_at=args.decided_at)
    print(json.dumps(counts), file=sys.stderr)
    if args.cmd == "sql":
        sys.stdout.write(to_sql(conn))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
