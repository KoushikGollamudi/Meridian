from pathlib import Path

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

from models.opportunity import Opportunity
from utils.json_storage import save_opportunities

opportunities = []

with sync_playwright() as p:

    browser = p.chromium.launch(headless=True)

    page = browser.new_page()

    try:
        page.goto("https://devpost.com/hackathons", wait_until="networkidle", timeout=60000)
    except Exception as e:
        print('goto networkidle failed, falling back:', e)
        try:
            page.goto("https://devpost.com/hackathons", timeout=60000)
        except Exception as e2:
            print('fallback goto failed:', e2)

    try:
        page.wait_for_selector("div.hackathon-tile", timeout=20000)
    except Exception:
        pass

    soup = BeautifulSoup(page.content(), "html.parser")

    cards = soup.select("div.hackathon-tile")

    for card in cards:

        title = card.select_one("h3")

        if title:
            title = title.get_text(strip=True)
        else:
            title = "Unknown"

        host = card.select_one(".host .label")

        if host:
            host = host.get_text(strip=True)
        else:
            host = "Unknown"

        prize = card.select_one(".prize")

        if prize:
            prize = prize.get_text(" ", strip=True)
        else:
            prize = "Unknown"

        url = None
        main_anchor = card.select_one('a.tile-anchor')
        if main_anchor and main_anchor.has_attr('href'):
            url = main_anchor['href']
            # normalize relative URLs
            if url.startswith('//'):
                url = 'https:' + url

        selector = 'span[class*="theme-label"]'
        found_spans = card.select(selector)

        tags = []
        for tag in found_spans:
            tag_name = tag.get_text(strip=True)
            if tag_name:
                tags.append(tag_name)
        deadline = card.select_one('.submission-period')
        if deadline:
            deadline = deadline.get_text(strip=True)
        else:
            deadline = "Unknown"

        # Extract location (exact text as displayed)
        location = None
        # Location appears inside an .info element, often within an <i> + <div class="info"><span>Location</span></div>
        location_el = card.select_one('.info span')
        if location_el:
            location = location_el.get_text(strip=True)
        else:
            location = "Unknown"

        participants_el = card.select_one('.participants')
        if participants_el:
            participants = participants_el.get_text(" ", strip=True)
        else:
            participants = "Unknown"

        # Extract thumbnail image URL (keep exactly as provided)
        thumbnail = None
        img = card.select_one('img.hackathon-thumbnail')
        if img and img.has_attr('src'):
            thumbnail = img['src']
            # normalize protocol-relative URLs
            if thumbnail.startswith('//'):
                thumbnail = 'https:' + thumbnail

        opportunity = Opportunity(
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

        opportunities.append(opportunity)

    # Save to JSON (after processing all cards)
    out_path = Path("data/opportunities.json")
    save_opportunities(opportunities, out_path)

    print(f"Found {len(cards)} hackathons.")
    print(f"Saved {len(opportunities)} opportunities to {out_path}.")