"""Expected Leverage Engine for SupeRR Pressure Intelligence."""
import sys
from pathlib import Path
from typing import Dict, Tuple, List, Optional
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PROCESSED_DATA_DIR
from src.models.outcome_probabilities import (
    OutcomeProbabilityEngine, OUTCOMES, OUTCOME_DELTAS
)
from src.models.win_probability import WinProbabilityEngine


class ExpectedLeverageEngine:
    def __init__(self):
        self.outcome_engine = OutcomeProbabilityEngine()
        self.outcome_engine.fit_from_training_data()
        self.wp_engine = WinProbabilityEngine()
        self.wp_engine.train_final_models()

    def compute_expected_leverage(self, states_df: pd.DataFrame, wp_before: np.ndarray) -> np.ndarray:
        """Compute vectorized Expected Leverage EL_t for all deliveries."""
        print(f"Calculating Expected Leverage across {len(states_df):,} deliveries...")
        n_samples = len(states_df)
        expected_leverage = np.zeros(n_samples, dtype=np.float64)

        # Pre-extract numpy arrays for fast calculation
        innings = states_df["innings"].values
        phases = states_df["innings_phase"].values
        w_lost = states_df["wickets_lost"].values
        w_rem = states_df["wickets_remaining"].values
        b_rem = states_df["legal_balls_remaining"].values
        b_bowled = states_df["legal_balls_bowled"].values
        scores = states_df["current_score"].values
        targets = states_df["target"].fillna(0).values
        runs_req = states_df["runs_required"].fillna(0).values
        is_knockouts = states_df["is_knockout"].values
        is_ipls = states_df["is_ipl"].values

        # Precompute outcome probability array of shape (n_samples, len(OUTCOMES))
        w_tiers = np.array([self.outcome_engine.get_wickets_tier(w) for w in w_lost])
        outcome_prob_matrix = np.zeros((n_samples, len(OUTCOMES)), dtype=np.float64)
        group_keys = list(zip(innings, phases, w_tiers))
        unique_keys = set(group_keys)
        key_to_probs = {}
        for k in unique_keys:
            inn_k, phase_k, wt_k = k
            p_dict = self.outcome_engine.get_outcome_probabilities(inn_k, phase_k, 0 if wt_k == "0-2" else (4 if wt_k == "3-5" else 7))
            key_to_probs[k] = np.array([p_dict.get(o, 0.0) for o in OUTCOMES], dtype=np.float64)

        for i, k in enumerate(group_keys):
            outcome_prob_matrix[i, :] = key_to_probs[k]

        # Loop over distinct outcomes and evaluate hypothetical states in batch
        for o_idx, o in enumerate(OUTCOMES):
            delta_r, delta_b, delta_w = OUTCOME_DELTAS[o]

            # Construct hypothetical next states
            hyp_score = scores + delta_r
            hyp_w_rem = np.maximum(0, w_rem - delta_w)
            hyp_w_lost = w_lost + delta_w
            hyp_b_rem = np.maximum(0, b_rem - delta_b)
            hyp_b_bowled = b_bowled + delta_b

            hyp_crr = np.where(hyp_b_bowled > 0, np.round((hyp_score * 6.0) / hyp_b_bowled, 2), 0.0)
            hyp_req = np.maximum(0, targets - hyp_score)
            hyp_rrr = np.where(
                hyp_b_rem > 0,
                np.round((hyp_req * 6.0) / hyp_b_rem, 2),
                np.where(hyp_req > 0, 36.0, 0.0)
            )

            # Projected 1st innings score for hyp state
            w_proj = hyp_b_bowled / (hyp_b_bowled + 30.0)
            rate_proj = w_proj * hyp_crr + (1 - w_proj) * 8.5
            hyp_proj = np.round(hyp_score + (hyp_b_rem / 6.0) * rate_proj, 1)

            # Build hypothetical state DataFrame for WP prediction
            hyp_df = pd.DataFrame({
                "innings": innings,
                "current_score": hyp_score,
                "legal_balls_remaining": hyp_b_rem,
                "wickets_remaining": hyp_w_rem,
                "current_run_rate": hyp_crr,
                "projected_final_score": hyp_proj,
                "legal_balls_bowled": hyp_b_bowled,
                "wickets_lost": hyp_w_lost,
                "runs_required": hyp_req,
                "required_run_rate": hyp_rrr,
                "target": targets,
                "is_knockout": is_knockouts,
                "is_ipl": is_ipls
            })

            # Predict hypothetical win probability
            wp_hyp = self.wp_engine.predict_win_probability(hyp_df)

            # Absolute WP swing
            delta_wp = np.abs(wp_hyp - wp_before)

            # Retrieve precomputed probability P(o | S_t) for each delivery
            p_o = outcome_prob_matrix[:, o_idx]

            expected_leverage += p_o * delta_wp

        print(f"Expected Leverage calculated. Mean EL: {np.mean(expected_leverage):.4f}, Max EL: {np.max(expected_leverage):.4f}")
        return np.maximum(0.0, expected_leverage)

    def generate_and_save_leverage(self) -> Path:
        """Run expected leverage pipeline and save to Parquet."""
        states_df = pd.read_parquet(PROCESSED_DATA_DIR / "match_states.parquet")
        states_df["is_ipl"] = states_df["comp_name"].str.contains("IPL|Indian Premier League", case=False, na=False).astype(int)
        states_df["is_knockout"] = states_df["is_knockout"].astype(int)

        wp_preds_df = pd.read_parquet(PROCESSED_DATA_DIR / "win_probability_predictions.parquet")
        wp_before = wp_preds_df["win_prob_before"].values

        el = self.compute_expected_leverage(states_df, wp_before)

        out_df = pd.DataFrame({
            "match_id": states_df["match_id"].values,
            "innings": states_df["innings"].values,
            "overid": states_df["overid"].values,
            "over_ball_num": states_df["over_ball_num"].values,
            "innings_ball_num": states_df["innings_ball_num"].values,
            "expected_leverage": np.round(el, 5)
        })

        out_path = PROCESSED_DATA_DIR / "expected_leverage.parquet"
        out_df.to_parquet(out_path, index=False)
        print(f"Saved expected leverage to: {out_path} ({out_path.stat().st_size / (1024*1024):.2f} MB)")
        return out_path


if __name__ == "__main__":
    eng = ExpectedLeverageEngine()
    eng.generate_and_save_leverage()
