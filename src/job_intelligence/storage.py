"""SQLite storage for source-linked intelligence items."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import urldefrag, urlsplit, urlunsplit


SCHEMA = """
CREATE TABLE IF NOT EXISTS intelligence_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id TEXT NOT NULL,
    title TEXT NOT NULL,
    url TEXT NOT NULL UNIQUE,
    publisher TEXT,
    published_at TEXT,
    captured_at TEXT NOT NULL,
    claim_type TEXT NOT NULL DEFAULT 'unverified',
    summary TEXT,
    content_hash TEXT NOT NULL,
    metadata_json TEXT NOT NULL DEFAULT '{}'
);
CREATE INDEX IF NOT EXISTS idx_items_published_at
    ON intelligence_items(published_at);
CREATE INDEX IF NOT EXISTS idx_items_source_id
    ON intelligence_items(source_id);
"""


def canonicalize_url(url: str) -> str:
    """Remove fragments and normalize trivial URL differences for deduplication."""
    value = url.strip()
    parts = urlsplit(value)
    if parts.scheme not in {"http", "https"} or not parts.netloc:
        raise ValueError("url must be an absolute HTTP(S) URL")
    path = parts.path or "/"
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, parts.query, ""))


def _hash_payload(item: dict[str, Any]) -> str:
    """Hash the full content when available; fall back to summary for legacy items."""
    text = item.get("content") or item.get("full_text") or item.get("summary") or ""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class IntelligenceStore:
    """Small standard-library SQLite repository; no network or AI calls."""

    def __init__(self, database: str | Path):
        self.database = str(database)
        with self.connect() as connection:
            connection.executescript(SCHEMA)

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database)
        connection.row_factory = sqlite3.Row
        return connection

    def add_item(self, item: dict[str, Any]) -> tuple[int, bool]:
        required = ("source_id", "title", "url", "captured_at")
        missing = [field for field in required if not item.get(field)]
        if missing:
            raise ValueError(f"Missing required fields: {', '.join(missing)}")

        url = canonicalize_url(item["url"])
        payload = item.get("summary") or ""
        content_hash = _hash_payload(item)
        metadata = json.dumps(item.get("metadata") or {}, sort_keys=True)

        with self.connect() as connection:
            existing = connection.execute(
                "SELECT id FROM intelligence_items WHERE url = ?", (url,)
            ).fetchone()
            if existing:
                return int(existing["id"]), False

            cursor = connection.execute(
                """
                INSERT INTO intelligence_items
                (source_id, title, url, publisher, published_at, captured_at,
                 claim_type, summary, content_hash, metadata_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item["source_id"], item["title"].strip(), url,
                    item.get("publisher"), item.get("published_at"),
                    item["captured_at"], item.get("claim_type", "unverified"),
                    item.get("summary"), content_hash, metadata,
                ),
            )
            return int(cursor.lastrowid), True

    def list_items(self, limit: int = 50) -> list[dict[str, Any]]:
        if limit < 1:
            raise ValueError("limit must be positive")
        with self.connect() as connection:
            rows = connection.execute(
                "SELECT * FROM intelligence_items "
                "ORDER BY COALESCE(published_at, captured_at) DESC, id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def ingest(self, items: Iterable[dict[str, Any]]) -> dict[str, int]:
        inserted = duplicates = 0
        for item in items:
            _, created = self.add_item(item)
            inserted += int(created)
            duplicates += int(not created)
        return {"inserted": inserted, "duplicates": duplicates}
