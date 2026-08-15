import unittest
from datetime import datetime, timedelta, timezone

from source_registry import SourceDefinition
import tempfile
import importlib

from collectors import state_storage as _state_storage


def _reload_freshness(tmpdir):
    _state_storage.STATE_DIR = tmpdir
    import collectors.freshness as freshness_mod

    importlib.reload(freshness_mod)
    return freshness_mod


freshness = None

INTERVALS_MINUTES = None
CollectionState = None
is_due = None
record_success = None
record_failure = None
get_state = None
reset_states = None




class FreshnessTests(unittest.TestCase):
    def setUp(self):
        # Use an isolated temporary state directory per test and reload freshness
        self._td = tempfile.TemporaryDirectory()
        mod = _reload_freshness(self._td.name)
        global freshness, INTERVALS_MINUTES, CollectionState, is_due, record_success, record_failure, get_state, reset_states
        freshness = mod
        INTERVALS_MINUTES = mod.INTERVALS_MINUTES
        CollectionState = mod.CollectionState
        is_due = mod.is_due
        record_success = mod.record_success
        record_failure = mod.record_failure
        get_state = mod.get_state
        reset_states = mod.reset_states
        reset_states()

    def test_never_collected_is_due(self):
        src = SourceDefinition(name="A", identifier="a", source_type="scraper", update_tier="frequent")
        self.assertTrue(is_due(src))

    def test_instant_always_due(self):
        src = SourceDefinition(name="I", identifier="inst", source_type="scraper", update_tier="instant")
        # record a success now
        now = datetime.now(timezone.utc)
        record_success("inst", now)
        self.assertTrue(is_due(src))

    def test_frequent_before_interval_not_due(self):
        src = SourceDefinition(name="F", identifier="freq", source_type="scraper", update_tier="frequent")
        now = datetime.now(timezone.utc)
        record_success("freq", now - timedelta(minutes=INTERVALS_MINUTES["frequent"] - 1))
        self.assertFalse(is_due(src, current_time=now))

    def test_frequent_after_interval_due(self):
        src = SourceDefinition(name="F", identifier="freq2", source_type="scraper", update_tier="frequent")
        now = datetime.now(timezone.utc)
        record_success("freq2", now - timedelta(minutes=INTERVALS_MINUTES["frequent"] + 1))
        self.assertTrue(is_due(src, current_time=now))

    def test_deep_before_24h_not_due(self):
        src = SourceDefinition(name="D", identifier="deep", source_type="scraper", update_tier="deep")
        now = datetime.now(timezone.utc)
        record_success("deep", now - timedelta(minutes=INTERVALS_MINUTES["deep"] - 10))
        self.assertFalse(is_due(src, current_time=now))

    def test_deep_after_24h_due(self):
        src = SourceDefinition(name="D", identifier="deep2", source_type="scraper", update_tier="deep")
        now = datetime.now(timezone.utc)
        record_success("deep2", now - timedelta(minutes=INTERVALS_MINUTES["deep"] + 5))
        self.assertTrue(is_due(src, current_time=now))

    def test_disabled_source_never_due(self):
        src = SourceDefinition(name="X", identifier="x", source_type="scraper", update_tier="frequent", enabled=False)
        self.assertFalse(is_due(src))

    def test_failed_collection_does_not_update_freshness(self):
        src = SourceDefinition(name="F", identifier="fail", source_type="scraper", update_tier="frequent")
        now = datetime.now(timezone.utc)
        # failure should not set last_collected_at
        record_failure("fail", now)
        state = get_state("fail")
        self.assertIsNotNone(state)
        self.assertIsNone(state.last_collected_at)
        self.assertTrue(is_due(src, current_time=now))

    def test_timezone_aware_datetimes_required(self):
        src = SourceDefinition(name="T", identifier="t", source_type="scraper", update_tier="frequent")
        naive = datetime.utcnow()  # naive
        with self.assertRaises(ValueError):
            record_success("t", naive)

    def test_unknown_tier_raises(self):
        src = SourceDefinition(name="U", identifier="u", source_type="scraper", update_tier="monthly")
        with self.assertRaises(ValueError):
            is_due(src)


if __name__ == "__main__":
    unittest.main()
