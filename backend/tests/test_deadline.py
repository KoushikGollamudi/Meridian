import unittest
from datetime import date, timedelta

from recommendation.deadline import analyze_deadline


class DummyOpportunity:
    def __init__(self, deadline=None):
        self.deadline = deadline


class DeadlineAnalysisTests(unittest.TestCase):
    def test_expired_deadline(self):
        opportunity = DummyOpportunity(deadline=(date.today() - timedelta(days=2)).strftime("%Y-%m-%d"))

        analysis = analyze_deadline(opportunity)

        self.assertEqual(analysis["score"], 0)
        self.assertEqual(analysis["urgency"], "Expired")
        self.assertEqual(analysis["days_remaining"], 0)
        self.assertIn("✗ Opportunity expired", analysis["reasons"])

    def test_critical_deadline(self):
        opportunity = DummyOpportunity(deadline=(date.today() + timedelta(days=5)).strftime("%Y-%m-%d"))

        analysis = analyze_deadline(opportunity)

        self.assertEqual(analysis["score"], 10)
        self.assertEqual(analysis["urgency"], "Critical")
        self.assertEqual(analysis["days_remaining"], 5)
        self.assertIn("✓ Deadline in 5 days", analysis["reasons"])

    def test_high_deadline(self):
        opportunity = DummyOpportunity(deadline=(date.today() + timedelta(days=20)).strftime("%Y-%m-%d"))

        analysis = analyze_deadline(opportunity)

        self.assertEqual(analysis["score"], 8)
        self.assertEqual(analysis["urgency"], "High")
        self.assertEqual(analysis["days_remaining"], 20)
        self.assertIn("✓ Deadline in 20 days", analysis["reasons"])

    def test_medium_deadline(self):
        opportunity = DummyOpportunity(deadline=(date.today() + timedelta(days=60)).strftime("%Y-%m-%d"))

        analysis = analyze_deadline(opportunity)

        self.assertEqual(analysis["score"], 6)
        self.assertEqual(analysis["urgency"], "Medium")
        self.assertEqual(analysis["days_remaining"], 60)
        self.assertIn("✓ Deadline in 60 days", analysis["reasons"])

    def test_low_deadline(self):
        opportunity = DummyOpportunity(deadline=(date.today() + timedelta(days=120)).strftime("%Y-%m-%d"))

        analysis = analyze_deadline(opportunity)

        self.assertEqual(analysis["score"], 4)
        self.assertEqual(analysis["urgency"], "Low")
        self.assertEqual(analysis["days_remaining"], 120)
        self.assertIn("✓ Deadline in 120 days", analysis["reasons"])

    def test_missing_deadline(self):
        opportunity = DummyOpportunity(deadline=None)

        analysis = analyze_deadline(opportunity)

        self.assertEqual(analysis["score"], 5)
        self.assertEqual(analysis["urgency"], "Unknown")
        self.assertIsNone(analysis["days_remaining"])
        self.assertIn("Deadline not provided", analysis["reasons"])


if __name__ == "__main__":
    unittest.main()
