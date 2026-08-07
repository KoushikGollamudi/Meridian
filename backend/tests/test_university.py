import unittest

from recommendation.university import UniversityAnalyzer, analyze_university


class DummyUser:
    def __init__(self, target_universities=None):
        self.target_universities = target_universities or []


class DummyOpportunity:
    def __init__(self, host):
        self.host = host


class UniversityAnalyzerTests(unittest.TestCase):
    def test_exact_match_returns_full_score(self):
        user = DummyUser(["Massachusetts Institute of Technology"])
        opportunity = DummyOpportunity("Massachusetts Institute of Technology")

        analysis = UniversityAnalyzer().analyze(user, opportunity)

        self.assertEqual(analysis["score"], 10)
        self.assertIn("✓ Hosted by preferred university", analysis["reasons"])

    def test_alias_match_returns_partial_score(self):
        user = DummyUser(["Massachusetts Institute of Technology"])
        opportunity = DummyOpportunity("MIT")

        analysis = UniversityAnalyzer().analyze(user, opportunity)

        self.assertEqual(analysis["score"], 8)
        self.assertTrue(any("MIT" in reason for reason in analysis["reasons"]))

    def test_no_preference_returns_neutral_score(self):
        user = DummyUser([])
        opportunity = DummyOpportunity("Stanford University")

        analysis = UniversityAnalyzer().analyze(user, opportunity)

        self.assertEqual(analysis["score"], 5)
        self.assertEqual(analysis["reasons"], ["No university preferences specified."])

    def test_no_match_returns_zero(self):
        user = DummyUser(["Carnegie Mellon University"])
        opportunity = DummyOpportunity("Georgia Tech")

        analysis = UniversityAnalyzer().analyze(user, opportunity)

        self.assertEqual(analysis["score"], 0)
        self.assertEqual(analysis["reasons"], ["✗ No preferred university match"])

    def test_punctuation_differences_are_normalized(self):
        user = DummyUser(["University of California, Berkeley"])
        opportunity = DummyOpportunity("University of California Berkeley")

        analysis = UniversityAnalyzer().analyze(user, opportunity)

        self.assertEqual(analysis["score"], 10)
        self.assertIn("✓ Hosted by preferred university", analysis["reasons"])

    def test_backward_compatible_wrapper(self):
        user = DummyUser(["MIT"])
        opportunity = DummyOpportunity("Massachusetts Institute of Technology")

        analysis = analyze_university(user, opportunity)

        self.assertEqual(analysis["score"], 8)


if __name__ == "__main__":
    unittest.main()
