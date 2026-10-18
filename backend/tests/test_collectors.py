import unittest
from unittest.mock import Mock, patch
import tempfile
import importlib

from collectors.base import SourceAdapter
from collectors.devpost_adapter import DevpostAdapter
import collectors as collectors_pkg
from collectors.source_registry import SourceDefinition, registry as source_registry
from collectors import state_storage
from devpost_collector import collect_devpost_cards
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError


class CollectorAdapterTests(unittest.TestCase):
    def setUp(self):
        self._temporary_directory = tempfile.TemporaryDirectory()
        self._original_state_directory = state_storage.STATE_DIR
        state_storage.STATE_DIR = self._temporary_directory.name
        import collectors.cursor as cursor_module

        self.cursor_module = importlib.reload(cursor_module)
        self.cursor_module.reset_cursors()

    def tearDown(self):
        self.cursor_module.reset_cursors()
        state_storage.STATE_DIR = self._original_state_directory
        import collectors.cursor as cursor_module

        importlib.reload(cursor_module)
        self._temporary_directory.cleanup()

    def _collect_from_html(self, html):
        playwright = Mock()
        browser = Mock()
        page = Mock()
        playwright.chromium.launch.return_value = browser
        browser.new_page.return_value = page
        page.wait_for_selector.side_effect = PlaywrightTimeoutError("cards not found")
        page.content.return_value = html

        with patch("devpost_collector.sync_playwright") as start_playwright:
            start_playwright.return_value.__enter__.return_value = playwright
            return collect_devpost_cards()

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

    def test_devpost_navigation_failure_is_not_reported_as_empty(self):
        playwright = Mock()
        browser = Mock()
        page = Mock()
        playwright.chromium.launch.return_value = browser
        browser.new_page.return_value = page
        page.goto.side_effect = [
            RuntimeError("network-idle navigation failed"),
            RuntimeError("fallback navigation failed"),
        ]

        with patch("devpost_collector.sync_playwright") as start_playwright:
            start_playwright.return_value.__enter__.return_value = playwright
            with self.assertRaisesRegex(RuntimeError, "Devpost navigation failed") as error:
                collect_devpost_cards()

        self.assertIn("fallback navigation failed", str(error.exception))
        page.wait_for_selector.assert_not_called()

    def test_devpost_zero_count_after_selector_timeout_fails_safely(self):
        html = (
            '<div id="results-and-filters">'
            '<div class="columns pb-7 large-9">'
            '<div><p class="result-count">Showing 0 hackathons</p></div>'
            '<div class="hackathons-container"></div>'
            "</div></div>"
        )

        with self.assertRaisesRegex(RuntimeError, "listing state could not be verified"):
            self._collect_from_html(html)

    def test_devpost_positive_count_without_cards_fails(self):
        html = (
            '<div id="results-and-filters">'
            '<div class="columns pb-7 large-9">'
            '<p class="result-count">Showing 1 hackathons</p>'
            '<div class="hackathons-container"></div>'
            "</div></div>"
        )

        with self.assertRaisesRegex(RuntimeError, "listing state could not be verified"):
            self._collect_from_html(html)

    def test_devpost_missing_count_does_not_verify_empty_listing(self):
        html = (
            '<div id="results-and-filters">'
            '<div class="columns pb-7 large-9">'
            '<div class="hackathons-container"></div>'
            "</div></div>"
        )

        with self.assertRaisesRegex(RuntimeError, "listing state could not be verified"):
            self._collect_from_html(html)

    def test_devpost_malformed_count_does_not_verify_empty_listing(self):
        html = (
            '<div id="results-and-filters">'
            '<div class="columns pb-7 large-9">'
            '<p class="result-count">No hackathons</p>'
            '<div class="hackathons-container"></div>'
            "</div></div>"
        )

        with self.assertRaisesRegex(RuntimeError, "listing state could not be verified"):
            self._collect_from_html(html)

    def test_devpost_missing_listing_container_does_not_verify_empty(self):
        html = (
            '<div id="results-and-filters">'
            '<div class="columns pb-7 large-9">'
            '<p class="result-count">Showing 0 hackathons</p>'
            "</div></div>"
        )

        with self.assertRaisesRegex(RuntimeError, "listing state could not be verified"):
            self._collect_from_html(html)

    def test_devpost_unrelated_zero_count_does_not_verify_empty_listing(self):
        html = (
            '<div class="unrelated"><p class="result-count">Showing 0 hackathons</p></div>'
            '<div id="results-and-filters">'
            '<div class="columns pb-7 large-9">'
            '<div class="hackathons-container"></div>'
            "</div></div>"
        )

        with self.assertRaisesRegex(RuntimeError, "listing state could not be verified"):
            self._collect_from_html(html)

    def test_devpost_card_outside_results_container_is_ignored(self):
        html = (
            '<div class="hackathon-tile"><h3>Unrelated card</h3></div>'
            '<div id="results-and-filters">'
            '<div class="columns pb-7 large-9">'
            '<p class="result-count">Showing 1 hackathons</p>'
            '<div class="hackathons-container"></div>'
            "</div></div>"
        )

        with self.assertRaisesRegex(RuntimeError, "listing state could not be verified"):
            self._collect_from_html(html)

    def test_devpost_listing_with_cards_is_collected(self):
        playwright = Mock()
        browser = Mock()
        page = Mock()
        playwright.chromium.launch.return_value = browser
        browser.new_page.return_value = page
        page.content.return_value = (
            '<div id="results-and-filters">'
            '<div class="columns pb-7 large-9">'
            '<p class="result-count">Showing 1 hackathons</p>'
            '<div class="hackathons-container">'
            '<div class="hackathon-tile"><h3>Example Hackathon</h3></div>'
            "</div></div></div>"
        )

        with patch("devpost_collector.sync_playwright") as start_playwright:
            start_playwright.return_value.__enter__.return_value = playwright
            cards = collect_devpost_cards()

        self.assertEqual(len(cards), 1)
        self.assertEqual(cards[0].select_one("h3").get_text(strip=True), "Example Hackathon")

    def test_devpost_selector_timeout_without_verified_empty_state_fails(self):
        playwright = Mock()
        browser = Mock()
        page = Mock()
        playwright.chromium.launch.return_value = browser
        browser.new_page.return_value = page
        page.wait_for_selector.side_effect = PlaywrightTimeoutError("cards did not load")
        page.content.return_value = "<html><body>Listing status unavailable</body></html>"

        with patch("devpost_collector.sync_playwright") as start_playwright:
            start_playwright.return_value.__enter__.return_value = playwright
            with self.assertRaisesRegex(RuntimeError, "listing state could not be verified"):
                collect_devpost_cards()


if __name__ == "__main__":
    unittest.main()
