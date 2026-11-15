"""Deep Inspection Script for Data Auditing & Validation."""
import sys
from pathlib import Path
import duckdb
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
from src.config import DATASET_FILES

con = duckdb.connect()

for t in ["competitions", "teams", "matches", "playing_eleven", "competition_team_player_mapping", "ball_by_ball"]:
    path = str(DATASET_FILES[t]).replace('\\', '/')
    con.execute(f"CREATE TABLE {t} AS SELECT * FROM read_csv_auto('{path}')")

print("--- COMPETITIONS DETAIL ---")
comps = con.execute("SELECT comp_id, comp_name, match_format, season FROM competitions ORDER BY comp_id").df()
print(comps.to_string())

print("\n--- T20 LEAGUE COMPETITIONS (Format = 'T20') ---")
t20_comps = con.execute("SELECT comp_id, comp_name, season FROM competitions WHERE match_format = 'T20' ORDER BY season, comp_id").df()
print(t20_comps)

print("\n--- RAJASTHAN ROYALS COMPETITIONS ---")
rr_comps = con.execute("""
    SELECT c.comp_id, c.comp_name, c.season, c.match_format, t.team_id, t.team_name
    FROM teams t
    JOIN competitions c ON t.comp_id = c.comp_id
    WHERE t.team_name = 'Rajasthan Royals'
    ORDER BY c.season
""").df()
print(rr_comps)

print("\n--- EXTRAS TYPE 'other' DETAIL ---")
other_extras = con.execute("""
    SELECT runs, extras_type, extras1_runs, extras_2_runs, stroke, delivery_style, count(*) 
    FROM ball_by_ball 
    WHERE extras_type = 'other' 
    GROUP BY runs, extras_type, extras1_runs, extras_2_runs, stroke, delivery_style
    LIMIT 10
""").df()
print(other_extras)

print("\n--- EXTRAS TYPE IS NONE BUT extras1_runs > 0 ---")
none_extras = con.execute("""
    SELECT match_id, innings, overid, over_ball_num, striker_name, runs, extras_type, extras1_runs, extras_2_runs
    FROM ball_by_ball
    WHERE extras_type IS NULL AND (extras1_runs > 0 OR extras_2_runs > 0)
""").df()
print(none_extras)

print("\n--- RUNS VS EXTRAS RELATIONSHIP ---")
# Check how bowler runs conceded and batter runs are represented
# In a wide: runs=0, extras1_runs=1 (or more). Does extras1_runs go to bowler? Yes, wides and no-balls go to bowler.
# In legbyes: runs=1?, extras1_runs=1. Does legbye go to bowler? No! Byes and legbyes do NOT go to bowler.
# In Overstep: runs=batter runs, extras1_runs=1 (no ball penalty), extras_2_runs=?
overstep_sample = con.execute("""
    SELECT runs, is_four, is_six, extras_type, extras1_runs, extras_2_runs, count(*)
    FROM ball_by_ball
    WHERE extras_type = 'Overstep'
    GROUP BY runs, is_four, is_six, extras_type, extras1_runs, extras_2_runs
""").df()
print("Overstep sample:")
print(overstep_sample)

print("\n--- LEGAL BALL DEFINITION ---")
# An over has legal balls. Which deliveries are non-legal balls?
# In cricket, Wide and No Ball (Overstep, other?) are non-legal balls.
# Leg-byes and Byes are legal balls!
# Let's check how many balls per over when extras occur:
legal_check = con.execute("""
    SELECT 
        extras_type,
        count(*) as count
    FROM ball_by_ball
    GROUP BY extras_type
""").df()
print("Extras distribution:")
print(legal_check)

print("\n--- SUPER OVERS ---")
super_overs = con.execute("""
    SELECT match_id, innings, count(*) as balls, sum(runs) as sum_runs
    FROM ball_by_ball
    WHERE innings > 2
    GROUP BY match_id, innings
    ORDER BY match_id, innings
""").df()
print(f"Total super over innings: {len(super_overs)}")
print(super_overs.head(10))

print("\n--- MATCH INTEGRITY CHECKS ---")
# 1. BBB match_id not in matches
bbb_not_in_m = con.execute("SELECT count(DISTINCT match_id) FROM ball_by_ball WHERE match_id NOT IN (SELECT match_id FROM matches)").fetchone()[0]
# 2. Matches not in BBB
m_not_in_bbb = con.execute("SELECT count(DISTINCT match_id) FROM matches WHERE match_id NOT IN (SELECT match_id FROM ball_by_ball)").fetchone()[0]
# 3. Matches not in playing_eleven
m_not_in_pe = con.execute("SELECT count(DISTINCT match_id) FROM matches WHERE match_id NOT IN (SELECT match_id FROM playing_eleven)").fetchone()[0]
# 4. Matches with revised overs / target
revised = con.execute("SELECT count(*) FROM matches WHERE revised_target IS NOT NULL OR first_inn_revised_overs IS NOT NULL OR second_inn_revised_overs IS NOT NULL").fetchone()[0]

print(f"1. BBB match IDs missing from matches.csv: {bbb_not_in_m}")
print(f"2. Match IDs in matches.csv missing from ball_by_ball: {m_not_in_bbb}")
print(f"3. Match IDs missing from playing_eleven: {m_not_in_pe}")
print(f"4. Matches with revised targets/overs: {revised}")
