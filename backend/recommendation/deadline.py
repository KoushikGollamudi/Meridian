"""Deadline intelligence for Meridian recommendations."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from recommendation.analyzer import Analyzer


class DeadlineAnalyzer(Analyzer):
    """Evaluate the deadline urgency of an opportunity using deterministic date logic."""

    def analyze(self, user: Any, opportunity: Any) -> dict[str, Any]:
        deadline_value = getattr(opportunity, "deadline", None)
        reasons = []

        if not deadline_value:
            return {
                "score": 5,
                "urgency": "Unknown",
                "days_remaining": None,
                "reasons": ["Deadline not provided"],
            }

        try:
            deadline_date = datetime.strptime(str(deadline_value), "%Y-%m-%d").date()
        except ValueError:
            return {
                "score": 5,
                "urgency": "Unknown",
                "days_remaining": None,
                "reasons": ["Deadline not provided"],
            }

        today = datetime.now().date()
        days_remaining = (deadline_date - today).days

        if days_remaining < 0:
            return {
                "score": 0,
                "urgency": "Expired",
                "days_remaining": 0,
                "reasons": ["✗ Opportunity expired"],
            }

        if days_remaining <= 7:
            score = 10
            urgency = "Critical"
            reason = f"✓ Deadline in {days_remaining} days"
        elif days_remaining <= 30:
            score = 8
            urgency = "High"
            reason = f"✓ Deadline in {days_remaining} days"
        elif days_remaining <= 90:
            score = 6
            urgency = "Medium"
            reason = f"✓ Deadline in {days_remaining} days"
        else:
            score = 4
            urgency = "Low"
            reason = f"✓ Deadline in {days_remaining} days"

        return {
            "score": score,
            "urgency": urgency,
            "days_remaining": days_remaining,
            "reasons": [reason],
        }


def analyze_deadline(opportunity: Any) -> dict[str, Any]:
    """Backward-compatible wrapper for deadline analysis."""
    return DeadlineAnalyzer().analyze(None, opportunity)


def score_deadline(user: Any, opportunity: Any) -> int:
    """Return just the deadline score for the recommendation engine."""
    return analyze_deadline(opportunity)["score"]