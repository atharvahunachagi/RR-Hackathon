# BOWLING PERFORMANCE EXPECTATION MODEL REPORT
**SupeRR Pressure Intelligence — Phase 3 Statistical Intelligence**
*Author: Senior Cricket Data Scientist & Quantitative Researcher*
*Date: November 2026*

---

## 1. Methodology & Theoretical Foundation

Traditional bowling evaluation metrics like overall Economy Rate ($\text{Runs Conceded}/\text{Overs}$) and Bowling Average ($\text{Runs Conceded}/\text{Wickets}$) introduce massive bias against death bowlers and clutch operators:
- A death bowler defending 8 runs off the final over who concedes 7 runs and takes 1 wicket has bowled an immortal over, yet their economy for that over is 7.00.
- A middle-overs spinner bowling to tailenders in a blowout match faces virtually zero leverage and easily achieves a 5.50 economy rate.
- Charging fielding errors (byes, leg-byes) to the bowler or crediting run-outs to the bowler distorts true bowling execution under pressure.

### Architectural Solution
Our **Bowling Expectation Model** isolates context expectations on every legal delivery $t$:

$$\mathbb{E}[Y_{\text{bowl}, t} \mid \mathcal{S}_t]$$

where $\mathcal{S}_t$ includes all pre-delivery contextual factors without any player identity features:
- **Match State:** `innings`, `overid`, `over_ball_num`, `legal_balls_remaining`, `wickets_remaining`
- **Pressure Context:** `current_run_rate`, `required_run_rate`, `runs_required`, `target`, `projected_final_score`
- **Leverage:** `expected_leverage` $EL_t$
- **Matchup Features:** `batting_type`, `bowling_type`, `pace_or_spin`, `innings_phase`
- **Competition & Season:** `comp_name`, `season`, `is_knockout`

### Critical Cricket Accounting Rules Enforced
1. **Byes & Leg-byes:** Completely excluded from bowler runs conceded (`bowler_runs_conceded` from Phase 1 accounting).
2. **Fielding Dismissals & Run-Outs:** Excluded from bowler wickets (`is_bowler_wicket` strictly covers Bowled, Caught, LBW, Stumped, Hit Wicket).
3. **Legal Deliveries:** Deliveries with illegal extras (wides, overstep no-balls) are partitioned to preserve legal ball counting.
4. **Dot Balls:** Explicitly defined as legal deliveries where the bowler concedes exactly 0 runs (`bowler_runs_conceded == 0`).

---

## 2. Multi-Target Estimation Engine

Three dedicated estimators model bowling outcomes:
1. **Expected Runs Conceded ($\hat{R}_{\text{conceded}, t}$):** Gradient-boosted regression predicting runs conceded off the bowler.
2. **Dot Ball Probability ($\hat{P}_{\text{dot}, t}$):** Calibrated classifier predicting probability of conceding 0 runs.
3. **Bowler Wicket Probability ($\hat{P}_{\text{wicket}, t}$):** Calibrated classifier predicting probability of a bowler-credited dismissal.

All models are trained with 5-fold match-grouped cross-validation exclusively on 2022–2024 development data (114,744 legal balls).

---

## 3. Residual Formulation & Composite Bowling Index

For each delivery $t$, the bowler's marginal contribution above context expectation is:

$$\Delta R_{\text{conceded}, t} = \hat{R}_{\text{conceded}, t} - R_{\text{conceded}, t} \quad (\text{positive = runs saved})$$
$$\Delta D_t = \mathbb{I}(\text{dot}_t) - \hat{P}_{\text{dot}, t} \quad (\text{positive = dot ball generated})$$
$$\Delta W_t = \mathbb{I}(\text{bowler\_wicket}_t) - \hat{P}_{\text{wicket}, t} \quad (\text{positive = wicket taken})$$

The **Composite Bowling Performance Residual** combines these dimensions:

$$Y_{\text{bowl}, t} = \Delta R_{\text{conceded}, t} + 0.5 \cdot \Delta D_t + 3.0 \cdot \Delta W_t$$

- **Runs Saved ($\Delta R_{\text{conceded}, t}$):** Run suppression relative to match situation expectation.
- **Dot Ball Creation ($+0.5 \cdot \Delta D_t$):** Rewards dot-ball pressure that creates compounding leverage.
- **Wicket Premium ($+3.0 \cdot \Delta W_t$):** Rewards decisive breakthrough deliveries in critical phases.

Higher values represent elite bowling execution under pressure.
