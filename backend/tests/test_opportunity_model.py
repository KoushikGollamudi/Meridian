import json
import tempfile
import unittest
from pathlib import Path

from models.opportunity import Opportunity
from utils.json_storage import save_opportunities


class OpportunityModelTests(unittest.TestCase):
    def test_to_dict_uses_standardized_schema(self):
        opportunity = Opportunity(
            title="AI for Good Hackathon",
            host="Devpost",
            source="devpost",
            url="https://devpost.com/software/ai-for-good",
            description="A student hackathon focused on AI for social impact.",
            prize="$2,000",
            deadline="2026-08-01",
            location="Remote",
            online=True,
            eligibility=["Students", "Open to beginners"],
            minimum_age=16,
            maximum_age=25,
            tags=["AI", "Python"],
            participants="300+",
            thumbnail="https://example.com/thumb.png",
        )

        payload = opportunity.to_dict()

        self.assertEqual(payload["title"], "AI for Good Hackathon")
        self.assertEqual(payload["source"], "devpost")
        self.assertTrue(payload["online"])
        self.assertEqual(payload["tags"], ["AI", "Python"])
        self.assertEqual(payload["minimum_age"], 16)

    def test_save_opportunities_writes_standardized_json(self):
        opportunity = Opportunity(
            title="Climate Tech Challenge",
            host="MLH",
            source="mlh",
            url="https://example.com/climate-tech",
            description="Build a solution for climate issues.",
            prize="$1,500",
            deadline="2026-09-15",
            location="Virtual",
            online=True,
            eligibility=["High school students"],
            minimum_age=14,
            maximum_age=None,
            tags=["Climate", "Hackathon"],
            participants="200",
            thumbnail="https://example.com/climate.png",
        )

        with tempfile.TemporaryDirectory() as tmp_dir:
            output_path = Path(tmp_dir) / "opportunities.json"
            save_opportunities([opportunity], output_path)

            self.assertTrue(output_path.exists())
            with output_path.open("r", encoding="utf-8") as handle:
                data = json.load(handle)

            self.assertEqual(data[0]["title"], "Climate Tech Challenge")
            self.assertEqual(data[0]["source"], "mlh")
            self.assertEqual(data[0]["tags"], ["Climate", "Hackathon"])


if __name__ == "__main__":
    unittest.main()
