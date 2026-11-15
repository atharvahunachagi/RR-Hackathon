"""Detailed Audit Checks for Sections 2, 3, 4, 5, 6."""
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

print("=== CHECK 1 & 2: MATCH INTEGRITY ===")
missing_bbb_matches = con.execute("""
    SELECT m.match_id, m.comp_id, c.comp_name, m.match_date, m.home_team, m.away_team, m.result
    FROM matches m
    JOIN competitions c ON m.comp_id = c.comp_id
    WHERE m.match_id NOT IN (SELECT DISTINCT match_id FROM ball_by_ball)
    ORDER BY m.match_date
""").df()
print(f"Matches in matches.csv without ball_by_ball records: {len(missing_bbb_matches)}")
print(missing_bbb_matches.to_string())

print("\n=== CHECK 3: PLAYING ELEVEN MISSING MATCHES ===")
missing_pe_matches = con.execute("""
    SELECT m.match_id, m.comp_id, c.comp_name, m.match_date, m.home_team, m.away_team, m.result
    FROM matches m
    JOIN competitions c ON m.comp_id = c.comp_id
    WHERE m.match_id NOT IN (SELECT DISTINCT match_id FROM playing_eleven)
""").df()
print(f"Matches in matches.csv without playing_eleven records: {len(missing_pe_matches)}")
print(missing_pe_matches)

print("\n=== CHECK 4 & 5: PLAYER INTEGRITY & UNMAPPED PLAYERS ===")
# Players in ball_by_ball: striker, non_striker, bowler, dismissed_player
bbb_players = con.execute("""
    SELECT DISTINCT striker_id as player_id, striker_name as player_name FROM ball_by_ball
    UNION
    SELECT DISTINCT non_striker_id as player_id, non_striker_name as player_name FROM ball_by_ball
    UNION
    SELECT DISTINCT bowler_id as player_id, bowler_name as player_name FROM ball_by_ball
""").df()
print(f"Total distinct players appearing in ball_by_ball: {len(bbb_players)}")

# Players appearing in deliveries but missing from playing XIs
players_not_in_pe = con.execute("""
    WITH delivery_players AS (
        SELECT DISTINCT match_id, striker_id as player_id, striker_name as player_name, 'striker' as role FROM ball_by_ball
        UNION
        SELECT DISTINCT match_id, non_striker_id as player_id, non_striker_name as player_name, 'non_striker' as role FROM ball_by_ball
        UNION
        SELECT DISTINCT match_id, bowler_id as player_id, bowler_name as player_name, 'bowler' as role FROM ball_by_ball
    )
    SELECT dp.match_id, dp.player_id, dp.player_name, dp.role
    FROM delivery_players dp
    LEFT JOIN playing_eleven pe ON dp.match_id = pe.match_id AND dp.player_id = pe.player_id
    WHERE pe.player_id IS NULL
""").df()
print(f"Deliveries where player is NOT in playing_eleven: {len(players_not_in_pe)}")
if len(players_not_in_pe) > 0:
    print(players_not_in_pe.head(20))

# Player IDs associated with multiple player names
multi_names = con.execute("""
    WITH all_p AS (
        SELECT player_id, player_name FROM competition_team_player_mapping
        UNION
        SELECT striker_id as player_id, striker_name as player_name FROM ball_by_ball
        UNION
        SELECT bowler_id as player_id, bowler_name as player_name FROM ball_by_ball
    )
    SELECT player_id, count(DISTINCT player_name) as name_count, list(DISTINCT player_name) as names
    FROM all_p
    GROUP BY player_id
    HAVING count(DISTINCT player_name) > 1
""").df()
print(f"\nPlayer IDs associated with multiple names: {len(multi_names)}")
if len(multi_names) > 0:
    print(multi_names.head(10))

# Player names associated with multiple player IDs
multi_ids = con.execute("""
    WITH all_p AS (
        SELECT player_id, player_name FROM competition_team_player_mapping
        UNION
        SELECT striker_id as player_id, striker_name as player_name FROM ball_by_ball
        UNION
        SELECT bowler_id as player_id, bowler_name as player_name FROM ball_by_ball
    )
    SELECT player_name, count(DISTINCT player_id) as id_count, list(DISTINCT player_id) as ids
    FROM all_p
    GROUP BY player_name
    HAVING count(DISTINCT player_id) > 1
""").df()
print(f"\nPlayer names associated with multiple IDs: {len(multi_ids)}")
if len(multi_ids) > 0:
    print(multi_ids.head(15))

print("\n=== CHECK 6: TEAMS INTEGRITY ===")
# Team IDs in matches vs teams
m_home_missing = con.execute("SELECT count(*) FROM matches WHERE home_team_id NOT IN (SELECT team_id FROM teams)").fetchone()[0]
m_away_missing = con.execute("SELECT count(*) FROM matches WHERE away_team_id NOT IN (SELECT team_id FROM teams)").fetchone()[0]
print(f"Matches with home_team_id not in teams: {m_home_missing}")
print(f"Matches with away_team_id not in teams: {m_away_missing}")

# Check team IDs with multiple names
team_names = con.execute("""
    SELECT team_id, count(DISTINCT team_name) as name_cnt, list(DISTINCT team_name) as names
    FROM teams
    GROUP BY team_id
    HAVING count(DISTINCT team_name) > 1
""").df()
print(f"Team IDs with multiple names in teams.csv: {len(team_names)}")
if len(team_names) > 0:
    print(team_names)

print("\n=== CHECK 7: DUPLICATE DELIVERIES ===")
dup_deliveries = con.execute("""
    SELECT match_id, innings, overid, over_ball_num, count(*) as cnt
    FROM ball_by_ball
    GROUP BY match_id, innings, overid, over_ball_num
    HAVING count(*) > 1
""").df()
print(f"Duplicate (match_id, innings, overid, over_ball_num) rows: {len(dup_deliveries)}")

dup_ibn = con.execute("""
    SELECT match_id, innings, innings_ball_num, count(*) as cnt
    FROM ball_by_ball
    GROUP BY match_id, innings, innings_ball_num
    HAVING count(*) > 1
""").df()
print(f"Duplicate (match_id, innings, innings_ball_num) rows: {len(dup_ibn)}")

print("\n=== CHECK 8: DUPLICATE PLAYER APPEARANCES IN PLAYING XI ===")
dup_pe = con.execute("""
    SELECT match_id, player_id, count(*) as cnt
    FROM playing_eleven
    GROUP BY match_id, player_id
    HAVING count(*) > 1
""").df()
print(f"Duplicate (match_id, player_id) in playing_eleven: {len(dup_pe)}")

print("\n=== CHECK 9: RAJASTHAN ROYALS MATCHES & BALL BY BALL ===")
rr_matches = con.execute("""
    SELECT 
        c.season,
        count(m.match_id) as total_rr_matches,
        count(DISTINCT CASE WHEN b.match_id IS NOT NULL THEN m.match_id END) as matches_with_bbb,
        sum(CASE WHEN m.win_team_id = 3 THEN 1 ELSE 0 END) as rr_wins
    FROM matches m
    JOIN competitions c ON m.comp_id = c.comp_id
    LEFT JOIN (SELECT DISTINCT match_id FROM ball_by_ball) b ON m.match_id = b.match_id
    WHERE m.home_team_id = 3 OR m.away_team_id = 3
    GROUP BY c.season
    ORDER BY c.season
""").df()
print("Rajasthan Royals matches by season:")
print(rr_matches)
