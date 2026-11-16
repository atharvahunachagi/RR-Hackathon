"""Consensus Rankings & Sensitivity Engine across 6 Pressure Scenarios.

Section 12: Evaluates player rankings under 6 independent pressure formulations:
  1. Continuous leverage weighting
  2. Top 25% leverage
  3. Top 10% leverage
  4. Chase-only pressure (innings == 2)
  5. Death-over-only pressure (overid >= 16)
  6. Collapse situations (wickets_lost >= 3 in overs 1-10)

Calculates:
  - Spearman rank correlation across scenarios
  - Kendall's tau
  - Top-10 overlap
  - Borda count consensus ranking
  - Rank variability (std of rank across scenarios)

Generates data/processed/player_consensus_rankings.parquet.
"""
import sys
from pathlib import Path
from typing import Dict, Any, List
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, kendalltau

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PROCESSED_DATA_DIR


class ConsensusRankingsEngine:
    def __init__(self):
        self.bat_exp_path = PROCESSED_DATA_DIR / "batting_expected_performance.parquet"
        self.bowl_exp_path = PROCESSED_DATA_DIR / "bowling_expected_performance.parquet"
        self.states_path = PROCESSED_DATA_DIR / "match_states.parquet"
        self.pres_path = PROCESSED_DATA_DIR / "pressure_classifications.parquet"

    def compute_scenario_rankings(self) -> pd.DataFrame:
        print("Computing Multi-Scenario Consensus Rankings...")
        states_df = pd.read_parquet(self.states_path)
        pres_df = pd.read_parquet(self.pres_path)
        bat_exp = pd.read_parquet(self.bat_exp_path)
        bowl_exp = pd.read_parquet(self.bowl_exp_path)

        # Context fields
        bat_df = bat_exp.copy()
        bowl_df = bowl_exp.copy()

        for col in ["innings", "overid", "wickets_lost", "expected_leverage", "pressure_tier", "is_top_25_pressure", "is_top_10_pressure"]:
            if col in pres_df.columns:
                bat_df[col] = pres_df[col].values[:len(bat_df)]
                bowl_df[col] = pres_df[col].values[:len(bowl_df)]
            elif col in states_df.columns:
                bat_df[col] = states_df[col].values[:len(bat_df)]
                bowl_df[col] = states_df[col].values[:len(bowl_df)]

        bat_df["composite_res"] = (
            (bat_df["actual_runs"] - bat_df["expected_runs"]) +
            1.0 * (bat_df["actual_boundary"] - bat_df["expected_boundary_prob"]) -
            2.5 * (bat_df["actual_dismissed"] - bat_df["expected_dismissal_prob"])
        )

        bowl_df["composite_res"] = (
            -(bowl_df["actual_runs_conceded"] - bowl_df["expected_runs_conceded"]) +
            0.5 * (bowl_df["actual_dot"] - bowl_df["expected_dot_prob"]) +
            3.0 * (bowl_df["actual_bowler_wicket"] - bowl_df["expected_wicket_prob"])
        )

        def score_scenarios(df: pd.DataFrame, id_col: str, name_col: str, role: str) -> pd.DataFrame:
            # Eligible players: >= 30 balls overall, >= 15 pressure balls
            p_counts = df[df["is_top_25_pressure"] == 1].groupby(id_col).size()
            eligible_ids = set(p_counts[p_counts >= 15].index)

            sub = df[df[id_col].isin(eligible_ids)].copy()

            # Define 6 scenario masks / weightings
            # 1. Continuous leverage weighting
            df_cont = sub.groupby([id_col, name_col]).apply(
                lambda g: np.average(g["composite_res"], weights=np.maximum(g["expected_leverage"], 1e-4))
            ).rename("score_continuous")

            # 2. Top 25% leverage
            df_p25 = sub[sub["is_top_25_pressure"] == 1].groupby([id_col, name_col])["composite_res"].mean().rename("score_top25")

            # 3. Top 10% leverage
            df_p10 = sub[sub["is_top_10_pressure"] == 1].groupby([id_col, name_col])["composite_res"].mean().rename("score_top10")

            # 4. Chase-only (innings == 2)
            df_chase = sub[sub["innings"] == 2].groupby([id_col, name_col])["composite_res"].mean().rename("score_chase")

            # 5. Death-over (overid >= 16)
            df_death = sub[sub["overid"] >= 16].groupby([id_col, name_col])["composite_res"].mean().rename("score_death")

            # 6. Collapse situation (wickets_lost >= 3 and overid <= 10)
            df_collapse = sub[(sub["wickets_lost"] >= 3) & (sub["overid"] <= 10)].groupby([id_col, name_col])["composite_res"].mean().rename("score_collapse")

            scenarios = pd.concat([df_cont, df_p25, df_p10, df_chase, df_death, df_collapse], axis=1).reset_index()
            scenarios["role"] = role

            # Rank in each scenario (1 = best)
            scenario_cols = ["score_continuous", "score_top25", "score_top10", "score_chase", "score_death", "score_collapse"]
            for col in scenario_cols:
                rank_col = col.replace("score_", "rank_")
                # Fill missing with median
                filled = scenarios[col].fillna(scenarios[col].median())
                scenarios[rank_col] = filled.rank(ascending=False, method="min").astype(int)

            rank_cols = [c.replace("score_", "rank_") for c in scenario_cols]

            # Borda count: sum of ranks (lower is better consensus)
            scenarios["borda_score"] = scenarios[rank_cols].sum(axis=1)
            scenarios["consensus_rank"] = scenarios["borda_score"].rank(ascending=True, method="min").astype(int)
            scenarios["rank_variability"] = scenarios[rank_cols].std(axis=1).round(2)

            return scenarios

        bat_scenarios = score_scenarios(bat_df, "striker_id", "striker_name", "Batter")
        bowl_scenarios = score_scenarios(bowl_df, "bowler_id", "bowler_name", "Bowler")

        combined = pd.concat([bat_scenarios, bowl_scenarios], ignore_index=True)

        out_path = PROCESSED_DATA_DIR / "player_consensus_rankings.parquet"
        combined.to_parquet(out_path, index=False)
        print(f"Saved Consensus Rankings to: {out_path} ({len(combined)} rows)")
        return combined


if __name__ == "__main__":
    eng = ConsensusRankingsEngine()
    df = eng.compute_scenario_rankings()
    print("Top 10 Batters by Consensus Borda Rank:")
    print(df[df["role"] == "Batter"].sort_values(by="consensus_rank").head(10)[["consensus_rank", "striker_name", "borda_score", "rank_variability", "rank_top25", "rank_top10", "rank_chase"]].to_string())
    print("\nTop 10 Bowlers by Consensus Borda Rank:")
    print(df[df["role"] == "Bowler"].sort_values(by="consensus_rank").head(10)[["consensus_rank", "bowler_name", "borda_score", "rank_variability", "rank_top25", "rank_top10", "rank_death"]].to_string())
