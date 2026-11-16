# BAYESIAN HIERARCHICAL MODEL & EMPIRICAL-BAYES SHRINKAGE REPORT
**SupeRR Pressure Intelligence — Phase 3 Statistical Intelligence**
*Author: Senior Cricket Data Scientist & Quantitative Researcher*
*Date: November 2026*

---

## 1. The Core Analytical Problem: Small-Sample Distortion in Pressure Situations

In T20 cricket, high-leverage and critical-pressure moments occur on a minority of deliveries:
- Top 25% Expected Leverage represents only 25% of match events ($\sim 60$ deliveries per match).
- Critical Pressure (Top 10%) represents only $\sim 24$ deliveries per match.
- Consequently, individual players often have small sample sizes in extreme leverage situations (e.g., 15–40 deliveries over 2–3 seasons).

Unregularized statistical estimators (such as raw strike rate in death overs or unadjusted runs above expected) suffer from extreme small-sample noise:
1. **Fluke Outliers:** A lower-order tailender who strikes two lucky sixes in 5 balls has an unadjusted pressure strike rate of 240.0.
2. **Punitive Small Samples:** A premier player who gets dismissed once on a 2-ball cameo in critical pressure is unfairly branded a "choker".
3. **Selection & Exposure Bias:** Top-order batters and death specialists face vastly different leverage exposure volumes.

To solve this, our Bayesian engine applies **Empirical-Bayes Hierarchical Shrinkage** coupled with **Match-Cluster Bootstrap Posterior Approximations**.

---

## 2. Mathematical Formulation: Normal-Normal Conjugate Shrinkage

For player $i$ with $n_i$ deliveries under pressure, let $\bar{y}_i$ denote their sample mean performance residual and $s_i^2$ their sample variance.

Under the hierarchical model:

$$y_{ij} \sim \mathcal{N}(\theta_i, \sigma^2)$$
$$\theta_i \sim \mathcal{N}(\mu_0, \tau^2)$$

where:
- $\theta_i$ is the player's true latent pressure ability.
- $\mu_0$ is the population prior mean (the league-wide average performance under pressure).
- $\tau^2$ is the between-player variance (the true dispersion of clutch ability across the league).
- $\sigma^2$ is the within-player delivery-to-delivery variance.

### Hyperprior Estimation via Empirical Bayes
Rather than picking arbitrary informative priors, $\mu_0$ and $\tau^2$ are estimated empirically from all players with sufficient evidence ($n \ge 15$):

$$\hat{\mu}_0 = \sum_i w_i \bar{y}_i, \quad w_i = \frac{n_i}{\sum_k n_k}$$
$$\hat{\tau}^2 = \max\left( \sum_i w_i (\bar{y}_i - \hat{\mu}_0)^2 - \frac{1}{K}\sum_i \frac{s_i^2}{n_i}, \; 0.001 \right)$$

### Posterior Derivation
The conditional posterior distribution of $\theta_i$ given the data is Normal:

$$\theta_i \mid \text{data} \sim \mathcal{N}(\hat{\theta}_i, V_i)$$

where the shrinkage factor $B_i \in [0, 1]$ determines how much weight is given to the population prior vs the observed sample:

$$B_i = \frac{\frac{s_i^2}{n_i}}{\frac{s_i^2}{n_i} + \hat{\tau}^2}$$
$$\hat{\theta}_i = (1 - B_i) \bar{y}_i + B_i \hat{\mu}_0$$
$$V_i = \frac{1}{\frac{n_i}{s_i^2} + \frac{1}{\hat{\tau}^2}}$$

### Behavior of the Shrinkage Factor $B_i$
- **Large Sample Size ($n_i \to \infty$):** $B_i \to 0 \implies \hat{\theta}_i \to \bar{y}_i$ (the data speaks for itself, minimal shrinkage).
- **Small Sample Size ($n_i \to 0$):** $B_i \to 1 \implies \hat{\theta}_i \to \hat{\mu}_0$ (shrunk heavily towards the league average, eliminating lucky fluke rankings).
- **High Variance ($s_i^2 \gg \tau^2$):** Eradicates erratic volatility and demands consistency.

---

## 3. Match-Cluster Bootstrap Posterior Engine

To avoid relying on asymptotic normal approximations and to correctly model **within-match clustering**, we implement a **Match-Cluster Bootstrap Engine** (500–1000 draws).

### Algorithmic Execution:
1. In each bootstrap iteration $b \in \{1, \dots, B\}$, resample entire matches with replacement.
2. All deliveries from sampled matches are assembled into the bootstrap universe.
3. Hyperpriors $(\mu_0^{(b)}, \tau^{2(b)})$ and shrunken estimates $\hat{\theta}_i^{(b)}$ are computed.
4. **Exact Ranking Evaluation:** All players are ranked from $1$ to $K$ *within each bootstrap draw*:
   $$r_i^{(b)} = \text{Rank}(\hat{\theta}_i^{(b)})$$
5. **Exact Top-10 Probability:**
   $$P(\text{Top 10})_i = \frac{1}{B} \sum_{b=1}^B \mathbb{I}(r_i^{(b)} \le 10)$$

This strictly adheres to the principle: **$P(\text{Top 10})$ must never be derived from a point estimate, but from the full joint ranking distribution across posterior realizations.**
