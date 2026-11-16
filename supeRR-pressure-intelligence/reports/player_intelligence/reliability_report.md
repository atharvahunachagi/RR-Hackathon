# PLAYER RELIABILITY & SAMPLE-ROBUSTNESS REPORT
**SupeRR Pressure Intelligence — Phase 3 Statistical Intelligence**
*Author: Senior Cricket Data Scientist & Quantitative Researcher*
*Date: November 2026*

---

## 1. Principles of Pressure Reliability in Cricket Intelligence

A fundamental flaw in naive cricket data science is treating a delivery as an independent and identically distributed (i.i.d.) trial regardless of match context.
- **Delivery Clustering:** A batter who accumulates 30 pressure deliveries across a single anomalous innings has demonstrated single-match peak performance, but zero longitudinal reliability.
- **Longitudinal Reliability:** A batter who delivers 30 pressure balls distributed across 10 distinct matches and 3 separate seasons against diverse bowling attacks and pitch conditions has demonstrated **repeatable clutch skill**.

### Multi-Dimensional Reliability Framework
Our **Player Reliability Engine** measures:
1. **Exposure Breadth:** Number of distinct pressure matches ($M_{\text{press}}$), total matches, and active seasons ($S$).
2. **Delivery Depth:** Total deliveries faced under elevated leverage ($N_{\text{press}}$, Top 25% Expected Leverage).
3. **Match Consistency ($\text{PosMatch}\%$):** Fraction of pressure matches where the player's match-level residual was positive:
   $$\text{PosMatch}\% = \frac{1}{M_{\text{press}}} \sum_{m=1}^{M_{\text{press}}} \mathbb{I}(\bar{Y}_{im} > 0)$$
4. **Match-to-Match Volatility ($\sigma_{\text{match}}^2$):** Empirical variance of player performance across matches.
5. **Bayesian Posterior Probability of Positive Clutch ($P(\Delta > 0)$):** Fraction of posterior draws where the player's pressure performance exceeds their baseline performance.

---

## 2. Confidence Tier Classification

Rather than discarding players below arbitrary minimum thresholds, we classify all players into transparent confidence tiers:

| Confidence Tier | Criteria | Statistical Interpretation | Hackathon Eligibility |
| :--- | :--- | :--- | :--- |
| **High Confidence** | $M_{\text{press}} \ge 15$, $N_{\text{press}} \ge 50$, $S \ge 2$ | Extremely robust longitudinal evidence; tight credible intervals. | Fully eligible for official Top 10 rankings. |
| **Moderate Confidence** | $M_{\text{press}} \ge 8$, $N_{\text{press}} \ge 25$ | Reliable sample; moderate posterior shrinkage applied. | Eligible with uncertainty flags noted. |
| **Emerging / Small Sample** | $M_{\text{press}} \ge 3$, $N_{\text{press}} \ge 10$ | High talent ceiling but wide credible intervals; heavy shrinkage. | Excluded from primary Top 10; flagged for scouting. |
| **Low Evidence** | $N_{\text{press}} < 10$ | Insufficient evidence under leverage; shrunk to population mean. | Ineligible for pressure rankings. |

---

## 3. Composite Reliability Score Formulation

To provide a single interpretable metric ($0 - 100$ scale), the **Reliability Score** is computed:

$$\text{Reliability} = \left( 0.35 \cdot \min\left(\frac{M_{\text{press}}}{25}, 1\right) + 0.25 \cdot \min\left(\frac{N_{\text{press}}}{100}, 1\right) + 0.20 \cdot \min\left(\frac{S}{3}, 1\right) + 0.20 \cdot \text{PosMatch}\% \right) \times 100$$

This formulation penalizes one-match wonders, rewards multi-year match-winners, and seamlessly integrates into executive franchise decision-making.
