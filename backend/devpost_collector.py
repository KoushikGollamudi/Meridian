"""Collect Devpost hackathon cards for the parsing pipeline."""

from __future__ import annotations

from bs4 import BeautifulSoup
from bs4.element import Tag
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright


def collect_devpost_cards(url: str = "https://devpost.com/hackathons") -> list[Tag]:
    """Load the Devpost hackathons page and return the hackathon card elements."""
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()

        try:
            page.goto(url, wait_until="networkidle", timeout=60000)
        except Exception as navigation_error:
            try:
                page.goto(url, timeout=60000)
            except Exception as fallback_exc:
                raise RuntimeError(
                    "Devpost navigation failed after network-idle and fallback "
                    f"attempts: {navigation_error}; {fallback_exc}"
                ) from fallback_exc

        selector_timeout = None
        try:
            page.wait_for_selector("div.hackathon-tile", timeout=20000)
        except PlaywrightTimeoutError as exc:
            selector_timeout = exc

        soup = BeautifulSoup(page.content(), "html.parser")
        results_region = soup.select_one(
            "#results-and-filters .columns.pb-7.large-9"
        )
        listing = (
            results_region.select_one(".hackathons-container")
            if results_region is not None
            else None
        )
        cards = listing.select("div.hackathon-tile") if listing is not None else []
        if cards:
            return cards
        raise RuntimeError(
            "Devpost listing state could not be verified: no hackathon cards "
            "were found inside the results container"
        ) from selector_timeout


if __name__ == "__main__":
    cards = collect_devpost_cards()
    print(f"Collected {len(cards)} hackathon cards.")