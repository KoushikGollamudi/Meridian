from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Union

from models.opportunity import Opportunity


def _serialize_opportunity(opportunity: Opportunity, legacy_format: bool = False) -> dict:
    """Serialize an Opportunity into either the standardized schema or the legacy JSON shape."""
    if not isinstance(opportunity, Opportunity):
        return dict(opportunity)

    if legacy_format:
        return {
            "title": opportunity.title,
            "host": opportunity.host,
            "url": opportunity.url,
            "prize": opportunity.prize,
            "deadline": opportunity.deadline,
            "location": opportunity.location,
            "participants": opportunity.participants,
            "thumbnail": opportunity.thumbnail,
            "tags": opportunity.tags,
        }

    return opportunity.to_dict()


def save_opportunities(
    opportunities: Iterable[Opportunity],
    output_path: Union[str, Path],
    legacy_format: bool = False,
) -> Path:
    """Save opportunities to JSON using either the full schema or the legacy scraper shape."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    payload = [
        _serialize_opportunity(opportunity, legacy_format=legacy_format)
        for opportunity in opportunities
    ]

    with output_path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=4, ensure_ascii=False)

    return output_path


def load_opportunities(input_path: Union[str, Path]) -> list[Opportunity]:
    """Load opportunities from JSON into Opportunity objects."""
    input_path = Path(input_path)

    with input_path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    return [Opportunity.from_dict(item) for item in data]
