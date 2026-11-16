"""Match State Reconstruction Engine for SupeRR Pressure Intelligence."""
import sys
from pathlib import Path
from typing import Optional
import duckdb
import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PROCESSED_DATA_DIR, DATASET_FILES
from src.data.loader import get_duckdb_connection, load_raw_tables, get_standardized_ball_by_ball


class MatchStateEngine:
    def __init__(self, con: Optional[duckdb.DuckDBPyConnection] = None):
        self.con = con or get_duckdb_connection()
        load_raw_tables(self.con)
        get_standardized_ball_by_ball(self.con)

    def build_match_states(self) -> pd.DataFrame:
        """Construct the complete pre-delivery and post-delivery match state dataset."""
        print("Reconstructing match states across all matches...")
        
        # 1. First innings totals per match
        self.con.execute("""
            CREATE OR REPLACE TEMP TABLE match_inn1_totals AS
            SELECT match_id, sum(total_delivery_runs) AS inn1_score
            FROM std_ball_by_ball
            WHERE innings = 1
            GROUP BY match_id
        """)

        # 2. Complete State Reconstruction via Window Functions
        query = """
            WITH raw_states AS (
                SELECT 
                    b.match_id,
                    b.innings,
                    b.overid,
                    b.over_ball_num,
                    b.innings_ball_num,
                    ROW_NUMBER() OVER (
                        PARTITION BY b.match_id, b.innings 
                        ORDER BY b.overid, b.over_ball_num
                    ) AS delivery_sequence,
                    b.batting_team_id,
                    bt.team_name AS batting_team_name,
                    b.bowling_team_id,
                    bwt.team_name AS bowling_team_name,
                    b.striker_id,
                    b.striker_name,
                    b.non_striker_id,
                    b.non_striker_name,
                    b.bowler_id,
                    b.bowler_name,
                    b.batting_type,
                    b.bowling_type,
                    b.pace_or_spin,
                    b.bowl_speed,
                    -- Pre-delivery cumulative metrics
                    COALESCE(SUM(b.total_delivery_runs) OVER w, 0) AS current_score,
                    COALESCE(SUM(CASE WHEN b.is_wicket THEN 1 ELSE 0 END) OVER w, 0) AS wickets_lost,
                    COALESCE(SUM(CASE WHEN b.is_legal_ball THEN 1 ELSE 0 END) OVER w, 0) AS legal_balls_bowled,
                    -- Delivery actuals
                    b.batter_runs,
                    b.extras_type,
                    b.extras1_runs,
                    b.extras_2_runs,
                    b.total_delivery_runs,
                    b.is_legal_ball,
                    b.is_wicket,
                    b.dismissal_type,
                    b.dismissed_player_id,
                    b.is_bowler_wicket,
                    b.bowler_runs_conceded,
                    -- Match context
                    m.comp_id,
                    c.comp_name,
                    c.match_format,
                    c.season,
                    m.match_date,
                    m.stage,
                    COALESCE(m.knock_out, FALSE) AS is_knockout,
                    m.venue_id,
                    m.venue_country,
                    m.win_team_id,
                    m.result AS match_result,
                    m.revised_target,
                    m.first_inn_revised_overs,
                    m.second_inn_revised_overs,
                    i1.inn1_score
                FROM std_ball_by_ball b
                JOIN matches m ON b.match_id = m.match_id
                JOIN competitions c ON m.comp_id = c.comp_id
                LEFT JOIN teams bt ON b.batting_team_id = bt.team_id AND bt.comp_id = m.comp_id
                LEFT JOIN teams bwt ON b.bowling_team_id = bwt.team_id AND bwt.comp_id = m.comp_id
                LEFT JOIN match_inn1_totals i1 ON b.match_id = i1.match_id
                WINDOW w AS (
                    PARTITION BY b.match_id, b.innings 
                    ORDER BY b.overid, b.over_ball_num 
                    ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
                )
            )
            SELECT 
                match_id,
                innings,
                delivery_sequence,
                overid,
                over_ball_num,
                innings_ball_num,
                batting_team_id,
                COALESCE(batting_team_name, 'Unknown') AS batting_team_name,
                bowling_team_id,
                COALESCE(bowling_team_name, 'Unknown') AS bowling_team_name,
                striker_id,
                striker_name,
                non_striker_id,
                non_striker_name,
                bowler_id,
                bowler_name,
                batting_type,
                bowling_type,
                pace_or_spin,
                bowl_speed,
                -- Innings phase
                CASE 
                    WHEN innings > 2 THEN 'Super Over'
                    WHEN overid BETWEEN 1 AND 6 THEN 'Powerplay'
                    WHEN overid BETWEEN 7 AND 15 THEN 'Middle'
                    ELSE 'Death'
                END AS innings_phase,
                -- Pre-delivery match state
                current_score,
                wickets_lost,
                GREATEST(0, 10 - wickets_lost) AS wickets_remaining,
                legal_balls_bowled,
                -- Total allocated balls for this innings (handling shortened matches and super overs)
                CASE 
                    WHEN innings > 2 THEN 6
                    WHEN innings = 1 AND first_inn_revised_overs IS NOT NULL THEN CAST(first_inn_revised_overs AS INTEGER)
                    WHEN innings = 2 AND second_inn_revised_overs IS NOT NULL THEN CAST(second_inn_revised_overs AS INTEGER)
                    ELSE 120
                END AS total_allocated_balls,
                -- Legal balls remaining
                GREATEST(0, (
                    CASE 
                        WHEN innings > 2 THEN 6
                        WHEN innings = 1 AND first_inn_revised_overs IS NOT NULL THEN CAST(first_inn_revised_overs AS INTEGER)
                        WHEN innings = 2 AND second_inn_revised_overs IS NOT NULL THEN CAST(second_inn_revised_overs AS INTEGER)
                        ELSE 120
                    END
                ) - legal_balls_bowled) AS legal_balls_remaining,
                -- Current run rate
                CASE 
                    WHEN legal_balls_bowled > 0 THEN ROUND((current_score * 6.0) / legal_balls_bowled, 2)
                    ELSE 0.0
                END AS current_run_rate,
                -- Target (2nd innings)
                CASE 
                    WHEN innings = 2 THEN COALESCE(revised_target, inn1_score + 1)
                    ELSE NULL
                END AS target,
                -- Runs required (2nd innings)
                CASE 
                    WHEN innings = 2 THEN GREATEST(0, COALESCE(revised_target, inn1_score + 1) - current_score)
                    ELSE NULL
                END AS runs_required,
                -- Required run rate (2nd innings)
                CASE 
                    WHEN innings = 2 THEN 
                        CASE 
                            WHEN (CASE WHEN second_inn_revised_overs IS NOT NULL THEN CAST(second_inn_revised_overs AS INTEGER) ELSE 120 END - legal_balls_bowled) <= 0 THEN 
                                CASE WHEN (COALESCE(revised_target, inn1_score + 1) - current_score) > 0 THEN 36.0 ELSE 0.0 END
                            ELSE ROUND((GREATEST(0, COALESCE(revised_target, inn1_score + 1) - current_score) * 6.0) / 
                                 NULLIF(CASE WHEN second_inn_revised_overs IS NOT NULL THEN CAST(second_inn_revised_overs AS INTEGER) ELSE 120 END - legal_balls_bowled, 0), 2)
                        END
                    ELSE NULL
                END AS required_run_rate,
                -- 1st Innings Projected Final Score (Bayesian Shrinkage blend with 8.5 league prior)
                CASE 
                    WHEN innings = 1 THEN 
                        ROUND(current_score + (
                            (GREATEST(0, (CASE WHEN first_inn_revised_overs IS NOT NULL THEN CAST(first_inn_revised_overs AS INTEGER) ELSE 120 END) - legal_balls_bowled) / 6.0) * 
                            (
                                (legal_balls_bowled / (legal_balls_bowled + 30.0)) * 
                                (CASE WHEN legal_balls_bowled > 0 THEN (current_score * 6.0) / legal_balls_bowled ELSE 8.5 END) +
                                (30.0 / (legal_balls_bowled + 30.0)) * 8.5
                            )
                        ), 1)
                    ELSE NULL
                END AS projected_final_score,
                -- Tournament Context
                comp_id,
                comp_name,
                match_format,
                season,
                match_date,
                stage,
                is_knockout,
                venue_id,
                venue_country,
                CASE WHEN revised_target IS NOT NULL OR first_inn_revised_overs IS NOT NULL OR second_inn_revised_overs IS NOT NULL THEN TRUE ELSE FALSE END AS is_dls_applied,
                -- Delivery Event
                batter_runs,
                extras_type,
                extras1_runs,
                extras_2_runs,
                total_delivery_runs,
                is_legal_ball,
                is_wicket,
                dismissal_type,
                dismissed_player_id,
                is_bowler_wicket,
                bowler_runs_conceded,
                -- Post-delivery states
                (current_score + total_delivery_runs) AS post_score,
                (wickets_lost + CASE WHEN is_wicket THEN 1 ELSE 0 END) AS post_wickets_lost,
                GREATEST(0, 10 - (wickets_lost + CASE WHEN is_wicket THEN 1 ELSE 0 END)) AS post_wickets_remaining,
                (legal_balls_bowled + CASE WHEN is_legal_ball THEN 1 ELSE 0 END) AS post_legal_balls_bowled,
                GREATEST(0, (
                    CASE 
                        WHEN innings > 2 THEN 6
                        WHEN innings = 1 AND first_inn_revised_overs IS NOT NULL THEN CAST(first_inn_revised_overs AS INTEGER)
                        WHEN innings = 2 AND second_inn_revised_overs IS NOT NULL THEN CAST(second_inn_revised_overs AS INTEGER)
                        ELSE 120
                    END
                ) - (legal_balls_bowled + CASE WHEN is_legal_ball THEN 1 ELSE 0 END)) AS post_legal_balls_remaining,
                -- Outcome Label
                win_team_id,
                match_result,
                CASE 
                    WHEN win_team_id IS NULL THEN NULL 
                    WHEN batting_team_id = win_team_id THEN 1 
                    ELSE 0 
                END AS batting_team_won
            FROM raw_states
            ORDER BY match_id, innings, overid, over_ball_num
        """
        df = self.con.execute(query).df()
        print(f"Constructed match states for {len(df):,} deliveries.")
        return df

    def save_match_states(self, df: Optional[pd.DataFrame] = None) -> Path:
        """Save match states to Parquet."""
        if df is None:
            df = self.build_match_states()
        out_path = PROCESSED_DATA_DIR / "match_states.parquet"
        df.to_parquet(out_path, index=False)
        print(f"Saved match states to: {out_path} ({out_path.stat().st_size / (1024*1024):.2f} MB)")
        return out_path


if __name__ == "__main__":
    engine = MatchStateEngine()
    states_df = engine.build_match_states()
    engine.save_match_states(states_df)
