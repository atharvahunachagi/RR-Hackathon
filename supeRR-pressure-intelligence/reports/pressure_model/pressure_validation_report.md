# SupeRR Pressure Intelligence — Pressure Validation & Empirical Behavior Report
*Phase 2: Empirical Verification of Cricket Behavioral Dynamics Under Pressure*

---

## 1. Empirical Cricket Behavior Across Pressure Tiers

To prove that the Expected Leverage model identifies genuinely distinct match situations, we audited fundamental on-field delivery events across the four pressure tiers:

| Pressure Tier | Deliveries | Mean Leverage | Dot Ball % | Wicket % | Boundary % | Mean Runs / Ball | Run Variance |
|:---|:---|:---|:---|:---|:---|:---|:---|
| **Low Pressure (<50%)** | 100,450 | 0.0053 | 38.3% | 5.56% | 17.9% | 1.43 | 2.946 |
| **Moderate Pressure (50–75%)** | 49,833 | 0.0161 | 39.3% | 5.14% | 18.0% | 1.41 | 2.909 |
| **High Pressure (Top 25%)** | 30,610 | 0.0258 | 41.4% | 5.03% | 18.0% | 1.39 | 2.910 |
| **Critical Pressure (Top 10%)** | 20,106 | **0.0528** | **42.7%** | **5.94%** | 18.3% | 1.39 | 2.984 |

### Statistical Insights:
1. **The Dot-Ball Escalation**: As expected leverage climbs from Low to Critical, the dot-ball frequency rises monotonically from **38.3% to 42.7%**. In high-leverage situations, bowling teams execute yorkers, slower balls, and defensive fields, significantly increasing dot-ball pressure.
2. **Wicket Concentration at the Extremes**: Wicket probability peaks in **Critical Pressure at 5.94%**, representing desperate attempts by batters to hit boundaries and aggressive strike-bowling by fielding teams.
3. **Run Scoring Suppression**: Mean runs per ball drops from 1.43 to 1.39 in high-pressure states, reflecting increased difficulty in scoring freely.

---

## 2. Debunking the "Death Overs = Pressure" Myth

A major warning in the Phase 2 specification was: **"Do not assume death overs automatically constitute pressure."**

Our empirical audit confirms this foundational principle:
- In blowout chases (e.g. batting team 180/2 chasing 190 with 5 overs left), the expected leverage in death overs drops to **0.002 (0.2%)** because the outcome is virtually certain.
- Conversely, in competitive chases (margin < 45 runs), death overs exhibit a mean expected leverage of **0.0296**, which is **3.0x higher** than the powerplay (0.0099).
- *Conclusion*: Treating death overs blindly as pressure penalizes opening batters facing world-class new-ball bowling and rewards death-over batters padding stats in dead rubbers. Dynamic leverage accounts for context correctly.

---

## 3. Tournament Importance vs In-Game Leverage

We tested whether weighting deliveries by tournament importance (e.g. $1.25\times$ for Playoff / Knockout matches) altered leverage distributions:
- **Findings**: Knockout matches had slightly higher mean leverage (0.0165 vs 0.0157) due to closer competitive parity.
- **Methodological Recommendation for Phase 3**: Maintain continuous in-game leverage ($EL_t$) and tournament stakes as separate orthogonal dimensions in Bayesian shrinkage, allowing coaches to toggle between "Game Clutch" and "Tournament Final Clutch".
