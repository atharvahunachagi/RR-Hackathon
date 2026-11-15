"""Rajasthan Royals Comprehensive Audit."""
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

print("=== RAJASTHAN ROYALS MATCH SUMMARY BY SEASON ===")
rr_summary = con.execute("""
    SELECT 
        c.season,
        count(m.match_id) as total_scheduled,
        sum(CASE WHEN m.result LIKE '%Abandoned%' THEN 1 ELSE 0 END) as abandoned,
        sum(CASE WHEN m.result NOT LIKE '%Abandoned%' THEN 1 ELSE 0 END) as matches_played,
        sum(CASE WHEN m.win_team_id = 3 THEN 1 ELSE 0 END) as wins,
        sum(CASE WHEN m.result NOT LIKE '%Abandoned%' AND m.win_team_id != 3 THEN 1 ELSE 0 END) as losses,
        round(sum(CASE WHEN m.win_team_id = 3 THEN 1.0 ELSE 0.0 END) / 
              nullif(sum(CASE WHEN m.result NOT LIKE '%Abandoned%' THEN 1.0 ELSE 0.0 END), 0) * 100, 1) as win_pct
    FROM matches m
    JOIN competitions c ON m.comp_id = c.comp_id
    WHERE m.home_team_id = 3 OR m.away_team_id = 3
    GROUP BY c.season
    ORDER BY c.season
""").df()
print(rr_summary)

print("\n=== RR PLAYERS APPEARANCES (playing_eleven is_played = True) ===")
rr_player_apps = con.execute("""
    SELECT 
        m.player_id,
        m.player_name,
        count(DISTINCT pe.match_id) as match_appearances,
        sum(CASE WHEN pe.is_captain THEN 1 ELSE 0 END) as captain_matches,
        sum(CASE WHEN pe.is_wk THEN 1 ELSE 0 END) as wk_matches,
        sum(CASE WHEN pe.is_impact = 1 THEN 1 ELSE 0 END) as impact_in,
        sum(CASE WHEN pe.is_impact_off = 1 THEN 1 ELSE 0 END) as impact_out,
        round(avg(nullif(pe.batting_order, 0)), 1) as avg_batting_order
    FROM playing_eleven pe
    JOIN matches mat ON pe.match_id = mat.match_id
    JOIN competition_team_player_mapping m ON pe.player_id = m.player_id AND m.team_id = 3
    WHERE pe.team_id = 3 AND pe.is_played = True
    GROUP BY m.player_id, m.player_name
    ORDER BY match_appearances DESC
""").df()
print(f"Total unique RR players who actually played: {len(rr_player_apps)}")
print(rr_player_apps.head(20).to_string())

print("\n=== RR BATTING PERFORMANCE BY PHASE ===")
# Phase definitions: Powerplay (1-6), Middle (7-15), Death (16-20)
rr_batting_phase = con.execute("""
    SELECT 
        CASE 
            WHEN overid BETWEEN 1 AND 6 THEN 'Powerplay (1-6)'
            WHEN overid BETWEEN 7 AND 15 THEN 'Middle (7-15)'
            WHEN overid BETWEEN 16 AND 20 THEN 'Death (16-20)'
            ELSE 'Super Over'
        END as innings_phase,
        count(*) as total_balls,
        sum(CASE WHEN extras_type IS NULL OR extras_type != 'wide' THEN 1 ELSE 0 END) as balls_faced,
        sum(runs) as runs_off_bat,
        sum(runs + extras1_runs + extras_2_runs) as total_runs,
        sum(CASE WHEN is_four THEN 1 ELSE 0 END) as fours,
        sum(CASE WHEN is_six THEN 1 ELSE 0 END) as sixes,
        sum(CASE WHEN runs = 0 AND (extras_type IS NULL OR extras_type != 'wide') THEN 1 ELSE 0 END) as dots,
        sum(CASE WHEN is_wicket = 1 THEN 1 ELSE 0 END) as wickets_lost,
        round(sum(runs) * 100.0 / nullif(sum(CASE WHEN extras_type IS NULL OR extras_type != 'wide' THEN 1 ELSE 0 END), 0), 2) as strike_rate,
        round(sum(CASE WHEN runs = 0 AND (extras_type IS NULL OR extras_type != 'wide') THEN 1.0 ELSE 0.0 END) * 100.0 / 
              nullif(sum(CASE WHEN extras_type IS NULL OR extras_type != 'wide' THEN 1.0 ELSE 0.0 END), 0), 1) as dot_pct
    FROM ball_by_ball
    WHERE batting_team_id = 3
    GROUP BY 1
    ORDER BY 1
""").df()
print(rr_batting_phase)

print("\n=== RR BOWLING PERFORMANCE BY PHASE ===")
rr_bowling_phase = con.execute("""
    SELECT 
        CASE 
            WHEN overid BETWEEN 1 AND 6 THEN 'Powerplay (1-6)'
            WHEN overid BETWEEN 7 AND 15 THEN 'Middle (7-15)'
            WHEN overid BETWEEN 16 AND 20 THEN 'Death (16-20)'
            ELSE 'Super Over'
        END as innings_phase,
        count(*) as total_deliveries,
        sum(CASE WHEN extras_type IS NULL OR extras_type IN ('legbyes', 'byes') THEN 1 ELSE 0 END) as legal_balls,
        sum(runs + CASE WHEN extras_type IN ('wide', 'Overstep', 'other') THEN extras1_runs ELSE 0 END) as bowler_runs_conceded,
        sum(CASE WHEN dismissal_type IN ('Bowled', 'Caught', 'LBW', 'Stump', 'Hit Wicket') THEN 1 ELSE 0 END) as bowler_wickets,
        sum(CASE WHEN is_four THEN 1 ELSE 0 END) as fours_conceded,
        sum(CASE WHEN is_six THEN 1 ELSE 0 END) as sixes_conceded,
        round(sum(runs + CASE WHEN extras_type IN ('wide', 'Overstep', 'other') THEN extras1_runs ELSE 0 END) * 6.0 / 
              nullif(sum(CASE WHEN extras_type IS NULL OR extras_type IN ('legbyes', 'byes') THEN 1.0 ELSE 0.0 END), 0), 2) as economy_rate
    FROM ball_by_ball
    WHERE bowling_team_id = 3
    GROUP BY 1
    ORDER BY 1
""").df()
print(rr_bowling_phase)
