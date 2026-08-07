"""University relevance analysis for Meridian recommendations."""

from __future__ import annotations

import re
from typing import Any

from recommendation.analyzer import Analyzer


ALIASES = {
    "mit": "massachusetts institute of technology",
    "massachusetts institute of technology": "massachusetts institute of technology",
    "cmu": "carnegie mellon university",
    "carnegie mellon university": "carnegie mellon university",
    "uc berkeley": "university of california, berkeley",
    "university of california, berkeley": "university of california, berkeley",
    "stanford": "stanford university",
    "stanford university": "stanford university",
}


class UniversityAnalyzer(Analyzer):
    """Evaluate how well an opportunity matches a user's preferred universities."""

    def analyze(self, user: Any, opportunity: Any) -> dict[str, Any]:
        preferred_universities = [
            str(university).strip()
            for university in getattr(user, "target_universities", [])
            if str(university).strip()
        ]

        if not preferred_universities:
            return {
                "score": 5,
                "reasons": ["No university preferences specified."],
                "details": {},
            }

        host_value = str(getattr(opportunity, "host", "") or "").strip()
        if not host_value:
            return {
                "score": 0,
                "reasons": ["✗ No preferred university match"],
                "details": {},
            }

        normalized_host = self._normalize(host_value)
        best_match = None
        best_score = 0
        display_name = host_value

        for preference in preferred_universities:
            normalized_preference = self._normalize(preference)
            resolved_preference = self._resolve_alias(normalized_preference)
            resolved_host = self._resolve_alias(normalized_host)

            if normalized_host == normalized_preference:
                best_match = preference
                best_score = 10
                display_name = preference
                break

            if resolved_host == resolved_preference:
                best_match = preference
                best_score = 8
                display_name = self._display_name(resolved_host)
                break

            if self._is_partial_match(normalized_host, normalized_preference):
                best_match = preference
                best_score = 8
                display_name = self._display_name(resolved_host)

        if best_score == 10:
            return {
                "score": 10,
                "reasons": ["✓ Hosted by preferred university", f"✓ Hosted by {display_name}"],
                "details": {"matched_university": best_match, "host": host_value},
            }

        if best_score == 8:
            return {
                "score": 8,
                "reasons": [
                    "✓ Matches preferred institution",
                    f"✓ Hosted by {host_value} ({display_name})",
                ],
                "details": {"matched_university": best_match, "host": host_value},
            }

        return {
            "score": 0,
            "reasons": ["✗ No preferred university match"],
            "details": {},
        }

    def _normalize(self, value: str) -> str:
        cleaned = re.sub(r"[^a-z0-9]+", " ", str(value).lower()).strip()
        return re.sub(r"\s+", " ", cleaned)

    def _resolve_alias(self, value: str) -> str:
        return ALIASES.get(value, value)

    def _is_partial_match(self, host_value: str, preference_value: str) -> bool:
        normalized_host = self._resolve_alias(host_value)
        normalized_preference = self._resolve_alias(preference_value)
        return (
            normalized_host in normalized_preference
            or normalized_preference in normalized_host
        )

    def _display_name(self, value: str) -> str:
        return value.replace("massachusetts institute of technology", "Massachusetts Institute of Technology").replace(
            "carnegie mellon university", "Carnegie Mellon University"
        ).replace("university of california, berkeley", "University of California, Berkeley").replace(
            "stanford university", "Stanford University"
        )


def analyze_university(user: Any, opportunity: Any) -> dict[str, Any]:
    """Backward-compatible wrapper for university analysis."""
    return UniversityAnalyzer().analyze(user, opportunity)


def score_university(user: Any, opportunity: Any) -> int:
    """Return just the university score for the recommendation engine."""
    return analyze_university(user, opportunity)["score"]