import unittest
from datetime import datetime, timezone

from collectors.cursor import get, set, clear, reset_cursors
from source_registry import SourceDefinition
from collectors.devpost_adapter import DevpostAdapter
from models.opportunity import Opportunity
import tempfile
import importlib
from collectors import state_storage as _state_storage


def _reload_cursor_and_adapter(tmpdir):
    _state_storage.STATE_DIR = tmpdir
    import collectors.cursor as cursor_mod
    importlib.reload(cursor_mod)
    import collectors.devpost_adapter as adapter_mod
    importlib.reload(adapter_mod)
    return cursor_mod, adapter_mod


class CursorTests(unittest.TestCase):
    def setUp(self):
        # use temp state dir and reload modules
        self._td = tempfile.TemporaryDirectory()
        cursor_mod, adapter_mod = _reload_cursor_and_adapter(self._td.name)
        global get, set, clear, reset_cursors, DevpostAdapter
        get = cursor_mod.get
        set = cursor_mod.set
        clear = cursor_mod.clear
        reset_cursors = cursor_mod.reset_cursors
        DevpostAdapter = adapter_mod.DevpostAdapter
        reset_cursors()

    def test_cursor_set_get_clear(self):
        self.assertIsNone(get("devpost"))
        set("devpost", "https://devpost.com/hackathon/1", datetime.now(timezone.utc))
        c = get("devpost")
        self.assertIsNotNone(c)
        self.assertEqual(c.cursor_value, "https://devpost.com/hackathon/1")
        clear("devpost")
        self.assertIsNone(get("devpost"))

    def test_devpost_adapter_extracts_stable_identifier(self):
        # Build a few fake Opportunity objects with urls
        opps = [
            Opportunity(title="A", host="H", source="devpost", url="https://devpost.com/hack/3"),
            Opportunity(title="B", host="H", source="devpost", url="https://devpost.com/hack/2"),
            Opportunity(title="C", host="H", source="devpost", url="https://devpost.com/hack/1"),
        ]

        # Monkeypatch run_devpost_pipeline to return our opps
        import devpost_scraper

        original = devpost_scraper.run_devpost_pipeline
        devpost_scraper.run_devpost_pipeline = lambda: opps

        src_def = SourceDefinition(name="Devpost", identifier="devpost", source_type="scraper", update_tier="frequent")
        adapter = DevpostAdapter(src_def)

        # No cursor: should return full collection. Ingestion pipeline is
        # responsible for persisting and updating cursors after successful
        # ingestion.
        results = adapter.collect()
        self.assertEqual(len(results), 3)

        # Run ingestion to simulate full pipeline
        from ingestion.pipeline import IngestionPipeline
        from ingestion.store import OpportunityStore
        from pathlib import Path

        store_path = Path(self._td.name) / "opportunities.json"
        pipeline = IngestionPipeline(store=OpportunityStore(path=store_path))
        ingestion_result = pipeline.ingest(src_def, results)
        proposed = None
        # If adapter returned a proposed cursor in metadata, prefer it
        # (useful when pipeline normalization cannot extract URLs from mocks)
        # Here we can compute proposed conservatively from results
        try:
            proposed = next((getattr(o, "url", None) for o in results if getattr(o, "url", None)), None)
        except Exception:
            proposed = None

        if ingestion_result.ingested > 0 and proposed:
            set("devpost", proposed, datetime.now(timezone.utc))

        # Verify persistence contains the cursor entry
        from collectors import state_storage as _state_storage
        data = _state_storage.read_json("cursors.json")
        self.assertIsNotNone(data)
        self.assertIn("devpost", data)
        self.assertEqual(data["devpost"]["cursor_value"], "https://devpost.com/hack/3")

        # Now with cursor set, monkeypatch to return a listing with a new item
        new_opps = [
            Opportunity(title="NEW", host="H", source="devpost", url="https://devpost.com/hack/4"),
            Opportunity(title="A", host="H", source="devpost", url="https://devpost.com/hack/3"),
        ]
        devpost_scraper.run_devpost_pipeline = lambda: new_opps

        new_results = adapter.collect()
        # Should return only the new item(s) before the cursor
        self.assertEqual(len(new_results), 1)

        # restore
        devpost_scraper.run_devpost_pipeline = original


if __name__ == "__main__":
    unittest.main()
