import tempfile
import unittest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from job_intelligence.storage import IntelligenceStore, canonicalize_url


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = IntelligenceStore(Path(self.temp.name) / "items.sqlite3")
        self.item = {
            "source_id": "official_openai",
            "title": "Example release",
            "url": "https://example.com/releases/1#overview",
            "publisher": "Example",
            "published_at": "2026-12-21T10:00:00Z",
            "captured_at": "2026-12-22T08:00:00Z",
            "claim_type": "confirmed",
            "summary": "A short factual summary.",
        }

    def tearDown(self):
        self.temp.cleanup()

    def test_canonical_url_removes_fragment(self):
        self.assertEqual(
            canonicalize_url("HTTPS://EXAMPLE.COM/path#part"),
            "https://example.com/path",
        )

    def test_insert_and_deduplicate(self):
        first_id, inserted = self.store.add_item(self.item)
        duplicate_id, inserted_again = self.store.add_item({
            **self.item, "url": "https://example.com/releases/1#different"
        })
        self.assertTrue(inserted)
        self.assertFalse(inserted_again)
        self.assertEqual(first_id, duplicate_id)
        self.assertEqual(len(self.store.list_items()), 1)

    def test_keeps_source_date_and_claim_type(self):
        self.store.add_item(self.item)
        saved = self.store.list_items()[0]
        self.assertEqual(saved["source_id"], "official_openai")
        self.assertEqual(saved["published_at"], "2026-12-21T10:00:00Z")
        self.assertEqual(saved["claim_type"], "confirmed")
        self.assertTrue(saved["content_hash"])

    def test_missing_required_field_rejected(self):
        with self.assertRaises(ValueError):
            self.store.add_item({"title": "Missing URL"})

    def test_invalid_url_rejected(self):
        with self.assertRaises(ValueError):
            canonicalize_url("javascript:alert(1)")

    def test_hash_uses_full_content_not_summary(self):
        self.store.add_item({**self.item, "url": "https://example.com/a", "content": "Full body A", "summary": "Same summary"})
        self.store.add_item({**self.item, "url": "https://example.com/b", "content": "Full body B", "summary": "Same summary"})
        hashes = {row["url"]: row["content_hash"] for row in self.store.list_items()}
        self.assertNotEqual(hashes["https://example.com/a"], hashes["https://example.com/b"])

    def test_hash_falls_back_to_summary_when_no_full_content(self):
        self.store.add_item(self.item)
        saved = self.store.list_items()[0]
        self.assertEqual(saved["content_hash"], self.store.list_items()[0]["content_hash"])
        self.store2 = IntelligenceStore(Path(self.temp.name) / "items2.sqlite3")
        self.store2.add_item({**self.item, "summary": "Different summary"})
        self.assertNotEqual(saved["content_hash"], self.store2.list_items()[0]["content_hash"])


if __name__ == "__main__":
    unittest.main()
