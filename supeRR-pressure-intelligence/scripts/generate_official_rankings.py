"""Generate Official Hackathon Rankings JSON Files and Player Profiles.

Produces:
  - data/processed/official_batter_rankings.json
  - data/processed/official_bowler_rankings.json
  - data/processed/player_profiles.json
  - data/processed/ranking_metadata.json
"""
import sys
import json
from pathlib import Path
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import PROCESSED_DATA_DIR


def generate_all_json_outputs():
    print("Generating Official Rankings & Player Profiles JSON files...")

    # Load tables
    top10_df = pd.read_parquet(PROCESSED_DATA_DIR / "player_top10_probabilities.parquet")
    rel_df = pd.read_parquet(PROCESSED_DATA_DIR / "player_reliability.parquet")
    arch_df = pd.read_parquet(PROCESSED_DATA_DIR / "player_pressure_archetypes.parquet")
    cons_df = pd.read_parquet(PROCESSED_DATA_DIR / "player_consensus_rankings.parquet")
    with open(PROCESSED_DATA_DIR / "pressure_response_curves.json", "r", encoding="utf-8") as f:
        curves_data = json.load(f)

    # 1. Batters
    bat_top = top10_df[top10_df["role"] == "Batter"].copy()
    bat_rel = rel_df[rel_df["role"] == "Batter"].copy()
    bat_arch = arch_df[arch_df["role"] == "Batter"].copy()
    bat_cons = cons_df[cons_df["role"] == "Batter"].copy()

    bat_merged = bat_top.merge(
        bat_rel[["player_id", "reliability_score", "confidence_tier", "positive_match_pct", "total_deliveries"]],
        on="player_id", how="left"
    ).merge(
        bat_arch[["player_id", "primary_archetype", "assigned_archetypes"]],
        on="player_id", how="left"
    ).merge(
        bat_cons[["striker_id", "consensus_rank", "rank_variability"]].rename(columns={"striker_id": "player_id"}),
        on="player_id", how="left"
    )

    # Eligibility filter for official Top 10: pressure_balls >= 50, pressure_matches >= 8, confidence_tier in ['High Confidence', 'Moderate Confidence']
    bat_merged["meets_evidence_requirements"] = (
        (bat_merged["pressure_balls"] >= 50) &
        (bat_merged["pressure_matches"] >= 8) &
        (bat_merged["confidence_tier"].isin(["High Confidence", "Moderate Confidence"]))
    )

    eligible_batters = bat_merged[bat_merged["meets_evidence_requirements"]].sort_values(
        by="posterior_mean", ascending=False
    ).reset_index(drop=True)

    official_batters = []
    for rank, row in enumerate(eligible_batters.head(10).itertuples(), start=1):
        pid_str = str(int(row.player_id))
        resp_curve = curves_data.get("batting_profiles", {}).get(pid_str, {})
        official_batters.append({
            "official_rank": rank,
            "player_id": int(row.player_id),
            "player_name": row.player_name,
            "role": "Batter",
            "posterior_mean": round(float(row.posterior_mean), 4),
            "posterior_median": round(float(row.posterior_median), 4),
            "posterior_sd": round(float(row.posterior_sd), 4),
            "clutch_delta": round(float(row.clutch_delta_mean), 4),
            "credible_interval_90": [round(float(row.ci_90_lo), 4), round(float(row.ci_90_hi), 4)],
            "credible_interval_95": [round(float(row.ci_95_lo), 4), round(float(row.ci_95_hi), 4)],
            "probability_top_10": round(float(row.p_top10), 4),
            "probability_top_5": round(float(row.p_top5), 4),
            "probability_positive_clutch": round(float(row.p_positive_clutch), 4),
            "pressure_balls": int(row.pressure_balls),
            "pressure_matches": int(row.pressure_matches),
            "total_matches": int(row.total_matches),
            "reliability_score": round(float(row.reliability_score), 2) if not pd.isna(row.reliability_score) else 0.0,
            "confidence_tier": str(row.confidence_tier),
            "primary_archetype": str(row.primary_archetype),
            "assigned_archetypes": str(row.assigned_archetypes),
            "consensus_borda_rank": int(row.consensus_rank) if not pd.isna(row.consensus_rank) else None,
            "rank_variability": float(row.rank_variability) if not pd.isna(row.rank_variability) else None,
            "pressure_classification": resp_curve.get("pressure_classification", "Pressure Stabiliser"),
            "continuous_leverage_slope": resp_curve.get("continuous_leverage_slope", 0.0),
            "flag_insufficient_evidence": False,
            "competition_coverage": "IPL & T20I (2022-2026)"
        })

    # 2. Bowlers
    bowl_top = top10_df[top10_df["role"] == "Bowler"].copy()
    bowl_rel = rel_df[rel_df["role"] == "Bowler"].copy()
    bowl_arch = arch_df[arch_df["role"] == "Bowler"].copy()
    bowl_cons = cons_df[cons_df["role"] == "Bowler"].copy()

    bowl_merged = bowl_top.merge(
        bowl_rel[["player_id", "reliability_score", "confidence_tier", "positive_match_pct", "total_deliveries"]],
        on="player_id", how="left"
    ).merge(
        bowl_arch[["player_id", "primary_archetype", "assigned_archetypes"]],
        on="player_id", how="left"
    ).merge(
        bowl_cons[["bowler_id", "consensus_rank", "rank_variability"]].rename(columns={"bowler_id": "player_id"}),
        on="player_id", how="left"
    )

    bowl_merged["meets_evidence_requirements"] = (
        (bowl_merged["pressure_balls"] >= 50) &
        (bowl_merged["pressure_matches"] >= 8) &
        (bowl_merged["confidence_tier"].isin(["High Confidence", "Moderate Confidence"]))
    )

    eligible_bowlers = bowl_merged[bowl_merged["meets_evidence_requirements"]].sort_values(
        by="posterior_mean", ascending=False
    ).reset_index(drop=True)

    official_bowlers = []
    for rank, row in enumerate(eligible_bowlers.head(10).itertuples(), start=1):
        pid_str = str(int(row.player_id))
        resp_curve = curves_data.get("bowling_profiles", {}).get(pid_str, {})
        official_bowlers.append({
            "official_rank": rank,
            "player_id": int(row.player_id),
            "player_name": row.player_name,
            "role": "Bowler",
            "posterior_mean": round(float(row.posterior_mean), 4),
            "posterior_median": round(float(row.posterior_median), 4),
            "posterior_sd": round(float(row.posterior_sd), 4),
            "clutch_delta": round(float(row.clutch_delta_mean), 4),
            "credible_interval_90": [round(float(row.ci_90_lo), 4), round(float(row.ci_90_hi), 4)],
            "credible_interval_95": [round(float(row.ci_95_lo), 4), round(float(row.ci_95_hi), 4)],
            "probability_top_10": round(float(row.p_top10), 4),
            "probability_top_5": round(float(row.p_top5), 4),
            "probability_positive_clutch": round(float(row.p_positive_clutch), 4),
            "pressure_balls": int(row.pressure_balls),
            "pressure_matches": int(row.pressure_matches),
            "total_matches": int(row.total_matches),
            "reliability_score": round(float(row.reliability_score), 2) if not pd.isna(row.reliability_score) else 0.0,
            "confidence_tier": str(row.confidence_tier),
            "primary_archetype": str(row.primary_archetype),
            "assigned_archetypes": str(row.assigned_archetypes),
            "consensus_borda_rank": int(row.consensus_rank) if not pd.isna(row.consensus_rank) else None,
            "rank_variability": float(row.rank_variability) if not pd.isna(row.rank_variability) else None,
            "pressure_classification": resp_curve.get("pressure_classification", "Pressure Stabiliser"),
            "continuous_leverage_slope": resp_curve.get("continuous_leverage_slope", 0.0),
            "flag_insufficient_evidence": False,
            "competition_coverage": "IPL & T20I (2022-2026)"
        })

    # Save Official Rankings JSONs
    with open(PROCESSED_DATA_DIR / "official_batter_rankings.json", "w", encoding="utf-8") as f:
        json.dump({"rankings": official_batters, "total_ranked": len(official_batters)}, f, indent=2)

    with open(PROCESSED_DATA_DIR / "official_bowler_rankings.json", "w", encoding="utf-8") as f:
        json.dump({"rankings": official_bowlers, "total_ranked": len(official_bowlers)}, f, indent=2)

    # 3. Comprehensive Player Profiles JSON
    all_profiles = {}
    for role, merged_df in [("Batter", bat_merged), ("Bowler", bowl_merged)]:
        for row in merged_df.itertuples():
            pid = int(row.player_id)
            pid_str = str(pid)
            curves_dict = curves_data.get("batting_profiles" if role == "Batter" else "bowling_profiles", {})
            curve = curves_dict.get(pid_str, {})
            all_profiles[f"{pid}_{role}"] = {
                "player_id": pid,
                "player_name": row.player_name,
                "role": role,
                "posterior_mean": round(float(row.posterior_mean), 4),
                "posterior_sd": round(float(row.posterior_sd), 4),
                "clutch_delta": round(float(row.clutch_delta_mean), 4),
                "ci_90": [round(float(row.ci_90_lo), 4), round(float(row.ci_90_hi), 4)],
                "p_top10": round(float(row.p_top10), 4),
                "p_positive_clutch": round(float(row.p_positive_clutch), 4),
                "pressure_deliveries": int(row.pressure_balls),
                "total_deliveries": int(getattr(row, "total_deliveries", row.pressure_balls)),
                "pressure_matches": int(row.pressure_matches),
                "total_matches": int(row.total_matches),
                "reliability_score": round(float(row.reliability_score), 2) if not pd.isna(row.reliability_score) else 0.0,
                "confidence_tier": str(row.confidence_tier),
                "primary_archetype": str(row.primary_archetype),
                "assigned_archetypes": str(row.assigned_archetypes),
                "consensus_rank": int(row.consensus_rank) if not pd.isna(row.consensus_rank) else None,
                "rank_variability": float(row.rank_variability) if not pd.isna(row.rank_variability) else None,
                "tier_performance": curve.get("tier_performance", {}),
                "pressure_classification": curve.get("pressure_classification", "Insufficient Evidence")
            }

    with open(PROCESSED_DATA_DIR / "player_profiles.json", "w", encoding="utf-8") as f:
        json.dump(all_profiles, f, indent=2)

    # 4. Ranking Metadata JSON
    metadata = {
        "pipeline_name": "SupeRR Pressure Intelligence — Phase 3 & 4 Bayesian Engine",
        "generated_at": pd.Timestamp.now().isoformat(),
        "temporal_development_boundary": "2022-2024 (Seasons: 2022, 2022/23, 2023, 2023/24, 2024)",
        "temporal_evaluation_boundary": "2025-2026 (Seasons: 2024/25, 2025, 2026)",
        "total_deliveries_analyzed": 200999,
        "legal_deliveries_modeled": 192444,
        "leverage_thresholds_dev_frozen": {
            "p50_moderate_pressure": 0.01235,
            "p67_elevated_pressure": 0.01760,
            "p75_high_pressure": 0.02105,
            "p90_critical_pressure": 0.03276,
            "p95_extreme_crisis": 0.04367
        },
        "bayesian_methodology": "Normal-Normal Conjugate Empirical-Bayes Shrinkage with 500-draw Match-Cluster Bootstrap",
        "evidence_inclusion_criteria": {
            "minimum_pressure_deliveries": 50,
            "minimum_pressure_matches": 8,
            "minimum_confidence_tier": "Moderate Confidence"
        },
        "primary_model_justification": "Highest forward out-of-sample Spearman correlation (Batting: +0.389, Bowling: +0.372) and robust credible interval bounds",
        "top_10_batters_summary": [b["player_name"] for b in official_batters],
        "top_10_bowlers_summary": [b["player_name"] for b in official_bowlers]
    }

    with open(PROCESSED_DATA_DIR / "ranking_metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    print("Successfully generated:")
    print("  - official_batter_rankings.json")
    print("  - official_bowler_rankings.json")
    print("  - player_profiles.json")
    print("  - ranking_metadata.json")


if __name__ == "__main__":
    generate_all_json_outputs()
