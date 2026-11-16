"""Player Reliability Engine.

Section 8: Player Reliability Model.
Evaluates:
  - pressure deliveries, innings/spells, distinct matches, seasons
  - positive-performance match percentage
  - match-to-match variability
  - reliability score & confidence tier (High Confidence, Moderate, Emerging, Low Sample)
Generates data/processed/player_reliability.parquet.
"""
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PROCESSED_DATA_DIR


class PlayerReliabilityEngine:
    def __init__(self):
        self.bat_exp_path = PROCESSED_DATA_DIR / "batting_expected_performance.parquet"
        self.bowl_exp_path = PROCESSED_DATA_DIR / "bowling_expected_performance.parquet"
        self.pres_path = PROCESSED_DATA_DIR / "pressure_classifications.parquet"
        self.bat_ratings_path = PROCESSED_DATA_DIR / "batting_bayesian_ratings.parquet"
        self.bowl_ratings_path = PROCESSED_DATA_DIR / "bowling_bayesian_ratings.parquet"

    def compute_reliability(self) -> pd.DataFrame:
        print("Computing Player Reliability Metrics...")
        pres_df = pd.read_parquet(self.pres_path)
        bat_exp = pd.read_parquet(self.bat_exp_path)
        bowl_exp = pd.read_parquet(self.bowl_exp_path)
        bat_ratings = pd.read_parquet(self.bat_ratings_path) if self.bat_ratings_path.exists() else None
        bowl_ratings = pd.read_parquet(self.bowl_ratings_path) if self.bowl_ratings_path.exists() else None

        bat_df = bat_exp.copy()
        bat_df["is_top_25_pressure"] = pres_df["is_top_25_pressure"].values[:len(bat_df)]
        run_res = bat_df["actual_runs"] - bat_df["expected_runs"]
        bnd_res = bat_df["actual_boundary"] - bat_df["expected_boundary_prob"]
        dism_res = bat_df["actual_dismissed"] - bat_df["expected_dismissal_prob"]
        bat_df["composite_res"] = run_res + 1.0 * bnd_res - 2.5 * dism_res

        bowl_df = bowl_exp.copy()
        bowl_df["is_top_25_pressure"] = pres_df["is_top_25_pressure"].values[:len(bowl_df)]
        b_run_res = -(bowl_df["actual_runs_conceded"] - bowl_df["expected_runs_conceded"])
        b_dot_res = bowl_df["actual_dot"] - bowl_df["expected_dot_prob"]
        b_wkt_res = bowl_df["actual_bowler_wicket"] - bowl_df["expected_wicket_prob"]
        bowl_df["composite_res"] = b_run_res + 0.5 * b_dot_res + 3.0 * b_wkt_res

        def process_role_df(df: pd.DataFrame, id_col: str, name_col: str, role_name: str, ratings_df: Optional[pd.DataFrame]):
            records = []
            for (pid, pname), grp in df.groupby([id_col, name_col]):
                n_total = len(grp)
                if n_total < 15:
                    continue

                p_grp = grp[grp["is_top_25_pressure"] == 1]
                p_delivs = len(p_grp)
                p_matches = p_grp["match_id"].nunique()
                total_matches = grp["match_id"].nunique()
                seasons = grp["season"].nunique()

                # Match-level positive percentage and variability
                if p_matches > 0:
                    match_means = p_grp.groupby("match_id")["composite_res"].mean()
                    pos_match_pct = float((match_means > 0).mean())
                    match_var = float(match_means.var()) if len(match_means) > 1 else 1.0
                else:
                    pos_match_pct = 0.0
                    match_var = 1.0

                # Bayesian clutch probability if available
                p_pos_clutch = 0.5
                if ratings_df is not None and pid in ratings_df["player_id"].values:
                    p_pos_clutch = float(ratings_df[ratings_df["player_id"] == pid].iloc[0].get("p_positive_clutch", 0.5))

                # Composite reliability score (0-100 scale)
                # Evaluates depth across matches (diminishing returns log curve) + match consistency + season breath
                match_breadth = min(p_matches / 25.0, 1.0)
                deliv_breadth = min(p_delivs / 100.0, 1.0)
                season_breadth = min(seasons / 3.0, 1.0)
                consistency = pos_match_pct

                rel_score = (
                    0.35 * match_breadth +
                    0.25 * deliv_breadth +
                    0.20 * season_breadth +
                    0.20 * consistency
                ) * 100.0

                if p_matches >= 15 and p_delivs >= 50 and seasons >= 2:
                    tier = "High Confidence"
                elif p_matches >= 8 and p_delivs >= 25:
                    tier = "Moderate Confidence"
                elif p_matches >= 3 and p_delivs >= 10:
                    tier = "Emerging / Small Sample"
                else:
                    tier = "Low Evidence"

                records.append({
                    "player_id": int(pid),
                    "player_name": pname,
                    "role": role_name,
                    "total_deliveries": n_total,
                    "pressure_deliveries": p_delivs,
                    "total_matches": total_matches,
                    "pressure_matches": p_matches,
                    "seasons_active": seasons,
                    "positive_match_pct": round(pos_match_pct, 4),
                    "match_to_match_var": round(match_var, 4),
                    "posterior_p_pos_clutch": round(p_pos_clutch, 4),
                    "reliability_score": round(rel_score, 2),
                    "confidence_tier": tier
                })
            return pd.DataFrame(records)

        bat_rel = process_role_df(bat_df, "striker_id", "striker_name", "Batter", bat_ratings)
        bowl_rel = process_role_df(bowl_df, "bowler_id", "bowler_name", "Bowler", bowl_ratings)

        combined_rel = pd.concat([bat_rel, bowl_rel], ignore_index=True)
        out_path = PROCESSED_DATA_DIR / "player_reliability.parquet"
        combined_rel.to_parquet(out_path, index=False)
        print(f"Saved Player Reliability to: {out_path} ({len(combined_rel)} rows)")
        return combined_rel


if __name__ == "__main__":
    eng = PlayerReliabilityEngine()
    df = eng.compute_reliability()
    print("Confidence Tier counts:")
    print(df.groupby(["role", "confidence_tier"]).size())
