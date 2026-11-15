"""Check all tables for string null representations like 'None', 'NaN', 'null'."""
import sys
from pathlib import Path
import duckdb
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
from src.config import DATASET_FILES

con = duckdb.connect()

tables = ["competitions", "teams", "matches", "playing_eleven", "competition_team_player_mapping", "ball_by_ball"]

for t in tables:
    path = str(DATASET_FILES[t]).replace('\\', '/')
    con.execute(f"CREATE TABLE {t} AS SELECT * FROM read_csv_auto('{path}')")
    cols = con.execute(f"PRAGMA table_info({t})").fetchall()
    print(f"\n=== Table: {t} ===")
    for col_info in cols:
        col_name = col_info[1]
        col_type = col_info[2]
        if 'VARCHAR' in col_type:
            res = con.execute(f"""
                SELECT 
                    count(CASE WHEN {col_name} = 'None' THEN 1 END) as cnt_None,
                    count(CASE WHEN {col_name} = 'null' THEN 1 END) as cnt_null,
                    count(CASE WHEN {col_name} = 'NaN' THEN 1 END) as cnt_nan,
                    count(CASE WHEN {col_name} = '' THEN 1 END) as cnt_empty,
                    count(CASE WHEN {col_name} IS NULL THEN 1 END) as cnt_sql_null
                FROM {t}
            """).fetchone()
            if any(x > 0 for x in res):
                print(f"  Col '{col_name:25s}': 'None'={res[0]}, 'null'={res[1]}, 'NaN'={res[2]}, ''={res[3]}, SQL_NULL={res[4]}")
