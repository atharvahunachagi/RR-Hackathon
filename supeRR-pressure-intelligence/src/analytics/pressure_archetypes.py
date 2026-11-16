"""Pressure Archetypes Engine.

Section 13: Assigns functional pressure archetypes based on situation-specific component scores:
Batting Archetypes:
  - Rescuer: High performance when wickets_lost >= 3 in early overs with boundary ability.
  - Chase Finisher: High performance in 2nd innings death overs (overs 16-20) under high leverage.
  - Powerplay Pressure Opener: Exceptional in overs 1-6 under elevated leverage.
  - Collapse Stabiliser: Minimizes dismissal probability during wickets-in-hand crises.

Bowling Archetypes:
  - Closer: High dot % and wicket delivery in overs 16-20 under high leverage.
  - Wicket Breaker: Exceptionally high bowler wicket probability in critical pressure moments.
  - Squeeze Bowler: Exceptional run suppression / dot ball generation in middle overs (7-15).
  - Middle-over Controller: Consistent positive residual performance across overs 7-15.

Generates data/processed/player_pressure_archetypes.parquet.
"""
import sys
from pathlib import Path
from typing import Dict, Any, List
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PROCESSED_DATA_DIR


class PressureArchetypesEngine:
    def __init__(self):
        self.bat_exp_path = PROCESSED_DATA_DIR / "batting_expected_performance.parquet"
        self.bowl_exp_path = PROCESSED_DATA_DIR / "bowling_expected_performance.parquet"
        self.states_path = PROCESSED_DATA_DIR / "match_states.parquet"
        self.pres_path = PROCESSED_DATA_DIR / "pressure_classifications.parquet"

    def assign_archetypes(self) -> pd.DataFrame:
        print("Classifying Player Pressure Archetypes...")
        states_df = pd.read_parquet(self.states_path)
        pres_df = pd.read_parquet(self.pres_path)
        bat_exp = pd.read_parquet(self.bat_exp_path)
        bowl_exp = pd.read_parquet(self.bowl_exp_path)

        bat_df = bat_exp.copy()
        bowl_df = bowl_exp.copy()

        # Context features
        for col in ["innings", "overid", "wickets_lost", "expected_leverage", "pressure_tier", "is_top_25_pressure", "is_top_10_pressure"]:
            if col in pres_df.columns:
                bat_df[col] = pres_df[col].values[:len(bat_df)]
                bowl_df[col] = pres_df[col].values[:len(bowl_df)]
            elif col in states_df.columns:
                bat_df[col] = states_df[col].values[:len(bat_df)]
                bowl_df[col] = states_df[col].values[:len(bowl_df)]

        bat_df["run_res"] = bat_df["actual_runs"] - bat_df["expected_runs"]
        bat_df["bnd_res"] = bat_df["actual_boundary"] - bat_df["expected_boundary_prob"]
        bat_df["dism_res"] = bat_df["actual_dismissed"] - bat_df["expected_dismissal_prob"]
        bat_df["composite_res"] = bat_df["run_res"] + 1.0 * bat_df["bnd_res"] - 2.5 * bat_df["dism_res"]

        bowl_df["run_res"] = -(bowl_df["actual_runs_conceded"] - bowl_df["expected_runs_conceded"])
        bowl_df["dot_res"] = bowl_df["actual_dot"] - bowl_df["expected_dot_prob"]
        bowl_df["wkt_res"] = bowl_df["actual_bowler_wicket"] - bowl_df["expected_wicket_prob"]
        bowl_df["composite_res"] = bowl_df["run_res"] + 0.5 * bowl_df["dot_res"] + 3.0 * bowl_df["wkt_res"]

        # 1. Batting Archetypes
        bat_records = []
        for (pid, pname), grp in bat_df.groupby(["striker_id", "striker_name"]):
            n_tot = len(grp)
            if n_tot < 25:
                continue

            # Subsets
            chase_death = grp[(grp["innings"] == 2) & (grp["overid"] >= 16) & (grp["is_top_25_pressure"] == 1)]
            collapse = grp[(grp["wickets_lost"] >= 3) & (grp["overid"] <= 10)]
            pp_press = grp[(grp["overid"] <= 6) & (grp["is_top_25_pressure"] == 1)]

            archetypes = []
            scores = {}

            # Chase Finisher: >= 10 chase death balls, composite residual >= 0.25
            if len(chase_death) >= 8:
                cf_score = chase_death["composite_res"].mean()
                scores["chase_finisher_score"] = round(float(cf_score), 3)
                if cf_score >= 0.20:
                    archetypes.append("Chase Finisher")
            else:
                scores["chase_finisher_score"] = 0.0

            # Rescuer: collapse situation with positive runs and boundary generation
            if len(collapse) >= 8:
                rescuer_score = collapse["run_res"].mean() + collapse["bnd_res"].mean()
                scores["rescuer_score"] = round(float(rescuer_score), 3)
                if rescuer_score >= 0.20:
                    archetypes.append("Rescuer")
            else:
                scores["rescuer_score"] = 0.0

            # Collapse Stabiliser: collapse situation with very low dismissal rate
            if len(collapse) >= 8:
                stab_score = -collapse["dism_res"].mean()  # positive = fewer dismissals than expected
                scores["collapse_stabiliser_score"] = round(float(stab_score), 3)
                if stab_score >= 0.05:
                    archetypes.append("Collapse Stabiliser")
            else:
                scores["collapse_stabiliser_score"] = 0.0

            # Powerplay Pressure Opener: PP under pressure
            if len(pp_press) >= 6:
                pp_score = pp_press["composite_res"].mean()
                scores["powerplay_pressure_score"] = round(float(pp_score), 3)
                if pp_score >= 0.20:
                    archetypes.append("Powerplay Pressure Opener")
            else:
                scores["powerplay_pressure_score"] = 0.0

            primary = archetypes[0] if archetypes else "Contextual Contributor"

            bat_records.append({
                "player_id": int(pid),
                "player_name": pname,
                "role": "Batter",
                "primary_archetype": primary,
                "assigned_archetypes": "; ".join(archetypes) if archetypes else "None",
                "archetype_count": len(archetypes),
                **scores
            })

        # 2. Bowling Archetypes
        bowl_records = []
        for (pid, pname), grp in bowl_df.groupby(["bowler_id", "bowler_name"]):
            n_tot = len(grp)
            if n_tot < 25:
                continue

            death_press = grp[(grp["overid"] >= 16) & (grp["is_top_25_pressure"] == 1)]
            middle_grp = grp[(grp["overid"] >= 7) & (grp["overid"] <= 15)]
            crit_press = grp[grp["is_top_10_pressure"] == 1]

            archetypes = []
            scores = {}

            # Closer: death overs under pressure
            if len(death_press) >= 8:
                closer_score = death_press["composite_res"].mean()
                scores["closer_score"] = round(float(closer_score), 3)
                if closer_score >= 0.20:
                    archetypes.append("Closer")
            else:
                scores["closer_score"] = 0.0

            # Wicket Breaker: high wicket probability in critical moments
            if len(crit_press) >= 8:
                wb_score = crit_press["wkt_res"].mean()
                scores["wicket_breaker_score"] = round(float(wb_score), 3)
                if wb_score >= 0.03:
                    archetypes.append("Wicket Breaker")
            else:
                scores["wicket_breaker_score"] = 0.0

            # Squeeze Bowler: middle overs run suppression & dot balls
            if len(middle_grp) >= 15:
                sq_score = middle_grp["run_res"].mean() + middle_grp["dot_res"].mean()
                scores["squeeze_score"] = round(float(sq_score), 3)
                if sq_score >= 0.15:
                    archetypes.append("Squeeze Bowler")
            else:
                scores["squeeze_score"] = 0.0

            # Middle-over Controller: consistent positive performance in middle overs
            if len(middle_grp) >= 15:
                moc_score = middle_grp["composite_res"].mean()
                scores["middle_controller_score"] = round(float(moc_score), 3)
                if moc_score >= 0.15:
                    archetypes.append("Middle-over Controller")
            else:
                scores["middle_controller_score"] = 0.0

            primary = archetypes[0] if archetypes else "Contextual Contributor"

            bowl_records.append({
                "player_id": int(pid),
                "player_name": pname,
                "role": "Bowler",
                "primary_archetype": primary,
                "assigned_archetypes": "; ".join(archetypes) if archetypes else "None",
                "archetype_count": len(archetypes),
                **scores
            })

        combined = pd.concat([pd.DataFrame(bat_records), pd.DataFrame(bowl_records)], ignore_index=True)

        out_path = PROCESSED_DATA_DIR / "player_pressure_archetypes.parquet"
        combined.to_parquet(out_path, index=False)
        print(f"Saved Player Pressure Archetypes to: {out_path} ({len(combined)} rows)")
        return combined


if __name__ == "__main__":
    eng = PressureArchetypesEngine()
    df = eng.assign_archetypes()
    print("Primary Archetype Counts:")
    print(df.groupby(["role", "primary_archetype"]).size())
