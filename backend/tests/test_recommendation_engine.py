import unittest

from recommendation.recommendation_engine import RecommendationEngine
from recommendation.scoring import calculate_skill_score
from recommendation.skills import analyze_skills


class DummyUser:
    def __init__(self, skills, age=None, country=None, target_universities=None):
        self.skills = skills
        self.age = age
        self.country = country
        self.target_universities = target_universities or []


class DummyOpportunity:
    def __init__(self, tags, minimum_age=None, maximum_age=None, location=None, online=None, eligibility=None):
        self.tags = tags
        self.minimum_age = minimum_age
        self.maximum_age = maximum_age
        self.location = location
        self.online = online
        self.eligibility = eligibility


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
        user = DummyUser(["Python", "Design", "AI"], age=20, country="India")
        strong_match = DummyOpportunity(["Python", "AI", "Data Science"], minimum_age=16, maximum_age=25, location="India", online=False, eligibility=["India"])
        weak_match = DummyOpportunity(["Design", "Productivity"], minimum_age=16, maximum_age=25, location="India", online=False, eligibility=["India"])

        self.assertEqual(calculate_skill_score(1.0), 40)
        self.assertEqual(calculate_skill_score(0.5), 20)

        engine = RecommendationEngine()
        recommendations = engine.recommend(user, [weak_match, strong_match])

        self.assertEqual(len(recommendations), 2)
        self.assertEqual(recommendations[0]["opportunity"], strong_match)
        self.assertEqual(recommendations[0]["score"], 77)
        self.assertTrue(recommendations[0]["reasons"])
        self.assertEqual(recommendations[1]["score"], 67)
        self.assertEqual(recommendations[1]["details"]["skill_analysis"]["matched_skills"], ["design"])


if __name__ == "__main__":
    unittest.main()
