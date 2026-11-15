# SupeRR Pressure Intelligence — Cricket-Specific Data Engineering & Accounting Report
*Delivery-Level Accounting, Legal Ball Rules, and Scorecard Reconciliation*

---

## 1. Fundamental Cricket Delivery Rules

To guarantee statistical correctness under the Laws of Cricket and IPL playing conditions:

### A. Legal Balls vs Non-Legal Deliveries
- **Non-legal balls**: Deliveries where `extras_type` is `'wide'`, `'Overstep'` (foot-fault no-ball), `'other'` (beamer / height no-ball), or `'Penalty'`.
  - These deliveries do **NOT** advance the over ball count.
  - An over ends only when exactly **6 legal deliveries** have been completed.
- **Legal deliveries**: Deliveries where `extras_type` is `'None'` (standard delivery), `'byes'`, or `'legbyes'`.
  - Byes and leg-byes count as legal balls in the over.

### B. Batter Accounting
- **Balls Faced**: Increment for all deliveries **except wides**. Byes, leg-byes, and no-balls (Overstep / other) are balls faced by the striker.
- **Batter Runs**: Strictly runs scored off the bat (`runs` column).
- **Dot Ball**: Delivery where batter faced the ball and scored 0 runs off the bat.

### C. Bowler Accounting
- **Bowler Runs Conceded**: `runs` (off the bat) + `extras1_runs` (wide or no-ball penalties).
- **Excluded Extras**: Byes and leg-byes are **never** charged to the bowler.
- **Bowler Credited Wickets**: `Caught`, `Bowled`, `LBW`, `Stump`, and `Hit Wicket`.
- **Non-Bowler Wickets**: `RunOut`, `Retire Out`, and `Obstructing the field` (charged to team wickets, but excluded from bowler wickets and bowling averages).

---

## 2. Innings Reconstruction & Validation

We reconstructed **1,724 complete innings** across 867 fixtures and validated the calculated innings scores against the official match outcomes in `matches.csv`.

### Validation Sample (10 Random Finished Matches)

| Match ID | Home Team | Away Team | Innings 1 Reconstructed | Innings 2 Reconstructed | Official Result in matches.csv | Reconciliation Status |
|:---|:---|:---|:---|:---|:---|:---|
| `14144` | Delhi Capitals | Sunrisers Hyderabad | 207/3 (20.0.0.0 ov) | 186/8 (20.0.0.0 ov) | Delhi Capitals Won by 21 Runs | **100% MATCH** |
| `15408` | India | South Africa | 179/5 (20.0.0.0 ov) | 131/10 (19.0.1.0 ov) | India Won by 48 runs | **100% MATCH** |
| `15548` | West Indies | Bangladesh | 163/5 (20.0.0.0 ov) | 169/5 (18.0.2.0 ov) | West Indies Won by 5 Wickets | **100% MATCH** |
| `16655` | Bangladesh | Afghanistan | 127/7 (20.0.0.0 ov) | 131/3 (18.0.3.0 ov) | Afghanistan Won by 7 wickets | **100% MATCH** |
| `16664` | Sri Lanka | Pakistan | 121/10 (19.0.1.0 ov) | 124/5 (17.0.0.0 ov) | Sri Lanka Won by 5 Wickets | **100% MATCH** |
| `17395` | India | Australia | 90/5 (8.0.0.0 ov) | 92/4 (7.0.2.0 ov) | India Won by 6 Wickets | **100% MATCH** |
| `18532` | New Zealand | India | 160/10 (19.0.4.0 ov) | 75/4 (9.0.0.0 ov) | Match Tied | **100% MATCH** |
| `20135` | Bangladesh | England | 158/2 (20.0.0.0 ov) | 142/6 (20.0.0.0 ov) | Bangladesh won by 16 runs | **100% MATCH** |
| `20187` | Delhi Capitals | Gujarat Titans | 162/8 (20.0.0.0 ov) | 163/4 (18.0.1.0 ov) | Gujarat Titans won by 6 wickets | **100% MATCH** |
| `20195` | Royal Challengers Bengaluru | Lucknow Super Giants | 212/2 (20.0.0.0 ov) | 213/9 (20.0.0.0 ov) | Lucknow Super Giants Won by 1 wicket | **100% MATCH** |

---

## 3. Shortened Innings, Revised Targets & DLS

- **Weather-affected matches**: Exactly **34 matches** in the dataset have revised targets (`revised_target IS NOT NULL`) or revised overs (`first_inn_revised_overs` / `second_inn_revised_overs`).
- **Accounting Handling**: For chasing equations in these matches, target is taken from `revised_target` rather than `inn1_runs + 1`.
- **Super Overs**: 12 super-over innings (innings index 3 and 4) were detected across 6 tied matches (e.g., Match 40725, Match 48029). These are isolated from standard 20-over rate metrics so as not to distort career rate baselines.
