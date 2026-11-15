"""Verify Cricket Accounting: Batter runs, bowler runs, extras, wickets, innings totals."""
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

print("=== TOTAL RUNS PER DELIVERY FORMULA TEST ===")
# Let's inspect deliveries where both runs > 0 and extras1_runs > 0, or extras_2_runs > 0
sample_extras = con.execute("""
    SELECT extras_type, runs, extras1_runs, extras_2_runs, count(*)
    FROM ball_by_ball
    WHERE extras1_runs > 0 OR extras_2_runs > 0
    GROUP BY extras_type, runs, extras1_runs, extras_2_runs
    ORDER BY extras_type, count(*) DESC
""").df()
print(sample_extras)

# Let's test a complete match innings reconstruction and compare against matches.csv
# Let's take match 13511 (England vs West Indies)
m_13511 = con.execute("SELECT * FROM matches WHERE match_id = 13511").df()
print("\nMatch 13511 meta:")
print(m_13511[['match_id', 'home_team', 'away_team', 'result']])

inn_13511 = con.execute("""
    SELECT 
        innings,
        batting_team_id,
        count(*) as total_deliveries,
        sum(CASE WHEN extras_type IN ('wide', 'Overstep', 'other', 'Penalty') THEN 0 ELSE 1 END) as legal_balls,
        sum(runs) as batter_runs,
        sum(extras1_runs) as sum_ext1,
        sum(extras_2_runs) as sum_ext2,
        sum(runs + extras1_runs + extras_2_runs) as total_runs_formula1,
        sum(CASE WHEN is_wicket = 1 THEN 1 ELSE 0 END) as wickets_fallen
    FROM ball_by_ball
    WHERE match_id = 13511
    GROUP BY innings, batting_team_id
    ORDER BY innings
""").df()
print("\nInnings reconstruction for match 13511:")
print(inn_13511)

# Check a few more matches with known results
sample_matches = con.execute("""
    WITH inn_summary AS (
        SELECT 
            match_id,
            innings,
            sum(runs + extras1_runs + extras_2_runs) as calc_runs,
            sum(CASE WHEN extras_type IN ('wide', 'Overstep', 'other', 'Penalty') THEN 0 ELSE 1 END) as legal_balls,
            sum(CASE WHEN is_wicket = 1 THEN 1 ELSE 0 END) as wickets
        FROM ball_by_ball
        GROUP BY match_id, innings
    )
    SELECT 
        m.match_id,
        m.home_team,
        m.away_team,
        m.win_team_id,
        m.result,
        i1.calc_runs as inn1_runs,
        i1.wickets as inn1_wkts,
        i1.legal_balls as inn1_balls,
        i2.calc_runs as inn2_runs,
        i2.wickets as inn2_wkts,
        i2.legal_balls as inn2_balls
    FROM matches m
    LEFT JOIN inn_summary i1 ON m.match_id = i1.match_id AND i1.innings = 1
    LEFT JOIN inn_summary i2 ON m.match_id = i2.match_id AND i2.innings = 2
    WHERE m.result NOT LIKE '%Abandoned%' AND m.result NOT LIKE '%No Result%'
    LIMIT 10
""").df()
print("\nSample match result validation:")
print(sample_matches.to_string())
