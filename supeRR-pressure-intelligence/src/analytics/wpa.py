"""Actual Win Probability Added (WPA) & Attribution Framework for SupeRR Pressure Intelligence."""
import sys
from pathlib import Path
from typing import Optional
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PROCESSED_DATA_DIR


class WinProbabilityAddedEngine:
    def __init__(self, data_path: Optional[Path] = None):
        self.data_path = data_path or (PROCESSED_DATA_DIR / "match_states.parquet")
        self.wp_path = PROCESSED_DATA_DIR / "win_probability_predictions.parquet"

    def compute_delivery_wpa(self) -> pd.DataFrame:
        """Compute delivery-level WPA and multi-agent attribution."""
        print("Calculating Actual Win Probability Added (WPA) & Attribution...")
        states_df = pd.read_parquet(self.data_path)
        wp_df = pd.read_parquet(self.wp_path)

        # Merge pre and post Win Probability
        df = states_df.copy()
        df["win_prob_before"] = wp_df["win_prob_before"].values
        df["win_prob_after"] = wp_df["win_prob_after"].values

        # Team Level WPA (Batting team perspective)
        wpa_team = df["win_prob_after"].values - df["win_prob_before"].values
        df["wpa_batting_team"] = np.round(wpa_team, 5)
        df["wpa_bowling_team"] = np.round(-wpa_team, 5)

        # Attribution vectors
        wpa_batter = np.zeros(len(df), dtype=np.float64)
        wpa_bowler = np.zeros(len(df), dtype=np.float64)
        wpa_fielding = np.zeros(len(df), dtype=np.float64)
        attribution_cat = []

        is_wkt = df["is_wicket"].values
        is_bowler_wkt = df["is_bowler_wicket"].values
        d_type = df["dismissal_type"].values
        ext_type = df["extras_type"].values
        bat_runs = df["batter_runs"].values

        for i in range(len(df)):
            w = wpa_team[i]
            ext = ext_type[i]
            b_run = bat_runs[i]
            wkt = is_wkt[i]
            bwkt = is_bowler_wkt[i]
            dt = d_type[i]

            # 1. Extras that are not charged to bowler (Byes, Leg-byes, Penalties)
            if ext in ["legbyes", "byes", "Penalty"]:
                # Attributed to team extras / non-striker running; bowler neither credited nor blamed
                wpa_batter[i] = 0.0
                wpa_bowler[i] = 0.0
                wpa_fielding[i] = 0.0
                attribution_cat.append("Extras / Byes-Legbyes")

            # 2. Wides and No-balls
            elif ext in ["wide", "Overstep", "other"]:
                # Entire negative swing for bowling team attributed to bowler
                wpa_bowler[i] = -w  # if w > 0, bowler loses WPA
                # If runs were scored off the bat on a no-ball, batter gets batting credit
                if b_run > 0:
                    wpa_batter[i] = w * 0.7
                    wpa_bowler[i] = -w * 0.7
                else:
                    wpa_batter[i] = 0.0
                attribution_cat.append("Illegal Delivery Concession")

            # 3. Bowler-Credited Dismissals (Bowled, Caught, LBW, Stump, Hit Wicket)
            elif bwkt:
                # Bowler earns positive WPA (+|w|), Batter suffers negative WPA (-|w|)
                wpa_bowler[i] = -w  # Note: w is negative from batting perspective, so -w is positive
                wpa_batter[i] = w   # negative swing for batter
                if dt == "Caught":
                    # In a catch, fielding unit shares credit (70% bowler, 30% catcher)
                    wpa_fielding[i] = (-w) * 0.30
                    wpa_bowler[i] = (-w) * 0.70
                attribution_cat.append(f"Bowler Wicket ({dt})")

            # 4. Non-Bowler Dismissals (Run Outs, Obstructing Field, Retire Out)
            elif wkt and not bwkt:
                if dt == "RunOut":
                    # Dismissed batter loses WPA; fielding side earns positive WPA
                    wpa_batter[i] = w  # negative for batter
                    wpa_fielding[i] = -w # positive for fielding unit
                    wpa_bowler[i] = 0.0
                    attribution_cat.append("Fielding Run Out")
                else:
                    wpa_batter[i] = w
                    wpa_bowler[i] = 0.0
                    attribution_cat.append("Field Dismissal (Other)")

            # 5. Standard Batting Delivery (Runs off the bat or dot ball)
            else:
                if b_run > 0:
                    # Positive runs: 85% batter credit, -85% bowler concession
                    wpa_batter[i] = w * 0.85
                    wpa_bowler[i] = -w * 0.85
                    attribution_cat.append("Batting Stroke")
                else:
                    # Dot ball: Bowler earns positive WPA, Batter suffers negative WPA
                    wpa_bowler[i] = -w
                    wpa_batter[i] = w
                    attribution_cat.append("Dot Ball")

        df["wpa_batter"] = np.round(wpa_batter, 5)
        df["wpa_bowler"] = np.round(wpa_bowler, 5)
        df["wpa_fielding"] = np.round(wpa_fielding, 5)
        df["attribution_category"] = attribution_cat

        out_cols = [
            "match_id", "innings", "overid", "over_ball_num", "innings_ball_num",
            "striker_id", "striker_name", "bowler_id", "bowler_name",
            "win_prob_before", "win_prob_after",
            "wpa_batting_team", "wpa_bowling_team",
            "wpa_batter", "wpa_bowler", "wpa_fielding", "attribution_category"
        ]
        return df[out_cols]

    def save_delivery_wpa(self, df: Optional[pd.DataFrame] = None) -> Path:
        """Save delivery WPA to Parquet."""
        if df is None:
            df = self.compute_delivery_wpa()
        out_path = PROCESSED_DATA_DIR / "delivery_wpa.parquet"
        df.to_parquet(out_path, index=False)
        print(f"Saved delivery WPA to: {out_path} ({out_path.stat().st_size / (1024*1024):.2f} MB)")
        return out_path


if __name__ == "__main__":
    engine = WinProbabilityAddedEngine()
    wpa_df = engine.compute_delivery_wpa()
    engine.save_delivery_wpa(wpa_df)

    # Print top 5 positive WPA deliveries for batters
    print("\nTop 5 Clutchest Batter Deliveries (Highest Batting WPA):")
    print(wpa_df.sort_values(by="wpa_batter", ascending=False)[
        ["match_id", "innings", "overid", "striker_name", "bowler_name", "win_prob_before", "win_prob_after", "wpa_batter", "attribution_category"]
    ].head(5).to_string())

    # Print top 5 positive WPA deliveries for bowlers
    print("\nTop 5 Clutchest Bowler Deliveries (Highest Bowling WPA):")
    print(wpa_df.sort_values(by="wpa_bowler", ascending=False)[
        ["match_id", "innings", "overid", "bowler_name", "striker_name", "win_prob_before", "win_prob_after", "wpa_bowler", "attribution_category"]
    ].head(5).to_string())
