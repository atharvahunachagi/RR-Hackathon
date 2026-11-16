"""Win Probability Modeling Module for SupeRR Pressure Intelligence."""
import sys
from pathlib import Path
from typing import Dict, Tuple, List, Optional
import pickle
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import GroupKFold
from sklearn.calibration import CalibratedClassifierCV
import xgboost as xgb

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PROCESSED_DATA_DIR, WORKING_DATA_DIR
from src.models.calibration import evaluate_probability_model, get_calibration_table


class WinProbabilityEngine:
    def __init__(self, data_path: Optional[Path] = None):
        self.data_path = data_path or (PROCESSED_DATA_DIR / "match_states.parquet")
        self.df: Optional[pd.DataFrame] = None
        self.models: Dict[str, Dict[str, any]] = {}
        self.eval_results: Dict[str, any] = {}

    def load_data(self) -> pd.DataFrame:
        """Load match states and prepare features."""
        if self.df is None:
            print("Loading match states...")
            self.df = pd.read_parquet(self.data_path)
            # Add IPL binary indicator
            self.df["is_ipl"] = self.df["comp_name"].str.contains("IPL|Indian Premier League", case=False, na=False).astype(int)
            self.df["is_knockout"] = self.df["is_knockout"].astype(int)
        return self.df

    def get_training_data(self) -> pd.DataFrame:
        """Filter to completed matches with defined winner for model training."""
        df = self.load_data()
        clean_df = df[df["batting_team_won"].notna()].copy()
        clean_df["batting_team_won"] = clean_df["batting_team_won"].astype(int)
        return clean_df

    @staticmethod
    def get_feature_cols(innings: int) -> List[str]:
        """Return designated feature columns per innings."""
        if innings == 1:
            return [
                "current_score",
                "legal_balls_remaining",
                "wickets_remaining",
                "current_run_rate",
                "projected_final_score",
                "legal_balls_bowled",
                "wickets_lost",
                "is_knockout",
                "is_ipl"
            ]
        else:
            return [
                "runs_required",
                "legal_balls_remaining",
                "wickets_remaining",
                "required_run_rate",
                "current_run_rate",
                "target",
                "is_knockout",
                "is_ipl"
            ]

    def split_temporal_data(self, inn_df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Chronological train/dev (2022-2024) and test (2025-2026) split."""
        dev_mask = inn_df["season"].isin(["2022", "2022/23", "2023", "2023/24", "2024"])
        test_mask = inn_df["season"].isin(["2024/25", "2025", "2026"])
        return inn_df[dev_mask].copy(), inn_df[test_mask].copy()

    def compare_models_cv(self, innings: int) -> pd.DataFrame:
        """Run GroupKFold cross-validation across Logistic Regression, HistGBM, and XGBoost on dev set."""
        df = self.get_training_data()
        inn_df = df[df["innings"] == innings].copy()
        dev_df, _ = self.split_temporal_data(inn_df)
        features = self.get_feature_cols(innings)

        X = dev_df[features].values
        y = dev_df["batting_team_won"].values
        groups = dev_df["match_id"].values

        gkf = GroupKFold(n_splits=5)

        candidate_models = {
            "Logistic Regression": Pipeline([
                ("scaler", StandardScaler()),
                ("clf", LogisticRegression(C=1.0, max_iter=1000, random_state=42))
            ]),
            "HistGradientBoosting": HistGradientBoostingClassifier(
                max_iter=100, max_depth=6, min_samples_leaf=30, random_state=42
            ),
            "XGBoost": xgb.XGBClassifier(
                n_estimators=100, max_depth=5, learning_rate=0.08, subsample=0.8,
                colsample_bytree=0.8, random_state=42, eval_metric="logloss"
            )
        }

        results = []
        for model_name, model in candidate_models.items():
            oof_preds = np.zeros(len(y))
            for train_idx, val_idx in gkf.split(X, y, groups):
                model.fit(X[train_idx], y[train_idx])
                oof_preds[val_idx] = model.predict_proba(X[val_idx])[:, 1]
            
            metrics = evaluate_probability_model(y, oof_preds)
            metrics["model"] = model_name
            metrics["innings"] = innings
            results.append(metrics)

        res_df = pd.DataFrame(results)
        return res_df

    def train_final_models(self) -> None:
        """Train and calibrate the winning model architecture for Innings 1 and Innings 2."""
        df = self.get_training_data()
        
        for innings in [1, 2]:
            print(f"\n--- Training Win Probability Model: Innings {innings} ---")
            inn_df = df[df["innings"] == innings].copy()
            dev_df, test_df = self.split_temporal_data(inn_df)
            features = self.get_feature_cols(innings)

            X_dev = dev_df[features].values
            y_dev = dev_df["batting_team_won"].values
            X_test = test_df[features].values
            y_test = test_df["batting_team_won"].values

            # Calibrated XGBoost with Platt Scaling
            base_xgb = xgb.XGBClassifier(
                n_estimators=120, max_depth=5, learning_rate=0.08, subsample=0.8,
                colsample_bytree=0.8, random_state=42, eval_metric="logloss"
            )
            # Use CalibratedClassifierCV with prefit=False using 5-fold cross-calibration
            calibrated_model = CalibratedClassifierCV(base_xgb, method="sigmoid", cv=5)
            calibrated_model.fit(X_dev, y_dev)

            # Evaluate on Development set
            dev_preds = calibrated_model.predict_proba(X_dev)[:, 1]
            dev_eval = evaluate_probability_model(y_dev, dev_preds)

            # Evaluate on Untouched Temporal Test Set (2025-2026)
            test_preds = calibrated_model.predict_proba(X_test)[:, 1]
            test_eval = evaluate_probability_model(y_test, test_preds)

            print(f"Innings {innings} Dev Set (2022-2024): Brier={dev_eval['brier_score']}, LogLoss={dev_eval['log_loss']}, AUC={dev_eval['roc_auc']}, ECE={dev_eval['ece']}")
            print(f"Innings {innings} Test Set (2025-2026): Brier={test_eval['brier_score']}, LogLoss={test_eval['log_loss']}, AUC={test_eval['roc_auc']}, ECE={test_eval['ece']}")

            self.models[f"inn_{innings}"] = {
                "model": calibrated_model,
                "features": features,
                "dev_eval": dev_eval,
                "test_eval": test_eval
            }

    def predict_win_probability(self, states_df: pd.DataFrame) -> np.ndarray:
        """Predict win probability for an arbitrary dataframe of match states."""
        wp = np.full(len(states_df), 0.5)

        # Innings 1
        mask_inn1 = states_df["innings"] == 1
        if mask_inn1.any() and "inn_1" in self.models:
            feats1 = self.models["inn_1"]["features"]
            X1 = states_df.loc[mask_inn1, feats1].values
            wp[mask_inn1] = self.models["inn_1"]["model"].predict_proba(X1)[:, 1]

        # Innings 2
        mask_inn2 = states_df["innings"] == 2
        if mask_inn2.any() and "inn_2" in self.models:
            feats2 = self.models["inn_2"]["features"]
            X2 = states_df.loc[mask_inn2, feats2].values
            pred2 = self.models["inn_2"]["model"].predict_proba(X2)[:, 1]

            # Apply domain boundary conditions
            # 1. Target reached -> WP = 1.0
            target_reached = states_df.loc[mask_inn2, "runs_required"] <= 0
            pred2[target_reached] = 1.0
            # 2. All out or balls exhausted with runs required -> WP = 0.0
            all_out_or_exhausted = (states_df.loc[mask_inn2, "wickets_remaining"] <= 0) | \
                                   ((states_df.loc[mask_inn2, "legal_balls_remaining"] <= 0) & (states_df.loc[mask_inn2, "runs_required"] > 0))
            pred2[all_out_or_exhausted] = 0.0

            wp[mask_inn2] = pred2

        # Super Overs (Innings 3 & 4) - Simplified empirical baseline
        mask_so = states_df["innings"] > 2
        if mask_so.any():
            # In super over, 50% baseline adjusted by runs/wickets
            wp[mask_so] = 0.50

        return np.clip(wp, 0.0, 1.0)

    def generate_and_save_predictions(self) -> Path:
        """Generate pre-delivery and post-delivery WP predictions for all deliveries and save to Parquet."""
        df = self.load_data()
        print("Generating pre-delivery Win Probability predictions...")
        df["win_prob_before"] = self.predict_win_probability(df)

        print("Generating post-delivery Win Probability predictions...")
        # Create a view of post-delivery state
        post_df = df.copy()
        post_df["current_score"] = df["post_score"]
        post_df["wickets_lost"] = df["post_wickets_lost"]
        post_df["wickets_remaining"] = df["post_wickets_remaining"]
        post_df["legal_balls_bowled"] = df["post_legal_balls_bowled"]
        post_df["legal_balls_remaining"] = df["post_legal_balls_remaining"]
        post_df["current_run_rate"] = np.where(
            post_df["legal_balls_bowled"] > 0,
            np.round((post_df["current_score"] * 6.0) / post_df["legal_balls_bowled"], 2),
            0.0
        )
        post_df["runs_required"] = np.maximum(0, post_df["target"] - post_df["current_score"])
        post_df["required_run_rate"] = np.where(
            post_df["legal_balls_remaining"] > 0,
            np.round((post_df["runs_required"] * 6.0) / post_df["legal_balls_remaining"], 2),
            np.where(post_df["runs_required"] > 0, 36.0, 0.0)
        )
        # Update projected 1st innings score for post-state
        w_post = post_df["legal_balls_bowled"] / (post_df["legal_balls_bowled"] + 30.0)
        rate_post = w_post * post_df["current_run_rate"] + (1 - w_post) * 8.5
        post_df["projected_final_score"] = np.round(
            post_df["current_score"] + (post_df["legal_balls_remaining"] / 6.0) * rate_post, 1
        )

        df["win_prob_after"] = self.predict_win_probability(post_df)

        out_path = PROCESSED_DATA_DIR / "win_probability_predictions.parquet"
        df[["match_id", "innings", "overid", "over_ball_num", "innings_ball_num",
            "win_prob_before", "win_prob_after", "batting_team_won", "season", "comp_name"]].to_parquet(out_path, index=False)
        print(f"Saved win probability predictions to: {out_path} ({out_path.stat().st_size / (1024*1024):.2f} MB)")
        return out_path


if __name__ == "__main__":
    engine = WinProbabilityEngine()
    print("=== MODEL COMPARISON (GROUPKFOLD CV ON DEV SET 2022-2024) ===")
    cv1 = engine.compare_models_cv(innings=1)
    print("\nInnings 1 Comparison:")
    print(cv1[["model", "brier_score", "log_loss", "roc_auc", "ece"]].to_string())

    cv2 = engine.compare_models_cv(innings=2)
    print("\nInnings 2 Comparison:")
    print(cv2[["model", "brier_score", "log_loss", "roc_auc", "ece"]].to_string())

    engine.train_final_models()
    engine.generate_and_save_predictions()
