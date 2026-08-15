import unittest
from pathlib import Path
from collectors.strategy_executor import StrategyExecutor
from collectors.strategy import ApiStrategy, ScraperStrategy
from source_registry import SourceDefinition
from unittest.mock import Mock, patch
from collectors.cursor import get as get_cursor
import tempfile


class StrategyExecutorTests(unittest.TestCase):
    def test_first_strategy_succeeds_second_not_called(self):
        exec = StrategyExecutor()
        src = SourceDefinition(name="X", identifier="x", source_type="api")

        called = {"a": False, "b": False}

        def a():
            called["a"] = True
            return [1]

        def b():
            called["b"] = True
            return [2]

        result = exec.execute(src, [(ApiStrategy(), a), (ScraperStrategy(), b)])
        self.assertTrue(result.success)
        self.assertEqual(result.opportunities, [1])
        self.assertTrue(called["a"])
        self.assertFalse(called["b"])

    def test_first_fails_second_succeeds(self):
        exec = StrategyExecutor()
        src = SourceDefinition(name="Y", identifier="y", source_type="api")

        def a():
            raise RuntimeError("boom")

        def b():
            return ["ok"]

        result = exec.execute(src, [(ApiStrategy(), a), (ScraperStrategy(), b)])
        self.assertTrue(result.success)
        self.assertEqual(result.opportunities, ["ok"]) 
        self.assertIn("attempts", result.metadata)

    def test_all_failures_return_failed_result(self):
        exec = StrategyExecutor()
        src = SourceDefinition(name="Z", identifier="z", source_type="api")

        def a():
            raise RuntimeError("a-fail")

        def b():
            raise RuntimeError("b-fail")

        result = exec.execute(src, [(ApiStrategy(), a), (ScraperStrategy(), b)])
        self.assertFalse(result.success)
        self.assertIn("attempts", result.metadata)
        self.assertEqual(len(result.metadata["attempts"]), 2)

    def test_devpost_api_stub_falls_back_to_scraper_and_updates_cursor(self):
        from collectors.devpost_adapter import DevpostAdapter
        from source_registry import get as get_source
        from collectors import state_storage
        import collectors.cursor as cursor_mod
        import importlib

        original_state_dir = state_storage.STATE_DIR
        def restore_cursor_state():
            state_storage.STATE_DIR = original_state_dir
            importlib.reload(cursor_mod)

        self.addCleanup(restore_cursor_state)

        with tempfile.TemporaryDirectory() as td:
            state_storage.STATE_DIR = td
            importlib.reload(cursor_mod)

            src = get_source("devpost")
            # ensure no pre-existing cursors in this temporary state dir
            cursor_mod.reset_cursors()
            adapter = DevpostAdapter(src)

            # initial cursor should be None
            self.assertIsNone(get_cursor("devpost"))

            # Patch API strat to raise and ensure scraper runs
            with patch("devpost_scraper.run_devpost_pipeline", return_value=[Mock(url="u1")]) as mock_run:
                strategies = [ApiStrategy(), ScraperStrategy()]
                result = adapter.execute_with_strategies(strategies)
                self.assertTrue(result.success)
                # scraper pipeline should have been called
                mock_run.assert_called()

                # Run ingestion pipeline and only then set cursor.
                from ingestion.pipeline import IngestionPipeline
                from ingestion.store import OpportunityStore

                pipeline = IngestionPipeline(store=OpportunityStore(path=Path(td) / "opportunities.json"))
                ingestion_result = pipeline.ingest(src, result.opportunities)
                proposed = None
                if getattr(result, "metadata", None) and result.metadata.get("proposed_cursor"):
                    proposed = result.metadata.get("proposed_cursor")
                elif ingestion_result.proposed_cursor:
                    proposed = ingestion_result.proposed_cursor

                if ingestion_result.ingested > 0 and proposed:
                    from collectors.cursor import set as set_cursor

                    set_cursor("devpost", proposed, None)

            # cursor should now be set
            c = cursor_mod.get("devpost")
            self.assertIsNotNone(c)
            self.assertEqual(c.cursor_value, "u1")

    def test_cursor_not_updated_when_all_strategies_fail(self):
        from collectors.devpost_adapter import DevpostAdapter
        from collectors.cursor import get as get_cursor, set as set_cursor
        from source_registry import get as get_source

        src = get_source("devpost")
        adapter = DevpostAdapter(src)

        # set initial cursor
        set_cursor("devpost", "orig", None)

        # Provide strategies that both fail
        def fail():
            raise RuntimeError("fail")

        res = StrategyExecutor().execute(src, [(ApiStrategy(), fail), (ScraperStrategy(), fail)])
        self.assertFalse(res.success)
        c = get_cursor("devpost")
        self.assertIsNotNone(c)
        self.assertEqual(c.cursor_value, "orig")


if __name__ == "__main__":
    unittest.main()
