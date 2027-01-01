# Slowpitch Softball Moneyball Analytics (CDJ 2026)

An end-to-end Data Science project testing a common belief in co-ed slowpitch softball: do games get won by heavy hitting, or by pitching control and defense? Using real tournament data scraped from CDJ 2026 (63 matches, 126 team-game performances), this project combines web scraping, feature engineering, machine learning, SHAP explainability, and an interactive Streamlit simulator.

**Live Interactive App:** [cdj-moneyball.streamlit.app](https://cdj-moneyball.streamlit.app)

![Win Probability Simulator](images/app_simulator.png)

---

## Key Findings

* **Pitching Control Outweighs Batting Power:** SHAP analysis shows that pitching efficiency (`whip`) is the single strongest driver of winning (accounting for ~47% of total model impact), ahead of team batting strength (`team_OPS` at ~30%).
* **Co-Ed Myth Busted:** Deploying a female pitcher (`has_female_pitcher`) has 0.0% negative impact on winning probability. Outcomes are driven by pitch control and limiting baserunners, not pitcher gender.
* **Simpler Models Win on Small Datasets:** Using 5-Fold GroupKFold cross-validation grouped by `game_id` (to prevent data leakage between Home and Away teams), **Logistic Regression** achieved **81.86% accuracy** and **0.9237 ROC-AUC**, outperforming Random Forest (0.8712 AUC) and XGBoost (0.8842 AUC).
* **Discipline and Clean Defense Separate Close Games:** Beyond WHIP and OPS, batter patience (`plate_discipline`) and limiting defensive mistakes (`E`) consistently separate winners from losers.

---

## Visual Highlights

### 1. Feature Contribution to Winning (Pitching vs Batting)
![Feature Contribution](images/Feature%20Contribution%20Stacked%20Bars.png)

### 2. SHAP Key Win Drivers
![Key Win Drivers SHAP](images/Key%20Win%20Drivers%20(SHAP).png)

### 3. Team Performance Quadrant (126 Team-Game Performances)
![Batting vs Pitching Quadrant](images/Batting%20vs%20Pitching%20Quadrant%20Scatterplot.png)

### 4. Team Power Map (Tournament Averages)
![Team Power Map](images/Team%20Power%20Map%20Scatterplot.png)

### 5. Exploratory Data Analysis (Wins vs Losses)
![EDA Boxplot](images/Boxplot.png)

### 6. Scraped Dataset Preview
##### **Games Data (`cdj_games.csv`)**
![Games Dataset Preview](images/preview_cdj_games.png)
---

## Data Pipeline and Feature Logic

All match data was collected from `cdj-live.site` using Playwright (handling dynamic Next.js rendering and team tab switching via `a.chip` selectors).

**Raw Scraped Datasets:**
- `cdj_games.csv`: 126 team-game rows (inning-by-inning scores, Runs, Hits, Errors).
- `cdj_batters.csv`: 1,733 individual batter records.
- `cdj_pitchers.csv`: 172 individual pitcher records.

**Modeling Dataset:**
- `df_master.csv`: 126 rows (63 Wins vs. 63 Losses, 0 missing values) with 36 engineered team-level features.

Before modeling, raw softball formats were cleaned and aggregated into `df_master.csv`. This included converting softball innings notation (for example, `3.2` innings means 3 full innings plus 2 outs) and parsing pitch counts and total bases from text notes using regular expressions.


### Engineered Features

* **Team OPS (`team_OPS`):** Measures overall offensive production by combining how frequently a team gets on base with how effectively they hit for extra bases.
* **Plate Discipline (`plate_discipline`):** Tracks how often batters show patience and draw walks relative to their total plate appearances.
* **Pitching WHIP (`whip`):** Measures how many baserunners (hits plus walks) a pitching staff allows per inning pitched. Lower values indicate tighter pitching control.
* **Strike Percentage (`strike_pct`):** The share of total pitches thrown that land in the strike zone.
* **Walk Rate Allowed (`walk_rate_allowed`):** The proportion of opposing batters who receive a free base via walk.
* **Female Pitcher Deployed (`has_female_pitcher`):** A binary indicator showing whether the team used a female pitcher in that match.
* **Defensive Errors (`E`):** Total fielding mistakes recorded by the team during the game.
* **Unearned Run Ratio (`unearned_run_ratio`):** The share of runs allowed that happened because of defensive errors rather than clean hits off the pitcher.

---

## Model Evaluation

To avoid data leakage (where one team from a match lands in the training set and its opponent lands in the test set), all models were evaluated using **5-Fold GroupKFold Cross-Validation** grouped by `game_id`.

| Model | Accuracy (5-Fold CV) | ROC-AUC (5-Fold CV) |
| :--- | :---: | :---: |
| **Logistic Regression (StandardScaler Pipeline)** | **81.86%** | **0.9237** |
| Random Forest | 81.03% | 0.8712 |
| XGBoost | 80.32% | 0.8842 |

---

## Interactive Web App

The deployed Streamlit app ([cdj-moneyball.streamlit.app](https://cdj-moneyball.streamlit.app)) lets coaches, players, and recruiters explore the findings interactively across four modules—complete with built-in **Metrics Glossaries** for non-softball readers:

1. **Win Simulator (Manual & Head-to-Head):** Adjust sliders for WHIP, Team OPS, Plate Discipline, Walk Rate, and Errors to test real-time win probabilities, or pit any two CDJ 2026 teams against each other in the **Head-to-Head Matchup Simulator** with an automated Key Mismatch Report.
2. **Team Quadrants:** Explore all 126 team-game performances on an interactive Plotly 4-quadrant scatter plot (OPS vs. WHIP) with hover tooltips for scores, Strike %, and Errors.
3. **Winning Factors & Mythbusters:** Visual breakdown of pitching vs. batting impact via SHAP feature importance, paired with data-backed **Tournament Mythbusters** (Female Pitcher impact, Home vs. Away win rates, and Walks vs. Hits).
4. **Lineup Optimizer & Moneyball Index:** Generate an optimized 10-batter order for any team based on OBP and RBI, visualize individual batter profiles, and uncover **The Underrated Players** using the `OBP - AVG` Moneyball Index.

![Head-to-Head Matchup Simulator](images/app_matchup.png)
![Winning Factors & Mythbusters](images/app_mythbusters.png)
![Lineup Optimizer & Player Comparison](images/app_lineup1.png)
![The Underrated Players](images/app_lineup2.png)
---

## Repository Structure

```text
slowpitch-softball-moneyball-ml/
├── .streamlit/                   # Streamlit theme configuration
├── data/                         # Raw scraped datasets (games, pitchers, urls)
├── scraper/                      # Playwright scraping scripts
│   ├── 01_get_links.py
│   └── 03_scrape_all_games.py
├── images/                       # Charts and visual assets for documentation
├── moneyball_analysis.ipynb      # End-to-end cleaning, EDA, modeling, and SHAP
├── app.py                        # Main Streamlit web application
├── cdj_batters.csv               # Batter dataset used by the app
├── df_master.csv                 # Cleaned team-game master dataset
├── model.pkl                     # Trained Logistic Regression pipeline
├── requirements.txt              # Python dependencies for deployment
└── README.md                     # Project documentation
