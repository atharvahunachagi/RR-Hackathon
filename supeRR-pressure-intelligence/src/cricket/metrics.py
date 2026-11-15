"""Cricket Performance Metrics & Partnership Reconstruction Module."""
import sys
from pathlib import Path
from typing import Dict, Tuple
import duckdb
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data.loader import get_duckdb_connection, load_raw_tables, get_standardized_ball_by_ball


class CricketMetricsEngine:
    def __init__(self, con: duckdb.DuckDBPyConnection = None):
        self.con = con or get_duckdb_connection()
        load_raw_tables(self.con)
        get_standardized_ball_by_ball(self.con)

    def calculate_batting_metrics(self, min_balls: int = 60) -> pd.DataFrame:
        """Calculate player batting metrics overall, by phase, and by chasing status."""
        df = self.con.execute(f"""
            WITH dismissals AS (
                SELECT dismissed_player_id AS player_id, count(*) AS dismissals
                FROM std_ball_by_ball
                WHERE is_wicket = TRUE AND dismissed_player_id IS NOT NULL
                GROUP BY dismissed_player_id
            ),
            overall AS (
                SELECT 
                    striker_id AS player_id,
                    striker_name AS player_name,
                    sum(batter_runs) AS runs,
                    sum(CASE WHEN is_batter_ball_faced THEN 1 ELSE 0 END) AS balls_faced,
                    sum(CASE WHEN is_four THEN 1 ELSE 0 END) AS fours,
                    sum(CASE WHEN is_six THEN 1 ELSE 0 END) AS sixes,
                    sum(CASE WHEN batter_runs = 0 AND is_batter_ball_faced THEN 1 ELSE 0 END) AS dots,
                    round(sum(batter_runs) * 100.0 / nullif(sum(CASE WHEN is_batter_ball_faced THEN 1 ELSE 0 END), 0), 2) AS strike_rate,
                    round(sum(CASE WHEN batter_runs = 0 AND is_batter_ball_faced THEN 1.0 ELSE 0.0 END) * 100.0 / 
                          nullif(sum(CASE WHEN is_batter_ball_faced THEN 1.0 ELSE 0.0 END), 0), 1) AS dot_pct,
                    round((sum(CASE WHEN is_four THEN 1.0 ELSE 0.0 END) * 4 + sum(CASE WHEN is_six THEN 1.0 ELSE 0.0 END) * 6) * 100.0 / 
                          nullif(sum(batter_runs), 0), 1) AS boundary_runs_pct
                FROM std_ball_by_ball
                GROUP BY striker_id, striker_name
            )
            SELECT 
                o.*,
                coalesce(d.dismissals, 0) AS dismissals,
                CASE 
                    WHEN coalesce(d.dismissals, 0) = 0 THEN round(o.runs, 2)
                    ELSE round(o.runs * 1.0 / d.dismissals, 2)
                END AS batting_average
            FROM overall o
            LEFT JOIN dismissals d ON o.player_id = d.player_id
            WHERE o.balls_faced >= {min_balls}
            ORDER BY o.runs DESC
        """).df()
        return df

    def calculate_bowling_metrics(self, min_balls: int = 60) -> pd.DataFrame:
        """Calculate bowler metrics overall, by phase, and bowling types."""
        df = self.con.execute(f"""
            SELECT 
                bowler_id AS player_id,
                bowler_name AS player_name,
                sum(CASE WHEN is_legal_ball THEN 1 ELSE 0 END) AS legal_balls,
                round(sum(CASE WHEN is_legal_ball THEN 1.0 ELSE 0.0 END) / 6.0, 1) AS overs,
                sum(bowler_runs_conceded) AS runs_conceded,
                sum(CASE WHEN is_bowler_wicket THEN 1 ELSE 0 END) AS wickets,
                sum(CASE WHEN is_four THEN 1 ELSE 0 END) AS fours_conceded,
                sum(CASE WHEN is_six THEN 1 ELSE 0 END) AS sixes_conceded,
                sum(CASE WHEN batter_runs = 0 AND (extras_type IS NULL OR extras_type = 'None') THEN 1 ELSE 0 END) AS dot_balls,
                round(sum(bowler_runs_conceded) * 6.0 / nullif(sum(CASE WHEN is_legal_ball THEN 1.0 ELSE 0.0 END), 0), 2) AS economy_rate,
                CASE 
                    WHEN sum(CASE WHEN is_bowler_wicket THEN 1 ELSE 0 END) = 0 THEN NULL
                    ELSE round(sum(bowler_runs_conceded) * 1.0 / sum(CASE WHEN is_bowler_wicket THEN 1 ELSE 0 END), 2)
                END AS bowling_average,
                CASE 
                    WHEN sum(CASE WHEN is_bowler_wicket THEN 1 ELSE 0 END) = 0 THEN NULL
                    ELSE round(sum(CASE WHEN is_legal_ball THEN 1.0 ELSE 0.0 END) / sum(CASE WHEN is_bowler_wicket THEN 1 ELSE 0 END), 2)
                END AS bowling_strike_rate,
                round(sum(CASE WHEN batter_runs = 0 AND (extras_type IS NULL OR extras_type = 'None') THEN 1.0 ELSE 0.0 END) * 100.0 / 
                      nullif(sum(CASE WHEN is_legal_ball THEN 1.0 ELSE 0.0 END), 0), 1) AS dot_pct,
                round((sum(CASE WHEN is_four THEN 1.0 ELSE 0.0 END) + sum(CASE WHEN is_six THEN 1.0 ELSE 0.0 END)) * 100.0 / 
                      nullif(sum(CASE WHEN is_legal_ball THEN 1.0 ELSE 0.0 END), 0), 1) AS boundary_concession_pct
            FROM std_ball_by_ball
            GROUP BY bowler_id, bowler_name
            HAVING sum(CASE WHEN is_legal_ball THEN 1 ELSE 0 END) >= {min_balls}
            ORDER BY wickets DESC, economy_rate ASC
        """).df()
        return df

    def calculate_phase_split_metrics(self) -> Dict[str, pd.DataFrame]:
        """Calculate batting and bowling performance partitioned by Powerplay, Middle, Death."""
        batting_phase = self.con.execute("""
            SELECT 
                innings_phase,
                count(*) AS deliveries,
                sum(batter_runs) AS runs,
                sum(CASE WHEN is_batter_ball_faced THEN 1 ELSE 0 END) AS balls_faced,
                sum(CASE WHEN is_four THEN 1 ELSE 0 END) AS fours,
                sum(CASE WHEN is_six THEN 1 ELSE 0 END) AS sixes,
                sum(CASE WHEN is_wicket THEN 1 ELSE 0 END) AS wickets_lost,
                round(sum(batter_runs) * 100.0 / nullif(sum(CASE WHEN is_batter_ball_faced THEN 1 ELSE 0 END), 0), 2) AS strike_rate,
                round(sum(CASE WHEN batter_runs = 0 AND is_batter_ball_faced THEN 1.0 ELSE 0.0 END) * 100.0 / 
                      nullif(sum(CASE WHEN is_batter_ball_faced THEN 1.0 ELSE 0.0 END), 0), 1) AS dot_pct
            FROM std_ball_by_ball
            WHERE innings_phase IN ('Powerplay', 'Middle', 'Death')
            GROUP BY innings_phase
            ORDER BY CASE innings_phase WHEN 'Powerplay' THEN 1 WHEN 'Middle' THEN 2 ELSE 3 END
        """).df()

        bowling_phase = self.con.execute("""
            SELECT 
                innings_phase,
                sum(CASE WHEN is_legal_ball THEN 1 ELSE 0 END) AS legal_balls,
                sum(bowler_runs_conceded) AS runs_conceded,
                sum(CASE WHEN is_bowler_wicket THEN 1 ELSE 0 END) AS wickets,
                sum(CASE WHEN is_four THEN 1 ELSE 0 END) AS fours,
                sum(CASE WHEN is_six THEN 1 ELSE 0 END) AS sixes,
                round(sum(bowler_runs_conceded) * 6.0 / nullif(sum(CASE WHEN is_legal_ball THEN 1.0 ELSE 0.0 END), 0), 2) AS economy_rate,
                round(sum(CASE WHEN is_legal_ball THEN 1.0 ELSE 0.0 END) / nullif(sum(CASE WHEN is_bowler_wicket THEN 1.0 ELSE 0.0 END), 0), 2) AS strike_rate
            FROM std_ball_by_ball
            WHERE innings_phase IN ('Powerplay', 'Middle', 'Death')
            GROUP BY innings_phase
            ORDER BY CASE innings_phase WHEN 'Powerplay' THEN 1 WHEN 'Middle' THEN 2 ELSE 3 END
        """).df()

        return {"batting_phase": batting_phase, "bowling_phase": bowling_phase}

    def reconstruct_partnerships(self) -> pd.DataFrame:
        """Reconstruct wicket-by-wicket partnerships for every match and innings."""
        df = self.con.execute("""
            WITH numbered_deliveries AS (
                SELECT 
                    match_id,
                    innings,
                    overid,
                    over_ball_num,
                    innings_ball_num,
                    batting_team_id,
                    striker_id,
                    striker_name,
                    non_striker_id,
                    non_striker_name,
                    batter_runs,
                    total_delivery_runs,
                    is_wicket,
                    is_batter_ball_faced,
                    -- Cumulative wickets before this ball gives wicket number / partnership index
                    sum(CASE WHEN is_wicket THEN 1 ELSE 0 END) OVER (
                        PARTITION BY match_id, innings 
                        ORDER BY overid, over_ball_num 
                        ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
                    ) AS partnership_num
                FROM std_ball_by_ball
            )
            SELECT 
                match_id,
                innings,
                coalesce(partnership_num, 0) + 1 AS wicket_partnership,
                min(striker_name) AS batter_a,
                max(non_striker_name) AS batter_b,
                sum(total_delivery_runs) AS partnership_runs,
                sum(CASE WHEN is_batter_ball_faced THEN 1 ELSE 0 END) AS partnership_balls,
                sum(CASE WHEN is_wicket THEN 1 ELSE 0 END) AS ended_with_wicket
            FROM numbered_deliveries
            GROUP BY match_id, innings, coalesce(partnership_num, 0) + 1
            ORDER BY match_id, innings, wicket_partnership
        """).df()
        return df


if __name__ == "__main__":
    engine = CricketMetricsEngine()
    bat = engine.calculate_batting_metrics(min_balls=100)
    print(f"Top 5 Batters:\n{bat[['player_name', 'runs', 'balls_faced', 'strike_rate', 'batting_average']].head(5)}")
    
    bowl = engine.calculate_bowling_metrics(min_balls=100)
    print(f"\nTop 5 Bowlers:\n{bowl[['player_name', 'overs', 'wickets', 'economy_rate', 'bowling_average']].head(5)}")

    phases = engine.calculate_phase_split_metrics()
    print("\nPhase Batting:\n", phases['batting_phase'])
    print("\nPhase Bowling:\n", phases['bowling_phase'])

    parts = engine.reconstruct_partnerships()
    print(f"\nTotal reconstructed partnerships: {len(parts):,}")
    print("Highest partnerships:\n", parts.sort_values(by="partnership_runs", ascending=False).head(5))
