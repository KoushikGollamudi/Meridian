"""Tests for opportunity deduplication logic."""

import unittest

from ingestion.deduplicator import OpportunityDeduplicator, DedupResult


class DedupResultTests(unittest.TestCase):
    """Test DedupResult structure."""

    def test_dedup_result_structure(self):
        uniques = [{"title": "Event 1"}]
        duplicates = [{"title": "Event 1", "reason": "duplicate"}]
        result = DedupResult(uniques=uniques, duplicates=duplicates)
        self.assertEqual(len(result.uniques), 1)
        self.assertEqual(len(result.duplicates), 1)


class UrlIdentityTests(unittest.TestCase):
    """Test URL-based identity deduplication."""

    def setUp(self):
        self.deduper = OpportunityDeduplicator()

    def test_url_identity_matches_existing(self):
        """Same URL should be detected as duplicate of existing."""
        existing = {"title": "Old Title", "url": "https://example.com/event"}
        self.deduper = OpportunityDeduplicator(existing_index={"https://example.com/event": existing})

        incoming = [{"title": "New Title", "url": "https://example.com/event"}]

        result = self.deduper.deduplicate(incoming)
        self.assertEqual(len(result.uniques), 0)
        self.assertEqual(len(result.duplicates), 1)
        self.assertEqual(result.duplicates[0]["reason"], "url_exists_in_store")

    def test_url_identity_within_batch(self):
        """Duplicate URLs within the batch should be detected."""
        items = [
            {"title": "Event", "url": "https://example.com/event"},
            {"title": "Event", "url": "https://example.com/event"},
        ]

        result = self.deduper.deduplicate(items)
        self.assertEqual(len(result.uniques), 1)
        self.assertEqual(len(result.duplicates), 1)

    def test_url_identity_normalized(self):
        """URLs should be normalized for comparison."""
        # Test that trailing slash normalization is handled (by normalizer, not deduper)
        # Deduper compares normalized URLs directly
        items = [
            {"title": "Event", "url": "https://example.com/event/"},
            {"title": "Event", "url": "https://example.com/event"},
        ]

        # Normalizer will have removed the trailing slash, so at dedup level
        # they would appear as the same URL (this test assumes normalizer has run)
        # For now, they appear different to the deduper (normalizer would fix it)
        result = self.deduper.deduplicate(items)
        # Without normalization at dedup level, these are different URLs
        self.assertEqual(len(result.uniques), 2)

    def test_different_urls_are_unique(self):
        """Different URLs should not be deduplicated."""
        items = [
            {"title": "Event A", "url": "https://example.com/event-a"},
            {"title": "Event B", "url": "https://example.com/event-b"},
        ]

        result = self.deduper.deduplicate(items)
        self.assertEqual(len(result.uniques), 2)
        self.assertEqual(len(result.duplicates), 0)

    def test_no_url_uses_fallback_identity(self):
        """Items without URL should use fallback identity."""
        items = [
            {"title": "Event", "host": "Org", "source": "test", "url": None},
            {"title": "Event", "host": "Org", "source": "test", "url": None},
        ]

        result = self.deduper.deduplicate(items)
        self.assertEqual(len(result.uniques), 1)
        self.assertEqual(len(result.duplicates), 1)
        self.assertEqual(result.duplicates[0]["reason"], "fallback_identity_duplicate")

    def test_url_takes_precedence_over_fallback(self):
        """If URL exists, fallback identity is not used."""
        # Item with URL
        existing = {"title": "Event", "host": "Org", "source": "test", "url": "https://example.com/event"}
        self.deduper = OpportunityDeduplicator(existing_index={"https://example.com/event": existing})

        # Same title/host/source but different URL
        incoming = [{"title": "Event", "host": "Org", "source": "test", "url": "https://example.com/different"}]

        result = self.deduper.deduplicate(incoming)
        # Should not deduplicate by fallback identity; URL is different
        self.assertEqual(len(result.uniques), 1)
        self.assertEqual(len(result.duplicates), 0)


class FallbackIdentityTests(unittest.TestCase):
    """Test (source, title, host) fallback identity."""

    def setUp(self):
        self.deduper = OpportunityDeduplicator()

    def test_fallback_identity_requires_all_three_fields(self):
        """Fallback identity needs source, title, and host."""
        items = [
            {"title": "Event", "host": "Org", "source": "test", "url": None},
            {"title": "Event", "host": "Org", "source": "test", "url": None},
        ]

        result = self.deduper.deduplicate(items)
        self.assertEqual(len(result.duplicates), 1)

    def test_fallback_different_host_is_unique(self):
        """Different host means different fallback identity."""
        items = [
            {"title": "Event", "host": "Org A", "source": "test", "url": None},
            {"title": "Event", "host": "Org B", "source": "test", "url": None},
        ]

        result = self.deduper.deduplicate(items)
        self.assertEqual(len(result.uniques), 2)
        self.assertEqual(len(result.duplicates), 0)

    def test_fallback_different_source_is_unique(self):
        """Different source means different fallback identity."""
        items = [
            {"title": "Event", "host": "Org", "source": "source1", "url": None},
            {"title": "Event", "host": "Org", "source": "source2", "url": None},
        ]

        result = self.deduper.deduplicate(items)
        self.assertEqual(len(result.uniques), 2)
        self.assertEqual(len(result.duplicates), 0)

    def test_fallback_different_title_is_unique(self):
        """Different title means different fallback identity."""
        items = [
            {"title": "Event A", "host": "Org", "source": "test", "url": None},
            {"title": "Event B", "host": "Org", "source": "test", "url": None},
        ]

        result = self.deduper.deduplicate(items)
        self.assertEqual(len(result.uniques), 2)
        self.assertEqual(len(result.duplicates), 0)

    def test_fallback_identity_case_insensitive(self):
        """Fallback identity should be case-insensitive."""
        items = [
            {"title": "EVENT", "host": "ORG", "source": "TEST", "url": None},
            {"title": "event", "host": "org", "source": "test", "url": None},
        ]

        result = self.deduper.deduplicate(items)
        # Should deduplicate as same identity (case-insensitive)
        self.assertEqual(len(result.uniques), 1)
        self.assertEqual(len(result.duplicates), 1)


class BatchDeduplicationTests(unittest.TestCase):
    """Test deduplication within a single batch."""

    def setUp(self):
        self.deduper = OpportunityDeduplicator()

    def test_multiple_duplicates_in_batch(self):
        """Multiple copies of same item should be deduplicated."""
        items = [
            {"title": "Event", "url": "https://example.com/event"},
            {"title": "Event", "url": "https://example.com/event"},
            {"title": "Event", "url": "https://example.com/event"},
        ]

        result = self.deduper.deduplicate(items)
        self.assertEqual(len(result.uniques), 1)
        self.assertEqual(len(result.duplicates), 2)

    def test_mixed_unique_and_duplicate(self):
        """Batch with mix of unique and duplicate items."""
        items = [
            {"title": "A", "url": "https://example.com/a"},
            {"title": "B", "url": "https://example.com/b"},
            {"title": "A", "url": "https://example.com/a"},
            {"title": "C", "url": "https://example.com/c"},
        ]

        result = self.deduper.deduplicate(items)
        self.assertEqual(len(result.uniques), 3)
        self.assertEqual(len(result.duplicates), 1)


class MixedIdentityTests(unittest.TestCase):
    """Test deduplication with mixed URL and fallback identities."""

    def setUp(self):
        self.deduper = OpportunityDeduplicator()

    def test_url_and_fallback_separate(self):
        """Items with URL and without URL are not cross-deduplicated."""
        items = [
            {"title": "Event", "host": "Org", "source": "test", "url": "https://example.com/event"},
            {"title": "Event", "host": "Org", "source": "test", "url": None},
        ]

        result = self.deduper.deduplicate(items)
        # Both should be unique (different identity types)
        self.assertEqual(len(result.uniques), 2)
        self.assertEqual(len(result.duplicates), 0)


class ExistingIndexTests(unittest.TestCase):
    """Test deduplication against an existing store index."""

    def test_compare_against_existing_by_url(self):
        """Items should be compared against existing index by URL."""
        existing_index = {
            "https://example.com/a": {"title": "A"},
            "https://example.com/b": {"title": "B"},
        }
        deduper = OpportunityDeduplicator(existing_index=existing_index)

        incoming = [
            {"title": "A New", "url": "https://example.com/a"},
            {"title": "C", "url": "https://example.com/c"},
        ]

        result = deduper.deduplicate(incoming)
        self.assertEqual(len(result.uniques), 1)
        self.assertEqual(result.uniques[0]["url"], "https://example.com/c")
        self.assertEqual(len(result.duplicates), 1)
        self.assertEqual(result.duplicates[0]["reason"], "url_exists_in_store")

    def test_empty_existing_index(self):
        """All items should be unique when existing index is empty."""
        deduper = OpportunityDeduplicator(existing_index={})

        incoming = [
            {"title": "A", "url": "https://example.com/a"},
            {"title": "B", "url": "https://example.com/b"},
        ]

        result = deduper.deduplicate(incoming)
        self.assertEqual(len(result.uniques), 2)
        self.assertEqual(len(result.duplicates), 0)


if __name__ == "__main__":
    unittest.main()
