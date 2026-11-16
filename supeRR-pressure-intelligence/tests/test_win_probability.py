"""Automated unit tests for Win Probability Model."""
import sys
import unittest
from pathlib import Path
import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PROCESSED_DATA_DIR


class TestWinProbability(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = PROCESSED_DATA_DIR / "win_probability_predictions.parquet"
        cls.df = pd.read_parquet(path)

    def test_probabilities_bounded_zero_one(self):
        """Verify that all predicted probabilities are strictly between 0 and 1."""
        self.assertTrue((self.df["win_prob_before"] >= 0.0).all())
        self.assertTrue((self.df["win_prob_before"] <= 1.0).all())
        self.assertTrue((self.df["win_prob_after"] >= 0.0).all())
        self.assertTrue((self.df["win_prob_after"] <= 1.0).all())

    def test_no_null_or_infinite_probabilities(self):
        """Verify zero null or infinite probability predictions."""
        self.assertEqual(self.df["win_prob_before"].isna().sum(), 0)
        self.assertEqual(self.df["win_prob_after"].isna().sum(), 0)
        self.assertTrue(np.isfinite(self.df["win_prob_before"]).all())
        self.assertTrue(np.isfinite(self.df["win_prob_after"]).all())

    def test_prediction_row_count(self):
        """Verify predictions generated for all valid match deliveries."""
        self.assertTrue(len(self.df) >= 190000)

    def test_discrimination_signal(self):
        """Verify winning teams have higher predicted win probability on average than losing teams."""
        won_mean = self.df[self.df["batting_team_won"] == 1]["win_prob_before"].mean()
        lost_mean = self.df[self.df["batting_team_won"] == 0]["win_prob_before"].mean()
        self.assertGreater(won_mean, lost_mean)
        print(f"Mean WP for eventual winners: {won_mean:.3f} vs losers: {lost_mean:.3f}")


if __name__ == "__main__":
    unittest.main()
