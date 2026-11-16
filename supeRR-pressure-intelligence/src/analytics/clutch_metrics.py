"""Clutch Metrics & Unified Delivery-Level Performance Dataset.

Section 3: Unified analytical dataset joining:
- match_states.parquet
- win_probability_predictions.parquet
- expected_leverage.parquet
- delivery_wpa.parquet
- pressure_classifications.parquet

Preserves player IDs as primary identifiers to maintain homonymous player separation.
Provides metrics aggregation for pressure vs non-pressure scenarios.
"""
import sys
from pathlib import Path
from typing import Optional, Dict, Any
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PROCESSED_DATA_DIR


class UnifiedPlayerPerformanceDataset:
    """Builds and serves the unified delivery-level analytical dataset."""

    def __init__(self):
        self.states_path = PROCESSED_DATA_DIR / "match_states.parquet"
        self.wp_path = PROCESSED_DATA_DIR / "win_probability_predictions.parquet"
        self.el_path = PROCESSED_DATA_DIR / "expected_leverage.parquet"
        self.wpa_path = PROCESSED_DATA_DIR / "delivery_wpa.parquet"
        self.pressure_path = PROCESSED_DATA_DIR / "pressure_classifications.parquet"

    def build_unified_dataset(self) -> pd.DataFrame:
        """Join all delivery-level parquet tables into a single analytical dataframe."""
        print("Loading parquet components for unified analytical dataset...")
        states_df = pd.read_parquet(self.states_path)
        wp_df = pd.read_parquet(self.wp_path)
        el_df = pd.read_parquet(self.el_path)
        wpa_df = pd.read_parquet(self.wpa_path)
        pres_df = pd.read_parquet(self.pressure_path)

        # Base dataframe
        df = states_df.copy()

        # Add win probability columns
        df["win_prob_before"] = wp_df["win_prob_before"].values
        df["win_prob_after"] = wp_df["win_prob_after"].values

        # Add expected leverage
        df["expected_leverage"] = el_df["expected_leverage"].values

        # Add WPA columns
        df["wpa_batting_team"] = wpa_df["wpa_batting_team"].values
        df["wpa_bowling_team"] = wpa_df["wpa_bowling_team"].values
        df["wpa_batter"] = wpa_df["wpa_batter"].values
        df["wpa_bowler"] = wpa_df["wpa_bowler"].values
        df["wpa_fielding"] = wpa_df["wpa_fielding"].values
        df["attribution_category"] = wpa_df["attribution_category"].values

        # Add pressure classification columns
        df["pressure_tier"] = pres_df["pressure_tier"].values
        df["is_top_50_pressure"] = pres_df["is_top_50_pressure"].values
        df["is_top_33_pressure"] = pres_df["is_top_33_pressure"].values
        df["is_top_25_pressure"] = pres_df["is_top_25_pressure"].values
        df["is_top_10_pressure"] = pres_df["is_top_10_pressure"].values
        df["leverage_percentile"] = pres_df["leverage_percentile"].values
        df["weighted_leverage"] = pres_df["weighted_leverage"].values

        # Computed delivery flags
        df["is_dot"] = ((df["batter_runs"] == 0) & (df["extras_type"].isin(["None", ""]))).astype(int)
        df["is_boundary"] = df["batter_runs"].isin([4, 6]).astype(int)
        df["is_four"] = (df["batter_runs"] == 4).astype(int)
        df["is_six"] = (df["batter_runs"] == 6).astype(int)

        return df


def compute_player_clutch_aggregates(unified_df: pd.DataFrame, min_pressure_balls: int = 15) -> Dict[str, pd.DataFrame]:
    """Aggregate raw batting and bowling metrics across pressure vs non-pressure situations."""
    # Batting
    legal_bat = unified_df[unified_df["is_legal_ball"]].copy()

    bat_records = []
    for (pid, pname), group in legal_bat.groupby(["striker_id", "striker_name"]):
        total_balls = len(group)
        if total_balls < 20:
            continue
        total_runs = group["batter_runs"].sum()
        total_dismissals = group["is_wicket"].sum()

        p_group = group[group["is_top_25_pressure"] == 1]
        p_balls = len(p_group)
        p_runs = p_group["batter_runs"].sum()
        p_dismissals = p_group["is_wicket"].sum()

        c_group = group[group["is_top_10_pressure"] == 1]
        c_balls = len(c_group)
        c_runs = c_group["batter_runs"].sum()

        overall_sr = (total_runs / total_balls * 100.0) if total_balls > 0 else 0.0
        pressure_sr = (p_runs / p_balls * 100.0) if p_balls > 0 else np.nan
        critical_sr = (c_runs / c_balls * 100.0) if c_balls > 0 else np.nan
        raw_sr_delta = pressure_sr - overall_sr if p_balls >= min_pressure_balls else np.nan

        bat_records.append({
            "player_id": pid,
            "player_name": pname,
            "total_balls": total_balls,
            "total_runs": total_runs,
            "overall_sr": round(overall_sr, 2),
            "pressure_balls": p_balls,
            "pressure_runs": p_runs,
            "pressure_sr": round(pressure_sr, 2) if not np.isnan(pressure_sr) else np.nan,
            "critical_balls": c_balls,
            "critical_runs": c_runs,
            "critical_sr": round(critical_sr, 2) if not np.isnan(critical_sr) else np.nan,
            "raw_sr_delta": round(raw_sr_delta, 2) if not np.isnan(raw_sr_delta) else np.nan,
            "total_wpa_batter": round(group["wpa_batter"].sum(), 4),
            "pressure_wpa_batter": round(p_group["wpa_batter"].sum(), 4) if p_balls > 0 else 0.0,
            "distinct_matches": group["match_id"].nunique(),
            "pressure_matches": p_group["match_id"].nunique() if p_balls > 0 else 0
        })

    bat_summary_df = pd.DataFrame(bat_records)

    # Bowling
    bowl_records = []
    legal_bowl = unified_df[unified_df["is_legal_ball"]].copy()

    for (pid, pname), group in legal_bowl.groupby(["bowler_id", "bowler_name"]):
        total_balls = len(group)
        if total_balls < 20:
            continue
        total_runs = group["bowler_runs_conceded"].sum()
        total_wkts = group["is_bowler_wicket"].sum()

        p_group = group[group["is_top_25_pressure"] == 1]
        p_balls = len(p_group)
        p_runs = p_group["bowler_runs_conceded"].sum()
        p_wkts = p_group["is_bowler_wicket"].sum()

        c_group = group[group["is_top_10_pressure"] == 1]
        c_balls = len(c_group)
        c_runs = c_group["bowler_runs_conceded"].sum()
        c_wkts = c_group["is_bowler_wicket"].sum()

        overall_econ = (total_runs / (total_balls / 6.0)) if total_balls > 0 else 0.0
        pressure_econ = (p_runs / (p_balls / 6.0)) if p_balls > 0 else np.nan
        critical_econ = (c_runs / (c_balls / 6.0)) if c_balls > 0 else np.nan
        raw_econ_delta = overall_econ - pressure_econ if p_balls >= min_pressure_balls else np.nan  # positive = better under pressure

        bowl_records.append({
            "player_id": pid,
            "player_name": pname,
            "total_balls": total_balls,
            "total_runs": total_runs,
            "total_wickets": total_wkts,
            "overall_economy": round(overall_econ, 2),
            "pressure_balls": p_balls,
            "pressure_runs": p_runs,
            "pressure_wickets": p_wkts,
            "pressure_economy": round(pressure_econ, 2) if not np.isnan(pressure_econ) else np.nan,
            "critical_balls": c_balls,
            "critical_runs": c_runs,
            "critical_wickets": c_wkts,
            "critical_economy": round(critical_econ, 2) if not np.isnan(critical_econ) else np.nan,
            "raw_econ_delta": round(raw_econ_delta, 2) if not np.isnan(raw_econ_delta) else np.nan,
            "total_wpa_bowler": round(group["wpa_bowler"].sum(), 4),
            "pressure_wpa_bowler": round(p_group["wpa_bowler"].sum(), 4) if p_balls > 0 else 0.0,
            "distinct_matches": group["match_id"].nunique(),
            "pressure_matches": p_group["match_id"].nunique() if p_balls > 0 else 0
        })

    bowl_summary_df = pd.DataFrame(bowl_records)

    return {"batting": bat_summary_df, "bowling": bowl_summary_df}
