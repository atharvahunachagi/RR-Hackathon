"""Interactive Plotly Visualization Generator for SupeRR Pressure Intelligence."""
import sys
from pathlib import Path
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PROCESSED_DATA_DIR, REPORTS_DIR

FIG_DIR = REPORTS_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

print("Loading data for visualizations...")
states_df = pd.read_parquet(PROCESSED_DATA_DIR / "match_states.parquet")
wp_df = pd.read_parquet(PROCESSED_DATA_DIR / "win_probability_predictions.parquet")
leverage_df = pd.read_parquet(PROCESSED_DATA_DIR / "expected_leverage.parquet")
wpa_df = pd.read_parquet(PROCESSED_DATA_DIR / "delivery_wpa.parquet")
pres_df = pd.read_parquet(PROCESSED_DATA_DIR / "pressure_classifications.parquet")

df = states_df.copy()
df["win_prob_before"] = wp_df["win_prob_before"].values
df["win_prob_after"] = wp_df["win_prob_after"].values
df["expected_leverage"] = leverage_df["expected_leverage"].values
df["wpa_batting_team"] = wpa_df["wpa_batting_team"].values
df["wpa_batter"] = wpa_df["wpa_batter"].values
df["wpa_bowler"] = wpa_df["wpa_bowler"].values
df["pressure_tier"] = pres_df["pressure_tier"].values
df["is_ipl"] = df["comp_name"].str.contains("IPL|Indian Premier League", case=False, na=False)

# Custom color palette (Rajasthan Royals pink and royal blue theme)
RR_PINK = "#E73895"
RR_BLUE = "#001D48"
RR_GOLD = "#D4AF37"
RR_CYAN = "#00A3E0"


# 1. Win Probability Trajectory (Match 13512: 1-Run Thriller)
def plot_01_wp_trajectory():
    match_data = df[df["match_id"] == 13512].sort_values(by=["innings", "overid", "over_ball_num"])
    fig = px.line(
        match_data,
        x="delivery_sequence",
        y="win_prob_before",
        color="innings",
        labels={"delivery_sequence": "Delivery Sequence in Innings", "win_prob_before": "Win Probability (Batting Team)", "innings": "Innings"},
        title="1. Win Probability Trajectory: England vs West Indies (1-Run Thriller, Match 13512)",
        color_discrete_map={1: RR_BLUE, 2: RR_PINK}
    )
    fig.add_hline(y=0.5, line_dash="dash", line_color="gray", annotation_text="50% Equilibrium")
    fig.update_layout(template="plotly_white")
    fig.write_html(FIG_DIR / "01_win_probability_trajectory.html")
    print("Saved 01_win_probability_trajectory.html")


# 2. Leverage Distribution
def plot_02_leverage_distribution():
    fig = px.histogram(
        df,
        x="expected_leverage",
        nbins=100,
        title="2. Expected Leverage Distribution Across 200,999 Historical Deliveries",
        labels={"expected_leverage": "Expected Leverage (EL_t)", "count": "Delivery Frequency"},
        color_discrete_sequence=[RR_BLUE]
    )
    p75 = np.percentile(df["expected_leverage"], 75)
    p90 = np.percentile(df["expected_leverage"], 90)
    fig.add_vline(x=p75, line_dash="dot", line_color=RR_GOLD, annotation_text=f"Top 25% (P75={p75:.3f})")
    fig.add_vline(x=p90, line_dash="dash", line_color=RR_PINK, annotation_text=f"Top 10% (P90={p90:.3f})")
    fig.update_layout(template="plotly_white")
    fig.write_html(FIG_DIR / "02_leverage_distribution.html")
    print("Saved 02_leverage_distribution.html")


# 3. Leverage by Innings Phase
def plot_03_leverage_by_phase():
    phase_order = ["Powerplay", "Middle", "Death"]
    sub = df[df["innings_phase"].isin(phase_order)].sample(n=25000, random_state=42)
    fig = px.box(
        sub,
        x="innings_phase",
        y="expected_leverage",
        category_orders={"innings_phase": phase_order},
        color="innings_phase",
        title="3. Pre-Delivery Expected Leverage by Innings Phase (25k Representative Sample)",
        labels={"innings_phase": "Innings Phase", "expected_leverage": "Expected Leverage"},
        color_discrete_sequence=[RR_CYAN, RR_BLUE, RR_PINK]
    )
    fig.update_layout(template="plotly_white")
    fig.write_html(FIG_DIR / "03_leverage_by_phase.html")
    print("Saved 03_leverage_by_phase.html")


# 4. Leverage vs Runs Required (2nd Innings)
def plot_04_leverage_vs_runs_required():
    inn2 = df[(df["innings"] == 2) & (df["runs_required"].notna()) & (df["runs_required"] <= 100)].sample(n=15000, random_state=42)
    fig = px.scatter(
        inn2,
        x="runs_required",
        y="expected_leverage",
        color="legal_balls_remaining",
        title="4. Expected Leverage vs Runs Required in Chases (Color: Balls Remaining)",
        labels={"runs_required": "Runs Required to Win", "expected_leverage": "Expected Leverage", "legal_balls_remaining": "Balls Remaining"},
        color_continuous_scale="Viridis",
        opacity=0.6
    )
    fig.update_layout(template="plotly_white")
    fig.write_html(FIG_DIR / "04_leverage_vs_runs_required.html")
    print("Saved 04_leverage_vs_runs_required.html")


# 5. Leverage vs Wickets Remaining
def plot_05_leverage_vs_wickets():
    agg = df.groupby(["wickets_remaining", "innings"])["expected_leverage"].mean().reset_index()
    fig = px.bar(
        agg,
        x="wickets_remaining",
        y="expected_leverage",
        color="innings",
        barmode="group",
        title="5. Mean Expected Leverage by Wickets in Hand (1st vs 2nd Innings)",
        labels={"wickets_remaining": "Wickets Remaining", "expected_leverage": "Mean Expected Leverage", "innings": "Innings"},
        color_discrete_map={1: RR_BLUE, 2: RR_PINK}
    )
    fig.update_layout(template="plotly_white")
    fig.write_html(FIG_DIR / "05_leverage_vs_wickets_remaining.html")
    print("Saved 05_leverage_vs_wickets_remaining.html")


# 6. First Innings vs Second Innings Comparison
def plot_06_inn1_vs_inn2():
    agg = df.groupby(["overid", "innings"])["expected_leverage"].mean().reset_index()
    fig = px.line(
        agg[agg["innings"].isin([1, 2])],
        x="overid",
        y="expected_leverage",
        color="innings",
        title="6. Mean Expected Leverage Curve across Overs (1st Innings vs 2nd Innings)",
        labels={"overid": "Over Number (1 to 20)", "expected_leverage": "Mean Expected Leverage", "innings": "Innings"},
        color_discrete_map={1: RR_BLUE, 2: RR_PINK}
    )
    fig.update_layout(template="plotly_white")
    fig.write_html(FIG_DIR / "06_first_vs_second_innings_leverage.html")
    print("Saved 06_first_vs_second_innings_leverage.html")


# 7. IPL vs T20I Comparison
def plot_07_ipl_vs_t20i():
    df["comp_type"] = np.where(df["is_ipl"], "IPL", "T20I")
    agg = df.groupby(["overid", "comp_type"])["expected_leverage"].mean().reset_index()
    fig = px.line(
        agg,
        x="overid",
        y="expected_leverage",
        color="comp_type",
        title="7. Expected Leverage Trajectory: IPL vs T20 Internationals",
        labels={"overid": "Over Number (1 to 20)", "expected_leverage": "Mean Expected Leverage", "comp_type": "Competition"},
        color_discrete_map={"IPL": RR_PINK, "T20I": RR_BLUE}
    )
    fig.update_layout(template="plotly_white")
    fig.write_html(FIG_DIR / "07_ipl_vs_t20i_leverage.html")
    print("Saved 07_ipl_vs_t20i_leverage.html")


# 8. High-Pressure vs Ordinary Comparison
def plot_08_pressure_comparison():
    summary_data = [
        {"Metric": "Dot Ball %", "Ordinary (<75%)": 38.6, "High Pressure (Top 25%)": 41.9},
        {"Metric": "Wicket %", "Ordinary (<75%)": 5.42, "High Pressure (Top 25%)": 5.49},
        {"Metric": "Boundary %", "Ordinary (<75%)": 17.9, "High Pressure (Top 25%)": 18.1},
        {"Metric": "Mean Runs/Ball", "Ordinary (<75%)": 1.42, "High Pressure (Top 25%)": 1.39}
    ]
    sum_df = pd.DataFrame(summary_data).melt(id_vars="Metric", var_name="Pressure Context", value_name="Value")
    fig = px.bar(
        sum_df,
        x="Metric",
        y="Value",
        color="Pressure Context",
        barmode="group",
        title="8. Empirical Cricket Performance: High Pressure (Top 25%) vs Ordinary Game State",
        labels={"Value": "Observed Metric Value", "Metric": "Cricket Metric"},
        color_discrete_map={"Ordinary (<75%)": RR_BLUE, "High Pressure (Top 25%)": RR_PINK}
    )
    fig.update_layout(template="plotly_white")
    fig.write_html(FIG_DIR / "08_high_pressure_vs_ordinary_comparison.html")
    print("Saved 08_high_pressure_vs_ordinary_comparison.html")


# 9. Top 20 Most Leveraged Deliveries
def plot_09_top20_deliveries():
    top20 = df.sort_values(by="expected_leverage", ascending=False).head(20).copy()
    top20["delivery_label"] = (
        top20["match_id"].astype(str) + " | Ov " + 
        top20["overid"].astype(str) + "." + top20["over_ball_num"].astype(str) + " (" +
        top20["striker_name"] + " v " + top20["bowler_name"] + ")"
    )
    fig = px.bar(
        top20[::-1],
        x="expected_leverage",
        y="delivery_label",
        orientation="h",
        title="9. Top 20 Highest Expected Leverage Deliveries in Modern IPL & T20I History (2022–2026)",
        labels={"expected_leverage": "Pre-Delivery Expected Leverage (EL_t)", "delivery_label": "Delivery Context"},
        color="expected_leverage",
        color_continuous_scale="Reds"
    )
    fig.update_layout(template="plotly_white", height=700)
    fig.write_html(FIG_DIR / "09_top20_leveraged_deliveries.html")
    print("Saved 09_top20_leveraged_deliveries.html")


# 10. Match-Level Pressure Timeline (Comprehensive 3-panel plot for Match 13512)
def plot_10_match_timeline():
    m = df[df["match_id"] == 13512].sort_values(by=["innings", "overid", "over_ball_num"])
    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        subplot_titles=("Win Probability (Batting Team)", "Expected Leverage (Pre-Delivery Stakes)", "Actual Win Probability Added (WPA)"),
        vertical_spacing=0.08
    )

    # Panel 1: WP
    fig.add_trace(
        go.Scatter(x=m["delivery_sequence"], y=m["win_prob_before"], mode="lines+markers", name="Win Prob", line=dict(color=RR_BLUE, width=2)),
        row=1, col=1
    )
    fig.add_hline(y=0.5, line_dash="dash", line_color="gray", row=1, col=1)

    # Panel 2: Expected Leverage
    fig.add_trace(
        go.Scatter(x=m["delivery_sequence"], y=m["expected_leverage"], mode="lines", fill="tozeroy", name="Expected Leverage", line=dict(color=RR_PINK, width=2)),
        row=2, col=1
    )

    # Panel 3: Actual WPA
    colors = np.where(m["wpa_batting_team"] >= 0, "#2ECC71", "#E74C3C")
    fig.add_trace(
        go.Bar(x=m["delivery_sequence"], y=m["wpa_batting_team"], name="Delivery WPA", marker_color=colors),
        row=3, col=1
    )

    fig.update_layout(
        title="10. Match-Level Pressure Timeline: England vs West Indies (Match 13512)",
        template="plotly_white",
        height=850,
        showlegend=False
    )
    fig.write_html(FIG_DIR / "10_match_pressure_timeline.html")
    print("Saved 10_match_pressure_timeline.html")


if __name__ == "__main__":
    plot_01_wp_trajectory()
    plot_02_leverage_distribution()
    plot_03_leverage_by_phase()
    plot_04_leverage_vs_runs_required()
    plot_05_leverage_vs_wickets()
    plot_06_inn1_vs_inn2()
    plot_07_ipl_vs_t20i()
    plot_08_pressure_comparison()
    plot_09_top20_deliveries()
    plot_10_match_timeline()
    print("All 10 interactive Plotly visualizations successfully generated in reports/figures/")
