"""Comprehensive tests for ingestion idempotency and update semantics."""

import unittest
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from models.opportunity import Opportunity
from ingestion.pipeline import IngestionPipeline
from ingestion.store import OpportunityStore
from ingestion.normalizer import normalize_opportunity
from collectors.cursor import set as set_cursor, get as get_cursor, reset_cursors
from collectors.freshness import record_success, record_failure, reset_states
from collectors import state_storage as _state_storage


class IdempotencyTests(unittest.TestCase):
    """Test that repeated ingestion produces idempotent results."""

    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        _state_storage.STATE_DIR = self._td.name
        reset_cursors()
        reset_states()
        self.store_path = Path(self._td.name) / "opportunities.json"
        self.pipeline = IngestionPipeline(store=OpportunityStore(path=self.store_path))

    def tearDown(self):
        self._td.cleanup()

    def test_same_opportunity_ingested_twice_is_idempotent(self):
        """Ingesting the same opportunity twice should produce exactly one stored record."""
        opp = Opportunity(
            title="AI Hackathon",
            host="Acme Corp",
            source="devpost",
            url="https://devpost.com/software/ai-hack-1",
        )

        # First ingestion
        result1 = self.pipeline.ingest(None, [opp])
        self.assertEqual(result1.received, 1)
        self.assertEqual(result1.ingested, 1)
        self.assertEqual(result1.duplicates, 0)

        # Second ingestion of same opportunity
        result2 = self.pipeline.ingest(None, [opp])
        self.assertEqual(result2.received, 1)
        self.assertEqual(result2.ingested, 0)  # Should be deduplicated
        self.assertEqual(result2.duplicates, 1)

        # Verify only one opportunity in store
        store = OpportunityStore(path=self.store_path)
        all_opps = store.all()
        self.assertEqual(len(all_opps), 1)
        self.assertEqual(all_opps[0].title, "AI Hackathon")

    def test_same_opportunity_in_batch_deduplicates(self):
        """Same opportunity appearing multiple times in one batch should deduplicate."""
        opp = Opportunity(
            title="ML Conference",
            host="Tech Org",
            source="devpost",
            url="https://devpost.com/ml-conf",
        )

        # Ingest batch with duplicates
        result = self.pipeline.ingest(None, [opp, opp, opp])
        self.assertEqual(result.received, 3)
        self.assertEqual(result.ingested, 1)
        self.assertEqual(result.duplicates, 2)

        # Verify only one in store
        store = OpportunityStore(path=self.store_path)
        all_opps = store.all()
        self.assertEqual(len(all_opps), 1)

    def test_url_with_trailing_slash_is_idempotent(self):
        """URLs with and without trailing slashes should normalize to same record."""
        opp1 = Opportunity(
            title="Conference",
            host="Org",
            source="test",
            url="https://example.com/conference/",
        )
        opp2 = Opportunity(
            title="Conference",
            host="Org",
            source="test",
            url="https://example.com/conference",
        )

        # First URL with trailing slash
        result1 = self.pipeline.ingest(None, [opp1])
        self.assertEqual(result1.ingested, 1)

        # Second URL without trailing slash
        result2 = self.pipeline.ingest(None, [opp2])
        self.assertEqual(result2.ingested, 0)  # Should be deduplicated
        self.assertEqual(result2.duplicates, 1)

        # Only one in store
        store = OpportunityStore(path=self.store_path)
        all_opps = store.all()
        self.assertEqual(len(all_opps), 1)

    def test_process_restart_maintains_idempotency(self):
        """After process restart (reload from disk), same ingestion is idempotent."""
        opp = Opportunity(
            title="Challenge",
            host="Sponsor",
            source="test",
            url="https://example.com/challenge",
        )

        # Process 1: ingest opportunity
        pipeline1 = IngestionPipeline(store=OpportunityStore(path=self.store_path))
        result1 = pipeline1.ingest(None, [opp])
        self.assertEqual(result1.ingested, 1)

        # Simulate process restart: create new pipeline (reloads from disk)
        pipeline2 = IngestionPipeline(store=OpportunityStore(path=self.store_path))
        result2 = pipeline2.ingest(None, [opp])
        self.assertEqual(result2.ingested, 0)  # Should be deduplicated
        self.assertEqual(result2.duplicates, 1)

    def test_empty_collection_is_successful_but_stores_nothing(self):
        """Empty collection should not error and should not store records."""
        result = self.pipeline.ingest(None, [])
        self.assertEqual(result.received, 0)
        self.assertEqual(result.ingested, 0)
        self.assertEqual(result.duplicates, 0)
        self.assertEqual(result.failed, 0)

        # Store should be empty
        store = OpportunityStore(path=self.store_path)
        all_opps = store.all()
        self.assertEqual(len(all_opps), 0)


class IdentityTests(unittest.TestCase):
    """Test identity resolution and deduplication logic."""

    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.store_path = Path(self._td.name) / "opportunities.json"
        self.pipeline = IngestionPipeline(store=OpportunityStore(path=self.store_path))

    def tearDown(self):
        self._td.cleanup()

    def test_url_identity_primary(self):
        """URL should be the primary identity for deduplication."""
        opp1 = Opportunity(
            title="Hackathon",
            host="Company A",
            source="devpost",
            url="https://devpost.com/hack/1",
        )

        result1 = self.pipeline.ingest(None, [opp1])
        self.assertEqual(result1.ingested, 1)

        # Same URL but different title/host (URL should match)
        opp2 = Opportunity(
            title="Different Title",
            host="Company B",
            source="different_source",
            url="https://devpost.com/hack/1",
        )

        result2 = self.pipeline.ingest(None, [opp2])
        self.assertEqual(result2.ingested, 0)  # URL match, not a new record
        self.assertEqual(result2.duplicates, 1)

    def test_fallback_identity_when_no_url(self):
        """When no URL, (source, title, host) should identify record."""
        opp1 = Opportunity(
            title="Challenge",
            host="Org X",
            source="internal_db",
            url=None,
        )

        result1 = self.pipeline.ingest(None, [opp1])
        self.assertEqual(result1.ingested, 1)

        # Same title/host/source without URL
        opp2 = Opportunity(
            title="Challenge",
            host="Org X",
            source="internal_db",
            url=None,
        )

        result2 = self.pipeline.ingest(None, [opp2])
        self.assertEqual(result2.ingested, 0)  # Fallback match
        self.assertEqual(result2.duplicates, 1)

    def test_different_host_is_distinct_identity(self):
        """Different host with same title should be distinct."""
        opp1 = Opportunity(
            title="AI Summit",
            host="Company A",
            source="test",
            url=None,
        )
        opp2 = Opportunity(
            title="AI Summit",
            host="Company B",
            source="test",
            url=None,
        )

        result = self.pipeline.ingest(None, [opp1, opp2])
        self.assertEqual(result.ingested, 2)  # Both distinct (different hosts)
        self.assertEqual(result.duplicates, 0)

    def test_same_title_different_source_is_distinct(self):
        """Same title but different source should be distinct."""
        opp1 = Opportunity(
            title="Hackathon",
            host="Company",
            source="devpost",
            url=None,
        )
        opp2 = Opportunity(
            title="Hackathon",
            host="Company",
            source="mlh",
            url=None,
        )

        result = self.pipeline.ingest(None, [opp1, opp2])
        self.assertEqual(result.ingested, 2)  # Both distinct (different sources)
        self.assertEqual(result.duplicates, 0)


class MergeSemanticTests(unittest.TestCase):
    """Test that merge semantics preserve richer data and avoid data loss."""

    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.store_path = Path(self._td.name) / "opportunities.json"
        self.pipeline = IngestionPipeline(store=OpportunityStore(path=self.store_path))

    def tearDown(self):
        self._td.cleanup()

    def test_richer_description_is_preserved(self):
        """When incoming description is longer, it should replace existing."""
        opp1 = Opportunity(
            title="Workshop",
            host="Org",
            source="test",
            url="https://example.com/ws",
            description="Short desc",
        )

        result1 = self.pipeline.ingest(None, [opp1])
        self.assertEqual(result1.ingested, 1)

        # Update with richer description
        opp2 = Opportunity(
            title="Workshop",
            host="Org",
            source="test",
            url="https://example.com/ws",
            description="This is a much longer and more detailed description of the workshop",
        )

        result2 = self.pipeline.ingest(None, [opp2])
        self.assertEqual(result2.ingested, 0)  # Same record (by URL)

        # Verify merged record has richer description
        store = OpportunityStore(path=self.store_path)
        merged = store.get_by_url("https://example.com/ws")
        self.assertIn("much longer", merged.description)

    def test_empty_incoming_data_does_not_erase_existing(self):
        """Empty incoming values should not overwrite existing data."""
        opp1 = Opportunity(
            title="Event",
            host="Org",
            source="test",
            url="https://example.com/event",
            description="Important description",
            deadline="2026-12-31",
        )

        result1 = self.pipeline.ingest(None, [opp1])
        self.assertEqual(result1.ingested, 1)

        # Update with empty description and deadline
        opp2 = Opportunity(
            title="Event",
            host="Org",
            source="test",
            url="https://example.com/event",
            description="",  # Empty
            deadline=None,  # Empty
        )

        result2 = self.pipeline.ingest(None, [opp2])

        # Verify existing data was preserved
        store = OpportunityStore(path=self.store_path)
        merged = store.get_by_url("https://example.com/event")
        self.assertEqual(merged.description, "Important description")
        self.assertEqual(merged.deadline, "2026-12-31")

    def test_tags_are_merged_not_replaced(self):
        """Tags should be merged (combined), not replaced."""
        opp1 = Opportunity(
            title="Challenge",
            host="Org",
            source="test",
            url="https://example.com/challenge",
            tags=["AI", "Python"],
        )

        result1 = self.pipeline.ingest(None, [opp1])
        self.assertEqual(result1.ingested, 1)

        # Update with additional tags
        opp2 = Opportunity(
            title="Challenge",
            host="Org",
            source="test",
            url="https://example.com/challenge",
            tags=["Machine Learning", "Python"],
        )

        result2 = self.pipeline.ingest(None, [opp2])

        # Verify tags are merged
        store = OpportunityStore(path=self.store_path)
        merged = store.get_by_url("https://example.com/challenge")
        # Should have all unique tags
        self.assertIn("AI", merged.tags)
        self.assertIn("Python", merged.tags)
        self.assertIn("Machine Learning", merged.tags)

    def test_source_identity_is_preserved(self):
        """Source field should be preserved during merge."""
        opp1 = Opportunity(
            title="Event",
            host="Org",
            source="devpost",
            url="https://devpost.com/event",
        )

        result1 = self.pipeline.ingest(None, [opp1])
        self.assertEqual(result1.ingested, 1)

        # Update with different source value (should not override)
        opp2 = Opportunity(
            title="Event",
            host="Org",
            source="mlh",  # Different source
            url="https://devpost.com/event",
        )

        result2 = self.pipeline.ingest(None, [opp2])

        # Source should remain as original
        store = OpportunityStore(path=self.store_path)
        merged = store.get_by_url("https://devpost.com/event")
        self.assertEqual(merged.source, "devpost")


class BatchSemanticTests(unittest.TestCase):
    """Test batch ingestion semantics and partial failures."""

    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.store_path = Path(self._td.name) / "opportunities.json"
        self.pipeline = IngestionPipeline(store=OpportunityStore(path=self.store_path))

    def tearDown(self):
        self._td.cleanup()

    def test_partial_batch_failure_stores_valid_items(self):
        """If some items fail normalization, valid items should still be stored."""
        opp_valid = Opportunity(
            title="Valid Event",
            host="Org",
            source="test",
            url="https://example.com/valid",
        )

        # Invalid item - object without proper attributes (will fail normalization)
        class BadObject:
            def to_dict(self):
                raise ValueError("Cannot serialize")

        invalid_item = BadObject()

        result = self.pipeline.ingest(None, [opp_valid, invalid_item])
        self.assertEqual(result.received, 2)
        self.assertEqual(result.ingested, 1)  # Valid item ingested
        self.assertEqual(result.failed, 1)  # Invalid item failed

        # Verify valid item was stored
        store = OpportunityStore(path=self.store_path)
        all_opps = store.all()
        self.assertEqual(len(all_opps), 1)
        self.assertEqual(all_opps[0].title, "Valid Event")

    def test_metadata_counts_are_accurate(self):
        """IngestionResult counts should be accurate."""
        opps = [
            Opportunity(
                title=f"Event {i}",
                host="Org",
                source="test",
                url=f"https://example.com/event{i}",
            )
            for i in range(5)
        ]

        result1 = self.pipeline.ingest(None, opps)
        self.assertEqual(result1.received, 5)
        self.assertEqual(result1.ingested, 5)
        self.assertEqual(result1.duplicates, 0)

        # Ingest same batch again
        result2 = self.pipeline.ingest(None, opps)
        self.assertEqual(result2.received, 5)
        self.assertEqual(result2.ingested, 0)
        self.assertEqual(result2.duplicates, 5)

    def test_deterministic_ordering_after_merges(self):
        """Stored opportunities should have deterministic ordering."""
        opp1 = Opportunity(
            title="Event A",
            host="Org",
            source="test",
            url="https://example.com/a",
        )
        opp2 = Opportunity(
            title="Event B",
            host="Org",
            source="test",
            url="https://example.com/b",
        )

        self.pipeline.ingest(None, [opp2, opp1])  # Unordered input

        # Fetch in two separate loads (simulating process restart)
        store1 = OpportunityStore(path=self.store_path)
        order1 = [o.url for o in store1.all()]

        store2 = OpportunityStore(path=self.store_path)
        order2 = [o.url for o in store2.all()]

        # Orders should be identical (deterministic)
        self.assertEqual(order1, order2)


class CursorSafetyTests(unittest.TestCase):
    """Test that cursor and freshness updates are safe on failures."""

    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        _state_storage.STATE_DIR = self._td.name
        reset_cursors()
        reset_states()
        self.store_path = Path(self._td.name) / "opportunities.json"

    def tearDown(self):
        self._td.cleanup()

    def test_cursor_not_updated_on_ingestion_failure(self):
        """When ingestion fails, cursor should not be updated."""
        # This test uses the runner to verify end-to-end cursor safety
        from collectors.runner import CollectionRunner
        from source_registry import SourceDefinition, registry as source_registry
        from collectors import register_adapter

        src = SourceDefinition(
            name="Test",
            identifier="cursor-test",
            source_type="scraper",
            update_tier="frequent",
        )
        source_registry.register(src)

        # Register adapter that returns bad data
        class FailingAdapter:
            def __init__(self, source_def):
                self._source_def = source_def

            @property
            def source_id(self):
                return self._source_def.identifier

            def collect(self):
                # Return object that can't be normalized
                return [None]

        register_adapter("cursor-test", FailingAdapter)

        # Run collection (should fail)
        runner = CollectionRunner()
        now = datetime.now(timezone.utc)
        results = runner.run_due_sources(current_time=now)

        # Verify cursor was not set
        cursor = get_cursor("cursor-test")
        self.assertIsNone(cursor)

        # Verify failure was recorded
        result = next(r for r in results if r["source_id"] == "cursor-test")
        self.assertEqual(result["status"], "failed")


if __name__ == "__main__":
    unittest.main()
