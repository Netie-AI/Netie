#!/usr/bin/env python3
"""Estate ontology gate (DR-0004). Run from scripts/: python3 test_estate_ontology.py

Executes the schema on SQLite. The PostgreSQL execution, including row security, is the
separate `estate_ontology.py pg-check` step in CI: it needs a server, so it is not here.
"""

from __future__ import annotations

import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import estate_ontology as eo  # noqa: E402

TAXONOMY = {
    "doc_type": {"meeting-minutes", "contract", "proposal"},
    "domain": {"sales", "delivery", "finance"},
    "sensitivity": set(eo.SENSITIVITY),
}


def seeded() -> sqlite3.Connection:
    conn = eo.connect()
    conn.executescript(
        """
        INSERT INTO collection VALUES ('netie', 'Netie company', 'founder', 'internal');
        INSERT INTO collection VALUES ('customer-a', 'Customer A', 'delivery lead', 'confidential');
        INSERT INTO source_system VALUES ('dropconvert', 'DropConvert', 'app');
        INSERT INTO organisation VALUES ('o1', 'netie', 'Netie', 'MY', 'self');
        INSERT INTO organisation VALUES ('o2', 'customer-a', 'Customer A', 'SG', 'customer');
        INSERT INTO label VALUES ('l1', 'doc_type', 'meeting-minutes', NULL, 'Minutes of a meeting');
        """
    )
    return conn


def put(conn: sqlite3.Connection, content: bytes = b"hello", collection: str = "netie", **over):
    fields = dict(collection_id=collection, source_system_id="dropconvert", title="Minutes",
                  content=content, blob_key="blob/1")
    fields.update(over)
    return eo.ingest_document(conn, **fields)


class Ontology(unittest.TestCase):
    def test_every_table_is_an_object_with_a_key(self) -> None:
        onto = eo.derive(eo.connect())
        self.assertEqual(onto["keyless"], [])
        self.assertGreaterEqual(len(onto["objects"]), 20)

    def test_everything_connects_to_document(self) -> None:
        self.assertEqual(eo.connected(eo.derive(eo.connect())), [])

    def test_connectivity_check_can_fail(self) -> None:
        conn = eo.connect()
        conn.execute("CREATE TABLE island (island_id TEXT PRIMARY KEY)")
        conn.execute("CREATE TABLE heap (x TEXT)")
        onto = eo.derive(conn)
        self.assertEqual(eo.connected(onto), ["island"])
        self.assertEqual(onto["keyless"], ["heap"])

    def test_links_are_the_declared_foreign_keys(self) -> None:
        links = {(link["from"], link["to"], tuple(link["columns"])) for link in eo.derive(eo.connect())["links"]}
        self.assertIn(("document_project", "project", ("collection_id", "project_id")), links)
        self.assertIn(("document", "source_system", ("source_system_id",)), links)
        self.assertIn(("document_label", "label", ("label_id",)), links)

    def test_generated_file_is_current(self) -> None:
        self.assertEqual(eo.GENERATED.read_text(encoding="utf-8"), eo.render())


class SchemaRules(unittest.TestCase):
    def test_a_link_cannot_cross_collections(self) -> None:
        conn = seeded()
        doc = put(conn)["document_id"]
        conn.execute("INSERT INTO document_organisation VALUES ('netie', ?, 'o1')", (doc,))
        with self.assertRaises(sqlite3.IntegrityError):
            conn.execute("INSERT INTO document_organisation VALUES ('netie', ?, 'o2')", (doc,))
        with self.assertRaises(sqlite3.IntegrityError):
            conn.execute("INSERT INTO document_organisation VALUES ('customer-a', ?, 'o2')", (doc,))

    def test_a_label_is_applied_only_with_a_decider_and_only_if_it_exists(self) -> None:
        conn = seeded()
        doc = put(conn)["document_id"]
        with self.assertRaises(sqlite3.IntegrityError):
            conn.execute("INSERT INTO document_label VALUES ('netie', ?, 'l1', 0.95, 'model:x', 'applied', NULL, NULL)", (doc,))
        with self.assertRaises(sqlite3.IntegrityError):
            conn.execute("INSERT INTO document_label VALUES ('netie', ?, 'invented', 0.99, 'model:x', 'proposed', NULL, NULL)", (doc,))
        with self.assertRaises(sqlite3.IntegrityError):
            conn.execute("INSERT INTO document_label VALUES ('netie', ?, 'l1', 1.2, 'model:x', 'proposed', NULL, NULL)", (doc,))
        conn.execute("INSERT INTO document_label VALUES ('netie', ?, 'l1', 0.6, 'model:x', 'proposed', NULL, NULL)", (doc,))

    def test_facets_are_fixed(self) -> None:
        conn = seeded()
        with self.assertRaises(sqlite3.IntegrityError):
            conn.execute("INSERT INTO label VALUES ('l9', 'vibe', 'cool', NULL, 'not a facet')")


class OneWayIn(unittest.TestCase):
    def test_stored_then_duplicate_and_both_are_recorded(self) -> None:
        conn = seeded()
        first, second = put(conn), put(conn, title="Same file, new name")
        self.assertEqual((first["outcome"], second["outcome"]), ("stored", "duplicate"))
        self.assertEqual(first["document_id"], second["document_id"])
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM document").fetchone()[0], 1)
        outcomes = [r[0] for r in conn.execute("SELECT outcome FROM ingest_event ORDER BY rowid")]
        self.assertEqual(outcomes, ["stored", "duplicate"])

    def test_same_bytes_in_another_collection_is_a_separate_document(self) -> None:
        conn = seeded()
        a, b = put(conn), put(conn, collection="customer-a")
        self.assertEqual(b["outcome"], "stored")
        self.assertNotEqual(a["document_id"], b["document_id"])

    def test_unregistered_source_or_collection_is_refused_and_stores_nothing(self) -> None:
        conn = seeded()
        for bad, code in ((dict(source_system_id="mystery"), "unregistered_source"),
                          (dict(collection="nowhere"), "unknown_collection")):
            with self.assertRaises(eo.EstateRefused) as ctx:
                put(conn, **bad)
            self.assertEqual(ctx.exception.code, code)
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM document").fetchone()[0], 0)
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM ingest_event").fetchone()[0], 0)

    def test_a_bad_file_is_refused_and_the_refusal_is_recorded(self) -> None:
        conn = seeded()
        for bad in (dict(content=b""), dict(title="  "), dict(blob_key="")):
            self.assertEqual(put(conn, **bad)["outcome"], "refused")
        rows = list(conn.execute("SELECT outcome, reason, document_id FROM ingest_event"))
        self.assertEqual(len(rows), 3)
        self.assertTrue(all(r[0] == "refused" and r[1] and r[2] is None for r in rows))
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM document").fetchone()[0], 0)


def decide(proposals, floor="internal", **kw):
    return eo.decide_labels(proposals, TAXONOMY, collection_floor=floor, **kw)


def status(result, facet, name):
    return next(d["status"] for d in result["decisions"] if (d["facet"], d["name"]) == (facet, name))


class Labels(unittest.TestCase):
    def test_strong_label_is_applied_and_weak_one_waits(self) -> None:
        r = decide([{"facet": "doc_type", "name": "contract", "confidence": 0.97},
                    {"facet": "domain", "name": "sales", "confidence": 0.70}])
        self.assertEqual(status(r, "doc_type", "contract"), "applied")
        self.assertEqual(status(r, "domain", "sales"), "proposed")
        self.assertEqual((r["unclassified"], r["needs_person"]), (False, True))

    def test_a_model_cannot_invent_a_label_or_a_facet(self) -> None:
        r = decide([{"facet": "doc_type", "name": "secret-plan", "confidence": 0.99},
                    {"facet": "mood", "name": "sales", "confidence": 0.99},
                    {"facet": "domain", "name": "sales", "confidence": 7}])
        self.assertEqual([d["status"] for d in r["decisions"]], ["rejected"] * 3)
        self.assertTrue(r["unclassified"])

    def test_no_type_means_unclassified_not_a_guess(self) -> None:
        r = decide([{"facet": "doc_type", "name": "contract", "confidence": 0.55}])
        self.assertEqual(status(r, "doc_type", "contract"), "proposed")
        self.assertEqual((r["unclassified"], r["needs_person"]), (True, True))
        self.assertEqual(decide([])["unclassified"], True)

    def test_two_strong_types_go_to_a_person(self) -> None:
        r = decide([{"facet": "doc_type", "name": "contract", "confidence": 0.95},
                    {"facet": "doc_type", "name": "proposal", "confidence": 0.93}])
        self.assertEqual({d["status"] for d in r["decisions"]}, {"proposed"})
        self.assertTrue(r["unclassified"])

    def test_sensitivity_only_goes_up(self) -> None:
        low = decide([{"facet": "sensitivity", "name": "public", "confidence": 0.99}], floor="confidential")
        self.assertEqual(low["sensitivity"], "confidential")
        self.assertEqual(status(low, "sensitivity", "public"), "rejected")
        doubt = decide([{"facet": "sensitivity", "name": "restricted", "confidence": 0.55}], floor="internal")
        self.assertEqual(doubt["sensitivity"], "restricted")
        faint = decide([{"facet": "sensitivity", "name": "restricted", "confidence": 0.2}], floor="internal")
        self.assertEqual(faint["sensitivity"], "internal")
        both = decide([{"facet": "sensitivity", "name": "internal", "confidence": 0.95},
                       {"facet": "sensitivity", "name": "restricted", "confidence": 0.6}], floor="public")
        self.assertEqual(both["sensitivity"], "restricted")
        self.assertEqual(status(both, "sensitivity", "internal"), "rejected")

    def test_bad_arguments_fail_loud(self) -> None:
        with self.assertRaises(ValueError):
            decide([], floor="secret")
        with self.assertRaises(ValueError):
            decide([], auto_apply=0.3)


class Seed(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        import estate_seed

        cls.seed = estate_seed
        cls.conn = estate_seed.build()

    def test_every_governed_document_is_filed_and_typed(self) -> None:
        got = self.seed.summary(self.conn)
        self.assertGreaterEqual(got["documents"], 60)
        self.assertEqual((got["unclassified"], got["labels_waiting"]), (0, 0))
        self.assertGreaterEqual(got["product_links"], 10)
        self.assertEqual(got["by_doc_type"]["constitution"], 1)

    def test_internal_collection_starts_empty(self) -> None:
        n = self.conn.execute("SELECT COUNT(*) FROM document WHERE collection_id='netie'").fetchone()[0]
        self.assertEqual(n, 0)

    def test_every_handbook_page_has_a_domain(self) -> None:
        import build_handbook as hb

        pages = {p.name for p in (hb.ROOT / hb.COMPANY).glob("*.md")}
        self.assertEqual(sorted(pages - set(self.seed.HANDBOOK_DOMAIN)), [])

    def test_an_unknown_path_is_left_unclassified(self) -> None:
        proposals, products = self.seed.classify_path("somewhere/new/NOTES.md", "text")
        taxonomy = {f: [n for n, _ in rows] for f, rows in self.seed.TAXONOMY.items()}
        verdict = eo.decide_labels(proposals, taxonomy, collection_floor="public")
        self.assertEqual((verdict["unclassified"], products), (True, []))
        typed, linked = self.seed.classify_path("Software Blueprint/DMS/PRD-001-x.md", "text")
        self.assertIn({"facet": "doc_type", "name": "prd", "confidence": 1.0}, typed)
        self.assertEqual(linked, ["DMS"])

    def test_seed_sql_is_deterministic_and_loads_twice(self) -> None:
        sql = self.seed.to_sql(self.conn)
        self.assertEqual(sql, self.seed.to_sql(self.seed.build()))
        fresh = eo.connect()
        fresh.executescript(sql)
        fresh.executescript(sql)
        want = self.conn.execute("SELECT COUNT(*) FROM document").fetchone()[0]
        self.assertEqual(fresh.execute("SELECT COUNT(*) FROM document").fetchone()[0], want)
        self.assertEqual(fresh.execute("SELECT COUNT(*) FROM ingest_event").fetchone()[0], want)
        self.assertEqual(fresh.execute("PRAGMA foreign_key_check").fetchall(), [])


class PaperlessBridge(unittest.TestCase):
    """A fake Paperless API, same JSON shape as the real one (results, next, tags by id)."""

    def fake(self, docs, tags, blobs):
        import json

        def fetch(path):
            if path.startswith("/api/tags/"):
                return json.dumps({"results": tags, "next": None}).encode()
            if path.startswith("/api/documents/?"):
                if "page=2" in path:
                    return json.dumps({"results": docs[1:], "next": None}).encode()
                return json.dumps({"results": docs[:1], "next": "http://x/api/documents/?page=2&page_size=100"}).encode()
            doc_id = int(path.split("/")[3])
            return blobs[doc_id]
        return fetch

    def test_files_every_document_with_person_tags_and_a_floor(self) -> None:
        import estate_paperless as ep

        tags = [{"id": 1, "name": "doc_type:contract"}, {"id": 2, "name": "urgent"},
                {"id": 3, "name": "doc_type:not-in-list"}, {"id": 4, "name": "sensitivity:restricted"}]
        docs = [{"id": 10, "title": "MSA", "tags": [1, 2], "mime_type": "application/pdf"},
                {"id": 11, "title": "Untyped scan", "tags": [3]},
                {"id": 12, "title": "Same bytes as MSA", "tags": [1]},
                {"id": 13, "title": "Payroll", "tags": [1, 4]},
                {"id": 14, "title": "Empty", "tags": []}]
        blobs = {10: b"msa", 11: b"scan", 12: b"msa", 13: b"pay", 14: b""}
        conn = ep.scratch("netie", "internal")
        got = ep.collect(self.fake(docs, tags, blobs), conn, collection="netie", floor="internal", decided_at="t")
        self.assertEqual(got, {"documents": 5, "stored": 3, "duplicate": 1, "refused": 1, "unclassified": 1})
        rows = dict(((r[0], r[1]), r[2]) for r in conn.execute(
            "SELECT d.title, dl.label_id, dl.status FROM document_label dl JOIN document d USING (document_id)"))
        self.assertEqual(rows[("MSA", "doc_type:contract")], "applied")
        self.assertEqual(rows[("MSA", "sensitivity:internal")], "applied")
        self.assertNotIn(("Untyped scan", "doc_type:not-in-list"), rows)
        self.assertEqual(rows[("Payroll", "sensitivity:restricted")], "applied")
        self.assertNotIn(("Payroll", "sensitivity:internal"), rows)
        self.assertFalse(any(label.startswith("doc_type:") for (title, label) in rows if title == "Untyped scan"))
        self.assertEqual(conn.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_sql_loads_into_a_seeded_database_twice(self) -> None:
        import estate_paperless as ep
        import estate_seed

        conn = ep.scratch("netie", "internal")
        ep.collect(self.fake([{"id": 1, "title": "Note", "tags": []}], [], {1: b"hello"}), conn,
                   collection="netie", floor="internal", decided_at="t")
        db = eo.connect()
        db.executescript(estate_seed.to_sql(estate_seed.build()))
        for _ in range(2):
            db.executescript(ep.to_sql(conn))
        self.assertEqual(db.execute("SELECT COUNT(*) FROM document WHERE collection_id='netie'").fetchone()[0], 1)
        self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])


class PostgresCheckNeverSkips(unittest.TestCase):
    def test_missing_dsn_is_a_failure_not_a_skip(self) -> None:
        import contextlib
        import io
        import os

        saved = os.environ.pop("ESTATE_PG_DSN", None)
        try:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(eo.pg_check(), 2)
            self.assertIn("never skips", out.getvalue())
        finally:
            if saved is not None:
                os.environ["ESTATE_PG_DSN"] = saved


if __name__ == "__main__":
    unittest.main()
