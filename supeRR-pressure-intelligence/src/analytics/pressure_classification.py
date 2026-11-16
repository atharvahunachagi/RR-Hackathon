"""Pressure Classification & Empirical Validation Module for SupeRR Pressure Intelligence.

BUG FIX (Phase 3 Pre-Requisite):
  - Thresholds previously computed on ALL 200,999 deliveries including 2025-2026 test set.
  - Now: thresholds are FROZEN on dev seasons (2022, 2022/23, 2023, 2023/24, 2024) only.
  - Applied to all deliveries (dev + test) for inference.
"""
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional
import numpy as np
import pandas as pd
from scipy.stats import rankdata

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PROCESSED_DATA_DIR

# Dev seasons — MUST match exactly with win_probability.py and outcome_probabilities.py
DEV_SEASONS = {"2022", "2022/23", "2023", "2023/24", "2024"}


class PressureClassificationEngine:
    def __init__(self):
        self.states_path = PROCESSED_DATA_DIR / "match_states.parquet"
        self.leverage_path = PROCESSED_DATA_DIR / "expected_leverage.parquet"
        self.wpa_path = PROCESSED_DATA_DIR / "delivery_wpa.parquet"
        # Frozen thresholds — set when build_pressure_classifications() is called
        self.frozen_thresholds: Dict[str, float] = {}

    def build_pressure_classifications(self) -> pd.DataFrame:
        """Classify every delivery into standardized pressure tiers.

        CRITICAL: Percentile thresholds are computed ONLY on dev-period deliveries
        (seasons 2022/2022-23/2023/2023-24/2024) and then applied to ALL deliveries.
        This prevents temporal leakage into the 2025-2026 test period.
        """
        print("Building Pressure Classifications & Cross-Tabulations...")
        states_df = pd.read_parquet(self.states_path)
        leverage_df = pd.read_parquet(self.leverage_path)
        wpa_df = pd.read_parquet(self.wpa_path)

        df = states_df.copy()
        df["expected_leverage"] = leverage_df["expected_leverage"].values
        df["win_prob_before"] = wpa_df["win_prob_before"].values
        df["win_prob_after"] = wpa_df["win_prob_after"].values
        df["wpa_batting_team"] = wpa_df["wpa_batting_team"].values
        df["wpa_batter"] = wpa_df["wpa_batter"].values
        df["wpa_bowler"] = wpa_df["wpa_bowler"].values

        el = df["expected_leverage"].values

        # === FROZEN THRESHOLDS — computed on DEV data only ===
        dev_mask = df["season"].isin(DEV_SEASONS)
        el_dev = df.loc[dev_mask, "expected_leverage"].values
        n_dev = dev_mask.sum()
        n_all = len(df)
        print(f"Dev deliveries used for threshold computation: {n_dev:,} / {n_all:,} total")

        p50 = float(np.percentile(el_dev, 50))
        p67 = float(np.percentile(el_dev, 66.67))
        p75 = float(np.percentile(el_dev, 75))
        p90 = float(np.percentile(el_dev, 90))
        p95 = float(np.percentile(el_dev, 95))

        self.frozen_thresholds = {
            "p50": p50, "p67": p67, "p75": p75, "p90": p90, "p95": p95,
            "n_dev_deliveries": int(n_dev),
            "n_all_deliveries": int(n_all),
        }
        print(f"[DEV-FROZEN] Leverage Percentiles: P50={p50:.5f}, P67={p67:.5f}, "
              f"P75={p75:.5f}, P90={p90:.5f}, P95={p95:.5f}")

        # Sanity: compare with all-data percentiles for audit report
        p50_all = float(np.percentile(el, 50))
        p75_all = float(np.percentile(el, 75))
        p90_all = float(np.percentile(el, 90))
        self.frozen_thresholds["p50_all_data"] = p50_all
        self.frozen_thresholds["p75_all_data"] = p75_all
        self.frozen_thresholds["p90_all_data"] = p90_all
        print(f"[ALL-DATA]   Leverage Percentiles: P50={p50_all:.5f}, P75={p75_all:.5f}, P90={p90_all:.5f}")

        # === Apply frozen thresholds to ALL deliveries ===
        conditions = [
            el >= p90,
            (el >= p75) & (el < p90),
            (el >= p50) & (el < p75),
            el < p50
        ]
        tier_labels = [
            "Critical Pressure (Top 10%)",
            "High Pressure (Top 25%)",
            "Moderate Pressure (50-75%)",
            "Low Pressure (<50%)"
        ]
        df["pressure_tier"] = np.select(conditions, tier_labels, default="Low Pressure (<50%)")

        # Binary flags using frozen thresholds
        df["is_top_50_pressure"] = (el >= p50).astype(int)
        df["is_top_33_pressure"] = (el >= p67).astype(int)
        df["is_top_25_pressure"] = (el >= p75).astype(int)
        df["is_top_10_pressure"] = (el >= p90).astype(int)

        # Leverage percentile rank — computed within each data split to prevent leakage
        pct_rank = np.zeros(len(df))
        pct_rank[dev_mask.values] = (
            rankdata(el_dev, method="average") / n_dev * 100.0
        )
        test_mask = ~dev_mask
        el_test = df.loc[test_mask, "expected_leverage"].values
        if len(el_test) > 0:
            pct_rank[test_mask.values] = (
                rankdata(el_test, method="average") / len(el_test) * 100.0
            )
        df["leverage_percentile"] = np.round(pct_rank, 2)

        # Match importance weight (knockouts get 1.25x weight)
        df["match_importance_weight"] = np.where(df["is_knockout"] == 1, 1.25, 1.0)
        df["weighted_leverage"] = np.round(
            df["expected_leverage"] * df["match_importance_weight"], 5
        )

        out_cols = [
            "match_id", "innings", "overid", "over_ball_num", "innings_ball_num",
            "striker_id", "striker_name", "bowler_id", "bowler_name",
            "expected_leverage", "leverage_percentile",
            "pressure_tier",
            "is_top_50_pressure", "is_top_33_pressure", "is_top_25_pressure", "is_top_10_pressure",
            "match_importance_weight", "weighted_leverage",
            "innings_phase", "is_knockout", "match_format", "season"
        ]
        return df[out_cols]

    def validate_pressure_behavior(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Validate empirical cricket behavior across pressure tiers (Part F)."""
        states_df = pd.read_parquet(self.states_path)
        full_df = pd.concat(
            [states_df, df[["expected_leverage", "pressure_tier",
                             "is_top_25_pressure", "is_top_10_pressure"]]],
            axis=1
        )

        summary = []
        for tier in [
            "Low Pressure (<50%)",
            "Moderate Pressure (50-75%)",
            "High Pressure (Top 25%)",
            "Critical Pressure (Top 10%)"
        ]:
            sub = full_df[full_df["pressure_tier"] == tier]
            n_delivs = len(sub)
            dot_pct = (sub["batter_runs"] == 0).mean() * 100.0
            wkt_pct = sub["is_wicket"].mean() * 100.0
            boundary_pct = (sub["batter_runs"].isin([4, 6])).mean() * 100.0
            avg_runs = sub["total_delivery_runs"].mean()
            run_var = sub["total_delivery_runs"].var()

            summary.append({
                "Pressure Tier": tier,
                "Deliveries": n_delivs,
                "Mean Leverage": round(sub["expected_leverage"].mean(), 4),
                "Dot Ball %": round(dot_pct, 1),
                "Wicket %": round(wkt_pct, 2),
                "Boundary %": round(boundary_pct, 1),
                "Mean Runs / Ball": round(avg_runs, 2),
                "Run Variance": round(run_var, 3),
            })

        val_df = pd.DataFrame(summary)
        return {"behavior_summary": val_df}

    def save_pressure_classifications(self, df: Optional[pd.DataFrame] = None) -> Path:
        """Save pressure classifications to Parquet."""
        if df is None:
            df = self.build_pressure_classifications()
        out_path = PROCESSED_DATA_DIR / "pressure_classifications.parquet"
        df.to_parquet(out_path, index=False)
        print(f"Saved pressure classifications to: {out_path} "
              f"({out_path.stat().st_size / (1024*1024):.2f} MB)")
        return out_path


if __name__ == "__main__":
    eng = PressureClassificationEngine()
    pres_df = eng.build_pressure_classifications()
    eng.save_pressure_classifications(pres_df)

    val = eng.validate_pressure_behavior(pres_df)
    print("\n=== PRESSURE VALIDATION: CRICKET BEHAVIOR ACROSS TIERS ===")
    print(val["behavior_summary"].to_string(index=False))
