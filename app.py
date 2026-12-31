import joblib
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Slowpitch Softball Moneyball",
    layout="wide",
)

# retro Y2K sports styling inspired by CDJ tournament palette
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=DM+Sans:wght@400;500;700&family=Share+Tech+Mono&display=swap');

    .stApp {
        background-color: #0A0E5C;
        font-family: 'DM Sans', sans-serif;
        color: #E6E8FF;
    }

    h1, h2, h3, .retro-title {
        font-family: 'Space Grotesk', sans-serif !important;
        font-weight: 700 !important;
        text-transform: uppercase;
        letter-spacing: -0.5px;
        color: #FFFFFF !important;
    }

    .retro-badge {
        display: inline-block;
        background-color: #FF55C4;
        color: #0A0E5C;
        font-family: 'Share Tech Mono', monospace;
        font-size: 11px;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 4px;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-bottom: 8px;
        border: 2px solid #0000FF;
    }

    .header-container {
        border-bottom: 3px solid #FF55C4;
        padding-bottom: 20px;
        margin-bottom: 25px;
    }

    .retro-card {
        background-color: #E6E8FF;
        color: #0A0E5C;
        border: 2px solid #0000FF;
        border-radius: 6px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 5px 5px 0px #0000FF;
    }

    .retro-card h4 {
        color: #0000FF !important;
    }

    .retro-metric-box {
        background-color: #E6E8FF;
        border: 2px solid #0000FF;
        border-radius: 6px;
        padding: 20px;
        text-align: center;
        box-shadow: 5px 5px 0px #0000FF;
    }

    .metric-value {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 38px;
        font-weight: 700;
        color: #0000FF;
        line-height: 1;
        margin-bottom: 4px;
    }

    .metric-label {
        font-family: 'DM Sans', sans-serif;
        font-size: 13px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        color: #0A0E5C;
    }

    .metric-sub {
        font-size: 11px;
        color: #4A4E8A;
        margin-top: 2px;
    }

    [role="tablist"] {
        gap: 10px !important;
        border-bottom: none !important;
        padding-bottom: 12px !important;
    }

    [role="tab"] {
        background-color: #1A217A !important;
        border: 2px solid #4A55D6 !important;
        border-radius: 999px !important;
        padding: 8px 20px !important;
        color: #E6E8FF !important;
    }

    [role="tab"] * {
        font-family: 'Space Grotesk', sans-serif !important;
        font-weight: 700 !important;
        font-size: 13px !important;
        text-transform: uppercase !important;
        color: #E6E8FF !important;
    }

    [role="tab"]:hover {
        background-color: #2A35A8 !important;
        border-color: #FF55C4 !important;
    }

    [role="tab"][aria-selected="true"] {
        background-color: #FF55C4 !important;
        border: 2px solid #FFFFFF !important;
    }

    [role="tab"][aria-selected="true"] * {
        color: #0A0E5C !important;
    }

    [data-baseweb="tab-highlight"],
    [data-baseweb="tab-border"] {
        display: none !important;
    }

    .retro-alert {
        padding: 16px;
        border-radius: 6px;
        border: 2px solid #0000FF;
        font-weight: 500;
        margin-top: 15px;
        box-shadow: 3px 3px 0px #0000FF;
    }

    .alert-win { background-color: #D1FAE5; color: #065F46; border-color: #10B981; }
    .alert-mid { background-color: #FEF3C7; color: #92400E; border-color: #F59E0B; }
    .alert-loss { background-color: #FFE4F3; color: #9D174D; border-color: #FF55C4; }

    div[data-testid="stSlider"] label,
    div[data-testid="stToggle"] label {
        font-weight: 700 !important;
        color: #E6E8FF !important;
        font-size: 13px !important;
    }

    div[data-testid="stMarkdownContainer"] p {
        font-size: 13.5px;
    }

    .react-aria-SelectionIndicator {
        display: none !important;
    }
    
    </style>
    """,
    unsafe_allow_html=True,
)

# cache model and data loading
@st.cache_resource
def load_model():
    return joblib.load("model.pkl")

@st.cache_data
def load_data():
    raw = pd.read_csv("df_master.csv")
    opp = raw[["game_id", "side", "team_name"]].rename(
        columns={"side": "opp_side", "team_name": "opp_team"}
    )
    merged = raw.merge(opp, on="game_id")
    merged = merged[merged["side"] != merged["opp_side"]].drop(columns=["opp_side"])
    merged["result_label"] = merged["result_win"].map({1: "Win", 0: "Loss"})
    merged["score_display"] = merged["R"].astype(str) + " - " + merged["opp_R"].astype(str)
    merged["matchup"] = merged["team_name"] + " vs " + merged["opp_team"]
    merged["strike_pct_display"] = (merged["strike_pct"] * 100).round(1)
    return merged

model = load_model()
df = load_data()

# Header banner
st.markdown(
    """
    <div class="header-container">
        <span class="retro-badge">/ MACHINE LEARNING • SPORTS ANALYTICS</span>
        <h1 style="margin: 0; font-size: 38px; line-height: 1.1;">SLOWPITCH SOFTBALL MONEYBALL</h1>
        <p style='color: #C7CCFF; font-size: 15px; line-height: 1.5; margin-top: -6px; margin-bottom: 12px;'>
        Machine learning simulator and tournament analytics based on <strong>63 co-ed slowpitch softball games</strong>
        (126 team performances & 1,733 batter records) from <strong>CDJ 2026 (Catalyst Dominates Jakarta)</strong>,
        a major slowpitch softball tournament held in Jakarta.
        <br>
        <span style='font-size: 13px; color: #9FA8FF;'>
            Data Source: Scraped & structured from official live box scores at
            <a href='https://cdj-live.site' target='_blank' style='color: #FF55C4; text-decoration: none;'>cdj-live.site</a>.
        </span>
    </p>
    <div style='margin-bottom: 18px;'>
        <a href='https://github.com/fernandofarrell/slowpitch-softball-moneyball-machine-learning' target='_blank'
           style='display: inline-block; padding: 6px 14px; font-size: 13px; font-weight: 600;
                  color: #FFFFFF; background-color: rgba(255, 85, 196, 0.12);
                  border: 1px solid #FF55C4; border-radius: 999px; text-decoration: none;'>
            View Code & Methodology on GitHub ↗
        </a>
    </div>
    """,
    unsafe_allow_html=True,
)

tab1, tab2, tab3, tab4 = st.tabs([
    "Win Simulator",
    "Team Quadrants",
    "Winning Factors",
    "Lineup Optimizer",
])

with tab1:
    sim_mode = st.radio(
        "Simulation Mode",
        ["Manual Sliders", "Team vs Team Matchup"],
        horizontal=True,
    )

    if sim_mode == "Manual Sliders":

        st.markdown("<h3 style='margin-bottom: 20px;'>Match Scenario Simulator</h3>", unsafe_allow_html=True)

        input_col, result_col = st.columns([2, 1], gap="large")

        with input_col:
            off_col, def_col = st.columns(2, gap="medium")

            with off_col:
                st.markdown("<h4 style='font-family: Space Grotesk, sans-serif; text-transform: uppercase; font-size: 16px; color: #FF55C4; margin-bottom: 12px;'>Batting & Offense</h4>", unsafe_allow_html=True)
                
                team_ops = st.slider(
                    "Batting Performance (OPS)",
                    min_value=0.400,
                    max_value=2.000,
                    value=float(round(df["team_OPS"].median(), 3)),
                    step=0.010,
                    format="%.3f",
                    help="On-Base Percentage + Slugging Percentage. Overall hitting power & base-reaching ability.",
                )
                
                plate_discipline = st.slider(
                    "Plate Discipline (Walk Rate)",
                    min_value=0.00,
                    max_value=0.40,
                    value=float(round(df["plate_discipline"].median(), 2)),
                    step=0.01,
                    format="%.2f",
                    help="Walks per plate appearance. Ability to draw walks and avoid chasing.",
                )

                st.markdown("<h4 style='font-family: Space Grotesk, sans-serif; text-transform: uppercase; font-size: 16px; color: #FF55C4; margin-top: 24px; margin-bottom: 12px;'>Fielding & Defense</h4>", unsafe_allow_html=True)
                
                errors = st.slider(
                    "Fielding Errors (E)",
                    min_value=0,
                    max_value=12,
                    value=int(df["E"].median()),
                    step=1,
                    help="Total defensive errors committed per game.",
                )
                
                unearned_run_ratio = st.slider(
                    "Runs Allowed from Errors (%)",
                    min_value=0.00,
                    max_value=1.00,
                    value=float(round(df["unearned_run_ratio"].median(), 2)),
                    step=0.05,
                    format="%.2f",
                    help="Percentage of opponent runs that scored due to fielding errors (unearned runs).",
                )

            with def_col:
                st.markdown("<h4 style='font-family: Space Grotesk, sans-serif; text-transform: uppercase; font-size: 16px; color: #FF55C4; margin-bottom: 12px;'>Pitching Control</h4>", unsafe_allow_html=True)
                
                whip = st.slider(
                    "Pitching Control (WHIP)",
                    min_value=0.50,
                    max_value=8.00,
                    value=float(round(df["whip"].median(), 2)),
                    step=0.10,
                    format="%.2f",
                    help="Walks + Hits per Inning Pitched. Baserunners allowed per inning (lower is better).",
                )
                
                strike_pct = st.slider(
                    "Strike Percentage",
                    min_value=0.30,
                    max_value=0.95,
                    value=float(round(df["strike_pct"].median(), 2)),
                    step=0.01,
                    format="%.2f",
                    help="Percentage of total pitches thrown for strikes.",
                )
                
                walk_rate_allowed = st.slider(
                    "Walk Rate Allowed",
                    min_value=0.00,
                    max_value=0.40,
                    value=float(round(df["walk_rate_allowed"].median(), 2)),
                    step=0.01,
                    format="%.2f",
                    help="Percentage of batters walked by your pitcher.",
                )

                st.markdown("<h4 style='font-family: Space Grotesk, sans-serif; text-transform: uppercase; font-size: 16px; color: #FF55C4; margin-top: 24px; margin-bottom: 12px;'>Team Roster</h4>", unsafe_allow_html=True)
                female_pitcher = st.toggle("Female Pitcher in Lineup", value=False)

        # predict using inputs ordered identical to features
        input_df = pd.DataFrame([{
            "team_OPS": team_ops,
            "plate_discipline": plate_discipline,
            "strike_pct": strike_pct,
            "walk_rate_allowed": walk_rate_allowed,
            "whip": whip,
            "has_female_pitcher": int(female_pitcher),
            "E": errors,
            "unearned_run_ratio": unearned_run_ratio,
        }])

        win_prob = model.predict_proba(input_df)[0][1]

        with result_col:
            st.markdown(
                f"""
                <div class="retro-card" style="text-align: center;">
                    <div class="retro-badge">PREDICTION ENGINE</div>
                    <h4 style="margin: 10px 0 5px 0; font-size: 15px; color: #C7CCFF;">WIN PROBABILITY</h4>
                    <div style="font-family: 'Space Grotesk', sans-serif; font-size: 64px; font-weight: 700; color: #0000FF; line-height: 1; margin: 10px 0;">
                        {win_prob:.1%}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.progress(float(win_prob))

            if win_prob >= 0.65:
                st.markdown(
                    """
                    <div class="retro-alert alert-win">
                        <strong>★ Strong Favorite</strong><br>
                        High win probability. Strong pitching control combined with healthy batting output correlates heavily with tournament victories.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            elif win_prob >= 0.45:
                st.markdown(
                    """
                    <div class="retro-alert alert-mid">
                        <strong>✦ Close Matchup</strong><br>
                        Toss-up scenario. Minor details like reducing fielding errors or limiting free bases will decide the outcome.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    """
                    <div class="retro-alert alert-loss">
                        <strong>⚠ Underdog Position</strong><br>
                        Low win probability. Consider lowering allowed baserunners (WHIP) or boosting batting power (OPS) to shift the odds.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        pass

    else:
        st.markdown("<h3>Head-to-Head Matchup Simulator</h3>", unsafe_allow_html=True)
        st.markdown(
            "<p style='color: #C7CCFF; margin-top: -8px; margin-bottom: 16px;'>"
            "Compare two CDJ 2026 teams using their tournament averages. Predictions are powered by the ML model (not just raw win rate)."
            "</p>",
            unsafe_allow_html=True,
        )

        # Ambil daftar tim dari df (sesuaikan nama variabel dataframe utama lu, misal df atau df_master)
        all_teams = sorted(df["team_name"].dropna().unique())
        c_t1, c_t2 = st.columns(2)
        with c_t1:
            idx_a = all_teams.index("Catalyst Invetra") if "Catalyst Invetra" in all_teams else 0
            team_a = st.selectbox("Team A", all_teams, index=idx_a, key="duel_a")
        with c_t2:
            idx_b = 1 if idx_a == 0 else 0
            team_b = st.selectbox("Team B", all_teams, index=idx_b, key="duel_b")

        if team_a == team_b:
            st.warning("Pilih dua tim yang berbeda untuk simulasi duel.")
        else:
            # Ambil fitur persis seperti yang dipakai saat training model.pkl
            feat_cols = list(model.feature_names_in_)
            avg_a = df[df["team_name"] == team_a][feat_cols].mean().to_frame().T
            avg_b = df[df["team_name"] == team_b][feat_cols].mean().to_frame().T

            # Prediksi probabilitas menang masing-masing, lalu normalisasi head-to-head
            prob_a_raw = model.predict_proba(avg_a)[0][1]
            prob_b_raw = model.predict_proba(avg_b)[0][1]
            prob_a = (prob_a_raw / (prob_a_raw + prob_b_raw)) * 100
            prob_b = 100 - prob_a

            winner = team_a if prob_a >= prob_b else team_b
            edge_val = abs(prob_a - prob_b)

            # Headline Prediksi
            col_res1, col_res2 = st.columns(2)
            col_res1.metric(f"{team_a} Win Prob", f"{prob_a:.1f}%")
            col_res2.metric(f"{team_b} Win Prob", f"{prob_b:.1f}%")

            # Key Mismatch Comparison (WHIP & OPS)
            whip_a = avg_a["whip"].values[0] if "whip" in avg_a.columns else 0
            whip_b = avg_b["whip"].values[0] if "whip" in avg_b.columns else 0
            ops_a = avg_a["team_OPS"].values[0] if "team_OPS" in avg_a.columns else 0
            ops_b = avg_b["team_OPS"].values[0] if "team_OPS" in avg_b.columns else 0

            whip_edge = team_a if whip_a < whip_b else team_b  # WHIP lebih kecil lebih bagus
            ops_edge = team_a if ops_a > ops_b else team_b     # OPS lebih besar lebih bagus

            st.markdown(
                f"""
                <div class="retro-card" style="margin-top: 12px;">
                    <h4 style="margin-top: 0; margin-bottom: 10px; font-family: Space Grotesk, sans-serif; text-transform: uppercase;">
                        Key Mismatch Report — Edge: {winner} (+{edge_val:.1f}%)
                    </h4>
                    <ul style="margin: 0; padding-left: 20px; line-height: 1.6; font-size: 14px;">
                        <li><strong>Pitching Control (WHIP — lower is better):</strong> {team_a} ({whip_a:.2f}) vs {team_b} ({whip_b:.2f}) → <strong>{whip_edge} leads</strong>.</li>
                        <li><strong>Offensive Firepower (Team OPS):</strong> {team_a} ({ops_a:.3f}) vs {team_b} ({ops_b:.3f}) → <strong>{ops_edge} leads</strong>.</li>
                        <li><strong>Why not just Win Rate?</strong> Because our ML model weights Pitching Control (WHIP: 47.0%) heavier than Slugging (OPS: 30.3%), a team with tighter pitching can out-predict a higher-slugging opponent.</li>
                    </ul>
                </div>
                """,
                unsafe_allow_html=True,
            )    

    st.markdown(
            """
            Metrics Glossary (For Non-Softball Readers)
            
            * **WHIP (Walks + Hits per Inning Pitched):** Measures pitching control. **Lower is better** (means the pitcher allows fewer runners on base).
            * **Team OPS (On-Base Plus Slugging):** Measures overall team offense, combining how often players reach base and how hard they hit. **Higher is better**.
            * **Plate Discipline / BB%:** How often batters draw a Walk (free pass to 1st base) instead of swinging at bad pitches.
            * **Strike %:** Percentage of pitches thrown in the strike zone.
            * **Walk Rate Allowed:** Percentage of batters the pitcher gives a free base to.
            """
        )


with tab2:
    st.markdown("<h3>Batting Output vs Pitching Control</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color: #C7CCFF; margin-top: -8px; margin-bottom: 20px;'>Mapping all 126 team performances. Lower WHIP (better pitching) is up; higher OPS (better batting) is right.</p>", unsafe_allow_html=True)

    median_ops = df["team_OPS"].median()
    median_whip = df["whip"].median()

    fig_quad = px.scatter(
        df,
        x="team_OPS",
        y="whip",
        color="result_label",
        color_discrete_map={"Win": "#0000FF", "Loss": "#FF55C4"},
        custom_data=["matchup", "score_display", "team_OPS", "whip", "strike_pct_display", "E"],
        labels={
            "team_OPS": "Team OPS (Batting Performance)",
            "whip": "Pitching WHIP (Lower is Better)",
            "result_label": "Result",
        },
        height=550,
    )

    fig_quad.update_traces(
        marker=dict(size=10, opacity=0.9, line=dict(width=1.5, color="#0A0E5C")),
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>"
            "Score: %{customdata[1]}<br>"
            "OPS: %{customdata[2]:.3f}<br>"
            "WHIP: %{customdata[3]:.2f}<br>"
            "Strike %: %{customdata[4]:.1f}%<br>"
            "Errors: %{customdata[5]}<extra></extra>"
        ),
    )

    # quadrant crosshairs
    fig_quad.add_vline(x=median_ops, line_dash="dash", line_color="#0A0E5C", line_width=1.5)
    fig_quad.add_hline(y=median_whip, line_dash="dash", line_color="#0A0E5C", line_width=1.5)

    fig_quad.update_yaxes(autorange="reversed")
    fig_quad.update_layout(
        paper_bgcolor="#E6E8FF",
        plot_bgcolor="#E6E8FF",
        font=dict(family="DM Sans, sans-serif", color="#0A0E5C", size=12),
        dragmode=False,  # Matikan drag-to-zoom
        hovermode="closest",  # Biar tap di HP langsung nempel ke titik terdekat
        xaxis=dict(
            fixedrange=True,  # Kunci sumbu X (nggak bisa di-zoom)
            title_font=dict(color="#0A0E5C"),
            tickfont=dict(color="#0A0E5C"),
            gridcolor="#C7CCFF",
        ),
        yaxis=dict(
            fixedrange=True,  # Kunci sumbu Y (nggak bisa di-zoom)
            autorange="reversed",
            title_font=dict(color="#0A0E5C"),
            tickfont=dict(color="#0A0E5C"),
            gridcolor="#C7CCFF",
        ),
        legend=dict(
            font=dict(color="#0A0E5C"),
            title_font=dict(color="#0A0E5C"),
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5,
        ),
        margin=dict(l=10, r=10, t=50, b=10),
    )

    st.plotly_chart(
        fig_quad,
        use_container_width=True,
        config={"displayModeBar": False, "scrollZoom": False},
    )

    st.markdown(
                """

                Metrics Glossary (For Non-Softball Readers)


                * **X-Axis — Team OPS:** Overall offensive strength (reaching base + hitting power). Further right = stronger offense.
                * **Y-Axis — WHIP (Reversed):** Pitching control (runners allowed per inning). Higher up = lower WHIP = better pitching.
                * **Win Rate:** Percentage of tournament games won by the team.
                """
            )

        
with tab3:
    st.markdown("<h3>What Actually Wins Slowpitch Softball Games?</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color: #C7CCFF; margin-top: -8px; margin-bottom: 25px;'>Data-driven breakdown showing which team attributes contribute most to winning.</p>", unsafe_allow_html=True)

    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown(
            """
            <div class="retro-metric-box">
                <div class="metric-value">47.0%</div>
                <div class="metric-label">Pitching Control (WHIP)</div>
                <div class="metric-sub">Single largest win driver</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            """
            <div class="retro-metric-box">
                <div class="metric-value">30.3%</div>
                <div class="metric-label">Hitting Power (OPS)</div>
                <div class="metric-sub">Primary offensive driver</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            """
            <div class="retro-metric-box">
                <div class="metric-value">0.0%</div>
                <div class="metric-label">Female Pitcher Effect</div>
                <div class="metric-sub">No direct impact on outcome</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='margin-top: 25px;'></div>", unsafe_allow_html=True)

    # feature importance data from model SHAP analysis
    shap_data = pd.DataFrame({
        "Feature": [
            "Female Pitcher (Co-Ed)",
            "Strike Percentage (%)",
            "Runs Allowed from Errors (%)",
            "Fielding Errors (E)",
            "Walks Allowed",
            "Plate Discipline (Walk Rate)",
            "Batting Performance (OPS)",
            "Pitching Control (WHIP)",
        ],
        "Impact_Pct": [0.0, 1.1, 1.3, 4.9, 6.2, 9.0, 30.3, 47.0],
        "Category": [
            "Pitching & Defense",
            "Pitching & Defense",
            "Pitching & Defense",
            "Pitching & Defense",
            "Pitching & Defense",
            "Batting & Plate Discipline",
            "Batting & Plate Discipline",
            "Pitching & Defense",
        ],
    })

    fig_bar = px.bar(
        shap_data,
        x="Impact_Pct",
        y="Feature",
        color="Category",
        orientation="h",
        text="Impact_Pct",
        color_discrete_map={"Pitching & Defense": "#0000FF", "Batting & Plate Discipline": "#FF55C4"},
        labels={"Impact_Pct": "Contribution to Winning (%)", "Feature": ""},
        height=420,
    )

    fig_bar.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside",
        marker=dict(line=dict(width=1.5, color="#0A0E5C")),
    )
    fig_bar.update_layout(
        paper_bgcolor="#E6E8FF",
        plot_bgcolor="#E6E8FF",
        font=dict(family="DM Sans, sans-serif", color="#0A0E5C", size=12),
        dragmode=False,  # Matikan drag-to-zoom
        hovermode="closest",  # Tap di HP langsung nempel ke batang terdekat
        xaxis=dict(
            fixedrange=True,  # Kunci sumbu X
            range=[0, 58],
            title_font=dict(color="#0A0E5C"),
            tickfont=dict(color="#0A0E5C"),
            gridcolor="#C7CCFF",
        ),
        yaxis=dict(
            fixedrange=True,  # Kunci sumbu Y
            title="",
            tickfont=dict(color="#0A0E5C", size=12),
            categoryorder="total ascending",
        ),
        legend=dict(
            font=dict(color="#0A0E5C"),
            title_font=dict(color="#0A0E5C"),
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5,
        ),
        margin=dict(l=10, r=35, t=50, b=10),
    )

    st.plotly_chart(
        fig_bar,
        use_container_width=True,
        config={"displayModeBar": False, "scrollZoom": False},
    )

    st.markdown(
        """
        <div class="retro-card">
            <h4 style="margin-top: 0; margin-bottom: 12px; font-family: Space Grotesk, sans-serif; text-transform: uppercase; font-size: 16px;">Key Analytics Takeaways</h4>
            <ul style="margin: 0; padding-left: 20px; line-height: 1.6; font-size: 14px;">
                <li style="margin-bottom: 10px;">
                    <strong>Pitching Control Beats Slugging (47.0% vs 30.3%):</strong> Limiting free bases and baserunners (WHIP) is the single most decisive factor in winning co-ed slowpitch games, outweighing raw team slugging (OPS).
                </li>
                <li style="margin-bottom: 10px;">
                    <strong>The Female Pitcher Myth (0.0% Direct Impact):</strong> While raw unadjusted statistics show teams with female pitchers won fewer games (34.9% vs 57.8%), model feature importance shows that <strong>gender itself has 0.0% direct predictive impact</strong>. The difference was entirely driven by higher WHIP and walk rates in those games. A female pitcher with strong control yields identical winning odds.
                </li>
                <li style="margin-bottom: 10px;">
                    <strong>Plate Discipline is Underrated (9.0%):</strong> Drawing walks and extending plate appearances contributes significantly to sustained offense without needing extra-base hits.
                </li>
                <li>
                    <strong>Model Performance:</strong> Evaluated using 5-fold GroupKFold validation grouped by game, achieving <strong>81.86% accuracy</strong> and <strong>0.9237 ROC-AUC</strong>.
                </li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # MYTHBUSTER SECTION 
    #Hitung Home vs Away Win Rate
    home_wr = df[df["side"].str.upper() == "HOME"]["result_win"].mean() * 100
    away_wr = df[df["side"].str.upper() == "AWAY"]["result_win"].mean() * 100
    home_text = (
        f"HOME teams won <strong>{home_wr:.1f}%</strong> of games vs AWAY teams at <strong>{away_wr:.1f}%</strong> — "
        f"almost 50/50, meaning batting last gives practically no advantage."
    )

    # Hitung Walks (b_BB) vs Hits (b_H) per game
    more_bb_wins, more_bb_total = 0, 0
    more_h_wins, more_h_total = 0, 0

    for _, g in df.groupby("game_id"):
        if len(g) == 2:
            r0, r1 = g.iloc[0], g.iloc[1]
            if r0["b_BB"] != r1["b_BB"]:
                more_bb_total += 1
                top_bb = r0 if r0["b_BB"] > r1["b_BB"] else r1
                if top_bb["result_win"] == 1:
                    more_bb_wins += 1
            if r0["b_H"] != r1["b_H"]:
                more_h_total += 1
                top_h = r0 if r0["b_H"] > r1["b_H"] else r1
                if top_h["result_win"] == 1:
                    more_h_wins += 1

    bb_wr = (more_bb_wins / more_bb_total * 100) if more_bb_total else 0
    h_wr = (more_h_wins / more_h_total * 100) if more_h_total else 0
    walk_hit_text = (
        f"Teams that drew <strong>more Walks (BB)</strong> than their opponent won <strong>{bb_wr:.1f}%</strong> of the time "
        f"({more_bb_wins}/{more_bb_total} games), while teams with <strong>more Hits (H)</strong> won <strong>{h_wr:.1f}%</strong> "
        f"of the time ({more_h_wins}/{more_h_total} games)."
    )

    st.markdown(
        f"""
        <div class="retro-card" style="margin-top: 16px;">
            <h4 style="margin-top: 0; margin-bottom: 12px; font-family: Space Grotesk, sans-serif; text-transform: uppercase; font-size: 16px;">
                Tournament Mythbusters (CDJ 2026 Data)
            </h4>
            <ul style="margin: 0; padding-left: 20px; line-height: 1.6; font-size: 14px;">
                <li style="margin-bottom: 10px;">
                    <strong>Does Home / Away Matter?</strong> {home_text}
                </li>
                <li>
                    <strong>Walks vs Hits:</strong> {walk_hit_text}
                </li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    import re

    st.markdown(
                """
                
                Metrics Glossary (For Non-Softball Readers)
                
                * **Feature Importance (SHAP):** Shows how much each metric contributes to the ML model's win prediction.
                * **WHIP:** Pitching control (Walks + Hits allowed per inning). Lower is better.
                * **Team OPS:** Combined hitting and on-base efficiency. Higher is better.
                * **Walks (BB):** Base on Balls, when a batter reaches 1st base without hitting because the pitcher threw 4 balls outside the strike zone.
                * **Hits (H):** When a batter successfully hits the ball into fair play and reaches base.
                """
            )

@st.cache_data
def load_batters_data():
    df_b = pd.read_csv("cdj_batters.csv")

    def parse_batter(s):
        s = str(s).strip()
        gender = "M" if s.endswith(" M") else ("F" if s.endswith(" F") else "-")
        if gender != "-":
            s = s[:-2].strip()
        s = re.sub(r"^\d+\s+", "", s)
        tokens = s.split()
        pos_tags = {
            "1B", "2B", "3B", "SS", "LF", "CF", "RF",
            "SF", "P", "C", "EP", "DH", "POTG", "EH",
        }
        while tokens and tokens[-1].strip(",.").upper() in pos_tags:
            tokens.pop()
        return " ".join(tokens).strip(",."), gender

    parsed = df_b["BATTER"].apply(parse_batter)
    df_b["Player"] = [p[0] for p in parsed]
    df_b["Gender"] = [p[1] for p in parsed]
    return df_b


    

with tab4:
    st.markdown("<h3>Moneyball Lineup Optimizer & Player Comparison</h3>", unsafe_allow_html=True)
    st.markdown(
        "<p style='color: #C7CCFF; margin-top: -8px; margin-bottom: 20px;'>"
        "Select any CDJ 2026 team to generate an optimized batting order based on OBP, Plate Discipline, and Run Production."
        "</p>",
        unsafe_allow_html=True,
    )

    df_batters = load_batters_data()
    teams_list = sorted(df_batters["team_name"].dropna().unique())

    col_sel1, col_sel2 = st.columns([2, 1])
    with col_sel1:
        default_idx = teams_list.index("Catalyst Invetra") if "Catalyst Invetra" in teams_list else 0
        selected_team = st.selectbox("Select Team", teams_list, index=default_idx)
    with col_sel2:
        min_pa = st.slider("Min Plate Appearances (AB + BB)", min_value=1, max_value=15, value=5)

    # Agregasi statistik per pemain untuk tim terpilih
    team_df = df_batters[df_batters["team_name"] == selected_team]
    agg = (
        team_df.groupby(["Player", "Gender"], as_index=False)
        .agg(
            Games=("game_id", "nunique"),
            AB=("AB", "sum"),
            H=("H", "sum"),
            R=("R", "sum"),
            BB=("BB", "sum"),
            SO=("SO", "sum"),
            RBI=("RBI", "sum"),
        )
    )
    agg["PA"] = agg["AB"] + agg["BB"]
    agg = agg[agg["PA"] >= min_pa].copy()

    if agg.empty:
        st.warning("No players meet the minimum Plate Appearances filter. Try lowering the slider.")
    else:
        agg["AVG"] = (agg["H"] / agg["AB"].replace(0, 1)).round(3)
        agg["OBP"] = ((agg["H"] + agg["BB"]) / agg["PA"].replace(0, 1)).round(3)
        agg["BB%"] = (agg["BB"] / agg["PA"].replace(0, 1) * 100).round(1)
        agg["Prod_Score"] = (agg["OBP"] * 50) + (agg["RBI"] * 2.5) + (agg["H"] * 1.5)

        # Logika Moneyball Batting Order (Top 10)
        pool = agg.copy()
        lineup_rows = []

        def pick_player(df_pool, sort_cols, ascending, role_label):
            if df_pool.empty:
                return df_pool
            best = df_pool.sort_values(by=sort_cols, ascending=ascending).iloc[0]
            row = best.to_dict()
            row["Role"] = role_label
            lineup_rows.append(row)
            return df_pool[df_pool["Player"] != best["Player"]]

        # #1 Leadoff (OBP tertinggi), #2 Table-Setter (OBP & BB%), #3-#4 Clean-up (RBI & H)
        pool = pick_player(pool, ["OBP", "BB%", "PA"], [False, False, False], "#1 Leadoff (Max OBP)")
        pool = pick_player(pool, ["OBP", "AVG", "BB%"], [False, False, False], "#2 Table-Setter")
        pool = pick_player(pool, ["RBI", "AVG", "H"], [False, False, False], "#3 Clean-up (RBI)")
        pool = pick_player(pool, ["RBI", "H", "OBP"], [False, False, False], "#4 Clean-up (Power)")

        # Sisa urutan #5 - #10 berdasarkan Prod_Score
        slot = 5
        while not pool.empty and slot <= 10:
            pool = pick_player(pool, ["Prod_Score", "OBP"], [False, False], f"#{slot} Lineup")
            slot += 1

        lineup_df = pd.DataFrame(lineup_rows)
        display_cols = ["Role", "Player", "Gender", "PA", "AVG", "OBP", "H", "BB", "RBI", "R"]

        st.markdown(f"#### Recommended Batting Order — {selected_team}")
        st.dataframe(
            lineup_df[display_cols],
            use_container_width=True,
            hide_index=True,
        )

        # Scatter Plot: OBP vs RBI untuk semua pemain tim terpilih
        st.markdown("#### Team Batter Profile (OBP vs RBI)")
        fig_batters = px.scatter(
            agg,
            x="OBP",
            y="RBI",
            size="PA",
            color="Gender",
            text="Player",
            hover_data=["AVG", "H", "BB", "R", "PA"],
            color_discrete_map={"M": "#0000FF", "F": "#FF55C4", "-": "#0A0E5C"},
            height=420,
        )
        fig_batters.update_traces(
            textposition="top center",
            textfont=dict(color="#0A0E5C", size=10),
            marker=dict(line=dict(width=1.5, color="#0A0E5C")),
        )
        fig_batters.update_layout(
            paper_bgcolor="#E6E8FF",
            plot_bgcolor="#E6E8FF",
            font=dict(family="DM Sans, sans-serif", color="#0A0E5C", size=11),
            dragmode=False,
            hovermode="closest",
            xaxis=dict(
                fixedrange=True,
                title="On-Base Percentage (OBP)",
                title_font=dict(color="#0A0E5C"),
                tickfont=dict(color="#0A0E5C"),
                gridcolor="#C7CCFF",
            ),
            yaxis=dict(
                fixedrange=True,
                title="Runs Batted In (RBI)",
                title_font=dict(color="#0A0E5C"),
                tickfont=dict(color="#0A0E5C"),
                gridcolor="#C7CCFF",
            ),
            legend=dict(
                font=dict(color="#0A0E5C"),
                title_font=dict(color="#0A0E5C"),
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="center",
                x=0.5,
            ),
            margin=dict(l=10, r=10, t=50, b=10),
        )
        st.plotly_chart(
            fig_batters,
            use_container_width=True,
            config={"displayModeBar": False, "scrollZoom": False},
        )

#THE UNDERRATED PLAYERS 
        st.markdown("---")
        st.markdown("#### The Underrated Players (Moneyball Index: OBP - AVG)")
        st.markdown(
            "<p style='color: #C7CCFF; margin-top: -8px; margin-bottom: 12px;'>"
            "Players whose On-Base Percentage (OBP) is much higher than their Batting Average (AVG) — hidden value from drawing walks."
            "</p>",
            unsafe_allow_html=True,
        )

        scope_underrated = st.radio(
            "Scope",
            [f"{selected_team} Only", "All CDJ 2026 Teams"],
            horizontal=True,
            key="underrated_scope",
        )

        if scope_underrated == "All CDJ 2026 Teams":
            u_df = (
                df_batters.groupby(["Player", "team_name", "Gender"], as_index=False)
                .agg(AB=("AB", "sum"), H=("H", "sum"), BB=("BB", "sum"), RBI=("RBI", "sum"))
            )
            u_df["PA"] = u_df["AB"] + u_df["BB"]
            u_df = u_df[u_df["PA"] >= min_pa].copy()
            u_df["AVG"] = u_df["H"] / u_df["AB"].replace(0, 1)
            u_df["OBP"] = (u_df["H"] + u_df["BB"]) / u_df["PA"].replace(0, 1)
            u_df["OBP_Diff"] = u_df["OBP"] - u_df["AVG"]
            u_cols = ["Player", "team_name", "PA", "BB", "AVG", "OBP", "OBP_Diff"]
        else:
            u_df = agg.copy()
            u_df["OBP_Diff"] = u_df["OBP"] - u_df["AVG"]
            u_cols = ["Player", "PA", "BB", "AVG", "OBP", "OBP_Diff"]

        top_underrated = u_df.sort_values(by=["OBP_Diff", "OBP"], ascending=[False, False]).head(10)

        st.dataframe(
            top_underrated[u_cols],
            use_container_width=True,
            hide_index=True,
            column_config={
                "team_name": "Team",
                "AVG": st.column_config.NumberColumn("AVG", format="%.3f"),
                "OBP": st.column_config.NumberColumn("OBP", format="%.3f"),
                "OBP_Diff": st.column_config.NumberColumn("OBP - AVG", format="+%.3f"),
            },
        )

    st.markdown(
            """

            Metrics Glossary (For Non-Softball Readers)

            * **PA (Plate Appearances):** Total times a player came up to bat (AB + BB).
            * **AVG (Batting Average):** Hits divided by At-Bats (`H / AB`). Traditional measure of hitting accuracy.
            * **OBP (On-Base Percentage):** How often a player reaches base via Hits or Walks (`(H + BB) / PA`). Key metric in Moneyball strategy.
            * **OBP - AVG (Moneyball Index):** The gap between reaching base and pure hitting. A high positive gap highlights underrated players who get on base frequently through walks.
            * **H (Hits):** Successful hits into play.
            * **BB (Walks / Base on Balls):** Free passes to 1st base earned through patience at the plate.
            * **RBI (Runs Batted In):** Number of teammates' runs scored as a result of this player's turn at bat.
            * **R (Runs):** Number of times this player crossed home plate to score a point.
            """
        )