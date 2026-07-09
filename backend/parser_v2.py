from opportunity import Opportunity

with open("data/devpost_raw.txt", "r", encoding="utf-8") as f:
    text = f.read()

lines = text.split("\n")

for i, line in enumerate(lines):

    if line == "Build with Gemini XPRIZE":

        title = lines[i]

        prize = lines[i + 3]

        host = lines[i + 5]

        deadline = lines[i + 6]

        tags = [lines[i + 8]]

        gemini = Opportunity(
            title=title,
            host=host,
            deadline=deadline,
            prize=prize,
            tags=tags
        )

        print(gemini)

        break