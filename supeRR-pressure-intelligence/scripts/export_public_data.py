"""Export key data structures to public/data for frontend and analytics interoperability."""
import sys
from pathlib import Path
import json
import duckdb
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PUBLIC_DATA_DIR
from src.data.loader import get_duckdb_connection, load_raw_tables, get_standardized_ball_by_ball
from src.cricket.metrics import CricketMetricsEngine
from src.analytics.rr_audit import RajasthanRoyalsAuditor

con = get_duckdb_connection()
load_raw_tables(con)
get_standardized_ball_by_ball(con)

metrics = CricketMetricsEngine(con)
rr = RajasthanRoyalsAuditor(con)

# 1. RR Seasons
rr_seasons = rr.get_season_summary().to_dict(orient="records")
with open(PUBLIC_DATA_DIR / "rr_season_summary.json", "w", encoding="utf-8") as f:
    json.dump(rr_seasons, f, indent=2)

# 2. RR Top Players
rr_roster = rr.get_player_roster_and_appearances().to_dict(orient="records")
with open(PUBLIC_DATA_DIR / "rr_player_profiles.json", "w", encoding="utf-8") as f:
    json.dump(rr_roster, f, indent=2)

# 3. Top Batters Baseline
top_batters = metrics.calculate_batting_metrics(min_balls=150).head(20).to_dict(orient="records")
with open(PUBLIC_DATA_DIR / "exploratory_batting_top20.json", "w", encoding="utf-8") as f:
    json.dump(top_batters, f, indent=2)

# 4. Top Bowlers Baseline
top_bowlers = metrics.calculate_bowling_metrics(min_balls=150).head(20).to_dict(orient="records")
with open(PUBLIC_DATA_DIR / "exploratory_bowling_top20.json", "w", encoding="utf-8") as f:
    json.dump(top_bowlers, f, indent=2)

print(f"Exported JSON payloads to {PUBLIC_DATA_DIR}")
