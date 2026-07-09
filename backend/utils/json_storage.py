from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Union

from models.opportunity import Opportunity


def save_opportunities(opportunities: Iterable[Opportunity], output_path: Union[str, Path]) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    payload = [opportunity.to_dict() if isinstance(opportunity, Opportunity) else dict(opportunity) for opportunity in opportunities]

    with output_path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=4, ensure_ascii=False)

    return output_path


def load_opportunities(input_path: Union[str, Path]) -> list[Opportunity]:
    input_path = Path(input_path)

    with input_path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    return [Opportunity.from_dict(item) for item in data]
