"""Scoring helpers for Meridian's deterministic recommendation engine."""

from __future__ import annotations

SKILLS_WEIGHT = 40
ELIGIBILITY_WEIGHT = 25
LOCATION_WEIGHT = 15
DEADLINE_WEIGHT = 10
UNIVERSITY_WEIGHT = 10

TOTAL_SCORE = (
    SKILLS_WEIGHT
    + ELIGIBILITY_WEIGHT
    + LOCATION_WEIGHT
    + DEADLINE_WEIGHT
    + UNIVERSITY_WEIGHT
)


def calculate_skill_score(match_ratio: float) -> int:
    """Return the skill component score for a given match ratio."""
    return round(match_ratio * SKILLS_WEIGHT)
