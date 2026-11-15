"""Investigation of edge cases and playing_eleven duplicates."""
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

print("=== INSPECT DUPLICATE (match_id, player_id) IN PLAYING_ELEVEN ===")
dup_pe = con.execute("""
    WITH dups AS (
        SELECT match_id, player_id
        FROM playing_eleven
        GROUP BY match_id, player_id
        HAVING count(*) > 1
    )
    SELECT pe.* 
    FROM playing_eleven pe
    JOIN dups d ON pe.match_id = d.match_id AND pe.player_id = d.player_id
    ORDER BY pe.match_id, pe.player_id
""").df()
print(dup_pe.head(20))

print("\n=== INSPECT MATCHES 37087, 37092, 37095 ===")
m_inspect = con.execute("""
    SELECT m.match_id, m.comp_id, c.comp_name, m.match_date, m.home_team, m.away_team
    FROM matches m
    JOIN competitions c ON m.comp_id = c.comp_id
    WHERE m.match_id IN (37087, 37092, 37095)
""").df()
print(m_inspect)

print("\nPlaying eleven for match 37087:")
pe_37087 = con.execute("""
    SELECT pe.*, m.player_name
    FROM playing_eleven pe
    LEFT JOIN competition_team_player_mapping m ON pe.player_id = m.player_id
    WHERE pe.match_id = 37087
""").df()
print(f"Count of rows in playing_eleven for 37087: {len(pe_37087)}")

print("\n=== INSPECT MULTIPLE IDS: RASHID KHAN & ABDUL SAMAD ===")
for p_name in ['Rashid Khan', 'Abdul Samad', 'Basil Hameed']:
    mapping = con.execute(f"""
        SELECT comp_id, comp_name, team_id, team_name, player_id, player_name
        FROM competition_team_player_mapping
        WHERE player_name = '{p_name}'
    """).df()
    print(f"\nMapping for {p_name}:")
    print(mapping)

    bbb_p = con.execute(f"""
        SELECT DISTINCT striker_id, striker_name, bowling_team_id
        FROM ball_by_ball
        WHERE striker_name = '{p_name}'
        UNION
        SELECT DISTINCT bowler_id, bowler_name, bowling_team_id
        FROM ball_by_ball
        WHERE bowler_name = '{p_name}'
    """).df()
    print(f"Ball by ball for {p_name}:")
    print(bbb_p)
