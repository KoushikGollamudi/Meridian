import unittest

from source_registry import (
    SourceDefinition,
    SourceRegistry,
    registry as module_registry,
)


class SourceRegistryTests(unittest.TestCase):
    def test_register_and_retrieve_source(self):
        registry = SourceRegistry()
        src = SourceDefinition(
            name="Test Source",
            identifier="testsource",
            source_type="api",
            base_url="https://example.com",
            enabled=True,
            priority=10,
            update_tier="instant",
        )

        registry.register(src)
        fetched = registry.get("testsource")
        self.assertEqual(fetched.identifier, src.identifier)
        self.assertEqual(fetched.name, src.name)
        self.assertEqual(fetched.source_type, src.source_type)
        # default strategies should include the source_type
        self.assertEqual(fetched.strategies, ["api"])
        self.assertEqual(len(registry.all()), 1)

    def test_duplicate_source_rejected(self):
        registry = SourceRegistry()
        src = SourceDefinition(
            name="A",
            identifier="dup",
            source_type="api",
            update_tier="frequent",
        )
        registry.register(src)
        with self.assertRaises(ValueError):
            registry.register(src)

    def test_invalid_source_type(self):
        registry = SourceRegistry()
        with self.assertRaises(ValueError):
            registry.register(
                SourceDefinition(
                    name="Bad",
                    identifier="bad",
                    source_type="unsupported",
                    update_tier="frequent",
                )
            )

    def test_invalid_update_tier(self):
        registry = SourceRegistry()
        with self.assertRaises(ValueError):
            registry.register(
                SourceDefinition(
                    name="BadTier",
                    identifier="badtier",
                    source_type="scraper",
                    update_tier="monthly",
                )
            )

    def test_list_all_sources(self):
        registry = SourceRegistry()
        a = SourceDefinition(name="A", identifier="a", source_type="api", update_tier="instant")
        b = SourceDefinition(name="B", identifier="b", source_type="scraper", update_tier="frequent")
        registry.register(a)
        registry.register(b)
        all_names = [s.name for s in registry.all()]
        self.assertCountEqual(all_names, ["A", "B"])

    def test_devpost_registered_in_module_registry(self):
        # module_registry is the module-level registry created at import time
        devpost = module_registry.get("devpost")
        self.assertEqual(devpost.identifier, "devpost")
        self.assertEqual(devpost.name, "Devpost")
        self.assertEqual(devpost.source_type, "scraper")
        self.assertEqual(devpost.update_tier, "frequent")
        # Devpost should explicitly declare API-first then scraper fallback
        self.assertTrue(hasattr(devpost, "strategies"))
        self.assertEqual(devpost.strategies, ["api", "scraper"])

    def test_default_strategy_configuration(self):
        registry = SourceRegistry()
        a = SourceDefinition(name="A", identifier="a", source_type="scraper", update_tier="frequent")
        registry.register(a)
        fetched = registry.get("a")
        # default strategies should include the source_type
        self.assertEqual(fetched.strategies, ["scraper"])

    def test_rejects_unsupported_strategy(self):
        registry = SourceRegistry()
        with self.assertRaises(ValueError):
            registry.register(
                SourceDefinition(name="Bad", identifier="bad", source_type="scraper", strategies=["bogus"], update_tier="frequent")
            )

    def test_rejects_empty_strategy_list(self):
        registry = SourceRegistry()
        with self.assertRaises(ValueError):
            registry.register(
                SourceDefinition(name="Empty", identifier="empty", source_type="scraper", strategies=[], update_tier="frequent")
            )

    def test_rejects_duplicate_strategy(self):
        registry = SourceRegistry()
        with self.assertRaises(ValueError):
            registry.register(
                SourceDefinition(name="Dup", identifier="dup", source_type="scraper", strategies=["api", "api"], update_tier="frequent")
            )

    def test_rejects_inconsistent_source_type_and_strategies(self):
        registry = SourceRegistry()
        # source_type is scraper but strategies do not include it
        with self.assertRaises(ValueError):
            registry.register(
                SourceDefinition(name="Incon", identifier="incon", source_type="scraper", strategies=["api"], update_tier="frequent")
            )


if __name__ == "__main__":
    unittest.main()
