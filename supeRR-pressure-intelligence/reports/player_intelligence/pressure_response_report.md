# PERSONAL PRESSURE RESPONSE CURVES & ARCHETYPE TAXONOMY
**SupeRR Pressure Intelligence — Phase 3 Statistical Intelligence**
*Author: Senior Cricket Data Scientist & Quantitative Researcher*
*Date: November 2026*

---

## 1. Continuum of Pressure: Beyond Arbitrary Phase Comparisons

Traditional cricket commentary often equates "pressure" solely with the death overs (overs 16–20). This is empirically false:
- A run chase in over 4 where the batting team is 18/3 chasing 190 has astronomical Expected Leverage ($EL > 0.035$), requiring immediate crisis stabilization.
- A death over in an innings where the team is 130/2 in over 19 of the 1st innings has moderate leverage ($EL \sim 0.015$), requiring routine boundary hunting.

To capture genuine pressure dynamics, our system defines pressure continuously through **Expected Leverage ($EL_t$)** and monitors player performance across 4 standardized tiers:
1. **Low Pressure ($< P_{50}$, $EL < 0.01235$):** Routine match conditions.
2. **Moderate Pressure ($P_{50} - P_{75}$, $0.01235 \le EL < 0.02105$):** Elevating tactical tension.
3. **High Pressure ($P_{75} - P_{90}$, $0.02105 \le EL < 0.03276$):** Top 25% leverage; match turning points.
4. **Critical Pressure ($> P_{90}$, $EL \ge 0.03276$):** Top 10% leverage; extreme crisis or match-deciding balls.

---

## 2. Personal Pressure Response Curves

For each player, we construct an empirical performance trajectory across these 4 tiers, as well as a continuous slope $\beta_i$:

$$Y_{ij} = \alpha_i + \beta_i \cdot z(EL_j) + \epsilon_{ij}$$

where $z(EL_j)$ is the delivery's standardized Expected Leverage within the match.

### Player Classification Taxonomy

Every eligible player is classified into one of four statistical categories based on their empirical Clutch Delta ($\Delta_{\text{clutch}} = \bar{Y}_{\text{high}} - \bar{Y}_{\text{low}}$) and continuous slope $\beta_i$:

1. **Pressure Improver ($\Delta_{\text{clutch}} \ge +0.15$ and $\beta_i > +0.05$):**
   - Performance systematically escalates as leverage increases.
   - Elite composure under crisis; thrives on high-stakes execution.
2. **Pressure Stabiliser ($|\Delta_{\text{clutch}}| < 0.15$):**
   - Performance remains invariant to pressure.
   - High technical floor; reliable execution regardless of match situation.
3. **Pressure Deteriorator ($\Delta_{\text{clutch}} \le -0.15$ and $\beta_i < -0.05$):**
   - Performance systematically degrades as leverage spikes.
   - Susceptible to panic, elevated dot-ball percentage, or reckless dismissals in crunch moments.
4. **Insufficient Evidence ($N_{\text{press}} < 15$ deliveries):**
   - Sample too sparse for definitive classification; assigned prior shrinkage.

---

## 3. Pressure Archetypes

Beyond 1-dimensional rankings, tactical franchise intelligence requires **specialized functional profiles**:

### Batting Archetypes:
- **Rescuer:** Dominates in collapse situations (wickets lost $\ge 3$ in overs 1–10) through scoring efficiency and boundary generation.
- **Chase Finisher:** Elite performance in 2nd innings death overs (overs 16–20) under high leverage.
- **Powerplay Pressure Opener:** Executes under elevated early leverage against new-ball swing.
- **Collapse Stabiliser:** Minimizes dismissal hazard during batting collapses to preserve match viability.

### Bowling Archetypes:
- **Closer:** Executes death overs (overs 16–20) under high leverage with high dot-ball % and run suppression.
- **Wicket Breaker:** High probability of taking a bowler-credited wicket in critical leverage moments ($EL > P_{90}$).
- **Squeeze Bowler:** Generates dot balls and suppresses runs in middle overs (overs 7–15) to strangle the opposition.
- **Middle-Over Controller:** Sustained positive performance in middle overs.
