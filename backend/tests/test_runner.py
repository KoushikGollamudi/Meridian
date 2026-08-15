import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from source_registry import SourceDefinition, registry as source_registry
from collectors import register_adapter, get_adapter, AdapterNotFoundError
from collectors.runner import CollectionRunner
from collectors.freshness import reset_states, get_state


class FakeAdapter:
    def __init__(self, source_def):
        self._source_def = source_def

    @property
    def source_id(self):
        return self._source_def.identifier

    def collect(self):
        return [1, 2, 3]


class NoneAdapter(FakeAdapter):
    def collect(self):
        return None


class FailingAdapter(FakeAdapter):
    def collect(self):
        raise RuntimeError("collection failed")


class RunnerTests(unittest.TestCase):
    def setUp(self):
        reset_states()
        # Prevent the real Devpost pipeline from running during runner tests
        self._patcher = patch("devpost_scraper.run_devpost_pipeline", return_value=[])
        self._mock_run = self._patcher.start()

    def test_due_source_is_collected(self):
        src = SourceDefinition(name="A", identifier="run-a", source_type="scraper", update_tier="frequent")
        source_registry.register(src)
        register_adapter("run-a", FakeAdapter)

        now = datetime.now(timezone.utc)
        runner = CollectionRunner()
        results = runner.run_due_sources(current_time=now)

        # Find our source in results
        res = next(r for r in results if r["source_id"] == "run-a")
        self.assertEqual(res["status"], "collected")
        self.assertEqual(res["collected_count"], 3)
        state = get_state("run-a")
        self.assertIsNotNone(state)
        self.assertEqual(state.status, "success")

    def test_fresh_source_is_skipped(self):
        src = SourceDefinition(name="B", identifier="run-b", source_type="scraper", update_tier="frequent")
        source_registry.register(src)
        register_adapter("run-b", FakeAdapter)

        now = datetime.now(timezone.utc)
        # record success just now so not due
        from collectors.freshness import record_success

        record_success("run-b", now)
        runner = CollectionRunner()
        results = runner.run_due_sources(current_time=now)
        res = next(r for r in results if r["source_id"] == "run-b")
        self.assertEqual(res["status"], "skipped")

    def test_disabled_source_is_skipped(self):
        src = SourceDefinition(name="X", identifier="run-x", source_type="scraper", enabled=False, update_tier="frequent")
        source_registry.register(src)
        register_adapter("run-x", FakeAdapter)

        runner = CollectionRunner()
        results = runner.run_due_sources()
        res = next(r for r in results if r["source_id"] == "run-x")
        self.assertEqual(res["status"], "skipped")

    def test_failed_collection_records_failure(self):
        src = SourceDefinition(name="F", identifier="run-f", source_type="scraper", update_tier="frequent")
        source_registry.register(src)
        register_adapter("run-f", FailingAdapter)

        now = datetime.now(timezone.utc)
        runner = CollectionRunner()
        results = runner.run_due_sources(current_time=now)
        res = next(r for r in results if r["source_id"] == "run-f")
        self.assertEqual(res["status"], "failed")
        self.assertIn("collection failed", res["error"])
        state = get_state("run-f")
        self.assertIsNotNone(state)
        self.assertEqual(state.status, "failed")
        self.assertIsNone(state.last_collected_at)

    def test_failed_source_does_not_stop_others(self):
        s1 = SourceDefinition(name="S1", identifier="s1", source_type="scraper", update_tier="frequent")
        s2 = SourceDefinition(name="S2", identifier="s2", source_type="scraper", update_tier="frequent")
        source_registry.register(s1)
        source_registry.register(s2)
        register_adapter("s1", FailingAdapter)
        register_adapter("s2", FakeAdapter)

        now = datetime.now(timezone.utc)
        runner = CollectionRunner()
        results = runner.run_due_sources(current_time=now)
        # Find by source id
        r1 = next(r for r in results if r["source_id"] == "s1")
        r2 = next(r for r in results if r["source_id"] == "s2")
        self.assertEqual(r1["status"], "failed")
        self.assertEqual(r2["status"], "collected")

    def test_collected_count_none_is_zero(self):
        src = SourceDefinition(name="N", identifier="none", source_type="scraper", update_tier="frequent")
        source_registry.register(src)
        register_adapter("none", NoneAdapter)

        now = datetime.now(timezone.utc)
        runner = CollectionRunner()
        results = runner.run_due_sources(current_time=now)
        res = next(r for r in results if r["source_id"] == "none")
        self.assertEqual(res["collected_count"], 0)

    def test_unknown_adapter_fails(self):
        src = SourceDefinition(name="U", identifier="unknown", source_type="scraper", update_tier="frequent")
        source_registry.register(src)

        now = datetime.now(timezone.utc)
        runner = CollectionRunner()
        results = runner.run_due_sources(current_time=now)
        res = next(r for r in results if r["source_id"] == "unknown")
        self.assertEqual(res["status"], "failed")
        self.assertTrue(res["error"]) 

    def test_supplied_current_time_used_consistently(self):
        src = SourceDefinition(name="T", identifier="time", source_type="scraper", update_tier="frequent")
        source_registry.register(src)
        register_adapter("time", FakeAdapter)

        now = datetime.now(timezone.utc) - timedelta(minutes=9999)
        runner = CollectionRunner()
        results = runner.run_due_sources(current_time=now)
        # ensure recorded timestamp equals supplied time
        from collectors.freshness import get_state

        state = get_state("time")
        self.assertIsNotNone(state)
        self.assertEqual(state.last_collected_at, now)

    def tearDown(self):
        self._patcher.stop()


if __name__ == "__main__":
    unittest.main()
