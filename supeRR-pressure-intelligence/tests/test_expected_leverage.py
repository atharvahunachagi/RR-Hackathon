"""Automated unit tests for Expected Leverage Model."""
import sys
import unittest
from pathlib import Path
import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PROCESSED_DATA_DIR


class TestExpectedLeverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = PROCESSED_DATA_DIR / "expected_leverage.parquet"
        cls.df = pd.read_parquet(path)
        states_path = PROCESSED_DATA_DIR / "match_states.parquet"
        cls.states = pd.read_parquet(states_path)
        cls.merged = pd.concat([cls.states, cls.df[["expected_leverage"]]], axis=1)

    def test_row_count(self):
        """Verify leverage calculated for all 200,999 deliveries."""
        self.assertEqual(len(self.df), 200999)

    def test_non_negative_leverage(self):
        """Verify expected leverage is strictly non-negative."""
        self.assertTrue((self.df["expected_leverage"] >= 0.0).all())

    def test_no_null_or_infinite(self):
        """Verify zero null or infinite values."""
        self.assertEqual(self.df["expected_leverage"].isna().sum(), 0)
        self.assertTrue(np.isfinite(self.df["expected_leverage"]).all())

    def test_close_chase_leverage_gradient(self):
        """Verify that in competitive chases (2nd inn, close score), death overs exhibit elevated leverage."""
        close_chase = self.merged[
            (self.merged["innings"] == 2) & 
            (self.merged["runs_required"] <= 45) & 
            (self.merged["runs_required"] > 0)
        ]
        pp_chase = close_chase[close_chase["innings_phase"] == "Powerplay"]["expected_leverage"].mean()
        death_chase = close_chase[close_chase["innings_phase"] == "Death"]["expected_leverage"].mean()
        print(f"Close Chase Mean EL Powerplay: {pp_chase:.4f} vs Death: {death_chase:.4f}")
        self.assertGreater(death_chase, pp_chase)


if __name__ == "__main__":
    unittest.main()
