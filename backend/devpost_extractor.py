from playwright.sync_api import sync_playwright

with sync_playwright() as p:

    browser = p.chromium.launch(headless=False)

    page = browser.new_page()

    page.goto("https://devpost.com/hackathons")

    page.wait_for_timeout(5000)

    text = page.locator("body").inner_text()

    lines = text.split("\n")

    print("\nPOSSIBLE HACKATHONS:\n")

    for line in lines:

        line = line.strip()

        if (
            len(line) > 5
            and "left" not in line
            and "$" not in line
            and "participants" not in line
            and "Online" not in line
            and "Managed by" not in line
        ):
            print(line)

    input("\nPress Enter to close browser...")

    browser.close()