"""Cricket Accounting & Reconstruction Engine."""
import sys
from pathlib import Path
from typing import Dict, Tuple
import duckdb
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data.loader import get_duckdb_connection, load_raw_tables, get_standardized_ball_by_ball


class CricketAccountingEngine:
    def __init__(self, con: duckdb.DuckDBPyConnection = None):
        self.con = con or get_duckdb_connection()
        load_raw_tables(self.con)
        get_standardized_ball_by_ball(self.con)

    def reconstruct_all_innings(self) -> pd.DataFrame:
        """Reconstruct total innings metrics from delivery-level data."""
        df = self.con.execute("""
            SELECT 
                match_id,
                innings,
                batting_team_id,
                bowling_team_id,
                count(*) AS total_deliveries,
                sum(CASE WHEN is_legal_ball THEN 1 ELSE 0 END) AS legal_balls,
                floor(sum(CASE WHEN is_legal_ball THEN 1 ELSE 0 END) / 6) + 
                    (sum(CASE WHEN is_legal_ball THEN 1 ELSE 0 END) % 6) / 10.0 AS overs_formatted,
                sum(batter_runs) AS batter_runs,
                sum(extras1_runs + extras_2_runs) AS total_extras,
                sum(CASE WHEN extras_type = 'wide' THEN extras1_runs ELSE 0 END) AS wide_extras,
                sum(CASE WHEN extras_type IN ('Overstep', 'other') THEN extras1_runs + extras_2_runs ELSE 0 END) AS noball_extras,
                sum(CASE WHEN extras_type = 'legbyes' THEN extras1_runs ELSE 0 END) AS legbye_extras,
                sum(CASE WHEN extras_type = 'byes' THEN extras1_runs ELSE 0 END) AS bye_extras,
                sum(CASE WHEN extras_type = 'Penalty' THEN extras1_runs ELSE 0 END) AS penalty_extras,
                sum(total_delivery_runs) AS total_innings_runs,
                sum(CASE WHEN is_wicket THEN 1 ELSE 0 END) AS total_wickets_lost,
                sum(CASE WHEN is_bowler_wicket THEN 1 ELSE 0 END) AS bowler_wickets_taken,
                sum(CASE WHEN is_four THEN 1 ELSE 0 END) AS total_fours,
                sum(CASE WHEN is_six THEN 1 ELSE 0 END) AS total_sixes,
                sum(CASE WHEN batter_runs = 0 AND is_batter_ball_faced THEN 1 ELSE 0 END) AS dot_balls
            FROM std_ball_by_ball
            GROUP BY match_id, innings, batting_team_id, bowling_team_id
            ORDER BY match_id, innings
        """).df()
        return df

    def validate_innings_against_matches(self) -> pd.DataFrame:
        """Validate reconstructed innings scores against match outcomes in matches.csv."""
        df = self.con.execute("""
            WITH inn_summary AS (
                SELECT 
                    match_id,
                    innings,
                    sum(total_delivery_runs) AS inn_runs,
                    sum(CASE WHEN is_wicket THEN 1 ELSE 0 END) AS inn_wkts,
                    sum(CASE WHEN is_legal_ball THEN 1 ELSE 0 END) AS legal_balls
                FROM std_ball_by_ball
                GROUP BY match_id, innings
            )
            SELECT 
                m.match_id,
                m.comp_id,
                m.home_team,
                m.away_team,
                m.win_team_id,
                m.result,
                i1.inn_runs AS inn1_runs,
                i1.inn_wkts AS inn1_wkts,
                i1.legal_balls AS inn1_balls,
                i2.inn_runs AS inn2_runs,
                i2.inn_wkts AS inn2_wkts,
                i2.legal_balls AS inn2_balls,
                m.revised_target,
                m.first_inn_revised_overs,
                m.second_inn_revised_overs
            FROM matches m
            LEFT JOIN inn_summary i1 ON m.match_id = i1.match_id AND i1.innings = 1
            LEFT JOIN inn_summary i2 ON m.match_id = i2.match_id AND i2.innings = 2
            WHERE m.result NOT LIKE '%Abandoned%' AND m.result NOT LIKE '%No Result%'
        """).df()
        return df


if __name__ == "__main__":
    engine = CricketAccountingEngine()
    inns = engine.reconstruct_all_innings()
    print(f"Reconstructed {len(inns):,} innings across all matches.")
    print("Sample reconstructed innings:")
    print(inns.head(5).to_string())

    val = engine.validate_innings_against_matches()
    print(f"\nValidated {len(val):,} completed matches against match results.")
    print(val[['match_id', 'home_team', 'away_team', 'inn1_runs', 'inn2_runs', 'result']].head(5).to_string())
