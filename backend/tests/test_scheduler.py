import importlib
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

from collectors import state_storage
from collectors.scheduler import CollectionScheduler
from source_registry import SourceDefinition, SourceRegistry


class FakeRunner:
    """Runner double that records the exact source subset selected by a scheduler."""

    def __init__(self, failures=None):
        self.calls = []
        self.failures = set(failures or [])

    def run_due_sources(self, current_time=None, sources=None):
        self.calls.append((current_time, list(sources or [])))
        return [
            {
                "source_id": source.identifier,
                "status": "failed" if source.identifier in self.failures else "collected",
                "collected_count": 0 if source.identifier in self.failures else 1,
                "error": "collection failed" if source.identifier in self.failures else None,
            }
            for source in sources or []
        ]


class CollectionSchedulerTests(unittest.TestCase):
    def setUp(self):
        self._temporary_directory = tempfile.TemporaryDirectory()
        self._original_state_directory = state_storage.STATE_DIR
        state_storage.STATE_DIR = self._temporary_directory.name
        import collectors.freshness as freshness

        self.freshness = importlib.reload(freshness)
        self.freshness.reset_states()
        self.registry = SourceRegistry()
        self.runner = FakeRunner()
        self.now = datetime(2026, 8, 15, 12, 0, tzinfo=timezone.utc)

    def tearDown(self):
        state_storage.STATE_DIR = self._original_state_directory
        import collectors.freshness as freshness

        importlib.reload(freshness)
        self._temporary_directory.cleanup()

    def _register(self, identifier, *, tier="frequent", enabled=True, priority=50):
        source = SourceDefinition(
            name=identifier.title(),
            identifier=identifier,
            source_type="scraper",
            update_tier=tier,
            enabled=enabled,
            priority=priority,
        )
        self.registry.register(source)
        return source

    def _run(self):
        return CollectionScheduler(runner=self.runner, source_registry_instance=self.registry).run_once(self.now)

    def _result_for(self, result, identifier):
        return next(item for item in result.source_results if item.source_id == identifier)

    def test_no_sources_due_collects_nothing(self):
        source = self._register("fresh")
        self.freshness.record_success(source.identifier, self.now)

        result = self._run()

        self.assertEqual(result.source_results[0].status, "skipped_fresh")
        self.assertEqual(self.runner.calls, [])

    def test_never_collected_source_is_scheduled(self):
        self._register("new")

        result = self._run()

        scheduled = self._result_for(result, "new")
        self.assertTrue(scheduled.scheduled)
        self.assertEqual(scheduled.status, "collected")

    def test_disabled_source_is_skipped(self):
        self._register("disabled", enabled=False)

        result = self._run()

        self.assertEqual(self._result_for(result, "disabled").status, "skipped_disabled")
        self.assertEqual(self.runner.calls, [])

    def test_instant_source_is_scheduled(self):
        source = self._register("instant", tier="instant")
        self.freshness.record_success(source.identifier, self.now)

        self.assertTrue(self._result_for(self._run(), "instant").scheduled)

    def test_frequent_source_before_interval_is_skipped(self):
        source = self._register("frequent")
        self.freshness.record_success(source.identifier, self.now - timedelta(minutes=119))

        self.assertEqual(self._result_for(self._run(), "frequent").status, "skipped_fresh")

    def test_frequent_source_after_interval_is_scheduled(self):
        source = self._register("frequent")
        self.freshness.record_success(source.identifier, self.now - timedelta(minutes=120))

        self.assertTrue(self._result_for(self._run(), "frequent").scheduled)

    def test_deep_source_before_interval_is_skipped(self):
        source = self._register("deep", tier="deep")
        self.freshness.record_success(source.identifier, self.now - timedelta(minutes=1439))

        self.assertEqual(self._result_for(self._run(), "deep").status, "skipped_fresh")

    def test_deep_source_after_interval_is_scheduled(self):
        source = self._register("deep", tier="deep")
        self.freshness.record_success(source.identifier, self.now - timedelta(minutes=1440))

        self.assertTrue(self._result_for(self._run(), "deep").scheduled)

    def test_multiple_due_sources_are_all_processed(self):
        self._register("first")
        self._register("second")

        result = self._run()

        self.assertEqual([item.source_id for item in result.source_results], ["first", "second"])
        self.assertEqual([source.identifier for source in self.runner.calls[0][1]], ["first", "second"])

    def test_one_failing_source_does_not_stop_other_due_sources(self):
        self._register("broken")
        self._register("healthy")
        self.runner.failures.add("broken")

        result = self._run()

        self.assertEqual(self._result_for(result, "broken").status, "failed")
        self.assertEqual(self._result_for(result, "healthy").status, "collected")

    def test_supplied_current_time_is_used_deterministically(self):
        source = self._register("time")
        self.freshness.record_success(source.identifier, self.now - timedelta(minutes=120))

        result = self._run()

        self.assertEqual(result.current_time, self.now)
        self.assertEqual(self.runner.calls[0][0], self.now)

    def test_result_ordering_uses_priority_then_identifier(self):
        fresh = self._register("zeta", priority=10)
        self._register("beta", priority=100)
        self._register("alpha", priority=100, enabled=False)
        self.freshness.record_success(fresh.identifier, self.now)

        result = self._run()

        self.assertEqual([item.source_id for item in result.source_results], ["alpha", "beta", "zeta"])
        self.assertEqual(
            [item.status for item in result.source_results],
            ["skipped_disabled", "collected", "skipped_fresh"],
        )

    def test_runner_receives_only_due_sources(self):
        fresh = self._register("fresh")
        self._register("due")
        self.freshness.record_success(fresh.identifier, self.now)

        self._run()

        self.assertEqual([source.identifier for source in self.runner.calls[0][1]], ["due"])


if __name__ == "__main__":
    unittest.main()
