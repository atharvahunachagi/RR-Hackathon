# CRICKET PRESSURE ARCHETYPE TAXONOMY REPORT
**SupeRR Pressure Intelligence — Phase 3 Statistical Intelligence**
*Author: Senior Cricket Data Scientist & Quantitative Researcher*
*Date: November 2026*

---

## 1. Executive Summary

A single scalar rating, while mathematically valuable for ranking, obscures functional specialization. A franchise preparing for an IPL mega-auction or match tactical planning needs to know **how** a player delivers value under pressure.

To meet this franchise need, we designed a **Multi-Dimensional Pressure Archetype Engine** that decomposes player residuals across situational contexts.

---

## 2. Batting Archetypes

| Archetype | Operational Definition | Primary Component Metric | Key Tactical Value |
| :--- | :--- | :--- | :--- |
| **Chase Finisher** | Overs 16–20 in 2nd Innings under High Leverage ($EL \ge P_{75}$) | Composite Residual $\ge +0.20$ in chase death overs | Closes out tight run chases; ice-cold boundary execution. |
| **Rescuer** | Innings where $\ge 3$ wickets lost in overs 1–10 | Runs Above Expected + Boundary Residual $\ge +0.20$ | Rebuilds after top-order collapse without stagnating run rate. |
| **Collapse Stabiliser** | Innings where $\ge 3$ wickets lost in overs 1–10 | Dismissal Residual $\le -0.05$ (fewer wickets than expected) | Batting anchor that preserves wickets in crisis moments. |
| **Powerplay Pressure Opener** | Overs 1–6 under elevated leverage ($EL \ge P_{75}$) | Composite Residual $\ge +0.20$ in Powerplay | Attacks elite new-ball bowling in high-stakes knockout games. |

---

## 3. Bowling Archetypes

| Archetype | Operational Definition | Primary Component Metric | Key Tactical Value |
| :--- | :--- | :--- | :--- |
| **Closer** | Overs 16–20 under High Leverage ($EL \ge P_{75}$) | Composite Residual $\ge +0.20$ in death overs | Executes yorkers and change-ups to defend tight totals. |
| **Wicket Breaker** | Critical Pressure Moments ($EL \ge P_{90}$) | Wicket Residual $\ge +0.03$ (takes wickets when match hangs in balance) | Breaks crucial partnerships in game-defining moments. |
| **Squeeze Bowler** | Middle Overs (7–15) across all leverage | Runs Saved + Dot Residual $\ge +0.15$ | Creates compounding dot-ball pressure that induces errors. |
| **Middle-Over Controller**| Middle Overs (7–15) across all leverage | Composite Residual $\ge +0.15$ | Maintains territorial match control through the middle phase. |

---

## 4. Multi-Archetype Assignment Rules
- Players are scored independently on each archetype.
- A player may qualify for multiple archetypes (e.g. an elite all-phase bowler can be both a *Closer* and a *Wicket Breaker*).
- Players with insufficient situational sample or balanced profiles are designated as *Contextual Contributors*, avoiding forced misclassification.
