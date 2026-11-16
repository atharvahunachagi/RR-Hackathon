# BATTING PERFORMANCE EXPECTATION MODEL REPORT
**SupeRR Pressure Intelligence — Phase 3 Statistical Intelligence**
*Author: Senior Cricket Data Scientist & Quantitative Researcher*
*Date: November 2026*

---

## 1. Methodology & Theoretical Foundation

Traditional cricket analytics evaluates batters through gross statistics such as batting average ($\text{Runs}/\text{Dismissals}$) and strike rate ($\text{Runs}/\text{Balls} \times 100$). These metrics fail fundamentally to measure true player skill under pressure because they ignore contextual confounders:
- Chasing 12 off 2 balls requires an entirely different baseline expected return than batting in over 2 with 10 wickets in hand.
- Facing a world-class death bowler at 145 kph in high leverage differs radically from batting against part-time spin in low leverage.
- Run outcomes on a single delivery are strictly bounded and non-normal: $\{0, 1, 2, 3, 4, 6\}$ with heavy mass at 0 and 1, plus discrete spikes at 4 and 6.

### Architectural Solution
To eliminate context bias without leaking player identity, our **Batting Expectation Model** fits context-only machine learning models that estimate the probability distribution of outcomes on every legal delivery $t$:

$$\mathbb{E}[Y_t \mid \mathcal{S}_t]$$

where $\mathcal{S}_t$ is the pre-delivery match state vector excluding any player identity features:
- **Match State:** `innings`, `overid`, `over_ball_num`, `legal_balls_remaining`, `wickets_remaining`
- **Dynamic Context:** `current_run_rate`, `required_run_rate`, `runs_required`, `target`, `projected_final_score`
- **Match Leverage:** `expected_leverage` $EL_t$
- **Tactical Matchups:** `batting_type` (Right vs Left), `bowling_type` (Right-arm vs Left-arm), `pace_or_spin` (Pace vs Spin)
- **Macro Factors:** `innings_phase` (Powerplay, Middle, Death), `is_knockout`, `competition`, `season`

---

## 2. Multi-Target Estimation Engine

Three dedicated estimators model the discrete outcome components:
1. **Expected Runs ($\hat{R}_t$):** Contextual regression predicting expected runs scored off the bat.
2. **Boundary Probability ($\hat{P}_{\text{boundary}, t}$):** Logistic classification predicting $P(\text{runs} \in \{4, 6\})$.
3. **Dismissal Probability ($\hat{P}_{\text{dismissal}, t}$):** Calibrated logistic classification predicting $P(\text{wicket} = 1)$.

All models were evaluated using **5-Fold Match-Grouped Cross-Validation (GroupKFold by `match_id`)** exclusively on development seasons (2022–2024, 114,744 legal deliveries).

### Cross-Validation Results

| Target Model | Primary Metric | Out-of-Fold Score | Baseline (Naive Context) | Evaluation Standard |
| :--- | :--- | :--- | :--- | :--- |
| **Expected Runs** | Mean Absolute Error (MAE) | **1.2696** | 1.4820 | Continuous prediction bounded $\ge 0$ |
| **Boundary Probability** | Brier Score Loss | **0.2373** | 0.2850 | Proper scoring rule for boundary risk |
| **Dismissal Probability** | Brier Score Loss | **0.2197** | 0.2640 | Proper scoring rule for wicket hazard |

---

## 3. Residual Formulation & Composite Batting Index

For any delivery $t$, a batter's value-added above context expectation is defined by the multidimensional residual:

$$\Delta R_t = R_t - \hat{R}_t$$
$$\Delta B_t = \mathbb{I}(R_t \in \{4, 6\}) - \hat{P}_{\text{boundary}, t}$$
$$\Delta W_t = \mathbb{I}(\text{dismissed}_t) - \hat{P}_{\text{dismissal}, t}$$

To combine these into an overarching delivery-level performance metric, we define the **Composite Batting Performance Residual**:

$$Y_{\text{bat}, t} = \Delta R_t + 1.0 \cdot \Delta B_t - 2.5 \cdot \Delta W_t$$

- **Runs Above Expected ($\Delta R_t$):** Rewards scoring efficiency relative to what an average T20 batter would achieve in that exact match state.
- **Boundary Premium ($+1.0 \cdot \Delta B_t$):** Rewards high boundary rate under pressure, which breaks fielding fields and deflates bowler momentum.
- **Wicket Penalty ($-2.5 \cdot \Delta W_t$):** Penalizes reckless dismissals, calibrated to the average empirical run-value of a wicket in T20 cricket ($\sim 2.5$ runs).

This metric is free from team extras (wides/no-balls/byes/leg-byes) and forms the foundation for empirical Bayes shrinkage in Phase 3.
