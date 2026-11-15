"""Data loading module for SupeRR Pressure Intelligence."""
import sys
from pathlib import Path
from typing import Dict, Optional, Tuple

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import duckdb
import pandas as pd
from src.config import DATASET_FILES, RAW_DATA_DIR, WORKING_DATA_DIR


def get_duckdb_connection(memory_db: bool = True) -> duckdb.DuckDBPyConnection:
    """Create a high-performance DuckDB connection."""
    con = duckdb.connect(":memory:" if memory_db else str(WORKING_DATA_DIR / "cricket_intel.duckdb"))
    return con


def load_raw_tables(con: duckdb.DuckDBPyConnection) -> Dict[str, int]:
    """Load all raw CSV datasets into DuckDB tables with standardized typing."""
    row_counts = {}
    for table_name, file_path in DATASET_FILES.items():
        if table_name == "problem_statement":
            continue
        p = str(file_path).replace("\\", "/")
        con.execute(f"CREATE OR REPLACE TABLE {table_name} AS SELECT * FROM read_csv_auto('{p}')")
        cnt = con.execute(f"SELECT count(*) FROM {table_name}").fetchone()[0]
        row_counts[table_name] = cnt
    return row_counts


def get_standardized_ball_by_ball(con: duckdb.DuckDBPyConnection) -> None:
    """Create a standardized delivery table that properly parses 'None' strings and flags."""
    con.execute("""
        CREATE OR REPLACE TABLE std_ball_by_ball AS
        SELECT
            match_id,
            innings,
            overid,
            over_ball_num,
            innings_ball_num,
            batting_team_id,
            bowling_team_id,
            striker_id,
            striker_name,
            non_striker_id,
            non_striker_name,
            bowler_id,
            bowler_name,
            batting_type,
            bowling_type,
            batting_order,
            runs AS batter_runs,
            is_four,
            is_six,
            is_wicket,
            dismissal_type_id,
            dismissal_type,
            dismissed_player_id,
            CASE WHEN extras_type = 'None' OR extras_type IS NULL THEN NULL ELSE extras_type END AS extras_type,
            COALESCE(extras1_runs, 0) AS extras1_runs,
            COALESCE(extras_2_runs, 0) AS extras_2_runs,
            -- Total runs on delivery
            (runs + COALESCE(extras1_runs, 0) + COALESCE(extras_2_runs, 0)) AS total_delivery_runs,
            -- Legal delivery flag (wide, no-ball/overstep, other no-ball, penalty are NOT legal balls)
            CASE 
                WHEN extras_type IN ('wide', 'Overstep', 'other', 'Penalty') THEN FALSE 
                ELSE TRUE 
            END AS is_legal_ball,
            -- Bowler runs conceded (striker runs + wide + no-ball extras)
            CASE 
                WHEN extras_type IN ('wide', 'Overstep', 'other') THEN runs + COALESCE(extras1_runs, 0)
                WHEN extras_type IN ('legbyes', 'byes', 'Penalty') THEN 0
                ELSE runs
            END AS bowler_runs_conceded,
            -- Bowler credited wicket (Bowled, Caught, LBW, Stump, Hit Wicket)
            CASE 
                WHEN dismissal_type IN ('Bowled', 'Caught', 'LBW', 'Stump', 'Hit Wicket') THEN TRUE 
                ELSE FALSE 
            END AS is_bowler_wicket,
            -- Batter balls faced flag (wides do NOT count as balls faced)
            CASE 
                WHEN extras_type = 'wide' THEN FALSE 
                ELSE TRUE 
            END AS is_batter_ball_faced,
            -- Phase classification (Powerplay 1-6, Middle 7-15, Death 16-20, Super Over > 20 or innings > 2)
            CASE 
                WHEN innings > 2 THEN 'Super Over'
                WHEN overid BETWEEN 1 AND 6 THEN 'Powerplay'
                WHEN overid BETWEEN 7 AND 15 THEN 'Middle'
                WHEN overid BETWEEN 16 AND 20 THEN 'Death'
                ELSE 'Other'
            END AS innings_phase,
            pace_or_spin,
            bowl_speed,
            CASE WHEN stroke = 'None' THEN NULL ELSE stroke END AS stroke,
            CASE WHEN delivery_style = 'None' THEN NULL ELSE delivery_style END AS delivery_style,
            over_or_around,
            on_or_off,
            delivery_ist_time
        FROM ball_by_ball
    """)


if __name__ == "__main__":
    con = get_duckdb_connection()
    counts = load_raw_tables(con)
    for tbl, count in counts.items():
        print(f"Loaded {tbl}: {count:,} rows")
    get_standardized_ball_by_ball(con)
    std_cnt = con.execute("SELECT count(*) FROM std_ball_by_ball").fetchone()[0]
    print(f"Standardized ball_by_ball table created: {std_cnt:,} rows")
