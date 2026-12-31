from playwright.sync_api import sync_playwright
import pandas as pd
import time

URL = "https://cdj-live.site/schedule"
DAYS = ["4 DEC", "5 DEC", "6 DEC"]

game_links = set()

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto(URL, wait_until="domcontentloaded")
    time.sleep(3) # wait Next.js render finish

    for day in DAYS:
        print(f"\nProcessing {day}")
        try:
            # Click the first element that contains the date text (not an exact match)
            page.get_by_text(day, exact=False).first.click(timeout=5000)
            time.sleep(1.5)
        except Exception as e:
            print(f"Fail to click {day}: {e}")

        try:
            # finding SHOW button
            show_btn = page.get_by_text("SHOW", exact=False)
            if show_btn.count() > 0:
                show_btn.first.click(timeout=5000)
                time.sleep(1.5)
        except Exception as e:
            print(f"The SHOW button is not clicked / is missing: {e}")

        # Ambil semua link game
        links = page.locator("a[href*='/games/']").all()
        print(f"Found {len(links)} link in {day}")
        for link in links:
            href = link.get_attribute("href")
            if href:
                full_url = f"https://cdj-live.site{href}" if href.startswith("/") else href
                game_links.add(full_url)

    browser.close()

df = pd.DataFrame(sorted(list(game_links)), columns=["game_url"])
df.to_csv("game_urls.csv", index=False)
print(f"\nTotal unique links collected: {len(df)} (Target: 63)")