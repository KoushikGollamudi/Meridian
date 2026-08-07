"""Public entry point for Meridian's deterministic recommendation engine."""

from __future__ import annotations

from recommendation.deadline import DeadlineAnalyzer, analyze_deadline
from recommendation.eligibility import EligibilityAnalyzer, analyze_eligibility
from recommendation.location import LocationAnalyzer, analyze_location
from recommendation.scoring import (
    DEADLINE_WEIGHT,
    ELIGIBILITY_WEIGHT,
    LOCATION_WEIGHT,
    SKILLS_WEIGHT,
    UNIVERSITY_WEIGHT,
    calculate_skill_score,
)
from recommendation.skills import SkillAnalyzer, analyze_skills
from recommendation.university import UniversityAnalyzer, analyze_university


class RecommendationEngine:
    """Generate explainable recommendations using deterministic scoring."""

    def recommend(self, user, opportunities):
        """Recommend opportunities for a user and explain why each one was selected."""
        recommendations = []

        analyzers = [
            ("skill", SkillAnalyzer(), analyze_skills),
            ("eligibility", EligibilityAnalyzer(), analyze_eligibility),
            ("location", LocationAnalyzer(), analyze_location),
            ("deadline", DeadlineAnalyzer(), analyze_deadline),
            ("university", UniversityAnalyzer(), analyze_university),
        ]

        for opportunity in opportunities:
            skill_analysis = analyze_skills(user, opportunity)
            skill_score = calculate_skill_score(skill_analysis["match_ratio"])

            analysis_results = []
            total_score = skill_score
            reasons = []

            if skill_analysis["matched_skills"]:
                reasons.append(
                    f"Matched skills: {', '.join(skill_analysis['matched_skills'])}."
                )
            if skill_analysis["missing_user_skills"]:
                reasons.append(
                    "User skills not represented in the opportunity: "
                    f"{', '.join(skill_analysis['missing_user_skills'])}."
                )
            if not reasons:
                reasons.append("No direct skill overlap was found.")

            for name, analyzer, legacy_function in analyzers:
                if name == "skill":
                    analysis_result = analyzer.analyze(user, opportunity)
                    analysis_results.append((name, analysis_result))
                    continue

                analysis_result = analyzer.analyze(user, opportunity)
                analysis_results.append((name, analysis_result))
                total_score += analysis_result["score"]
                reasons.extend(analysis_result.get("reasons", []))
                if analysis_result.get("failed_checks"):
                    reasons.extend(
                        [f"✗ {check}" for check in analysis_result["failed_checks"]]
                    )

            recommendations.append(
                {
                    "opportunity": opportunity,
                    "score": total_score,
                    "reasons": reasons,
                    "details": {
                        "skill_analysis": skill_analysis,
                        "weights": {
                            "skills": SKILLS_WEIGHT,
                            "eligibility": ELIGIBILITY_WEIGHT,
                            "location": LOCATION_WEIGHT,
                            "deadline": DEADLINE_WEIGHT,
                            "university": UNIVERSITY_WEIGHT,
                        },
                        **dict((f"{name}_analysis", result) for name, result in analysis_results),
                    },
                }
            )

        recommendations.sort(key=lambda recommendation: recommendation["score"], reverse=True)
        return recommendations