from pathlib import Path

from opportunity import Opportunity
from utils.json_storage import save_opportunities

with open("data/devpost_raw.txt", "r", encoding="utf-8") as f:
    text = f.read()

lines = text.split("\n")

opportunities = []

for i in range(len(lines)):

    try:

        if "in prizes" in lines[i]:

            title = lines[i - 3]
            prize = lines[i]
            host = lines[i + 2]
            deadline = lines[i + 3]

            if lines[i + 4] == "Managed by Devpost":
                tags = [lines[i + 5]]
            else:
                tags = [lines[i + 4]]

            opportunities.append(
                Opportunity(
                    title=title,
                    host=host,
                    source="devpost",
                    deadline=deadline,
                    prize=prize,
                    tags=tags,
                )
            )

    except Exception:
        pass

output_path = Path("data/opportunities.json")
save_opportunities(opportunities, output_path)

print("Saved", len(opportunities), "opportunities!")