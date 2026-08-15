import unittest
from collectors import strategy
from source_registry import SourceDefinition
from models.opportunity import Opportunity
from collectors.devpost_adapter import DevpostAdapter
from unittest.mock import patch


class StrategyTests(unittest.TestCase):
    def test_collection_result_structure(self):
        src = SourceDefinition(name="X", identifier="x", source_type="scraper")
        s = strategy.ScraperStrategy()
        result = s.wrap_collection(lambda: [Opportunity("T")], src, incremental=False)
        self.assertEqual(result.source_id, "x")
        self.assertEqual(result.strategy, "scraper")
        self.assertTrue(result.collected_at.tzinfo is not None)
        self.assertTrue(result.success)

    def test_api_strategy_stub(self):
        src = SourceDefinition(name="A", identifier="a", source_type="api")
        s = strategy.ApiStrategy()
        def fail():
            raise NotImplementedError("api not implemented")
        result = s.wrap_collection(fail, src, incremental=False)
        self.assertFalse(result.success)
        self.assertIn("not implemented", result.error.lower())

    def test_scraper_executes_callable(self):
        src = SourceDefinition(name="S", identifier="s", source_type="scraper")
        s = strategy.ScraperStrategy()
        result = s.wrap_collection(lambda: [1,2,3], src, incremental=True)
        self.assertTrue(result.success)
        self.assertEqual(result.opportunities, [1,2,3])
        self.assertTrue(result.incremental)

    def test_community_exists(self):
        src = SourceDefinition(name="C", identifier="c", source_type="community")
        strategies = strategy.get_strategies_for_source(src)
        self.assertEqual(len(strategies), 1)
        self.assertEqual(strategies[0].name, "community")

    def test_get_strategies_uses_source_definition(self):
        # explicit api->scraper
        dev = SourceDefinition(name="Devpost", identifier="devpost", source_type="scraper", strategies=["api", "scraper"])
        strategies = strategy.get_strategies_for_source(dev)
        self.assertEqual([s.name for s in strategies], ["api", "scraper"])

    def test_default_strategy_is_source_type(self):
        s = SourceDefinition(name="X", identifier="x", source_type="scraper")
        strategies = strategy.get_strategies_for_source(s)
        self.assertEqual([st.name for st in strategies], ["scraper"])

    def test_invalid_source_type_raises(self):
        bogus = SourceDefinition(name="B", identifier="b", source_type="bogus")
        with self.assertRaises(ValueError):
            # get_strategies_for_source will error because strategies/source_type are unsupported
            strategy.get_strategies_for_source(bogus)

    def test_devpost_adapter_uses_scraper_strategy(self):
        src = SourceDefinition(name="Devpost", identifier="devpost", source_type="scraper")
        adapter = DevpostAdapter(src)
        # adapter should declare a collection_strategy and it should be a scraper
        self.assertTrue(hasattr(adapter, "collection_strategy"))
        self.assertEqual(adapter.collection_strategy.name, "scraper")

        # Patch the underlying pipeline so no network access occurs
        with patch("devpost_scraper.run_devpost_pipeline", return_value=[Opportunity("T", url="u")]):
            res = adapter.collect()
            self.assertIsInstance(res, list)
            self.assertEqual(len(res), 1)


if __name__ == "__main__":
    unittest.main()
