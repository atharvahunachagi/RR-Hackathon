"""Bowling Expectation Model for SupeRR Pressure Intelligence — Phase 3.

Fits context-only XGBoost models (no player identity features) to predict:
  - expected_runs_conceded : expected runs conceded on a delivery (excl. byes/leg-byes)
  - expected_dot_prob      : probability of a dot ball
  - expected_wicket_prob   : probability of a bowler wicket

IMPORTANT:
  - Byes and leg-byes are NOT charged to the bowler (use bowler_runs_conceded).
  - Run-outs and other fielding dismissals are NOT counted as bowler wickets.
  - Trained on dev seasons (2022-2024) only.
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

BOWLING_FEATURES = [
    "innings",
    "overid",
    "over_ball_num",
    "legal_balls_remaining",
    "wickets_remaining",
    "current_run_rate",
    "required_run_rate",
    "runs_required",
    "target",
    "innings_phase_enc",
    "is_knockout",
    "batting_type_enc",
    "bowling_type_enc",
    "pace_or_spin_enc",
    "expected_leverage",
    "comp_name_enc",
    "season_enc",
    # Batter quality proxy: projected scoring rate so far
    "projected_final_score",
]


class BowlingExpectationModel:
    """Context-aware bowling expectation model (no player identity features)."""

    def __init__(self):
        self.states_path = PROCESSED_DATA_DIR / "match_states.parquet"
        self.leverage_path = PROCESSED_DATA_DIR / "expected_leverage.parquet"
        self.models = {}
        self.cv_scores = {}
        self.feature_importances = {}

    def _load_and_prepare(self) -> pd.DataFrame:
        ms = pd.read_parquet(self.states_path)
        el = pd.read_parquet(self.leverage_path)
        df = ms.copy()
        df["expected_leverage"] = el["expected_leverage"].values

        # Only legal deliveries
        df = df[df["is_legal_ball"]].copy()

        # Encode categories
        df["innings_phase_enc"] = df["innings_phase"].map(
            {"Powerplay": 0, "Middle": 1, "Death": 2}
        ).fillna(1).astype(int)
        df["batting_type_enc"] = df["batting_type"].map({"Right": 0, "Left": 1}).fillna(0).astype(int)
        df["bowling_type_enc"] = df["bowling_type"].map({"Right-arm": 0, "Left-arm": 1}).fillna(0).astype(int)
        df["pace_or_spin_enc"] = df["pace_or_spin"].map({"Pace": 0, "Spin": 1}).fillna(0).astype(int)
        comp_map = {c: i for i, c in enumerate(df["comp_name"].dropna().unique())}
        df["comp_name_enc"] = df["comp_name"].map(comp_map).fillna(-1).astype(int)
        season_order = ["2022", "2022/23", "2023", "2023/24", "2024", "2024/25", "2025", "2026"]
        df["season_enc"] = df["season"].map({s: i for i, s in enumerate(season_order)}).fillna(8).astype(int)
        df["required_run_rate"] = df["required_run_rate"].fillna(0.0)
        df["runs_required"] = df["runs_required"].fillna(0.0)
        df["target"] = df["target"].fillna(0.0)

        # Bowling targets
        # bowler_runs_conceded already excludes byes/leg-byes (from Phase 1 accounting)
        df["is_dot"] = (df["bowler_runs_conceded"] == 0).astype(int)
        # is_bowler_wicket already set in accounting (excludes run-outs)
        df["bowler_wicket"] = df["is_bowler_wicket"].fillna(0).astype(int)

        return df

    def fit(self) -> pd.DataFrame:
        print("=== Bowling Expectation Model ===")
        df = self._load_and_prepare()

        dev_mask = df["season"].isin(DEV_SEASONS)
        df_dev = df[dev_mask].copy()
        df_all = df.copy()

        X_dev = df_dev[BOWLING_FEATURES].astype(float)
        X_all = df_all[BOWLING_FEATURES].astype(float)
        groups_dev = df_dev["match_id"].values

        print(f"Dev deliveries (legal only): {len(df_dev):,} / All: {len(df_all):,}")

        gkf = GroupKFold(n_splits=5)

        # --- (1) Runs conceded (regression) ---
        y_runs = df_dev["bowler_runs_conceded"].values.astype(float)
        runs_oof = np.zeros(len(df_dev))
        xgb_runs = XGBRegressor(
            n_estimators=250, max_depth=5, learning_rate=0.05,
            subsample=0.8, colsample_bytree=0.8, min_child_weight=10,
            tree_method="hist",
            random_state=RANDOM_SEED, n_jobs=-1, verbosity=0
        )
        for _, (tr, va) in enumerate(gkf.split(X_dev, y_runs, groups_dev)):
            xgb_runs.fit(X_dev.iloc[tr], y_runs[tr])
            runs_oof[va] = xgb_runs.predict(X_dev.iloc[va])
        xgb_runs.fit(X_dev, y_runs)
        self.models["runs"] = xgb_runs
        self.cv_scores["runs_mae"] = float(mean_absolute_error(y_runs, runs_oof))
        print(f"  Runs conceded CV MAE: {self.cv_scores['runs_mae']:.4f}")

        # --- (2) Dot ball probability ---
        y_dot = df_dev["is_dot"].values
        dot_oof = np.zeros(len(df_dev))
        xgb_dot = XGBClassifier(
            n_estimators=250, max_depth=5, learning_rate=0.05,
            subsample=0.8, colsample_bytree=0.8, min_child_weight=10,
            tree_method="hist",
            random_state=RANDOM_SEED, n_jobs=-1, verbosity=0,
            eval_metric="logloss"
        )
        for _, (tr, va) in enumerate(gkf.split(X_dev, y_dot, groups_dev)):
            xgb_dot.fit(X_dev.iloc[tr], y_dot[tr])
            dot_oof[va] = xgb_dot.predict_proba(X_dev.iloc[va])[:, 1]
        xgb_dot.fit(X_dev, y_dot)
        self.models["dot"] = xgb_dot
        self.cv_scores["dot_brier"] = float(brier_score_loss(y_dot, dot_oof))
        print(f"  Dot ball CV Brier: {self.cv_scores['dot_brier']:.4f}")

        # --- (3) Bowler wicket probability ---
        y_wkt = df_dev["bowler_wicket"].values
        wkt_oof = np.zeros(len(df_dev))
        pos_w = float((y_wkt == 0).sum()) / max(1.0, float((y_wkt == 1).sum()))
        xgb_wkt = XGBClassifier(
            n_estimators=250, max_depth=5, learning_rate=0.05,
            subsample=0.8, colsample_bytree=0.8, min_child_weight=10,
            scale_pos_weight=pos_w,
            tree_method="hist",
            random_state=RANDOM_SEED, n_jobs=-1, verbosity=0,
            eval_metric="logloss"
        )
        for _, (tr, va) in enumerate(gkf.split(X_dev, y_wkt, groups_dev)):
            xgb_wkt.fit(X_dev.iloc[tr], y_wkt[tr])
            wkt_oof[va] = xgb_wkt.predict_proba(X_dev.iloc[va])[:, 1]
        xgb_wkt.fit(X_dev, y_wkt)
        self.models["wicket"] = xgb_wkt
        self.cv_scores["wicket_brier"] = float(brier_score_loss(y_wkt, wkt_oof))
        print(f"  Wicket CV Brier: {self.cv_scores['wicket_brier']:.4f}")

        for name, model in self.models.items():
            self.feature_importances[name] = dict(zip(BOWLING_FEATURES, model.feature_importances_))

        out = df_all[["match_id", "innings", "overid", "over_ball_num",
                       "innings_ball_num", "bowler_id", "bowler_name",
                       "season", "expected_leverage"]].copy()
        out["expected_runs_conceded"] = np.clip(xgb_runs.predict(X_all), 0, None)
        out["expected_dot_prob"] = xgb_dot.predict_proba(X_all)[:, 1]
        out["expected_wicket_prob"] = xgb_wkt.predict_proba(X_all)[:, 1]
        out["actual_runs_conceded"] = df_all["bowler_runs_conceded"].values
        out["actual_dot"] = df_all["is_dot"].values
        out["actual_bowler_wicket"] = df_all["bowler_wicket"].values
        out["is_legal_ball"] = True

        return out

    def save(self, df: pd.DataFrame) -> Path:
        out_path = PROCESSED_DATA_DIR / "bowling_expected_performance.parquet"
        df.to_parquet(out_path, index=False)
        print(f"Saved: {out_path} ({out_path.stat().st_size / (1024**2):.2f} MB, {len(df):,} rows)")
        return out_path


if __name__ == "__main__":
    model = BowlingExpectationModel()
    df = model.fit()
    model.save(df)
    print("CV Scores:", model.cv_scores)
