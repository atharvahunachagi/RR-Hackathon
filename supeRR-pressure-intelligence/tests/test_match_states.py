"""Automated unit tests for Match State Reconstruction."""
import sys
import unittest
from pathlib import Path
import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PROCESSED_DATA_DIR
from src.analytics.match_state import MatchStateEngine


class TestMatchStateReconstruction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = PROCESSED_DATA_DIR / "match_states.parquet"
        if not path.exists():
            engine = MatchStateEngine()
            cls.df = engine.build_match_states()
            engine.save_match_states(cls.df)
        else:
            cls.df = pd.read_parquet(path)

    def test_total_delivery_count(self):
        """Verify that exactly 200,999 delivery states exist."""
        self.assertEqual(len(self.df), 200999)

    def test_pre_delivery_initial_state(self):
        """Verify that for every innings, delivery sequence 1 starts at 0 runs, 0 wickets, 0 legal balls."""
        first_balls = self.df[self.df["delivery_sequence"] == 1]
        self.assertTrue((first_balls["current_score"] == 0).all())
        self.assertTrue((first_balls["wickets_lost"] == 0).all())
        self.assertTrue((first_balls["legal_balls_bowled"] == 0).all())
        self.assertTrue((first_balls["wickets_remaining"] == 10).all())

    def test_illegal_deliveries_do_not_consume_legal_balls(self):
        """Verify that wides and no-balls do not increment legal_balls_bowled."""
        # Find deliveries that are illegal (wides, oversteps, other, penalty)
        illegal_mask = self.df["is_legal_ball"] == False
        illegal_deliveries = self.df[illegal_mask]
        
        # In post-state, post_legal_balls_bowled should equal legal_balls_bowled
        self.assertTrue(
            (illegal_deliveries["post_legal_balls_bowled"] == illegal_deliveries["legal_balls_bowled"]).all()
        )

    def test_legal_deliveries_increment_balls(self):
        """Verify that legal deliveries increment legal_balls_bowled by exactly 1."""
        legal_deliveries = self.df[self.df["is_legal_ball"] == True]
        self.assertTrue(
            (legal_deliveries["post_legal_balls_bowled"] == legal_deliveries["legal_balls_bowled"] + 1).all()
        )

    def test_score_and_wickets_state_transitions(self):
        """Verify post_score and post_wickets reconcile exactly with delivery actuals."""
        self.assertTrue(
            (self.df["post_score"] == self.df["current_score"] + self.df["total_delivery_runs"]).all()
        )
        expected_post_wkts = self.df["wickets_lost"] + self.df["is_wicket"].astype(int)
        self.assertTrue(
            (self.df["post_wickets_lost"] == expected_post_wkts).all()
        )

    def test_second_innings_target_and_runs_required(self):
        """Verify second innings target and runs required formulas."""
        inn2 = self.df[self.df["innings"] == 2]
        self.assertTrue((inn2["target"].notna()).all())
        expected_req = np.maximum(0, inn2["target"] - inn2["current_score"])
        self.assertTrue((inn2["runs_required"] == expected_req).all())


if __name__ == "__main__":
    unittest.main()
