"""Personal Pressure Response Curves & Player Classification.

Section 7: Measures player performance across Low, Moderate, High, and Critical leverage tiers.
Estimates continuous response curve slope and classifies players into:
  - Pressure Improver
  - Pressure Stabiliser
  - Pressure Deteriorator
  - Insufficient Evidence

Generates data/processed/pressure_response_curves.json.
"""
import sys
import json
from pathlib import Path
from typing import Dict, Any, List, Optional
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PROCESSED_DATA_DIR


class PressureResponseEngine:
    def __init__(self):
        self.bat_exp_path = PROCESSED_DATA_DIR / "batting_expected_performance.parquet"
        self.bowl_exp_path = PROCESSED_DATA_DIR / "bowling_expected_performance.parquet"
        self.pres_path = PROCESSED_DATA_DIR / "pressure_classifications.parquet"
        self.bat_ratings_path = PROCESSED_DATA_DIR / "batting_bayesian_ratings.parquet"
        self.bowl_ratings_path = PROCESSED_DATA_DIR / "bowling_bayesian_ratings.parquet"

    def build_response_curves(self) -> Dict[str, Any]:
        print("Computing Personal Pressure Response Curves...")
        pres_df = pd.read_parquet(self.pres_path)
        bat_exp = pd.read_parquet(self.bat_exp_path)
        bowl_exp = pd.read_parquet(self.bowl_exp_path)
        bat_ratings = pd.read_parquet(self.bat_ratings_path) if self.bat_ratings_path.exists() else None
        bowl_ratings = pd.read_parquet(self.bowl_ratings_path) if self.bowl_ratings_path.exists() else None

        # Add pressure tier to batting and bowling
        bat_df = bat_exp.copy()
        bat_df["pressure_tier"] = pres_df["pressure_tier"].values[:len(bat_df)]
        bat_df["expected_leverage"] = pres_df["expected_leverage"].values[:len(bat_df)]
        run_res = bat_df["actual_runs"] - bat_df["expected_runs"]
        bnd_res = bat_df["actual_boundary"] - bat_df["expected_boundary_prob"]
        dism_res = bat_df["actual_dismissed"] - bat_df["expected_dismissal_prob"]
        bat_df["composite_residual"] = run_res + 1.0 * bnd_res - 2.5 * dism_res

        bowl_df = bowl_exp.copy()
        bowl_df["pressure_tier"] = pres_df["pressure_tier"].values[:len(bowl_df)]
        bowl_df["expected_leverage"] = pres_df["expected_leverage"].values[:len(bowl_df)]
        b_run_res = -(bowl_df["actual_runs_conceded"] - bowl_df["expected_runs_conceded"])
        b_dot_res = bowl_df["actual_dot"] - bowl_df["expected_dot_prob"]
        b_wkt_res = bowl_df["actual_bowler_wicket"] - bowl_df["expected_wicket_prob"]
        bowl_df["composite_residual"] = b_run_res + 0.5 * b_dot_res + 3.0 * b_wkt_res

        tiers = [
            "Low Pressure (<50%)",
            "Moderate Pressure (50-75%)",
            "High Pressure (Top 25%)",
            "Critical Pressure (Top 10%)"
        ]

        def process_role(df: pd.DataFrame, id_col: str, name_col: str, ratings_df: Optional[pd.DataFrame] = None):
            profiles = {}
            for (pid, pname), grp in df.groupby([id_col, name_col]):
                n_total = len(grp)
                if n_total < 25:
                    continue

                tier_perf = {}
                tier_counts = {}
                for t in tiers:
                    sub = grp[grp["pressure_tier"] == t]
                    tier_counts[t] = len(sub)
                    tier_perf[t] = round(float(sub["composite_residual"].mean()), 4) if len(sub) > 0 else 0.0

                p_count = tier_counts["High Pressure (Top 25%)"] + tier_counts["Critical Pressure (Top 10%)"]
                base_perf = tier_perf["Low Pressure (<50%)"]
                high_perf = tier_perf["High Pressure (Top 25%)"]
                crit_perf = tier_perf["Critical Pressure (Top 10%)"]
                avg_press_perf = round(float(
                    grp[grp["pressure_tier"].isin(["High Pressure (Top 25%)", "Critical Pressure (Top 10%)"])]["composite_residual"].mean()
                ), 4) if p_count > 0 else 0.0

                clutch_delta = round(avg_press_perf - base_perf, 4)

                # Continuous slope: regression of residual on normalized expected leverage
                el_std = grp["expected_leverage"].std()
                if el_std > 1e-5 and n_total >= 30:
                    z_el = (grp["expected_leverage"] - grp["expected_leverage"].mean()) / el_std
                    slope = float(np.cov(z_el, grp["composite_residual"])[0, 1] / np.var(z_el))
                else:
                    slope = 0.0

                # Classification
                if p_count < 15:
                    classification = "Insufficient Evidence"
                elif clutch_delta >= 0.15 and slope > 0.05:
                    classification = "Pressure Improver"
                elif clutch_delta <= -0.15 and slope < -0.05:
                    classification = "Pressure Deteriorator"
                else:
                    classification = "Pressure Stabiliser"

                # Grab credible interval from ratings if available
                ci_90 = None
                if ratings_df is not None and pid in ratings_df["player_id"].values:
                    p_row = ratings_df[ratings_df["player_id"] == pid].iloc[0]
                    ci_90 = [float(p_row.get("ci_90_lo", 0.0)), float(p_row.get("ci_90_hi", 0.0))]

                profiles[str(pid)] = {
                    "player_id": int(pid),
                    "player_name": pname,
                    "total_deliveries": n_total,
                    "pressure_deliveries": p_count,
                    "tier_performance": tier_perf,
                    "tier_delivery_counts": tier_counts,
                    "normal_baseline": base_perf,
                    "average_pressure_performance": avg_press_perf,
                    "high_pressure_performance": high_perf,
                    "critical_pressure_performance": crit_perf,
                    "clutch_delta": clutch_delta,
                    "continuous_leverage_slope": round(slope, 4),
                    "pressure_classification": classification,
                    "credible_interval_90": ci_90
                }
            return profiles

        bat_profiles = process_role(bat_df, "striker_id", "striker_name", bat_ratings)
        bowl_profiles = process_role(bowl_df, "bowler_id", "bowler_name", bowl_ratings)

        output_data = {
            "metadata": {
                "description": "Personal Pressure Response Curves across 4 leverage tiers and continuous slopes.",
                "tier_definitions": tiers,
                "n_batters": len(bat_profiles),
                "n_bowlers": len(bowl_profiles)
            },
            "batting_profiles": bat_profiles,
            "bowling_profiles": bowl_profiles
        }

        out_path = PROCESSED_DATA_DIR / "pressure_response_curves.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(output_data, f, indent=2)
        print(f"Saved Pressure Response Curves to: {out_path}")
        return output_data


if __name__ == "__main__":
    eng = PressureResponseEngine()
    data = eng.build_response_curves()
    print("Classifications sample:")
    for role in ["batting_profiles", "bowling_profiles"]:
        classes = {}
        for p in data[role].values():
            c = p["pressure_classification"]
            classes[c] = classes.get(c, 0) + 1
        print(f"  {role}: {classes}")
