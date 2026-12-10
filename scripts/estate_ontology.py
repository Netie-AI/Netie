#!/usr/bin/env python3
"""Estate ontology: derived from the company database schema, never written by hand.

    python3 scripts/estate_ontology.py render     # rewrite ecosystem/ESTATE-ONTOLOGY.md
    python3 scripts/estate_ontology.py check      # fail if the generated file is stale
    python3 scripts/estate_ontology.py pg-check   # execute schema + row security on PostgreSQL
    python3 scripts/estate_ontology.py pg-deploy-check   # build as deployed, load the seed, check as the app role

An object type is a table with a primary key. A link is a declared foreign key. The same
rule as dms_ontology.py ("Nothing invented") and DMS space_ontology (no guessed joins).

Two portable contracts live here as well, so every backend files things the same way:

    ingest_document()  one way in: dedupe by content hash, refuse an unregistered source,
                       record every arrival, including the refused ones
    decide_labels()    what happens to labels a model proposes: it cannot invent one, a
                       weak one waits for a person, sensitivity only ever goes up

Stdlib only. DMS is the store in production (DR-0004). This module is the contract.
"""

from __future__ import annotations

import hashlib
import os
import sqlite3
import subprocess
import sys
import uuid
from collections.abc import Iterable, Mapping
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent  # scripts/ in a checkout, netie/_contracts in a wheel
ROOT = HERE.parent
SCHEMA = HERE / "estate_schema.sql"
RLS = HERE / "estate_rls.pg.sql"
PG_CHECK = HERE / "estate_pg_check.sql"
GENERATED = ROOT / "ecosystem" / "ESTATE-ONTOLOGY.md"

SENSITIVITY = ("public", "internal", "confidential", "restricted")  # low to high
SINGLE_VALUED = ("doc_type", "sensitivity", "lifecycle")
AUTO_APPLY = 0.90      # at or above: applied by rule. Below: waits for a person.
RAISE_ON_DOUBT = 0.50  # a sensitivity guess this strong raises the level, never lowers it


class EstateRefused(Exception):
    """The arrival or the label breaks a rule. Nothing was stored for it."""

    def __init__(self, code: str, message: str) -> None:
        self.code = code
        super().__init__(f"{code}: {message}")


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def connect(path: str = ":memory:") -> sqlite3.Connection:
    """A SQLite database with the estate schema loaded and foreign keys enforced."""
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA.read_text(encoding="utf-8"))
    return conn


# --- ontology, derived -----------------------------------------------------------------


def derive(conn: sqlite3.Connection) -> dict[str, Any]:
    """Read objects and links back out of the live schema. No second description of it."""
    tables = [r["name"] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
    )]
    objects: list[dict[str, Any]] = []
    links: list[dict[str, Any]] = []
    keyless: list[str] = []
    for table in tables:
        cols = list(conn.execute(f"PRAGMA table_info({table})"))
        key = [c["name"] for c in sorted(cols, key=lambda c: c["pk"]) if c["pk"]]
        if not key:
            keyless.append(table)
            continue
        fks: dict[int, dict[str, Any]] = {}
        for row in conn.execute(f"PRAGMA foreign_key_list({table})"):
            fk = fks.setdefault(row["id"], {"from": table, "to": row["table"], "columns": [], "to_columns": []})
            fk["columns"].append(row["from"])
            fk["to_columns"].append(row["to"])
        table_links = sorted(fks.values(), key=lambda f: (f["to"], f["columns"]))
        targets = {f["to"] for f in table_links} - {"collection"}
        non_key = [c["name"] for c in cols if c["name"] not in key and c["name"] != "collection_id"]
        kind = "link" if len(key) > 1 and len(targets) >= 2 and len(non_key) <= 5 else "entity"
        if table in ("ingest_event",):
            kind = "audit"
        objects.append({"name": table, "key": key, "properties": [c["name"] for c in cols], "kind": kind})
        links.extend(table_links)
    return {"objects": objects, "links": links, "keyless": keyless}


def connected(ontology: Mapping[str, Any]) -> list[str]:
    """Objects that cannot be reached from `document` by following links either way."""
    names = {o["name"] for o in ontology["objects"]}
    edges: dict[str, set[str]] = {n: set() for n in names}
    for link in ontology["links"]:
        if link["from"] in names and link["to"] in names:
            edges[link["from"]].add(link["to"])
            edges[link["to"]].add(link["from"])
    seen, todo = {"document"}, ["document"]
    while todo:
        for nxt in edges[todo.pop()]:
            if nxt not in seen:
                seen.add(nxt)
                todo.append(nxt)
    return sorted(names - seen)


def render(ontology: Mapping[str, Any] | None = None) -> str:
    onto = ontology or derive(connect())
    out = [
        "# Estate ontology",
        "",
        "Generated by `python3 scripts/estate_ontology.py render` from `scripts/estate_schema.sql`.",
        "Do not edit. Change the schema, then render.",
        "",
        "An object type is a table with a primary key. A link is a declared foreign key.",
        "",
        f"Objects: {len(onto['objects'])}. Links: {len(onto['links'])}.",
        "",
        "## Objects",
        "",
        "| Object | Kind | Key | Properties |",
        "|---|---|---|---|",
    ]
    for obj in onto["objects"]:
        props = ", ".join(p for p in obj["properties"] if p not in obj["key"])
        out.append(f"| `{obj['name']}` | {obj['kind']} | {', '.join(obj['key'])} | {props} |")
    out += ["", "## Links", "", "| From | Through | To |", "|---|---|---|"]
    for link in onto["links"]:
        through = ", ".join(link["columns"])
        out.append(f"| `{link['from']}` | {through} | `{link['to']}` ({', '.join(link['to_columns'])}) |")
    return "\n".join(out) + "\n"


# --- one way in ------------------------------------------------------------------------


def document_id_for(collection_id: str, content_sha256: str) -> str:
    return hashlib.sha256(f"{collection_id}:{content_sha256}".encode("utf-8")).hexdigest()[:32]


def ingest_document(
    conn: sqlite3.Connection,
    *,
    collection_id: str,
    source_system_id: str,
    title: str,
    content: bytes,
    blob_key: str,
    mime: str = "",
    language: str = "",
    origin_uri: str = "",
) -> dict[str, Any]:
    """Register one file. Returns the outcome. Every call writes one ingest_event row."""
    digest = hashlib.sha256(content).hexdigest()
    event_id = uuid.uuid4().hex
    known_source = conn.execute(
        "SELECT 1 FROM source_system WHERE source_system_id=?", (source_system_id,)
    ).fetchone()
    known_collection = conn.execute(
        "SELECT 1 FROM collection WHERE collection_id=?", (collection_id,)
    ).fetchone()
    if not known_collection:
        # No collection to hang an audit row on. Nothing is stored, the caller is told why.
        raise EstateRefused("unknown_collection", f"collection {collection_id!r} does not exist")
    if not known_source:
        raise EstateRefused("unregistered_source", f"source system {source_system_id!r} is not registered")
    reason = ""
    if not content:
        reason = "empty file"
    elif not title.strip():
        reason = "no title"
    elif not blob_key.strip():
        reason = "no blob key"
    if reason:
        with conn:
            conn.execute(
                "INSERT INTO ingest_event (ingest_event_id, collection_id, source_system_id, document_id,"
                " content_sha256, outcome, reason, received_at) VALUES (?,?,?,?,?,?,?,?)",
                (event_id, collection_id, source_system_id, None, digest, "refused", reason, _now()),
            )
        return {"outcome": "refused", "reason": reason, "document_id": None, "content_sha256": digest}
    existing = conn.execute(
        "SELECT document_id FROM document WHERE collection_id=? AND content_sha256=?", (collection_id, digest)
    ).fetchone()
    # Same bytes in the same collection get the same id on every instance, so a reload or a
    # second database agrees with the first.
    document_id = existing["document_id"] if existing else document_id_for(collection_id, digest)
    outcome = "duplicate" if existing else "stored"
    with conn:
        if not existing:
            conn.execute(
                "INSERT INTO document (document_id, collection_id, source_system_id, title, content_sha256,"
                " blob_key, mime, language, origin_uri, ingested_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (document_id, collection_id, source_system_id, title.strip(), digest, blob_key.strip(),
                 mime, language, origin_uri, _now()),
            )
        conn.execute(
            "INSERT INTO ingest_event (ingest_event_id, collection_id, source_system_id, document_id,"
            " content_sha256, outcome, reason, received_at) VALUES (?,?,?,?,?,?,?,?)",
            (event_id, collection_id, source_system_id, document_id, digest, outcome, None, _now()),
        )
    return {"outcome": outcome, "reason": None, "document_id": document_id, "content_sha256": digest}


# --- labels a model proposes -----------------------------------------------------------


def decide_labels(
    proposals: Iterable[Mapping[str, Any]],
    taxonomy: Mapping[str, Iterable[str]],
    *,
    collection_floor: str,
    auto_apply: float = AUTO_APPLY,
) -> dict[str, Any]:
    """Turn a model's proposed labels into decisions. Pure: no database, no model call.

    proposals: [{"facet": ..., "name": ..., "confidence": 0..1}, ...]
    taxonomy:  {facet: names that exist}. A label outside it is rejected, never created.
    """
    if collection_floor not in SENSITIVITY:
        raise ValueError(f"collection_floor must be one of {SENSITIVITY}")
    if not 0.5 < auto_apply <= 1:
        raise ValueError("auto_apply must be above 0.5 and at most 1")
    known = {facet: set(names) for facet, names in taxonomy.items()}
    decisions: list[dict[str, Any]] = []
    for raw in proposals:
        facet, name = str(raw.get("facet", "")), str(raw.get("name", ""))
        try:
            conf = float(raw.get("confidence", -1))
        except (TypeError, ValueError):
            conf = -1.0
        row = {"facet": facet, "name": name, "confidence": conf}
        if name not in known.get(facet, set()):
            decisions.append({**row, "status": "rejected", "reason": "not in the taxonomy"})
        elif not 0 <= conf <= 1:
            decisions.append({**row, "status": "rejected", "reason": "confidence out of range"})
        elif conf >= auto_apply:
            decisions.append({**row, "status": "applied", "reason": f"rule:auto>={auto_apply:.2f}"})
        else:
            decisions.append({**row, "status": "proposed", "reason": "below the auto-apply line"})

    # A single-valued facet keeps one applied label. Two strong candidates is a person's call.
    for facet in SINGLE_VALUED:
        applied = [d for d in decisions if d["facet"] == facet and d["status"] == "applied"]
        if len(applied) > 1:
            for d in applied:
                d["status"], d["reason"] = "proposed", "more than one strong candidate"

    # Sensitivity: the collection floor always holds. A guess can raise it, never lower it.
    level = SENSITIVITY.index(collection_floor)
    for d in decisions:
        if d["facet"] == "sensitivity" and d["status"] != "rejected" and d["confidence"] >= RAISE_ON_DOUBT:
            level = max(level, SENSITIVITY.index(d["name"]))
    for d in decisions:
        if d["facet"] == "sensitivity" and d["status"] == "applied" and SENSITIVITY.index(d["name"]) < level:
            d["status"], d["reason"] = "rejected", "below the resolved sensitivity"
    sensitivity = SENSITIVITY[level]

    has_type = any(d["facet"] == "doc_type" and d["status"] == "applied" for d in decisions)
    waiting = any(d["status"] == "proposed" for d in decisions)
    return {
        "decisions": decisions,
        "sensitivity": sensitivity,
        "unclassified": not has_type,           # no guess: it goes to a person's queue
        "needs_person": waiting or not has_type,
    }


# --- PostgreSQL execution (CI job and by hand) -----------------------------------------


def pg_check() -> int:
    """Load schema + row security into a scratch schema on PostgreSQL and run the assertions."""
    dsn = os.environ.get("ESTATE_PG_DSN", "")
    if not dsn:
        print("FAIL: ESTATE_PG_DSN is not set. This check executes on PostgreSQL or it fails. It never skips.")
        return 2
    scratch = f"estate_check_{os.getpid()}"
    script = "\n".join([
        f"CREATE SCHEMA {scratch};",
        f"SET search_path TO {scratch};",
        SCHEMA.read_text(encoding="utf-8"),
        RLS.read_text(encoding="utf-8"),
        PG_CHECK.read_text(encoding="utf-8"),
    ])
    try:
        proc = subprocess.run(
            ["psql", dsn, "-v", "ON_ERROR_STOP=1", "-q", "-f", "-"],
            input=script, capture_output=True, text=True,
        )
    finally:
        subprocess.run(
            ["psql", dsn, "-q", "-c", f"DROP SCHEMA IF EXISTS {scratch} CASCADE; DROP ROLE IF EXISTS estate_check_reader;"],
            capture_output=True, text=True,
        )
    out = (proc.stdout + proc.stderr).strip()
    print(out[-3000:])
    if proc.returncode != 0 or "ESTATE_PG_CHECK_OK" not in out:
        print("FAIL: PostgreSQL check did not pass")
        return 1
    print("ok PostgreSQL executed the schema, the row security and the assertions")
    return 0


def _psql(dsn: str, script: str, *variables: str) -> subprocess.CompletedProcess[str]:
    args = ["psql", dsn, "-v", "ON_ERROR_STOP=1", "-q"]
    for var in variables:
        args += ["-v", var]
    return subprocess.run(args + ["-f", "-"], input=script, capture_output=True, text=True)


def pg_deploy_check() -> int:
    """Build a scratch database the way deploy/estate does, load the seed, check it as the app role."""
    import urllib.parse

    import estate_seed

    dsn = os.environ.get("ESTATE_PG_DSN", "")
    if not dsn:
        print("FAIL: ESTATE_PG_DSN is not set. This check executes on PostgreSQL or it fails. It never skips.")
        return 2
    name, role = f"estate_deploy_{os.getpid()}", f"estate_app_{os.getpid()}"
    parts = urllib.parse.urlsplit(dsn)
    scratch = urllib.parse.urlunsplit(parts._replace(path="/" + name))
    made = _psql(dsn, f"CREATE DATABASE {name};")
    if made.returncode != 0:
        print(made.stderr[-800:])
        print("FAIL: could not create the scratch database")
        return 1
    try:
        steps = (
            ("schema", SCHEMA.read_text(encoding="utf-8")),
            ("row security", RLS.read_text(encoding="utf-8")),
            ("roles", (HERE / "estate_roles.pg.sql").read_text(encoding="utf-8")),
            ("seed", estate_seed.to_sql(estate_seed.build())),
            ("seed again (must be idempotent)", estate_seed.to_sql(estate_seed.build())),
            ("checks", (HERE / "estate_deploy_check.sql").read_text(encoding="utf-8")),
        )
        out = ""
        for label, script in steps:
            proc = _psql(scratch, script, f"app_role={role}", "app_password=scratch-only")
            out = (proc.stdout + proc.stderr).strip()
            if proc.returncode != 0:
                print(out[-2000:])
                print(f"FAIL: step '{label}' failed on PostgreSQL")
                return 1
    finally:
        _psql(dsn, f"DROP DATABASE IF EXISTS {name} WITH (FORCE); DROP ROLE IF EXISTS {role};")
    if "ESTATE_DEPLOY_CHECK_OK" not in out:
        print(out[-2000:])
        print("FAIL: deploy check did not finish")
        return 1
    print("ok PostgreSQL built the database as deployed, loaded the seed twice and passed the app-role checks")
    return 0


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else "check"
    if cmd == "render":
        GENERATED.write_text(render(), encoding="utf-8")
        print(f"wrote {GENERATED.relative_to(ROOT)}")
        return 0
    if cmd == "check":
        current = GENERATED.read_text(encoding="utf-8") if GENERATED.is_file() else ""
        if current != render():
            print("FAIL: ecosystem/ESTATE-ONTOLOGY.md is stale. Run: python3 scripts/estate_ontology.py render")
            return 1
        print("ok estate ontology file is current")
        return 0
    if cmd == "pg-check":
        return pg_check()
    if cmd == "pg-deploy-check":
        return pg_deploy_check()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
