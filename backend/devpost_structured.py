from playwright.sync_api import sync_playwright


with sync_playwright() as p:

    browser = p.chromium.launch(headless=False)

    page = browser.new_page()

    page.goto("https://devpost.com/hackathons")

    page.wait_for_timeout(5000)

    text = page.locator("body").inner_text()

    lines = text.split("\n")

    print("\nPOSSIBLE OPPORTUNITIES:\n")

    for i, line in enumerate(lines):

        if "Hackathon" in line or "Challenge" in line or "XPRIZE" in line:

            print("\n-------------------")

            for j in range(max(0, i-2), min(len(lines), i+6)):
                print(lines[j])

    input("\nPress Enter to close browser...")

    browser.close()