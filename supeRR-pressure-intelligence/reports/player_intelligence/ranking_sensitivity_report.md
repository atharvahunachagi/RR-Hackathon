# MULTI-SCENARIO CONSENSUS RANKINGS & SENSITIVITY REPORT
**SupeRR Pressure Intelligence — Phase 3 Statistical Intelligence**
*Author: Senior Cricket Data Scientist & Quantitative Researcher*
*Date: November 2026*

---

## 1. Sensitivity Analysis Architecture

A critical tenet of rigorous quantitative research is testing whether findings are artifacts of a specific parameterization. If a player ranks #1 only under one specific cut-off but drops to #50 under slight perturbations, their ranking lacks robustness.

To evaluate ranking stability, we formulated **six independent pressure paradigms**:
1. **Scenario 1 — Continuous Leverage Weighting:** Every delivery weighted strictly by its pre-delivery Expected Leverage $w_j = EL_j$.
2. **Scenario 2 — Top 25% Leverage Cut-off:** Evaluates deliveries in the top quartile of empirical leverage ($EL \ge 0.02105$).
3. **Scenario 3 — Critical Pressure Cut-off (Top 10%):** Evaluates crisis deliveries ($EL \ge 0.03276$).
4. **Scenario 4 — Chase-Only Pressure:** Evaluates 2nd innings deliveries where a concrete target and required run rate govern decision-making.
5. **Scenario 5 — Death-Over Pressure:** Conventional cricket definition isolating overs 16–20.
6. **Scenario 6 — Crisis / Collapse Situations:** Isolates deliveries where 3 or more wickets have fallen within the first 10 overs.

---

## 2. Statistical Concordance Metrics

Across all eligible players ($N_{\text{press}} \ge 15$), we evaluate concordance across scenarios using:
- **Spearman Rank Correlation ($\rho$):** Measures monotonic alignment between ranking vectors.
- **Kendall's Tau ($\tau$):** Measures pairwise order preservation.
- **Top-10 Overlap ($\mathcal{J}_{10}$):** Jaccard index of top-10 set intersection.
- **Borda Count Ranking:** Sum of ordinal ranks across all 6 scenarios, identifying the **most universally robust clutch players**.
- **Rank Variability ($\sigma_{\text{rank}}$):** Standard deviation of a player's rank across the 6 paradigms.

### Methodological Selection of the Primary Model
While Borda count serves as an essential robustness check, the **Bayesian Hierarchical Leverage Model (Scenario 2 with Continuous Shrinkage)** is selected as the **Official Hackathon Primary Ranking**:
1. **Mathematical Superiority:** Partial pooling prevents small-sample overfitting, whereas raw Borda ranks treat sparse scenarios (e.g. collapse situations with 8 balls) equally with dense scenarios.
2. **Predictive Validity:** As demonstrated in our temporal validation, the Bayesian model achieves the highest out-of-sample forward correlation on 2025–2026 data.
3. **Risk-Aware Decision Making:** Only the Bayesian model provides credible intervals and genuine posterior probabilities of top-10 inclusion.
