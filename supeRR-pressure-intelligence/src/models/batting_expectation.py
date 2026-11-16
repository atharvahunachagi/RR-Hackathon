"""Batting Expectation Model for SupeRR Pressure Intelligence — Phase 3.

Fits context-only XGBoost models (no player identity features) to predict:
  - expected_runs        : expected batter runs on a delivery
  - expected_boundary_prob : probability of hitting a boundary (4 or 6)
  - expected_dismissal_prob: probability of batter dismissal

Trained on dev seasons (2022-2024) only. Predictions generated for all deliveries.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold
from sklearn.metrics import brier_score_loss, mean_absolute_error
from xgboost import XGBClassifier, XGBRegressor

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PROCESSED_DATA_DIR, RANDOM_SEED

DEV_SEASONS = {"2022", "2022/23", "2023", "2023/24", "2024"}

# Context features — deliberately exclude player IDs to prevent identity leakage
BATTING_FEATURES = [
    "innings",
    "overid",
    "over_ball_num",
    "legal_balls_remaining",
    "wickets_remaining",
    "current_run_rate",
    "required_run_rate",
    "runs_required",
    "target",
    "projected_final_score",
    "innings_phase_enc",
    "is_knockout",
    "batting_type_enc",
    "bowling_type_enc",
    "pace_or_spin_enc",
    "expected_leverage",
    "comp_name_enc",
    "season_enc",
]


class BattingExpectationModel:
    """Context-aware batting expectation model (no player identity features)."""

    def __init__(self):
        self.states_path = PROCESSED_DATA_DIR / "match_states.parquet"
        self.leverage_path = PROCESSED_DATA_DIR / "expected_leverage.parquet"
        self.models = {}
        self.cv_scores = {}
        self.feature_importances = {}

    def _load_and_prepare(self) -> pd.DataFrame:
        """Load and merge match states with leverage; engineer features."""
        ms = pd.read_parquet(self.states_path)
        el = pd.read_parquet(self.leverage_path)
        df = ms.copy()
        df["expected_leverage"] = el["expected_leverage"].values

        # Only model legal deliveries (wides/no-balls excluded from batter outcomes)
        df = df[df["is_legal_ball"]].copy()

        # Encode categorical features
        df["innings_phase_enc"] = df["innings_phase"].map(
            {"Powerplay": 0, "Middle": 1, "Death": 2}
        ).fillna(1).astype(int)

        df["batting_type_enc"] = df["batting_type"].map(
            {"Right": 0, "Left": 1}
        ).fillna(0).astype(int)

        df["bowling_type_enc"] = df["bowling_type"].map(
            {"Right-arm": 0, "Left-arm": 1}
        ).fillna(0).astype(int)

        df["pace_or_spin_enc"] = df["pace_or_spin"].map(
            {"Pace": 0, "Spin": 1}
        ).fillna(0).astype(int)

        # Encode competition
        comp_map = {c: i for i, c in enumerate(df["comp_name"].dropna().unique())}
        df["comp_name_enc"] = df["comp_name"].map(comp_map).fillna(-1).astype(int)

        # Encode season ordinal
        season_order = ["2022", "2022/23", "2023", "2023/24", "2024", "2024/25", "2025", "2026"]
        season_map = {s: i for i, s in enumerate(season_order)}
        df["season_enc"] = df["season"].map(season_map).fillna(len(season_order)).astype(int)

        # Fill missing numerics
        df["required_run_rate"] = df["required_run_rate"].fillna(0.0)
        df["runs_required"] = df["runs_required"].fillna(0.0)
        df["target"] = df["target"].fillna(0.0)

        # Target columns
        df["is_boundary"] = df["batter_runs"].isin([4, 6]).astype(int)
        df["is_dismissed"] = df["is_wicket"].astype(int)

        return df

    def fit(self) -> pd.DataFrame:
        """Fit models on dev data; generate predictions for all deliveries."""
        print("=== Batting Expectation Model ===")
        df = self._load_and_prepare()

        dev_mask = df["season"].isin(DEV_SEASONS)
        df_dev = df[dev_mask].copy()
        df_all = df.copy()

        X_dev = df_dev[BATTING_FEATURES].astype(float)
        X_all = df_all[BATTING_FEATURES].astype(float)
        groups_dev = df_dev["match_id"].values

        print(f"Dev deliveries (legal only): {len(df_dev):,} / All: {len(df_all):,}")

        # 5-fold GroupKFold (match-grouped) cross-validation on dev data
        gkf = GroupKFold(n_splits=5)

        # --- (1) Expected runs (regression) ---
        y_runs = df_dev["batter_runs"].values.astype(float)
        runs_oof = np.zeros(len(df_dev))
        xgb_runs = XGBRegressor(
            n_estimators=250, max_depth=5, learning_rate=0.05,
            subsample=0.8, colsample_bytree=0.8,
            min_child_weight=10, reg_alpha=0.1,
            tree_method="hist",
            random_state=RANDOM_SEED, n_jobs=-1, verbosity=0
        )
        for fold, (tr_idx, va_idx) in enumerate(gkf.split(X_dev, y_runs, groups_dev)):
            xgb_runs.fit(X_dev.iloc[tr_idx], y_runs[tr_idx])
            runs_oof[va_idx] = xgb_runs.predict(X_dev.iloc[va_idx])
        # Final fit on all dev data
        xgb_runs.fit(X_dev, y_runs)
        self.models["runs"] = xgb_runs
        self.cv_scores["runs_mae"] = float(mean_absolute_error(y_runs, runs_oof))
        print(f"  Runs model CV MAE: {self.cv_scores['runs_mae']:.4f}")

        # --- (2) Boundary probability (classification) ---
        y_bnd = df_dev["is_boundary"].values
        bnd_oof = np.zeros(len(df_dev))
        xgb_bnd = XGBClassifier(
            n_estimators=250, max_depth=5, learning_rate=0.05,
            subsample=0.8, colsample_bytree=0.8,
            min_child_weight=10, scale_pos_weight=float((y_bnd == 0).sum()) / float((y_bnd == 1).sum()),
            tree_method="hist",
            random_state=RANDOM_SEED, n_jobs=-1, verbosity=0,
            eval_metric="logloss"
        )
        for fold, (tr_idx, va_idx) in enumerate(gkf.split(X_dev, y_bnd, groups_dev)):
            xgb_bnd.fit(X_dev.iloc[tr_idx], y_bnd[tr_idx])
            bnd_oof[va_idx] = xgb_bnd.predict_proba(X_dev.iloc[va_idx])[:, 1]
        xgb_bnd.fit(X_dev, y_bnd)
        self.models["boundary"] = xgb_bnd
        self.cv_scores["boundary_brier"] = float(brier_score_loss(y_bnd, bnd_oof))
        print(f"  Boundary model CV Brier: {self.cv_scores['boundary_brier']:.4f}")

        # --- (3) Dismissal probability (classification) ---
        y_dism = df_dev["is_dismissed"].values
        dism_oof = np.zeros(len(df_dev))
        xgb_dism = XGBClassifier(
            n_estimators=250, max_depth=5, learning_rate=0.05,
            subsample=0.8, colsample_bytree=0.8,
            min_child_weight=10, scale_pos_weight=float((y_dism == 0).sum()) / float((y_dism == 1).sum()),
            tree_method="hist",
            random_state=RANDOM_SEED, n_jobs=-1, verbosity=0,
            eval_metric="logloss"
        )
        for fold, (tr_idx, va_idx) in enumerate(gkf.split(X_dev, y_dism, groups_dev)):
            xgb_dism.fit(X_dev.iloc[tr_idx], y_dism[tr_idx])
            dism_oof[va_idx] = xgb_dism.predict_proba(X_dev.iloc[va_idx])[:, 1]
        xgb_dism.fit(X_dev, y_dism)
        self.models["dismissal"] = xgb_dism
        self.cv_scores["dismissal_brier"] = float(brier_score_loss(y_dism, dism_oof))
        print(f"  Dismissal model CV Brier: {self.cv_scores['dismissal_brier']:.4f}")

        # Feature importances
        for name, model in self.models.items():
            self.feature_importances[name] = dict(
                zip(BATTING_FEATURES, model.feature_importances_)
            )

        # Generate predictions for ALL deliveries
        out = df_all[["match_id", "innings", "overid", "over_ball_num",
                       "innings_ball_num", "striker_id", "striker_name",
                       "season", "expected_leverage"]].copy()
        out["expected_runs"] = np.clip(xgb_runs.predict(X_all), 0, None)
        out["expected_boundary_prob"] = xgb_bnd.predict_proba(X_all)[:, 1]
        out["expected_dismissal_prob"] = xgb_dism.predict_proba(X_all)[:, 1]
        out["actual_runs"] = df_all["batter_runs"].values
        out["actual_boundary"] = df_all["is_boundary"].values
        out["actual_dismissed"] = df_all["is_dismissed"].values
        out["is_legal_ball"] = True

        return out

    def save(self, df: pd.DataFrame) -> Path:
        out_path = PROCESSED_DATA_DIR / "batting_expected_performance.parquet"
        df.to_parquet(out_path, index=False)
        print(f"Saved: {out_path} ({out_path.stat().st_size / (1024**2):.2f} MB, {len(df):,} rows)")
        return out_path


if __name__ == "__main__":
    model = BattingExpectationModel()
    df = model.fit()
    model.save(df)
    print("CV Scores:", model.cv_scores)
