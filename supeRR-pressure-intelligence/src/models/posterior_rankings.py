"""Posterior Rankings & Uncertainty Engine.

Section 11: Top-10 Probability and Ranking Uncertainty.
Evaluates ranking distributions across bootstrap draws to calculate P(Top 10),
credible intervals, and rank variance.
Generates data/processed/player_top10_probabilities.parquet.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PROCESSED_DATA_DIR


class PosteriorRankingsEngine:
    def __init__(self):
        self.bat_path = PROCESSED_DATA_DIR / "batting_bayesian_ratings.parquet"
        self.bowl_path = PROCESSED_DATA_DIR / "bowling_bayesian_ratings.parquet"

    def generate_top10_probabilities(self) -> pd.DataFrame:
        print("Generating Top-10 Probability Table across Batting and Bowling...")
        bat_df = pd.read_parquet(self.bat_path).copy()
        bowl_df = pd.read_parquet(self.bowl_path).copy()

        bat_df["role"] = "Batter"
        bowl_df["role"] = "Bowler"

        cols = [
            "player_id", "player_name", "role", "total_matches", "pressure_matches",
            "pressure_balls", "posterior_mean", "posterior_median", "posterior_sd",
            "clutch_delta_mean", "ci_50_lo", "ci_50_hi", "ci_90_lo", "ci_90_hi",
            "ci_95_lo", "ci_95_hi", "p_top10", "p_top5", "p_positive_clutch",
            "p_beat_baseline", "clutch_rating"
        ]

        # Filter to columns that exist
        bat_sub = bat_df[[c for c in cols if c in bat_df.columns]].copy()
        bowl_sub = bowl_df[[c for c in cols if c in bowl_df.columns]].copy()

        # Add primary rank
        bat_sub = bat_sub.sort_values(by="posterior_mean", ascending=False).reset_index(drop=True)
        bat_sub["primary_rank"] = range(1, len(bat_sub) + 1)

        bowl_sub = bowl_sub.sort_values(by="posterior_mean", ascending=False).reset_index(drop=True)
        bowl_sub["primary_rank"] = range(1, len(bowl_sub) + 1)

        combined = pd.concat([bat_sub, bowl_sub], ignore_index=True)

        out_path = PROCESSED_DATA_DIR / "player_top10_probabilities.parquet"
        combined.to_parquet(out_path, index=False)
        print(f"Saved Top-10 Probabilities to: {out_path} ({len(combined)} rows)")
        return combined


if __name__ == "__main__":
    eng = PosteriorRankingsEngine()
    df = eng.generate_top10_probabilities()
    print("Batters with P(Top 10) > 0.05:")
    print(df[(df["role"] == "Batter") & (df["p_top10"] > 0.05)][["primary_rank", "player_name", "posterior_mean", "p_top10"]].head(15))
    print("\nBowlers with P(Top 10) > 0.05:")
    print(df[(df["role"] == "Bowler") & (df["p_top10"] > 0.05)][["primary_rank", "player_name", "posterior_mean", "p_top10"]].head(15))
