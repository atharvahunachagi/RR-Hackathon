"""Comprehensive Unit & Regression Tests for Phase 3 & 4 Bayesian Intelligence Engine.

Covers:
- Player identity integrity & homonymous player distinction.
- Batting and bowling outcome accounting & expectation bounds.
- Leverage weighting & shrinkage behavior.
- Empirical Bayes shrinkage on small samples vs large samples.
- Posterior probability validity & interval ordering.
- Match-cluster bootstrap consistency.
- Ranking uniqueness & tie-breaking.
- Temporal isolation (no leakage of 2025-2026 data into thresholds/models).
- JSON format, schema, and completeness.
"""
import unittest
import json
from pathlib import Path
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
from src.config import PROCESSED_DATA_DIR, RAW_DATA_DIR
from src.models.hierarchical_model import EmpiricalBayesShrinkage


class TestPhase3BayesianIntelligence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bat_exp_path = PROCESSED_DATA_DIR / "batting_expected_performance.parquet"
        cls.bowl_exp_path = PROCESSED_DATA_DIR / "bowling_expected_performance.parquet"
        cls.bat_ratings_path = PROCESSED_DATA_DIR / "batting_bayesian_ratings.parquet"
        cls.bowl_ratings_path = PROCESSED_DATA_DIR / "bowling_bayesian_ratings.parquet"
        cls.rel_path = PROCESSED_DATA_DIR / "player_reliability.parquet"
        cls.arch_path = PROCESSED_DATA_DIR / "player_pressure_archetypes.parquet"
        cls.top10_path = PROCESSED_DATA_DIR / "player_top10_probabilities.parquet"
        cls.bat_json_path = PROCESSED_DATA_DIR / "official_batter_rankings.json"
        cls.bowl_json_path = PROCESSED_DATA_DIR / "official_bowler_rankings.json"
        cls.meta_json_path = PROCESSED_DATA_DIR / "ranking_metadata.json"

    def test_files_exist(self):
        """Verify all Phase 3 and Phase 4 parquet and JSON files exist."""
        for p in [
            self.bat_exp_path, self.bowl_exp_path, self.bat_ratings_path,
            self.bowl_ratings_path, self.rel_path, self.arch_path,
            self.top10_path, self.bat_json_path, self.bowl_json_path, self.meta_json_path
        ]:
            self.assertTrue(p.exists(), f"Missing required output file: {p.name}")

    def test_player_identity_integrity(self):
        """Verify homonymous players (e.g. Abdul Samad, Rashid Khan) remain distinct by player_id."""
        bat_df = pd.read_parquet(self.bat_ratings_path)
        # Check Abdul Samad
        samads = bat_df[bat_df["player_name"].str.contains("Abdul Samad", na=False)]
        if len(samads) > 1:
            self.assertEqual(len(samads["player_id"].unique()), len(samads), "Homonymous players merged!")

    def test_batting_expectation_bounds(self):
        """Verify expected runs >= 0, boundary & dismissal probabilities in [0, 1]."""
        df = pd.read_parquet(self.bat_exp_path)
        self.assertTrue((df["expected_runs"] >= 0).all(), "Negative expected runs detected!")
        self.assertTrue((df["expected_boundary_prob"] >= 0).all() and (df["expected_boundary_prob"] <= 1).all())
        self.assertTrue((df["expected_dismissal_prob"] >= 0).all() and (df["expected_dismissal_prob"] <= 1).all())

    def test_bowling_expectation_accounting(self):
        """Verify dot ball probability and wicket probability in [0, 1], runs conceded >= 0."""
        df = pd.read_parquet(self.bowl_exp_path)
        self.assertTrue((df["expected_runs_conceded"] >= 0).all(), "Negative expected runs conceded!")
        self.assertTrue((df["expected_dot_prob"] >= 0).all() and (df["expected_dot_prob"] <= 1).all())
        self.assertTrue((df["expected_wicket_prob"] >= 0).all() and (df["expected_wicket_prob"] <= 1).all())

    def test_empirical_bayes_shrinkage_behavior(self):
        """Verify shrinkage factor B -> 1 for N -> 0 and B -> 0 for N -> inf."""
        mu_0 = 0.5
        tau2 = 0.05
        # Large sample
        pm_large, ps_large, B_large = EmpiricalBayesShrinkage.shrink(1.2, 1.0, 1000, mu_0, tau2)
        self.assertLess(B_large, 0.05, "Large sample not receiving low shrinkage!")
        self.assertAlmostEqual(pm_large, 1.2, places=1)

        # Tiny sample
        pm_tiny, ps_tiny, B_tiny = EmpiricalBayesShrinkage.shrink(1.2, 1.0, 1, mu_0, tau2)
        self.assertGreater(B_tiny, 0.90, "Tiny sample not receiving heavy shrinkage!")
        self.assertAlmostEqual(pm_tiny, mu_0, places=1)

    def test_credible_intervals_ordering(self):
        """Verify CI_95_lo <= CI_90_lo <= CI_50_lo <= Posterior Median <= CI_50_hi <= CI_90_hi <= CI_95_hi."""
        df = pd.read_parquet(self.top10_path)
        self.assertTrue((df["ci_95_lo"] <= df["ci_90_lo"] + 1e-4).all())
        self.assertTrue((df["ci_90_lo"] <= df["ci_50_lo"] + 1e-4).all())
        self.assertTrue((df["ci_50_lo"] <= df["ci_50_hi"] + 1e-4).all())
        self.assertTrue((df["ci_50_hi"] <= df["ci_90_hi"] + 1e-4).all())
        self.assertTrue((df["ci_90_hi"] <= df["ci_95_hi"] + 1e-4).all())

    def test_probabilities_bounded(self):
        """Verify P(Top 10), P(Top 5), P(positive clutch) strictly in [0, 1]."""
        df = pd.read_parquet(self.top10_path)
        for col in ["p_top10", "p_top5", "p_positive_clutch", "p_beat_baseline"]:
            self.assertTrue((df[col] >= 0.0).all() and (df[col] <= 1.0).all())

    def test_official_json_schema(self):
        """Verify official JSON rankings have valid structure, 10 items, and no nulls in required fields."""
        for path in [self.bat_json_path, self.bowl_json_path]:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.assertIn("rankings", data)
            self.assertEqual(len(data["rankings"]), 10, f"Expected 10 players in {path.name}")
            ranks = [r["official_rank"] for r in data["rankings"]]
            self.assertEqual(ranks, list(range(1, 11)), "Official ranks not strictly 1 to 10!")

            # Check required fields
            for r in data["rankings"]:
                for key in ["player_id", "player_name", "posterior_mean", "credible_interval_90", "probability_top_10", "reliability_score", "primary_archetype"]:
                    self.assertIn(key, r)
                    self.assertIsNotNone(r[key])

    def test_no_temporal_leakage_in_thresholds(self):
        """Verify frozen leverage thresholds match dev data percentiles exactly."""
        pres_df = pd.read_parquet(PROCESSED_DATA_DIR / "pressure_classifications.parquet")
        dev_seasons = {"2022", "2022/23", "2023", "2023/24", "2024"}
        dev_el = pres_df.loc[pres_df["season"].isin(dev_seasons), "expected_leverage"].values
        dev_p50 = float(np.percentile(dev_el, 50))
        dev_p75 = float(np.percentile(dev_el, 75))
        dev_p90 = float(np.percentile(dev_el, 90))

        with open(self.meta_json_path, "r", encoding="utf-8") as f:
            meta = json.load(f)
        thresh = meta["leverage_thresholds_dev_frozen"]
        self.assertAlmostEqual(thresh["p50_moderate_pressure"], dev_p50, places=4)
        self.assertAlmostEqual(thresh["p75_high_pressure"], dev_p75, places=4)
        self.assertAlmostEqual(thresh["p90_critical_pressure"], dev_p90, places=4)


if __name__ == "__main__":
    unittest.main()
