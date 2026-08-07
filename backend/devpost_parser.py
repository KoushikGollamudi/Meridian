"""Parse Devpost hackathon cards into standardized Opportunity objects."""

from __future__ import annotations

from typing import Iterable

from bs4 import BeautifulSoup
from bs4.element import Tag

from models.opportunity import Opportunity


def _get_text(node: Tag | None, default: str = "Unknown") -> str:
    """Return the visible text for a node or a fallback value."""
    if node is None:
        return default
    text = node.get_text(strip=True)
    return text or default


def parse_devpost_cards(cards: Iterable[Tag]) -> list[Opportunity]:
    """Create Opportunity objects from Devpost hackathon card elements."""
    opportunities = []

    for card in cards:
        title = _get_text(card.select_one("h3"), "Unknown")
        host = _get_text(card.select_one(".host .label"), "Unknown")
        prize = _get_text(card.select_one(".prize"), "Unknown")

        url = None
        main_anchor = card.select_one("a.tile-anchor")
        if main_anchor and main_anchor.has_attr("href"):
            url = main_anchor["href"]
            if url.startswith("//"):
                url = "https:" + url

        tags = []
        for tag in card.select('span[class*="theme-label"]'):
            tag_name = tag.get_text(strip=True)
            if tag_name:
                tags.append(tag_name)

        deadline = _get_text(card.select_one(".submission-period"), "Unknown")
        location = _get_text(card.select_one(".info span"), "Unknown")
        participants = _get_text(card.select_one(".participants"), "Unknown")

        thumbnail = None
        img = card.select_one("img.hackathon-thumbnail")
        if img and img.has_attr("src"):
            thumbnail = img["src"]
            if thumbnail.startswith("//"):
                thumbnail = "https:" + thumbnail

        opportunities.append(
            Opportunity(
                title=title,
                host=host,
                source="devpost",
                url=url,
                description=None,
                prize=prize,
                deadline=deadline,
                location=location,
                online=None,
                eligibility=[],
                minimum_age=None,
                maximum_age=None,
                tags=tags,
                participants=participants,
                thumbnail=thumbnail,
            )
        )

    return opportunities


def parse_devpost_html(html: str) -> list[Opportunity]:
    """Parse Devpost HTML content into Opportunity objects."""
    soup = BeautifulSoup(html, "html.parser")
    return parse_devpost_cards(soup.select("div.hackathon-tile"))


if __name__ == "__main__":
    from devpost_collector import collect_devpost_cards

    opportunities = parse_devpost_cards(collect_devpost_cards())
    print(f"Parsed {len(opportunities)} opportunities.")