"""Automated unit tests for Pressure Classification."""
import sys
import unittest
from pathlib import Path
import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PROCESSED_DATA_DIR


class TestPressureClassification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = PROCESSED_DATA_DIR / "pressure_classifications.parquet"
        cls.df = pd.read_parquet(path)

    def test_row_count(self):
        """Verify pressure classifications exist for all 200,999 deliveries."""
        self.assertEqual(len(self.df), 200999)

    def test_tier_distribution(self):
        """Verify empirical percentile proportions match definitions."""
        top_10_share = self.df["is_top_10_pressure"].mean()
        top_25_share = self.df["is_top_25_pressure"].mean()
        top_50_share = self.df["is_top_50_pressure"].mean()

        self.assertAlmostEqual(top_10_share, 0.10, delta=0.01)
        self.assertAlmostEqual(top_25_share, 0.25, delta=0.01)
        self.assertAlmostEqual(top_50_share, 0.50, delta=0.01)

    def test_no_null_tiers(self):
        """Verify zero null pressure tiers or percentiles."""
        self.assertEqual(self.df["pressure_tier"].isna().sum(), 0)
        self.assertEqual(self.df["leverage_percentile"].isna().sum(), 0)

    def test_percentile_monotonicity(self):
        """Verify leverage percentile is monotonically non-decreasing with expected leverage."""
        sample = self.df.sample(n=1000, random_state=42).sort_values(by="expected_leverage")
        self.assertTrue(sample["leverage_percentile"].is_monotonic_increasing)


if __name__ == "__main__":
    unittest.main()
