"""Collect Devpost hackathon cards for the parsing pipeline."""

from __future__ import annotations

from bs4 import BeautifulSoup
from bs4.element import Tag
from playwright.sync_api import sync_playwright


def collect_devpost_cards(url: str = "https://devpost.com/hackathons") -> list[Tag]:
    """Load the Devpost hackathons page and return the hackathon card elements."""
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()

        try:
            page.goto(url, wait_until="networkidle", timeout=60000)
        except Exception as exc:
            print("goto networkidle failed, falling back:", exc)
            try:
                page.goto(url, timeout=60000)
            except Exception as fallback_exc:
                print("fallback goto failed:", fallback_exc)

        try:
            page.wait_for_selector("div.hackathon-tile", timeout=20000)
        except Exception:
            pass

        soup = BeautifulSoup(page.content(), "html.parser")
        return soup.select("div.hackathon-tile")


if __name__ == "__main__":
    cards = collect_devpost_cards()
    print(f"Collected {len(cards)} hackathon cards.")