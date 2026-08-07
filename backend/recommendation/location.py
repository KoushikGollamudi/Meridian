"""Region intelligence for Meridian recommendations."""

from __future__ import annotations

from typing import Any

from recommendation.analyzer import Analyzer

REGION_HIERARCHY = {
    "india": ["asia", "global"],
    "japan": ["asia", "global"],
    "germany": ["europe", "global"],
    "france": ["europe", "global"],
    "usa": ["north america", "global"],
    "canada": ["north america", "global"],
    "asia": ["global"],
    "europe": ["global"],
    "north america": ["global"],
    "global": [],
}


class LocationAnalyzer(Analyzer):
    """Evaluate location compatibility using a deterministic region hierarchy."""

    def analyze(self, user: Any, opportunity: Any) -> dict[str, Any]:
        user_country = getattr(user, "country", None)
        opportunity_location = getattr(opportunity, "location", None)
        opportunity_online = getattr(opportunity, "online", None)

        reasons = []
        failed_checks = []
        matched_level = None

        if opportunity_online:
            matched_level = "online"
            reasons.append("✓ Online participation")
            return {
                "eligible": True,
                "score": 15,
                "matched_level": matched_level,
                "reasons": reasons,
                "failed_checks": failed_checks,
            }

        if not user_country or not opportunity_location:
            reasons.append("⚠ Location details are unknown")
            return {
                "eligible": True,
                "score": 0,
                "matched_level": "unknown",
                "reasons": reasons,
                "failed_checks": failed_checks,
            }

        normalized_user_country = str(user_country).strip().lower()
        normalized_opportunity_location = str(opportunity_location).strip().lower()

        if normalized_user_country == normalized_opportunity_location:
            matched_level = "country"
            reasons.append(f"✓ Opportunity available in {user_country}")
            score = 15
        elif normalized_opportunity_location in REGION_HIERARCHY.get(normalized_user_country, []):
            matched_level = "region"
            if normalized_opportunity_location == "global":
                matched_level = "global"
                reasons.append("✓ Global opportunity")
                score = 10
            else:
                reasons.append(f"✓ Opportunity available across {opportunity_location}")
                score = 12
        else:
            matched_level = "mismatch"
            failed_checks.append(f"✗ Opportunity restricted to {opportunity_location}")
            reasons.append(f"✗ Opportunity restricted to {opportunity_location}")
            return {
                "eligible": False,
                "score": 0,
                "matched_level": matched_level,
                "reasons": reasons,
                "failed_checks": failed_checks,
            }

        return {
            "eligible": True,
            "score": score,
            "matched_level": matched_level,
            "reasons": reasons,
            "failed_checks": failed_checks,
        }


def analyze_location(user: Any, opportunity: Any) -> dict[str, Any]:
    """Backward-compatible wrapper for location analysis."""
    return LocationAnalyzer().analyze(user, opportunity)


def score_location(user: Any, opportunity: Any) -> int:
    """Return just the location score for the recommendation engine."""
    return analyze_location(user, opportunity)["score"]