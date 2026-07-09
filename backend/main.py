import json

from user import User
from opportunity import Opportunity
from matcher import calculate_match

print("MERIDIAN STARTED\n")

user = User(
    name="Krishna",
    grade=12,
    interests=[
        "Machine Learning/AI",
        "Education"
    ],
    skills=[
        "Python"
    ]
)

with open("data/opportunities.json", "r", encoding="utf-8") as f:
    data = json.load(f)

opportunities = []

for item in data:
    opportunity = Opportunity(
        title=item["title"],
        host=item["host"],
        deadline=item["deadline"],
        prize=item["prize"],
        tags=item["tags"]
    )

    opportunities.append(opportunity)

results = []

for opportunity in opportunities:
    score = calculate_match(user, opportunity)
    results.append((score, opportunity))

results.sort(reverse=True, key=lambda x: x[0])

print("RECOMMENDED OPPORTUNITIES\n")

for score, opportunity in results:
    print(opportunity.title)
    print("Match Score:", score)
    print("Host:", opportunity.host)
    print("Prize:", opportunity.prize)
    print("Tags:", opportunity.tags)
    print("-" * 40)