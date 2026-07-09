import requests
from bs4 import BeautifulSoup

url = "https://devpost.com/hackathons"

response = requests.get(url)

print("Status:", response.status_code)

html = response.text

print("\nSearching for known hackathon names...\n")

keywords = [
    "Gemini",
    "Qwen",
    "Brainwave",
    "Hackathon"
]

for keyword in keywords:

    print(keyword, "->", keyword in html)