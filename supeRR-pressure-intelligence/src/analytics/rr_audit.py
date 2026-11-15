"""Rajasthan Royals Specific Audit & Analytics Module."""
import sys
from pathlib import Path
from typing import Dict, Any
import duckdb
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data.loader import get_duckdb_connection, load_raw_tables, get_standardized_ball_by_ball


class RajasthanRoyalsAuditor:
    def __init__(self, con: duckdb.DuckDBPyConnection = None):
        self.con = con or get_duckdb_connection()
        load_raw_tables(self.con)
        get_standardized_ball_by_ball(self.con)
        self.rr_team_id = 3

    def get_season_summary(self) -> pd.DataFrame:
        """Get RR matches, wins, losses, win% by season."""
        df = self.con.execute(f"""
            SELECT 
                c.season,
                count(m.match_id) AS total_scheduled,
                sum(CASE WHEN m.result LIKE '%Abandoned%' THEN 1 ELSE 0 END) AS abandoned,
                sum(CASE WHEN m.result NOT LIKE '%Abandoned%' THEN 1 ELSE 0 END) AS played,
                sum(CASE WHEN m.win_team_id = {self.rr_team_id} THEN 1 ELSE 0 END) AS wins,
                sum(CASE WHEN m.result NOT LIKE '%Abandoned%' AND m.win_team_id != {self.rr_team_id} THEN 1 ELSE 0 END) AS losses,
                round(sum(CASE WHEN m.win_team_id = {self.rr_team_id} THEN 1.0 ELSE 0.0 END) / 
                      nullif(sum(CASE WHEN m.result NOT LIKE '%Abandoned%' THEN 1.0 ELSE 0.0 END), 0) * 100, 1) AS win_percentage
            FROM matches m
            JOIN competitions c ON m.comp_id = c.comp_id
            WHERE m.home_team_id = {self.rr_team_id} OR m.away_team_id = {self.rr_team_id}
            GROUP BY c.season
            ORDER BY c.season
        """).df()
        return df

    def get_player_roster_and_appearances(self) -> pd.DataFrame:
        """Get all RR players, appearances, roles, batting orders."""
        df = self.con.execute(f"""
            SELECT 
                m.player_id,
                m.player_name,
                count(DISTINCT pe.match_id) AS matches_in_xi,
                sum(CASE WHEN pe.is_captain THEN 1 ELSE 0 END) AS captain_matches,
                sum(CASE WHEN pe.is_wk THEN 1 ELSE 0 END) AS wk_matches,
                sum(CASE WHEN pe.is_impact = 1 THEN 1 ELSE 0 END) AS impact_sub_in,
                sum(CASE WHEN pe.is_impact_off = 1 THEN 1 ELSE 0 END) AS impact_sub_out,
                round(avg(nullif(pe.batting_order, 0)), 1) AS avg_batting_order
            FROM playing_eleven pe
            JOIN competition_team_player_mapping m ON pe.player_id = m.player_id AND m.team_id = {self.rr_team_id}
            WHERE pe.team_id = {self.rr_team_id} AND pe.is_played = TRUE
            GROUP BY m.player_id, m.player_name
            ORDER BY matches_in_xi DESC, m.player_name
        """).df()
        return df

    def get_phase_batting(self) -> pd.DataFrame:
        """RR batting by innings phase."""
        df = self.con.execute(f"""
            SELECT 
                innings_phase,
                count(*) AS deliveries,
                sum(CASE WHEN is_batter_ball_faced THEN 1 ELSE 0 END) AS balls_faced,
                sum(batter_runs) AS runs,
                sum(CASE WHEN is_four THEN 1 ELSE 0 END) AS fours,
                sum(CASE WHEN is_six THEN 1 ELSE 0 END) AS sixes,
                sum(CASE WHEN batter_runs = 0 AND is_batter_ball_faced THEN 1 ELSE 0 END) AS dots,
                sum(CASE WHEN is_wicket THEN 1 ELSE 0 END) AS wickets_lost,
                round(sum(batter_runs) * 100.0 / nullif(sum(CASE WHEN is_batter_ball_faced THEN 1 ELSE 0 END), 0), 2) AS strike_rate,
                round(sum(CASE WHEN batter_runs = 0 AND is_batter_ball_faced THEN 1.0 ELSE 0.0 END) * 100.0 / 
                      nullif(sum(CASE WHEN is_batter_ball_faced THEN 1.0 ELSE 0.0 END), 0), 1) AS dot_pct
            FROM std_ball_by_ball
            WHERE batting_team_id = {self.rr_team_id} AND innings_phase IN ('Powerplay', 'Middle', 'Death')
            GROUP BY innings_phase
            ORDER BY CASE innings_phase WHEN 'Powerplay' THEN 1 WHEN 'Middle' THEN 2 ELSE 3 END
        """).df()
        return df

    def get_phase_bowling(self) -> pd.DataFrame:
        """RR bowling by innings phase."""
        df = self.con.execute(f"""
            SELECT 
                innings_phase,
                count(*) AS total_deliveries,
                sum(CASE WHEN is_legal_ball THEN 1 ELSE 0 END) AS legal_balls,
                sum(bowler_runs_conceded) AS runs_conceded,
                sum(CASE WHEN is_bowler_wicket THEN 1 ELSE 0 END) AS wickets_taken,
                sum(CASE WHEN is_four THEN 1 ELSE 0 END) AS fours_conceded,
                sum(CASE WHEN is_six THEN 1 ELSE 0 END) AS sixes_conceded,
                round(sum(bowler_runs_conceded) * 6.0 / nullif(sum(CASE WHEN is_legal_ball THEN 1.0 ELSE 0.0 END), 0), 2) AS economy_rate,
                round(sum(CASE WHEN is_legal_ball THEN 1.0 ELSE 0.0 END) / nullif(sum(CASE WHEN is_bowler_wicket THEN 1.0 ELSE 0.0 END), 0), 2) AS strike_rate
            FROM std_ball_by_ball
            WHERE bowling_team_id = {self.rr_team_id} AND innings_phase IN ('Powerplay', 'Middle', 'Death')
            GROUP BY innings_phase
            ORDER BY CASE innings_phase WHEN 'Powerplay' THEN 1 WHEN 'Middle' THEN 2 ELSE 3 END
        """).df()
        return df


if __name__ == "__main__":
    rr = RajasthanRoyalsAuditor()
    print("RR Season Summary:\n", rr.get_season_summary())
    print("\nRR Top 10 Appearance Leaders:\n", rr.get_player_roster_and_appearances().head(10))
    print("\nRR Batting Phase:\n", rr.get_phase_batting())
    print("\nRR Bowling Phase:\n", rr.get_phase_bowling())
