from opportunity import Opportunity


with open("data/devpost_raw.txt", "r", encoding="utf-8") as f:
    text = f.read()

lines = text.split("\n")

opportunities = []

for i, line in enumerate(lines):

    if (
        "Hackathon" in line
        or "Challenge" in line
        or "XPRIZE" in line
    ):

        title = line

        opportunity = Opportunity(
            title=title,
            host="Unknown",
            deadline="Unknown",
            prize="Unknown",
            tags=[]
        )

        opportunities.append(opportunity)

print(f"\nFound {len(opportunities)} opportunities:\n")

for opp in opportunities:
    print(opp)
    print("\n" + "-" * 40)