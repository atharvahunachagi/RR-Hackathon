"""Diagnostic Exploration Script for SupeRR Pressure Intelligence."""
import sys
from pathlib import Path
import duckdb
import pandas as pd

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
from src.config import RAW_DATA_DIR, DATASET_FILES

print("Connecting DuckDB...")
con = duckdb.connect()

tables = [
    "competitions",
    "teams",
    "matches",
    "playing_eleven",
    "competition_team_player_mapping",
    "ball_by_ball"
]

for t in tables:
    path = str(DATASET_FILES[t]).replace('\\', '/')
    con.execute(f"CREATE TABLE {t} AS SELECT * FROM read_csv_auto('{path}')")
    cnt = con.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
    print(f"Loaded {t:32s} : {cnt:10,d} rows")

print("\n=== BALL BY BALL SCHEMA & SAMPLE ===")
cols = con.execute("PRAGMA table_info(ball_by_ball)").fetchall()
for c in cols:
    print(f"  {c[1]:25s} {c[2]:15s}")

print("\n=== EXTRAS TYPE BREAKDOWN ===")
extras_df = con.execute("""
    SELECT 
        extras_type, 
        count(*) as delivery_count, 
        sum(runs) as sum_runs,
        sum(extras1_runs) as sum_extras1, 
        sum(extras_2_runs) as sum_extras2
    FROM ball_by_ball 
    GROUP BY extras_type 
    ORDER BY count(*) DESC
""").df()
print(extras_df)

print("\n=== DISMISSAL TYPE BREAKDOWN ===")
dismissals_df = con.execute("""
    SELECT 
        dismissal_type_id,
        dismissal_type, 
        count(*) as count,
        sum(is_wicket) as sum_is_wicket
    FROM ball_by_ball 
    WHERE is_wicket = 1 OR dismissal_type IS NOT NULL 
    GROUP BY dismissal_type_id, dismissal_type 
    ORDER BY count(*) DESC
""").df()
print(dismissals_df)

print("\n=== OVERID & BALL NUM RANGES ===")
ranges_df = con.execute("""
    SELECT 
        min(innings) as min_inn, max(innings) as max_inn,
        min(overid) as min_over, max(overid) as max_over,
        min(over_ball_num) as min_obn, max(over_ball_num) as max_obn,
        min(innings_ball_num) as min_ibn, max(innings_ball_num) as max_ibn,
        min(runs) as min_runs, max(runs) as max_runs
    FROM ball_by_ball
""").df()
print(ranges_df)

print("\n=== COMPETITIONS BREAKDOWN ===")
comps_df = con.execute("""
    SELECT 
        match_format, 
        season, 
        count(distinct comp_id) as num_comps,
        count(*) as total_rows
    FROM competitions 
    GROUP BY match_format, season 
    ORDER BY match_format, season
""").df()
print(comps_df)

print("\n=== MATCHES BREAKDOWN BY COMPETITION FORMAT ===")
matches_fmt_df = con.execute("""
    SELECT 
        c.match_format,
        c.season,
        count(distinct m.match_id) as num_matches,
        min(m.match_date) as min_date,
        max(m.match_date) as max_date
    FROM matches m
    JOIN competitions c ON m.comp_id = c.comp_id
    GROUP BY c.match_format, c.season
    ORDER BY c.match_format, c.season
""").df()
print(matches_fmt_df)

print("\n=== RAJASTHAN ROYALS IN TEAMS ===")
rr_teams = con.execute("""
    SELECT DISTINCT comp_id, team_id, team_name 
    FROM teams 
    WHERE team_name ILIKE '%Rajasthan%' OR team_name ILIKE '%Royals%'
""").df()
print(rr_teams)

print("\n=== SAMPLE BALL BY BALL RUNS LOGIC ===")
# Check sample of wide, no ball, normal ball to verify runs vs extras
sample_logic = con.execute("""
    SELECT 
        match_id, innings, overid, over_ball_num, striker_name, bowler_name,
        runs, is_four, is_six, extras_type, extras1_runs, extras_2_runs, is_wicket, dismissal_type
    FROM ball_by_ball
    WHERE extras_type IS NOT NULL
    LIMIT 10
""").df()
print(sample_logic)
