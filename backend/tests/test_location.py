import unittest

from recommendation.location import analyze_location


class DummyUser:
    def __init__(self, country=None):
        self.country = country


class DummyOpportunity:
    def __init__(self, location=None, online=None):
        self.location = location
        self.online = online


class LocationAnalysisTests(unittest.TestCase):
    def test_exact_country_match(self):
        user = DummyUser(country="India")
        opportunity = DummyOpportunity(location="India", online=False)

        analysis = analyze_location(user, opportunity)

        self.assertTrue(analysis["eligible"])
        self.assertEqual(analysis["score"], 15)
        self.assertEqual(analysis["matched_level"], "country")
        self.assertIn("✓ Opportunity available in India", analysis["reasons"])

    def test_regional_match(self):
        user = DummyUser(country="India")
        opportunity = DummyOpportunity(location="Asia", online=False)

        analysis = analyze_location(user, opportunity)

        self.assertTrue(analysis["eligible"])
        self.assertEqual(analysis["score"], 12)
        self.assertEqual(analysis["matched_level"], "region")
        self.assertIn("✓ Opportunity available across Asia", analysis["reasons"])

    def test_global_match(self):
        user = DummyUser(country="India")
        opportunity = DummyOpportunity(location="Global", online=False)

        analysis = analyze_location(user, opportunity)

        self.assertTrue(analysis["eligible"])
        self.assertEqual(analysis["score"], 10)
        self.assertEqual(analysis["matched_level"], "global")
        self.assertIn("✓ Global opportunity", analysis["reasons"])

    def test_online_opportunity(self):
        user = DummyUser(country="India")
        opportunity = DummyOpportunity(location="Europe", online=True)

        analysis = analyze_location(user, opportunity)

        self.assertTrue(analysis["eligible"])
        self.assertEqual(analysis["score"], 15)
        self.assertEqual(analysis["matched_level"], "online")
        self.assertIn("✓ Online participation", analysis["reasons"])

    def test_country_mismatch(self):
        user = DummyUser(country="India")
        opportunity = DummyOpportunity(location="Germany", online=False)

        analysis = analyze_location(user, opportunity)

        self.assertFalse(analysis["eligible"])
        self.assertEqual(analysis["score"], 0)
        self.assertIn("✗ Opportunity restricted to Germany", analysis["failed_checks"])


if __name__ == "__main__":
    unittest.main()
