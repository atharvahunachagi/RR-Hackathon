# SupeRR Pressure Intelligence — Analytical Feature Feasibility Matrix
*Readiness Assessment for Phase 2: Dynamic Leverage-Weighted Pressure Modeling*

---

## 1. Feasibility Overview

Every one of the 10 proposed analytical components has been thoroughly audited against the supplied data schema.
- **Data Completeness**: All core contextual attributes (over, ball, innings, target, wickets, scores, venues, dates) are 100% available at delivery resolution.
- **Risk Assessment**: No external data dependencies exist. The entire analytical architecture can be executed deterministically from the supplied datasets.

---

## 2. Component Feasibility Table

| Proposed Component | Required Source Fields | Availability Status | Data Quality & Integrity | Engineering Required | Potential Limitations & Mitigation |
|:---|:---|:---|:---|:---|:---|
| **A. Dynamic Leverage-Weighted Pressure** | `match_id, innings, overid, over_ball_num, current_score, wickets_lost, balls_remaining, target, required_run_rate` | **Fully Available (Reconstructed at delivery level)** | High (0 duplicate balls, 100% chronological ordering) | Cumulative state tracking (runs, wickets, balls remaining) + Win Probability gradient / leverage formula | 1st innings target is not yet known; leverage must be derived from projected score distribution rather than fixed RRR. |
| **B. Expected Performance vs Actual (xRuns / xWickets)** | `overid, wickets_in_hand, required_run_rate, pace_or_spin, bowl_speed, batter_type, bowling_type` | **High Availability** | Good (bowl_speed has zeros in ~20% of deliveries where radar wasn't active) | Expected runs / wicket probability model per state (over, wickets, phase, bowling style) | Ball speed should be used conditionally or imputed with bowling type median. |
| **C. Win Probability Added (WPA)** | `pre_ball_win_prob, post_ball_win_prob, match outcome, revised_target, DLS` | **Derivable via Historical Calibration** | High across completed matches | Logistic regression or Gradient Boosting win probability model trained on pre-delivery match states | Must never confuse observed retrospective WPA with pre-delivery leverage (Strict Rule compliance). |
| **D. Personal Non-Pressure Baselines** | `striker_id, bowler_id, low_pressure deliveries (innings 1 early overs, blowout margins)` | **Fully Available** | High (959 distinct players with multi-season history) | Split each player's deliveries into low-leverage vs high-leverage partitions to compute personal delta | Players with small sample sizes in low leverage require empirical Bayes shrinkage toward league mean. |
| **E. Opposition & Venue Adjustments** | `venue_id, venue_country, bowling_team_id, batting_team_id, match_date` | **Fully Available** | High (100% venue and team IDs populated in matches.csv) | Venue par score indexing + opponent bowling/batting strength rating (Elo or Bradley-Terry) | Some international venues hosted only 1-2 matches, requiring hierarchical grouping by country. |
| **F. Bayesian Shrinkage** | `player_id, sample size (balls faced / legal balls bowled in clutch), variance of performance` | **Fully Available** | High | Beta-Binomial or Hierarchical Normal-Normal conjugate shrinkage model | Prior distribution specification must be empirically fitted across player cohorts (top-order vs finishers). |
| **G. Match-Level Consistency** | `match_id, player_id, performance under pressure per match` | **Fully Available** | High | Standard deviation and Gini coefficient of clutch contributions across individual matches | Distinguishing true consistency from variance in small-sample match opportunities. |
| **H. Posterior Ranking Probabilities** | `Bayesian posterior means and posterior standard deviations` | **Derivable from Component F** | High | Monte Carlo sampling from player posterior rating distributions to calculate P(Rank <= 10) | Computational overhead of MCMC / resampling; mitigated by vectorization in DuckDB/NumPy. |
| **I. Chronological Out-of-Sample Validation** | `match_date, season (2022-2024 train/val, 2025-2026 test)` | **Fully Available (2022 to 2026 timeline)** | High | Temporal train/test splitting harness respecting strict time arrow (no future data leakage) | IPL rules changed in 2023 with the Impact Player rule; must control for scoring environment inflation. |
| **J. Consensus Rankings Across Pressure Definitions** | `Multiple alternative pressure definitions (leverage-based, death-over-based, close-chase-based)` | **Fully Available** | High | Ensemble rank aggregation (Borda count / Copeland's method) across 3 distinct pressure definitions | Must present transparent individual ranking columns alongside the consensus ranking. |
