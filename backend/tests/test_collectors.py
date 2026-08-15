import unittest
from unittest.mock import patch

from collectors.base import SourceAdapter
from collectors.devpost_adapter import DevpostAdapter
import collectors as collectors_pkg
from source_registry import SourceDefinition, registry as source_registry


class CollectorAdapterTests(unittest.TestCase):
    def test_source_adapter_contract(self):
        # Ensure the interface defines required members
        self.assertTrue(hasattr(SourceAdapter, "source_id"))
        self.assertTrue(hasattr(SourceAdapter, "collect"))

    def test_devpost_adapter_exists_and_id(self):
        src_def = source_registry.get("devpost")
        adapter = DevpostAdapter(src_def)
        self.assertEqual(adapter.source_id, "devpost")

    def test_get_adapter_returns_devpost_adapter(self):
        # Request the adapter without manually registering it; built-ins should be auto-registered
        with patch("devpost_scraper.run_devpost_pipeline", return_value=[]) as mocked:
            adapter = collectors_pkg.get_adapter("devpost")
            self.assertIsInstance(adapter, DevpostAdapter)
            # collect should call the underlying pipeline
            result = adapter.collect()
            self.assertEqual(result, [])
            mocked.assert_called_once()

    def test_unknown_adapter_raises(self):
        with self.assertRaises(collectors_pkg.AdapterNotFoundError):
            collectors_pkg.get_adapter("no-such-source")

    def test_disabled_source_cannot_be_collected(self):
        # Create a disabled source and register it
        disabled = SourceDefinition(
            name="Disabled",
            identifier="disabled",
            source_type="scraper",
            enabled=False,
            update_tier="frequent",
        )
        source_registry.register(disabled)
        collectors_pkg.register_adapter("disabled", DevpostAdapter)

        with self.assertRaises(collectors_pkg.DisabledSourceError):
            collectors_pkg.get_adapter("disabled")


if __name__ == "__main__":
    unittest.main()
