import unittest

from recommendation.eligibility import analyze_eligibility


class DummyUser:
    def __init__(self, age=None, country=None):
        self.age = age
        self.country = country


class DummyOpportunity:
    def __init__(self, minimum_age=None, maximum_age=None, location=None, online=None, eligibility=None):
        self.minimum_age = minimum_age
        self.maximum_age = maximum_age
        self.location = location
        self.online = online
        self.eligibility = eligibility


class EligibilityAnalysisTests(unittest.TestCase):
    def test_eligible_user(self):
        user = DummyUser(age=18, country="India")
        opportunity = DummyOpportunity(minimum_age=16, maximum_age=25, location="India", online=False, eligibility=["India"])

        analysis = analyze_eligibility(user, opportunity)

        self.assertTrue(analysis["eligible"])
        self.assertEqual(analysis["score"], 25)
        self.assertEqual(analysis["failed_checks"], [])
        self.assertTrue(any("Meets age requirement" in reason for reason in analysis["reasons"]))

    def test_too_young(self):
        user = DummyUser(age=15, country="India")
        opportunity = DummyOpportunity(minimum_age=16, maximum_age=25, location="India", online=False, eligibility=["India"])

        analysis = analyze_eligibility(user, opportunity)

        self.assertFalse(analysis["eligible"])
        self.assertEqual(analysis["score"], 0)
        self.assertIn("Minimum age requirement not met", analysis["failed_checks"])

    def test_too_old(self):
        user = DummyUser(age=26, country="India")
        opportunity = DummyOpportunity(minimum_age=16, maximum_age=25, location="India", online=False, eligibility=["India"])

        analysis = analyze_eligibility(user, opportunity)

        self.assertFalse(analysis["eligible"])
        self.assertEqual(analysis["score"], 0)
        self.assertIn("Maximum age requirement not met", analysis["failed_checks"])

    def test_country_mismatch(self):
        user = DummyUser(age=20, country="India")
        opportunity = DummyOpportunity(minimum_age=16, maximum_age=25, location="United States", online=False, eligibility=["United States"])

        analysis = analyze_eligibility(user, opportunity)

        self.assertFalse(analysis["eligible"])
        self.assertEqual(analysis["score"], 0)
        self.assertIn("Country or region mismatch", analysis["failed_checks"])

    def test_online_opportunity_passes_location_check(self):
        user = DummyUser(age=20, country="India")
        opportunity = DummyOpportunity(minimum_age=16, maximum_age=25, location="United States", online=True, eligibility=["United States"])

        analysis = analyze_eligibility(user, opportunity)

        self.assertTrue(analysis["eligible"])
        self.assertEqual(analysis["score"], 25)
        self.assertEqual(analysis["failed_checks"], [])

    def test_missing_eligibility_data_is_unknown(self):
        user = DummyUser(age=20, country="India")
        opportunity = DummyOpportunity(minimum_age=None, maximum_age=None, location=None, online=None, eligibility=None)

        analysis = analyze_eligibility(user, opportunity)

        self.assertTrue(analysis["eligible"])
        self.assertEqual(analysis["score"], 15)
        self.assertEqual(analysis["failed_checks"], [])
        self.assertIn("Eligibility details are unknown", analysis["reasons"])


if __name__ == "__main__":
    unittest.main()
