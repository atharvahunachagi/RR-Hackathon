"""Historical Outcome Probabilities Engine with Bayesian Dirichlet Smoothing."""
import sys
from pathlib import Path
from typing import Dict, Tuple, List, Optional
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PROCESSED_DATA_DIR


# Standardized Discrete Outcome Space
OUTCOMES = [
    "dot",       # 0 runs, legal, 0 wkt
    "single",    # 1 run, legal, 0 wkt
    "two",       # 2 runs, legal, 0 wkt
    "three",     # 3 runs, legal, 0 wkt
    "four",      # 4 runs, legal, 0 wkt
    "six",       # 6 runs, legal, 0 wkt
    "wicket",    # 0 runs, legal, 1 wkt
    "wide",      # 1 run, illegal, 0 wkt
    "noball",    # 2 runs, illegal, 0 wkt (1 penalty + expected bat runs)
    "bye_legbye" # 1 run, legal, 0 wkt
]

# Physical state effects of each outcome: (delta_runs, delta_legal_balls, delta_wickets)
OUTCOME_DELTAS = {
    "dot": (0, 1, 0),
    "single": (1, 1, 0),
    "two": (2, 1, 0),
    "three": (3, 1, 0),
    "four": (4, 1, 0),
    "six": (6, 1, 0),
    "wicket": (0, 1, 1),
    "wide": (1, 0, 0),
    "noball": (2, 0, 0),
    "bye_legbye": (1, 1, 0)
}


class OutcomeProbabilityEngine:
    def __init__(self, data_path: Optional[Path] = None):
        self.data_path = data_path or (PROCESSED_DATA_DIR / "match_states.parquet")
        self.conditional_probs: Dict[Tuple[int, str, str], Dict[str, float]] = {}
        self.global_priors: Dict[str, float] = {}

    @staticmethod
    def map_delivery_to_outcome(row: pd.Series) -> str:
        """Categorize a delivery into the discrete outcome space."""
        if row["is_wicket"]:
            return "wicket"
        ext = row["extras_type"]
        if ext == "wide":
            return "wide"
        if ext in ["Overstep", "other"]:
            return "noball"
        if ext in ["legbyes", "byes"]:
            return "bye_legbye"
        
        runs = row["batter_runs"]
        if runs == 0:
            return "dot"
        elif runs == 1:
            return "single"
        elif runs == 2:
            return "two"
        elif runs == 3:
            return "three"
        elif runs == 4:
            return "four"
        elif runs == 6:
            return "six"
        else:
            return "single"

    @staticmethod
    def get_wickets_tier(wickets_lost: int) -> str:
        """Bucket wickets lost into 3 stable tiers."""
        if wickets_lost <= 2:
            return "0-2"
        elif wickets_lost <= 5:
            return "3-5"
        else:
            return "6-9"

    def fit_from_training_data(self, df: Optional[pd.DataFrame] = None) -> None:
        """Calculate conditional outcome probability tables with Laplace/Dirichlet smoothing."""
        if df is None:
            df = pd.read_parquet(self.data_path)
            # Use development period 2022-2024 to fit outcome distributions
            dev_mask = df["season"].isin(["2022", "2022/23", "2023", "2023/24", "2024"])
            df = df[dev_mask].copy()

        df["outcome"] = df.apply(self.map_delivery_to_outcome, axis=1)
        df["wickets_tier"] = df["wickets_lost"].apply(self.get_wickets_tier)

        # 1. Global prior distribution across all deliveries
        global_counts = df["outcome"].value_counts().to_dict()
        total_global = sum(global_counts.values())
        self.global_priors = {o: (global_counts.get(o, 0) + 1.0) / (total_global + len(OUTCOMES)) for o in OUTCOMES}

        # 2. Conditional distributions grouped by (innings, innings_phase, wickets_tier)
        grouped = df.groupby(["innings", "innings_phase", "wickets_tier", "outcome"]).size().unstack(fill_value=0)
        
        # Apply Dirichlet smoothing: alpha_weight = 50 pseudo-observations drawn from global prior
        alpha_weight = 50.0
        for idx in grouped.index:
            inn, phase, w_tier = idx
            row_counts = grouped.loc[idx].to_dict()
            total_n = sum(row_counts.values())

            smoothed = {}
            denom = total_n + alpha_weight
            for o in OUTCOMES:
                obs = row_counts.get(o, 0)
                prior = self.global_priors[o]
                smoothed[o] = (obs + alpha_weight * prior) / denom
            
            self.conditional_probs[(inn, phase, w_tier)] = smoothed

        print(f"Fitted conditional outcome distributions for {len(self.conditional_probs)} match states.")

    def get_outcome_probabilities(self, innings: int, phase: str, wickets_lost: int) -> Dict[str, float]:
        """Retrieve smoothed outcome probability distribution for a given state."""
        w_tier = self.get_wickets_tier(wickets_lost)
        key = (innings, phase, w_tier)
        return self.conditional_probs.get(key, self.global_priors)


if __name__ == "__main__":
    engine = OutcomeProbabilityEngine()
    engine.fit_from_training_data()
    print("\nSample Outcome Probabilities (2nd Innings, Death Phase, Wickets 3-5):")
    sample = engine.get_outcome_probabilities(innings=2, phase="Death", wickets_lost=4)
    for k, v in sample.items():
        print(f"  {k:12s}: {v * 100:.2f}%")
