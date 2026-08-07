"""Public entry point for Meridian's deterministic recommendation engine."""

from __future__ import annotations

from recommendation.deadline import score_deadline
from recommendation.eligibility import score_eligibility
from recommendation.location import score_location
from recommendation.scoring import (
    DEADLINE_WEIGHT,
    ELIGIBILITY_WEIGHT,
    LOCATION_WEIGHT,
    SKILLS_WEIGHT,
    UNIVERSITY_WEIGHT,
    calculate_skill_score,
)
from recommendation.skills import analyze_skills
from recommendation.university import score_university


class RecommendationEngine:
    """Generate explainable recommendations using deterministic scoring."""

    def recommend(self, user, opportunities):
        """Recommend opportunities for a user and explain why each one was selected."""
        recommendations = []

        for opportunity in opportunities:
            skill_analysis = analyze_skills(user, opportunity)
            skill_score = calculate_skill_score(skill_analysis["match_ratio"])

            eligibility_score = score_eligibility(user, opportunity)
            location_score = score_location(user, opportunity)
            deadline_score = score_deadline(user, opportunity)
            university_score = score_university(user, opportunity)

            total_score = (
                skill_score
                + eligibility_score
                + location_score
                + deadline_score
                + university_score
            )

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
                    },
                }
            )

        recommendations.sort(key=lambda recommendation: recommendation["score"], reverse=True)
        return recommendations