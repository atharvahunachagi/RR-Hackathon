"""Bayesian Batting Hierarchical Model.

Applies Empirical-Bayes Shrinkage and Match-Cluster Bootstrap to batting performance
above context-expectation across pressure tiers.
Generates data/processed/batting_bayesian_ratings.parquet.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PROCESSED_DATA_DIR, RANDOM_SEED
from src.models.hierarchical_model import EmpiricalBayesShrinkage, MatchClusterBootstrapEngine


class BayesianBattingModel:
    def __init__(self):
        self.unified_path = PROCESSED_DATA_DIR / "match_states.parquet"
        self.bat_exp_path = PROCESSED_DATA_DIR / "batting_expected_performance.parquet"
        self.pres_path = PROCESSED_DATA_DIR / "pressure_classifications.parquet"

    def run_pipeline(self, n_bootstraps: int = 500) -> pd.DataFrame:
        print("=== Running Bayesian Batting Model ===")
        # Load expectation output
        bat_exp = pd.read_parquet(self.bat_exp_path)
        pres_df = pd.read_parquet(self.pres_path)

        # Merge pressure tier flags
        df = bat_exp.copy()
        df["pressure_tier"] = pres_df["pressure_tier"].values[:len(df)]
        df["is_top_25_pressure"] = pres_df["is_top_25_pressure"].values[:len(df)]
        df["is_top_10_pressure"] = pres_df["is_top_10_pressure"].values[:len(df)]

        # Calculate delivery-level composite residual
        # Higher is better: more runs than expected, more boundaries, fewer dismissals
        run_res = df["actual_runs"] - df["expected_runs"]
        bnd_res = df["actual_boundary"] - df["expected_boundary_prob"]
        dism_res = df["actual_dismissed"] - df["expected_dismissal_prob"]

        df["batting_composite_residual"] = run_res + 1.0 * bnd_res - 2.5 * dism_res

        # Player aggregates
        player_stats = []
        for (pid, pname), grp in df.groupby(["striker_id", "striker_name"]):
            tot_balls = len(grp)
            p_grp = grp[grp["is_top_25_pressure"] == 1]
            c_grp = grp[grp["is_top_10_pressure"] == 1]
            base_grp = grp[grp["is_top_25_pressure"] == 0]

            p_balls = len(p_grp)
            c_balls = len(c_grp)
            base_balls = len(base_grp)

            tot_res = grp["batting_composite_residual"].mean()
            p_res = p_grp["batting_composite_residual"].mean() if p_balls > 0 else np.nan
            c_res = c_grp["batting_composite_residual"].mean() if c_balls > 0 else np.nan
            base_res = base_grp["batting_composite_residual"].mean() if base_balls > 0 else np.nan
            p_var = p_grp["batting_composite_residual"].var() if p_balls > 1 else 1.0

            # Match-level consistency in pressure situations
            if p_balls >= 10:
                match_means = p_grp.groupby("match_id")["batting_composite_residual"].mean()
                match_var = float(match_means.var()) if len(match_means) > 1 else 1.0
                pos_match_pct = float((match_means > 0).mean())
            else:
                match_var = 1.0
                pos_match_pct = 0.0

            player_stats.append({
                "player_id": pid,
                "player_name": pname,
                "total_balls": tot_balls,
                "pressure_balls": p_balls,
                "critical_balls": c_balls,
                "total_matches": grp["match_id"].nunique(),
                "pressure_matches": p_grp["match_id"].nunique() if p_balls > 0 else 0,
                "raw_overall_residual": round(float(tot_res), 4),
                "raw_baseline_residual": round(float(base_res), 4) if not np.isnan(base_res) else 0.0,
                "raw_pressure_residual": round(float(p_res), 4) if not np.isnan(p_res) else np.nan,
                "raw_critical_residual": round(float(c_res), 4) if not np.isnan(c_res) else np.nan,
                "raw_clutch_delta": round(float(p_res - base_res), 4) if (not np.isnan(p_res) and not np.isnan(base_res)) else np.nan,
                "pressure_var": round(float(p_var), 4) if not np.isnan(p_var) else 1.0,
                "match_var": round(match_var, 4),
                "positive_match_pct": round(pos_match_pct, 4)
            })

        stats_df = pd.DataFrame(player_stats)

        # Apply Empirical Bayes shrinkage to pressure performance
        valid_stats = stats_df[stats_df["pressure_balls"] >= 15].copy()
        mu_0, tau2 = EmpiricalBayesShrinkage.estimate_prior(
            valid_stats["raw_pressure_residual"].values,
            valid_stats["pressure_var"].values,
            valid_stats["pressure_balls"].values
        )
        print(f"Batting Pressure Prior: mu_0 = {mu_0:.4f}, tau^2 = {tau2:.4f}")

        eb_means = []
        eb_sds = []
        eb_factors = []
        for _, row in stats_df.iterrows():
            pm, ps, b = EmpiricalBayesShrinkage.shrink(
                row["raw_pressure_residual"],
                row["pressure_var"],
                int(row["pressure_balls"]),
                mu_0,
                tau2
            )
            eb_means.append(pm)
            eb_sds.append(ps)
            eb_factors.append(b)

        stats_df["eb_pressure_mean"] = [round(x, 4) for x in eb_means]
        stats_df["eb_pressure_sd"] = [round(x, 4) for x in eb_sds]
        stats_df["shrinkage_factor_B"] = [round(x, 4) for x in eb_factors]

        # Run Match-Cluster Bootstrap for joint rankings & credible intervals
        boot_engine = MatchClusterBootstrapEngine(n_bootstraps=n_bootstraps, random_seed=RANDOM_SEED)
        final_df = boot_engine.run_batting_bootstrap(df, stats_df)

        # Official score: combination of EB posterior mean and positive clutch delta
        final_df["clutch_rating"] = round(
            final_df["posterior_mean"] * 100.0 + 10.0 * final_df["clutch_delta_mean"], 2
        )

        out_path = PROCESSED_DATA_DIR / "batting_bayesian_ratings.parquet"
        final_df.to_parquet(out_path, index=False)
        print(f"Saved Batting Bayesian Ratings to: {out_path} ({len(final_df)} players)")
        return final_df


if __name__ == "__main__":
    m = BayesianBattingModel()
    df = m.run_pipeline()
    top = df.sort_values(by="posterior_mean", ascending=False).head(10)
    print("\nTop 10 Batters by Posterior Mean:")
    print(top[["player_name", "pressure_balls", "posterior_mean", "ci_90_lo", "ci_90_hi", "p_top10"]].to_string())
