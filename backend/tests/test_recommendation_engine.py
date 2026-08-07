import unittest

from recommendation.recommendation_engine import RecommendationEngine
from recommendation.scoring import calculate_skill_score
from recommendation.skills import analyze_skills


class DummyUser:
    def __init__(self, skills):
        self.skills = skills


class DummyOpportunity:
    def __init__(self, tags):
        self.tags = tags


class RecommendationEngineTests(unittest.TestCase):
    def test_analyze_skills_returns_ratio_and_lists(self):
        user = DummyUser(["Python", "Machine Learning", "Research"])
        opportunity = DummyOpportunity(["AI", "Python", "Data Science"])

        analysis = analyze_skills(user, opportunity)

        self.assertAlmostEqual(analysis["match_ratio"], 1 / 3)
        self.assertEqual(analysis["matched_skills"], ["python"])
        self.assertEqual(analysis["missing_user_skills"], ["machine learning", "research"])
        self.assertEqual(analysis["unmatched_tags"], ["ai", "data science"])

    def test_skill_scoring_and_engine_recommendations(self):
        user = DummyUser(["Python", "Design", "AI"])
        strong_match = DummyOpportunity(["Python", "AI", "Data Science"])
        weak_match = DummyOpportunity(["Design", "Productivity"])

        self.assertEqual(calculate_skill_score(1.0), 40)
        self.assertEqual(calculate_skill_score(0.5), 20)

        engine = RecommendationEngine()
        recommendations = engine.recommend(user, [weak_match, strong_match])

        self.assertEqual(len(recommendations), 2)
        self.assertEqual(recommendations[0]["opportunity"], strong_match)
        self.assertEqual(recommendations[0]["score"], 27)
        self.assertTrue(recommendations[0]["reasons"])
        self.assertEqual(recommendations[1]["score"], 17)
        self.assertEqual(recommendations[1]["details"]["skill_analysis"]["matched_skills"], ["design"])


if __name__ == "__main__":
    unittest.main()
