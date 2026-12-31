from playwright.sync_api import sync_playwright
import pandas as pd
import re
import time

df_urls = pd.read_csv("game_urls.csv")
urls = df_urls["game_url"].tolist()

games_data = []
batters_data = []
pitchers_data = []

def extract_table(table_locator):
    rows = table_locator.locator("tr").all()
    if len(rows) < 2:
        return []
    headers = [c.inner_text().strip() for c in rows[0].locator("th, td").all()]
    data = []
    for r in rows[1:]:
        cells = [c.inner_text().strip().replace("\n", " ") for c in r.locator("th, td").all()]
        if len(cells) == len(headers):
            data.append(dict(zip(headers, cells)))
    return data

def parse_extra_notes(body_text):
    notes = {}
    for key in ["2B", "3B", "TB", "SHF", "E", "#P", "TS", "BF"]:
        match = re.search(rf"^{re.escape(key)}:\s*(.+)$", body_text, re.MULTILINE)
        notes[key] = match.group(1).strip() if match else ""
    return notes

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    for idx, url in enumerate(urls, start=1):
        game_id = url.rstrip("/").split("/")[-1]
        print(f"[{idx}/{len(urls)}] Scraping {game_id}...")
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=20000)
            time.sleep(2.5)

            # grab team names from page title
            title = page.title()
            clean_title = title.split("·")[0].strip()
            if " vs " in clean_title:
                home_team, away_team = [t.strip() for t in clean_title.split(" vs ", 1)]
            else:
                home_team, away_team = "TEAM_1", "TEAM_2"

            # line score (table 0)
            tables = page.locator("table").all()
            if len(tables) >= 1:
                ls_rows = extract_table(tables[0])
                for r_idx, row in enumerate(ls_rows):
                    row["game_id"] = game_id
                    row["game_url"] = url
                    row["side"] = "HOME" if r_idx == 0 else "AWAY"
                    row["team_name"] = home_team if r_idx == 0 else away_team
                    games_data.append(row)

            # box score & pitcher stats for both teams
            for side, team_name in [("HOME", home_team), ("AWAY", away_team)]:
                tab = page.locator("a.chip", has_text=team_name)
                if tab.count() > 0:
                    tab.first.click()
                    time.sleep(1.5) # wait for table to update

                body_text = page.locator("body").inner_text()
                notes = parse_extra_notes(body_text)
                tables = page.locator("table").all()

                # batters (table 1)
                if len(tables) >= 2:
                    for b_row in extract_table(tables[1]):
                        first_val = str(list(b_row.values())[0]).upper()
                        if "TOTAL" in first_val:
                            continue
                        b_row["game_id"] = game_id
                        b_row["side"] = side
                        b_row["team_name"] = team_name
                        b_row["team_2B_note"] = notes["2B"]
                        b_row["team_3B_note"] = notes["3B"]
                        b_row["team_TB_note"] = notes["TB"]
                        b_row["team_E_note"] = notes["E"]
                        batters_data.append(b_row)

                # pitchers (table 2)
                if len(tables) >= 3:
                    for p_row in extract_table(tables[2]):
                        first_val = str(list(p_row.values())[0]).upper()
                        if "TOTAL" in first_val:
                            continue
                        p_row["game_id"] = game_id
                        p_row["side"] = side
                        p_row["team_name"] = team_name
                        p_row["note_P"] = notes["#P"]
                        p_row["note_TS"] = notes["TS"]
                        p_row["note_BF"] = notes["BF"]
                        pitchers_data.append(p_row)

        except Exception as e:
            print(f"   -> Failed {game_id}: {e}")

    browser.close()

pd.DataFrame(games_data).to_csv("cdj_games.csv", index=False)
pd.DataFrame(batters_data).to_csv("cdj_batters.csv", index=False)
pd.DataFrame(pitchers_data).to_csv("cdj_pitchers.csv", index=False)

print("\nDone.")
print(f"cdj_games.csv    : {len(games_data)} rows")
print(f"cdj_batters.csv  : {len(batters_data)} rows")
print(f"cdj_pitchers.csv : {len(pitchers_data)} rows")