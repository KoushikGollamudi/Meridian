"""Eligibility analysis for Meridian recommendations."""

from __future__ import annotations

from typing import Any

from recommendation.analyzer import Analyzer


class EligibilityAnalyzer(Analyzer):
    """Evaluate deterministic eligibility checks for a user-opportunity pair."""

    def analyze(self, user: Any, opportunity: Any) -> dict[str, Any]:
        failed_checks = []
        reasons = []

        user_age = getattr(user, "age", None)
        user_country = getattr(user, "country", None)
        opportunity_min_age = getattr(opportunity, "minimum_age", None)
        opportunity_max_age = getattr(opportunity, "maximum_age", None)
        opportunity_location = getattr(opportunity, "location", None)
        opportunity_online = getattr(opportunity, "online", None)
        opportunity_eligibility = getattr(opportunity, "eligibility", None)

        age_checks_present = opportunity_min_age is not None or opportunity_max_age is not None
        location_checks_present = opportunity_location is not None or opportunity_eligibility is not None

        if user_age is not None and age_checks_present:
            if opportunity_min_age is not None and user_age < opportunity_min_age:
                failed_checks.append("Minimum age requirement not met")
            if opportunity_max_age is not None and user_age > opportunity_max_age:
                failed_checks.append("Maximum age requirement not met")

        if user_age is not None and not failed_checks and age_checks_present:
            reasons.append("✓ Meets age requirement")
        elif user_age is not None and age_checks_present:
            reasons.append("✗ Age requirement not satisfied")

        if user_country is not None and location_checks_present:
            if opportunity_online:
                reasons.append("✓ Opportunity is online")
            elif opportunity_location:
                if str(user_country).lower() != str(opportunity_location).lower():
                    failed_checks.append("Country or region mismatch")
                else:
                    reasons.append(f"✓ Eligible for students from {user_country}")
            elif opportunity_eligibility:
                normalized_eligibility = {str(value).strip().lower() for value in opportunity_eligibility if str(value).strip()}
                if str(user_country).strip().lower() not in normalized_eligibility:
                    failed_checks.append("Country or region mismatch")
                else:
                    reasons.append(f"✓ Eligible for students from {user_country}")
        elif user_country is None and location_checks_present:
            reasons.append("⚠ Country information missing")
        elif location_checks_present:
            reasons.append("✓ Location criteria are available")

        if not age_checks_present and not location_checks_present:
            reasons.append("Eligibility details are unknown")

        eligible = not failed_checks
        if eligible and not reasons:
            reasons.append("✓ Eligibility appears acceptable")

        if eligible and not failed_checks and not reasons:
            reasons = ["✓ Eligibility appears acceptable"]

        if not eligible and not reasons:
            reasons.append("✗ Eligibility requirements were not met")

        if eligible:
            score = 25 if (age_checks_present or location_checks_present) else 15
        else:
            score = 0

        return {
            "eligible": eligible,
            "score": score,
            "reasons": reasons,
            "failed_checks": failed_checks,
        }


def analyze_eligibility(user: Any, opportunity: Any) -> dict[str, Any]:
    """Backward-compatible wrapper for eligibility analysis."""
    return EligibilityAnalyzer().analyze(user, opportunity)


def score_eligibility(user: Any, opportunity: Any) -> int:
    """Return just the eligibility score for the recommendation engine."""
    return analyze_eligibility(user, opportunity)["score"]