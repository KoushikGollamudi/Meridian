from playwright.sync_api import sync_playwright
import json

with sync_playwright() as p:

    browser = p.chromium.launch(headless=True)

    page = browser.new_page()

    page.goto("https://devpost.com/hackathons")

    page.wait_for_timeout(5000)

    text = page.locator("body").inner_text()

    with open("data/devpost_raw.txt", "w", encoding="utf-8") as f:
        f.write(text)

    print("Saved to data/devpost_raw.txt")

    browser.close()