from opportunity import Opportunity

with open("data/devpost_raw.txt", "r", encoding="utf-8") as f:
    text = f.read()

lines = text.split("\n")

opportunities = []

for i in range(len(lines)):

    try:

        # Look for prize lines
        if "in prizes" in lines[i]:

            title = lines[i - 3]

            prize = lines[i]

            host = lines[i + 2]

            deadline = lines[i + 3]

            # Handle both tag patterns
            if lines[i + 4] == "Managed by Devpost":
                tags = [lines[i + 5]]
            else:
                tags = [lines[i + 4]]

            opportunity = Opportunity(
                title=title,
                host=host,
                deadline=deadline,
                prize=prize,
                tags=tags
            )

            opportunities.append(opportunity)

    except:
        pass

print(f"\nFound {len(opportunities)} opportunities\n")

for opp in opportunities[:10]:
    print(opp)
    print("-" * 40)