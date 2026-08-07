"""Run the Devpost collection pipeline and persist opportunities to JSON."""

from __future__ import annotations

from pathlib import Path

from devpost_collector import collect_devpost_cards
from devpost_parser import parse_devpost_cards
from models.opportunity import Opportunity
from utils.json_storage import save_opportunities


def run_devpost_pipeline(output_path: str | Path = "data/opportunities.json") -> list[Opportunity]:
    """Collect, parse, and save Devpost opportunities using the modular pipeline."""
    cards = collect_devpost_cards()
    opportunities = parse_devpost_cards(cards)

    out_path = Path(output_path)
    save_opportunities(opportunities, out_path, legacy_format=True)

    print(f"Found {len(cards)} hackathons.")
    print(f"Saved {len(opportunities)} opportunities to {out_path}.")
    return opportunities


if __name__ == "__main__":
    run_devpost_pipeline()