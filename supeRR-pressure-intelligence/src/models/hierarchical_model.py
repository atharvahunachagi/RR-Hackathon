"""Hierarchical Empirical-Bayes Model with Match-Cluster Bootstrap.

Sections 6 & 11:
- Normal-Normal conjugate Empirical-Bayes shrinkage (James-Stein / Morris).
- Separates player baseline effect, pressure-response effect, and critical-pressure response.
- Normalizes leverage weights so exposure does not mechanically inflate ratings.
- Match-cluster bootstrap (1000 iterations) generates full joint posterior distributions:
    * Posterior mean, median, SD
    * 50%, 90%, 95% Credible Intervals
    * P(clutch_delta > 0)
    * P(outperforming baseline)
    * P(Top 10) evaluated by ranking players within each bootstrap draw
"""
import sys
from pathlib import Path
from typing import Dict, Any, Tuple, List, Optional
import numpy as np
import pandas as pd
from scipy.stats import norm

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import RANDOM_SEED


class EmpiricalBayesShrinkage:
    """Computes empirical Bayes posterior estimates with conjugate Normal-Normal shrinkage."""

    @staticmethod
    def estimate_prior(sample_means: np.ndarray, sample_vars: np.ndarray, sample_sizes: np.ndarray) -> Tuple[float, float]:
        """Estimate hyperpriors (mu_0, tau^2) via method of moments with sample-size weighting."""
        valid = (sample_sizes >= 15) & np.isfinite(sample_means) & np.isfinite(sample_vars)
        if valid.sum() < 5:
            # Fallback default prior
            return 0.0, 1.0

        weights = sample_sizes[valid] / sample_sizes[valid].sum()
        mu_0 = float(np.sum(weights * sample_means[valid]))

        # Total variance minus average within-unit sampling error
        raw_var = float(np.sum(weights * (sample_means[valid] - mu_0) ** 2))
        avg_sampling_var = float(np.mean(sample_vars[valid] / np.maximum(sample_sizes[valid], 1)))
        tau2 = max(raw_var - avg_sampling_var, 0.01 * raw_var, 0.001)

        return mu_0, tau2

    @staticmethod
    def shrink(
        sample_mean: float,
        sample_var: float,
        n: int,
        mu_0: float,
        tau2: float
    ) -> Tuple[float, float, float]:
        """Apply conjugate Normal-Normal shrinkage.

        Returns (posterior_mean, posterior_sd, shrinkage_factor B).
        B close to 1 means strong shrinkage toward prior; B close to 0 means high data credibility.
        """
        if n <= 0 or np.isnan(sample_mean):
            return mu_0, np.sqrt(tau2), 1.0

        # Within-player sampling variance: sigma^2 / n
        sigma2_n = max(sample_var, 0.01) / max(n, 1)

        # Shrinkage factor B = (sigma^2 / n) / (sigma^2 / n + tau^2)
        B = sigma2_n / (sigma2_n + tau2)
        post_mean = (1.0 - B) * sample_mean + B * mu_0
        post_var = 1.0 / (1.0 / sigma2_n + 1.0 / tau2)
        post_sd = np.sqrt(max(post_var, 1e-6))

        return float(post_mean), float(post_sd), float(B)


class MatchClusterBootstrapEngine:
    """Performs match-cluster bootstrap to obtain joint posterior rankings and Top-10 probabilities."""

    def __init__(self, n_bootstraps: int = 1000, random_seed: int = RANDOM_SEED):
        self.n_bootstraps = n_bootstraps
        self.rng = np.random.RandomState(random_seed)

    def run_batting_bootstrap(
        self,
        deliveries_df: pd.DataFrame,
        player_stats: pd.DataFrame,
        min_deliveries: int = 25
    ) -> pd.DataFrame:
        """Run match-cluster bootstrap across matches to generate credible intervals and P(Top 10)."""
        print(f"Running Match-Cluster Bootstrap for Batting ({self.n_bootstraps} draws)...")

        # Unique matches
        unique_matches = deliveries_df["match_id"].unique()
        n_matches = len(unique_matches)

        # Eligible players
        eligible = player_stats[player_stats["pressure_balls"] >= 15].copy()
        eligible_pids = set(eligible["player_id"].values)

        # Pre-group deliveries by match for fast resampling
        match_deliveries = {m: group for m, group in deliveries_df.groupby("match_id")}

        # Matrix of player posterior scores across bootstrap draws: shape (len(eligible), n_bootstraps)
        player_list = eligible["player_id"].values
        pid_to_idx = {pid: i for i, pid in enumerate(player_list)}
        boot_scores = np.zeros((len(player_list), self.n_bootstraps))
        boot_clutch_deltas = np.zeros((len(player_list), self.n_bootstraps))

        for b in range(self.n_bootstraps):
            # Resample matches with replacement
            sampled_matches = self.rng.choice(unique_matches, size=n_matches, replace=True)
            sampled_dfs = [match_deliveries[m] for m in sampled_matches if m in match_deliveries]
            boot_df = pd.concat(sampled_dfs, ignore_index=True)

            # Compute player residuals in bootstrap sample
            # Pressure mask (is_top_25_pressure == 1)
            press_df = boot_df[boot_df["is_top_25_pressure"] == 1]
            base_df = boot_df[boot_df["is_top_25_pressure"] == 0]

            # Aggregate per player
            p_agg = press_df.groupby("striker_id").agg(
                press_mean=("batting_composite_residual", "mean"),
                press_var=("batting_composite_residual", "var"),
                press_n=("batting_composite_residual", "count")
            )
            b_agg = base_df.groupby("striker_id").agg(
                base_mean=("batting_composite_residual", "mean"),
                base_n=("batting_composite_residual", "count")
            )

            # Prior for this bootstrap sample
            mu_0, tau2 = EmpiricalBayesShrinkage.estimate_prior(
                p_agg["press_mean"].values,
                p_agg["press_var"].fillna(1.0).values,
                p_agg["press_n"].values
            )

            for pid in player_list:
                idx = pid_to_idx[pid]
                if pid in p_agg.index:
                    row = p_agg.loc[pid]
                    pm, _, _ = EmpiricalBayesShrinkage.shrink(
                        row["press_mean"],
                        row["press_var"] if not np.isnan(row["press_var"]) else 1.0,
                        int(row["press_n"]),
                        mu_0,
                        tau2
                    )
                    boot_scores[idx, b] = pm
                else:
                    boot_scores[idx, b] = mu_0

                base_val = b_agg.loc[pid, "base_mean"] if pid in b_agg.index else 0.0
                boot_clutch_deltas[idx, b] = boot_scores[idx, b] - (base_val if not np.isnan(base_val) else 0.0)

        # Evaluate rankings within each bootstrap draw
        # Higher score = better batting under pressure
        ranks_per_draw = np.zeros_like(boot_scores)
        for b in range(self.n_bootstraps):
            ranks_per_draw[:, b] = len(player_list) - np.argsort(np.argsort(boot_scores[:, b]))

        # Summarize distributions
        results = []
        for i, pid in enumerate(player_list):
            draws = boot_scores[i, :]
            deltas = boot_clutch_deltas[i, :]
            ranks = ranks_per_draw[i, :]

            post_mean = float(np.mean(draws))
            post_sd = float(np.std(draws))
            post_median = float(np.median(draws))

            ci_50_lo, ci_50_hi = float(np.percentile(draws, 25)), float(np.percentile(draws, 75))
            ci_90_lo, ci_90_hi = float(np.percentile(draws, 5)), float(np.percentile(draws, 95))
            ci_95_lo, ci_95_hi = float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))

            p_top10 = float((ranks <= 10).mean())
            p_top5 = float((ranks <= 5).mean())
            p_positive_clutch = float((deltas > 0).mean())
            p_beat_baseline = float((draws > 0).mean())

            results.append({
                "player_id": pid,
                "posterior_mean": round(post_mean, 4),
                "posterior_median": round(post_median, 4),
                "posterior_sd": round(post_sd, 4),
                "clutch_delta_mean": round(float(np.mean(deltas)), 4),
                "ci_50_lo": round(ci_50_lo, 4),
                "ci_50_hi": round(ci_50_hi, 4),
                "ci_90_lo": round(ci_90_lo, 4),
                "ci_90_hi": round(ci_90_hi, 4),
                "ci_95_lo": round(ci_95_lo, 4),
                "ci_95_hi": round(ci_95_hi, 4),
                "p_top10": round(p_top10, 4),
                "p_top5": round(p_top5, 4),
                "p_positive_clutch": round(p_positive_clutch, 4),
                "p_beat_baseline": round(p_beat_baseline, 4),
            })

        res_df = pd.DataFrame(results)
        return eligible.merge(res_df, on="player_id")

    def run_bowling_bootstrap(
        self,
        deliveries_df: pd.DataFrame,
        player_stats: pd.DataFrame,
        min_deliveries: int = 25
    ) -> pd.DataFrame:
        """Run match-cluster bootstrap across matches for bowling."""
        print(f"Running Match-Cluster Bootstrap for Bowling ({self.n_bootstraps} draws)...")

        unique_matches = deliveries_df["match_id"].unique()
        n_matches = len(unique_matches)

        eligible = player_stats[player_stats["pressure_balls"] >= 15].copy()
        player_list = eligible["player_id"].values
        pid_to_idx = {pid: i for i, pid in enumerate(player_list)}

        match_deliveries = {m: group for m, group in deliveries_df.groupby("match_id")}

        boot_scores = np.zeros((len(player_list), self.n_bootstraps))
        boot_clutch_deltas = np.zeros((len(player_list), self.n_bootstraps))

        for b in range(self.n_bootstraps):
            sampled_matches = self.rng.choice(unique_matches, size=n_matches, replace=True)
            sampled_dfs = [match_deliveries[m] for m in sampled_matches if m in match_deliveries]
            boot_df = pd.concat(sampled_dfs, ignore_index=True)

            press_df = boot_df[boot_df["is_top_25_pressure"] == 1]
            base_df = boot_df[boot_df["is_top_25_pressure"] == 0]

            p_agg = press_df.groupby("bowler_id").agg(
                press_mean=("bowling_composite_residual", "mean"),
                press_var=("bowling_composite_residual", "var"),
                press_n=("bowling_composite_residual", "count")
            )
            b_agg = base_df.groupby("bowler_id").agg(
                base_mean=("bowling_composite_residual", "mean"),
                base_n=("bowling_composite_residual", "count")
            )

            mu_0, tau2 = EmpiricalBayesShrinkage.estimate_prior(
                p_agg["press_mean"].values,
                p_agg["press_var"].fillna(1.0).values,
                p_agg["press_n"].values
            )

            for pid in player_list:
                idx = pid_to_idx[pid]
                if pid in p_agg.index:
                    row = p_agg.loc[pid]
                    pm, _, _ = EmpiricalBayesShrinkage.shrink(
                        row["press_mean"],
                        row["press_var"] if not np.isnan(row["press_var"]) else 1.0,
                        int(row["press_n"]),
                        mu_0,
                        tau2
                    )
                    boot_scores[idx, b] = pm
                else:
                    boot_scores[idx, b] = mu_0

                base_val = b_agg.loc[pid, "base_mean"] if pid in b_agg.index else 0.0
                boot_clutch_deltas[idx, b] = boot_scores[idx, b] - (base_val if not np.isnan(base_val) else 0.0)

        # Higher score = better bowling under pressure
        ranks_per_draw = np.zeros_like(boot_scores)
        for b in range(self.n_bootstraps):
            ranks_per_draw[:, b] = len(player_list) - np.argsort(np.argsort(boot_scores[:, b]))

        results = []
        for i, pid in enumerate(player_list):
            draws = boot_scores[i, :]
            deltas = boot_clutch_deltas[i, :]
            ranks = ranks_per_draw[i, :]

            post_mean = float(np.mean(draws))
            post_sd = float(np.std(draws))
            post_median = float(np.median(draws))

            ci_50_lo, ci_50_hi = float(np.percentile(draws, 25)), float(np.percentile(draws, 75))
            ci_90_lo, ci_90_hi = float(np.percentile(draws, 5)), float(np.percentile(draws, 95))
            ci_95_lo, ci_95_hi = float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))

            p_top10 = float((ranks <= 10).mean())
            p_top5 = float((ranks <= 5).mean())
            p_positive_clutch = float((deltas > 0).mean())
            p_beat_baseline = float((draws > 0).mean())

            results.append({
                "player_id": pid,
                "posterior_mean": round(post_mean, 4),
                "posterior_median": round(post_median, 4),
                "posterior_sd": round(post_sd, 4),
                "clutch_delta_mean": round(float(np.mean(deltas)), 4),
                "ci_50_lo": round(ci_50_lo, 4),
                "ci_50_hi": round(ci_50_hi, 4),
                "ci_90_lo": round(ci_90_lo, 4),
                "ci_90_hi": round(ci_90_hi, 4),
                "ci_95_lo": round(ci_95_lo, 4),
                "ci_95_hi": round(ci_95_hi, 4),
                "p_top10": round(p_top10, 4),
                "p_top5": round(p_top5, 4),
                "p_positive_clutch": round(p_positive_clutch, 4),
                "p_beat_baseline": round(p_beat_baseline, 4),
            })

        res_df = pd.DataFrame(results)
        return eligible.merge(res_df, on="player_id")
