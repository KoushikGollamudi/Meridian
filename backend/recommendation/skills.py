"""Skill matching logic for Meridian recommendations."""

from __future__ import annotations

from typing import Any

from recommendation.analyzer import Analyzer


class SkillAnalyzer(Analyzer):
    """Analyze how well user skills match opportunity tags."""

    def analyze(self, user: Any, opportunity: Any) -> dict[str, Any]:
        user_skills = {
            skill.strip().lower()
            for skill in getattr(user, "skills", [])
            if str(skill).strip()
        }

        opportunity_tags = {
            tag.strip().lower()
            for tag in getattr(opportunity, "tags", [])
            if str(tag).strip()
        }

        matched_skills = sorted(user_skills & opportunity_tags)
        missing_user_skills = sorted(user_skills - opportunity_tags)
        unmatched_tags = sorted(opportunity_tags - user_skills)

        user_match = len(matched_skills) / len(user_skills) if user_skills else 0.0
        opportunity_match = len(matched_skills) / len(opportunity_tags) if opportunity_tags else 0.0
        match_ratio = (user_match + opportunity_match) / 2

        return {
            "match_ratio": match_ratio,
            "matched_skills": matched_skills,
            "missing_user_skills": missing_user_skills,
            "unmatched_tags": unmatched_tags,
        }


def analyze_skills(user: Any, opportunity: Any) -> dict[str, Any]:
    """Backward-compatible wrapper for the skill analysis logic."""
    return SkillAnalyzer().analyze(user, opportunity)