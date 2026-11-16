# SUPERR PRESSURE INTELLIGENCE — COMPREHENSIVE METHODOLOGY REPORT
**Rajasthan Royals SupeRR Selector Season 2 Hackathon**
*Authors: Senior Sports Data Scientist, Cricket Analytics Researcher & Quantitative Architect*

---

## 1. Introduction & The Pressure Confounding Problem
In contemporary T20 franchise analytics, evaluations routinely rely on aggregate statistics: Batting Strike Rate, Batting Average, Bowling Economy Rate, and phase breakdowns (e.g., Death Overs). These metrics suffer from four fatal statistical biases:
1. **Context Blindness:** A strike rate of 140 when chasing 12 off 2 overs against elite yorker execution is match-winning; a strike rate of 150 when chasing 90 off 10 overs with 9 wickets in hand is routine.
2. **Phase != Leverage Fallacy:** Death overs (16–20) are assumed to be "high pressure" by default. In reality, a blowout match where the batting team is 130/2 chasing 140 in over 17 has almost zero leverage ($EL < 0.005$), whereas over 4 in a steep chase where 3 wickets have fallen has extreme leverage ($EL > 0.035$).
3. **Small Sample Volatility:** Top-quartile leverage deliveries constitute only ~25% of match events. Evaluating players on unregularized sample means elevates small-sample flukes and unfairly punishes single-match failures.
4. **Information Leakage:** Models that tune thresholds on holdout evaluation sets produce artificially inflated predictive claims that fail in live production.

---

## 2. Dynamic Pressure Detection Engine
To objectively measure how much a delivery matters to the match outcome, we distinguish four non-interchangeable concepts:
- **Win Probability ($WP_t$):** $P(\text{Batting Team Wins} \mid \text{Match State } \mathcal{S}_t)$ evaluated via calibrated gradient boosting models trained exclusively on development data (2022–2024).
- **Expected Leverage ($EL_t$):** The expected swing in win probability across the distribution of prospective outcomes on delivery $t$:
  $$EL_t = \sum_{o \in \mathcal{O}} P(o \mid \mathcal{S}_t) \cdot |WP_{t+1}(o) - WP_t|$$
- **Win Probability Added ($WPA_t$):** The actual ex-post swing: $WPA_t = WP_{t+1} - WP_t$, disaggregated across batter, bowler, and fielding contributions.
- **Empirical Leverage Tiers:** Frozen on development seasons (2022–2024) to guarantee zero temporal leakage:
  - Low Pressure ($< P_{50}$, $EL < 0.01235$)
  - Moderate Pressure ($P_{50} - P_{75}$, $0.01235 \le EL < 0.02105$)
  - High Pressure ($P_{75} - P_{90}$, $0.02105 \le EL < 0.03276$)
  - Critical Pressure ($> P_{90}$, $EL \ge 0.03276$)

---

## 3. Contextual Performance Expectation Models
Before attributing player skill, we predict the baseline context expectation using XGBoost models fitted strictly on dev data (114,744 legal balls) without any player identity features:
- **Batting:** Expected Runs ($\hat{R}_t$, MAE: `1.2696`), Boundary Prob ($\hat{P}_{\text{bnd}}$, Brier: `0.2373`), Dismissal Prob ($\hat{P}_{\text{dism}}$, Brier: `0.2197`).
  $$\text{Batting Composite Residual } Y_{\text{bat}} = (R - \hat{R}) + 1.0 \cdot (\mathbb{I}_{\text{bnd}} - \hat{P}_{\text{bnd}}) - 2.5 \cdot (\mathbb{I}_{\text{dism}} - \hat{P}_{\text{dism}})$$
- **Bowling:** Expected Runs Conceded ($\hat{R}_{\text{conceded}}$, MAE: `1.2700`), Dot Prob ($\hat{P}_{\text{dot}}$, Brier: `0.2254`), Bowler Wicket Prob ($\hat{P}_{\text{wkt}}$, Brier: `0.2207`).
  $$\text{Bowling Composite Residual } Y_{\text{bowl}} = (\hat{R}_{\text{conceded}} - R_{\text{conceded}}) + 0.5 \cdot (\mathbb{I}_{\text{dot}} - \hat{P}_{\text{dot}}) + 3.0 \cdot (\mathbb{I}_{\text{wkt}} - \hat{P}_{\text{wkt}})$$

---

## 4. Empirical-Bayes Shrinkage & Match-Cluster Bootstrap
To govern small-sample uncertainty, we apply **Normal-Normal Conjugate Empirical-Bayes Shrinkage**:
$$\hat{\theta}_i = (1 - B_i) \bar{y}_i + B_i \mu_0, \quad B_i = \frac{\sigma_i^2 / n_i}{\sigma_i^2 / n_i + \tau^2}$$
where $\mu_0$ (population mean) and $\tau^2$ (between-player dispersion) are estimated from the league.

### Match-Cluster Bootstrap (500 iterations):
Entire matches are resampled with replacement to account for intra-match correlation. Within each draw, all players are ranked simultaneously.
- **Top-10 Probability:** $P(\text{Top 10}) = \frac{1}{B} \sum_{b=1}^B \mathbb{I}(\text{Rank}_b \le 10)$.
- **Credible Intervals:** Evaluated directly from the 5th and 95th percentiles of bootstrap draws.

---

## 5. Rajasthan Royals Recruitment Intelligence (RRPFS)
The **RR Pressure Fit Score (RRPFS)** combines:
- **Pressure Ability (35%):** Bayesian posterior rating under high leverage.
- **Reliability (25%):** Exposure breadth across matches, deliveries, and seasons.
- **Role Specific Need (20%):** Tactical alignment with RR historical weaknesses.
- **Top-10 Probability (10%):** Elite performance ceiling.
- **Clutch Delta (10%):** Elevation over personal baseline.
