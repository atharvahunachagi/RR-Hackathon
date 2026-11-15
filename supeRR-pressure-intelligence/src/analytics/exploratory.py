"""Exploratory Cricket Analytics Module for SupeRR Pressure Intelligence."""
import sys
from pathlib import Path
from typing import Dict, Any
import duckdb
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data.loader import get_duckdb_connection, load_raw_tables, get_standardized_ball_by_ball


class ExploratoryAnalyticsEngine:
    def __init__(self, con: duckdb.DuckDBPyConnection = None):
        self.con = con or get_duckdb_connection()
        load_raw_tables(self.con)
        get_standardized_ball_by_ball(self.con)

    def get_batting_chasing_vs_first_inn(self, min_balls: int = 100) -> pd.DataFrame:
        """Compare batter performance in 1st innings (setting target) vs 2nd innings (chasing)."""
        df = self.con.execute(f"""
            SELECT 
                striker_id AS player_id,
                striker_name AS player_name,
                -- 1st Innings
                sum(CASE WHEN innings = 1 THEN batter_runs ELSE 0 END) AS inn1_runs,
                sum(CASE WHEN innings = 1 AND is_batter_ball_faced THEN 1 ELSE 0 END) AS inn1_balls,
                round(sum(CASE WHEN innings = 1 THEN batter_runs ELSE 0.0 END) * 100.0 / 
                      nullif(sum(CASE WHEN innings = 1 AND is_batter_ball_faced THEN 1.0 ELSE 0.0 END), 0), 2) AS inn1_sr,
                -- 2nd Innings (Chasing)
                sum(CASE WHEN innings = 2 THEN batter_runs ELSE 0 END) AS chase_runs,
                sum(CASE WHEN innings = 2 AND is_batter_ball_faced THEN 1 ELSE 0 END) AS chase_balls,
                round(sum(CASE WHEN innings = 2 THEN batter_runs ELSE 0.0 END) * 100.0 / 
                      nullif(sum(CASE WHEN innings = 2 AND is_batter_ball_faced THEN 1.0 ELSE 0.0 END), 0), 2) AS chase_sr,
                -- Total
                sum(batter_runs) AS total_runs
            FROM std_ball_by_ball
            WHERE innings IN (1, 2)
            GROUP BY striker_id, striker_name
            HAVING sum(CASE WHEN is_batter_ball_faced THEN 1 ELSE 0 END) >= {min_balls}
            ORDER BY total_runs DESC
        """).df()
        return df

    def get_match_context_distributions(self) -> Dict[str, Any]:
        """Calculate match context parameters (targets, knockouts, venues)."""
        # Targets distribution in 2nd innings
        targets = self.con.execute("""
            WITH inn1_scores AS (
                SELECT match_id, sum(total_delivery_runs) AS inn1_total
                FROM std_ball_by_ball
                WHERE innings = 1
                GROUP BY match_id
            )
            SELECT 
                round(avg(inn1_total), 1) AS avg_target,
                round(median(inn1_total), 1) AS median_target,
                min(inn1_total) AS min_target,
                max(inn1_total) AS max_target,
                round(stddev(inn1_total), 1) AS stddev_target
            FROM inn1_scores
        """).df().to_dict(orient="records")[0]

        # Knockout vs League matches
        ko_summary = self.con.execute("""
            SELECT 
                coalesce(knock_out, FALSE) AS is_knockout,
                count(*) AS match_count
            FROM matches
            GROUP BY coalesce(knock_out, FALSE)
        """).df()

        # Venue distribution
        venues = self.con.execute("""
            SELECT 
                venue_country,
                count(DISTINCT match_id) AS matches_count
            FROM matches
            GROUP BY venue_country
            ORDER BY matches_count DESC
            LIMIT 10
        """).df()

        return {"target_stats": targets, "knockouts": ko_summary, "venues": venues}

    def get_dynamic_context_delivery_sample(self, match_id: int) -> pd.DataFrame:
        """Calculate dynamic in-game context (target, runs remaining, balls remaining, wickets remaining, RRR)."""
        df = self.con.execute(f"""
            WITH inn1_score AS (
                SELECT sum(total_delivery_runs) AS inn1_total
                FROM std_ball_by_ball
                WHERE match_id = {match_id} AND innings = 1
            ),
            rev_target AS (
                SELECT revised_target FROM matches WHERE match_id = {match_id}
            ),
            chase_balls AS (
                SELECT 
                    b.match_id,
                    b.innings,
                    b.overid,
                    b.over_ball_num,
                    b.innings_ball_num,
                    b.striker_name,
                    b.bowler_name,
                    b.batter_runs,
                    b.total_delivery_runs,
                    b.is_wicket,
                    b.is_legal_ball,
                    -- Cumulative runs scored in chase up to and including this ball
                    sum(b.total_delivery_runs) OVER (ORDER BY b.overid, b.over_ball_num) AS current_chase_score,
                    -- Cumulative wickets lost in chase
                    sum(CASE WHEN b.is_wicket THEN 1 ELSE 0 END) OVER (ORDER BY b.overid, b.over_ball_num) AS current_wickets_lost,
                    -- Legal balls bowled so far
                    sum(CASE WHEN b.is_legal_ball THEN 1 ELSE 0 END) OVER (ORDER BY b.overid, b.over_ball_num) AS legal_balls_bowled,
                    -- Target: revised_target if present else inn1_total + 1
                    coalesce(rt.revised_target, i1.inn1_total + 1) AS target
                FROM std_ball_by_ball b
                CROSS JOIN inn1_score i1
                CROSS JOIN rev_target rt
                WHERE b.match_id = {match_id} AND b.innings = 2
            )
            SELECT 
                overid,
                over_ball_num,
                striker_name,
                bowler_name,
                current_chase_score,
                10 - current_wickets_lost AS wickets_remaining,
                120 - legal_balls_bowled AS balls_remaining,
                target,
                greatest(0, target - current_chase_score) AS runs_remaining,
                round(greatest(0, target - current_chase_score) * 6.0 / nullif(120 - legal_balls_bowled, 0), 2) AS required_run_rate
            FROM chase_balls
            ORDER BY overid, over_ball_num
        """).df()
        return df


if __name__ == "__main__":
    eng = ExploratoryAnalyticsEngine()
    print("Match context distributions:\n", eng.get_match_context_distributions())
    chase_df = eng.get_batting_chasing_vs_first_inn(min_balls=150)
    print("\nTop 5 Chasing Batters:\n", chase_df.sort_values(by="chase_runs", ascending=False).head(5))
    
    # Test dynamic context on a close match (e.g. 13512)
    sample_context = eng.get_dynamic_context_delivery_sample(match_id=13512)
    print("\nDynamic context delivery sample for Match 13512 (last 5 balls):")
    print(sample_context.tail(5).to_string())
