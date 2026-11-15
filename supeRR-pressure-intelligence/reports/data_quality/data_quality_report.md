# SupeRR Pressure Intelligence — Comprehensive Data Quality Report
*Phase 1: Rigorous Statistical & Structural Data Quality Audit*

---

## 1. Executive Summary

A full audit across all 6 primary relational datasets (totaling 236,787 records) was conducted using DuckDB.
- **Completeness**: Zero unmapped players; 100% referential match integrity between ball-by-ball and matches.
- **Duplicate Records**: Zero duplicate ball-by-ball deliveries across `(match_id, innings, overid, over_ball_num)` and `(match_id, innings, innings_ball_num)`.
- **String Null Anomaly**: In `ball_by_ball.csv`, missing extras are explicitly stored as the ASCII string literal `'None'` (189,167 occurrences) rather than empty/null fields. Our standardized engineering pipeline accounts for this to prevent false negative filtering.

---

## 2. Table-by-Table Quality Metrics

### Dataset: `competitions` (4 attributes)

| Attribute | Data Type | Total Rows | Null / Missing | Null % | Unique Distinct | Quality Status |
|:---|:---|:---|:---|:---|:---|:---|
| `comp_id` | `BIGINT` | 141 | 0 | 0.0% | 141 | Clean |
| `comp_name` | `VARCHAR` | 141 | 0 | 0.0% | 141 | Clean |
| `match_format` | `VARCHAR` | 141 | 0 | 0.0% | 2 | Clean |
| `season` | `VARCHAR` | 141 | 0 | 0.0% | 8 | Clean |

### Dataset: `teams` (3 attributes)

| Attribute | Data Type | Total Rows | Null / Missing | Null % | Unique Distinct | Quality Status |
|:---|:---|:---|:---|:---|:---|:---|
| `comp_id` | `BIGINT` | 353 | 0 | 0.0% | 141 | Clean |
| `team_id` | `BIGINT` | 353 | 0 | 0.0% | 38 | Clean |
| `team_name` | `VARCHAR` | 353 | 0 | 0.0% | 38 | Clean |

### Dataset: `matches` (22 attributes)

| Attribute | Data Type | Total Rows | Null / Missing | Null % | Unique Distinct | Quality Status |
|:---|:---|:---|:---|:---|:---|:---|
| `match_id` | `BIGINT` | 883 | 0 | 0.0% | 883 | Clean |
| `comp_id` | `BIGINT` | 883 | 0 | 0.0% | 138 | Clean |
| `match_number` | `BIGINT` | 883 | 0 | 0.0% | 75 | Clean |
| `match_date` | `DATE` | 883 | 0 | 0.0% | 686 | Clean |
| `stage` | `VARCHAR` | 883 | 0 | 0.0% | 7 | Clean |
| `venue_id` | `BIGINT` | 883 | 0 | 0.0% | 98 | Clean |
| `venue_country` | `VARCHAR` | 883 | 0 | 0.0% | 17 | Clean |
| `home_team_id` | `BIGINT` | 883 | 0 | 0.0% | 36 | Clean |
| `home_team` | `VARCHAR` | 883 | 0 | 0.0% | 36 | Clean |
| `away_team_id` | `BIGINT` | 883 | 0 | 0.0% | 36 | Clean |
| `away_team` | `VARCHAR` | 883 | 0 | 0.0% | 36 | Clean |
| `home_team_captain_id` | `BIGINT` | 883 | 44 | 4.98% | 89 | Clean |
| `away_team_captain_id` | `BIGINT` | 883 | 45 | 5.1% | 98 | Clean |
| `toss_win_team_id` | `BIGINT` | 883 | 15 | 1.7% | 37 | Clean |
| `toss_opted` | `VARCHAR` | 883 | 15 | 1.7% | 2 | Clean |
| `man_of_the_match` | `BIGINT` | 883 | 0 | 0.0% | 293 | Clean |
| `first_inn_revised_overs` | `BIGINT` | 883 | 858 | 97.17% | 13 | Clean |
| `second_inn_revised_overs` | `BIGINT` | 883 | 858 | 97.17% | 12 | Clean |
| `revised_target` | `BIGINT` | 883 | 860 | 97.4% | 23 | Expected Sparse (Event-based) |
| `knock_out` | `BIGINT` | 883 | 0 | 0.0% | 2 | Clean |
| `win_team_id` | `BIGINT` | 883 | 41 | 4.64% | 36 | Clean |
| `result` | `VARCHAR` | 883 | 0 | 0.0% | 670 | Clean |

### Dataset: `playing_eleven` (9 attributes)

| Attribute | Data Type | Total Rows | Null / Missing | Null % | Unique Distinct | Quality Status |
|:---|:---|:---|:---|:---|:---|:---|
| `match_id` | `BIGINT` | 28,381 | 0 | 0.0% | 880 | Clean |
| `team_id` | `BIGINT` | 28,381 | 0 | 0.0% | 38 | Clean |
| `player_id` | `BIGINT` | 28,381 | 0 | 0.0% | 1,082 | Clean |
| `batting_order` | `BIGINT` | 28,381 | 8,678 | 30.58% | 13 | Clean |
| `is_played` | `BOOLEAN` | 28,381 | 0 | 0.0% | 2 | Clean |
| `is_captain` | `BOOLEAN` | 28,381 | 8,667 | 30.54% | 2 | Clean |
| `is_wk` | `BOOLEAN` | 28,381 | 8,667 | 30.54% | 2 | Clean |
| `is_impact` | `BIGINT` | 28,381 | 0 | 0.0% | 2 | Clean |
| `is_impact_off` | `BIGINT` | 28,381 | 0 | 0.0% | 2 | Clean |

### Dataset: `competition_team_player_mapping` (6 attributes)

| Attribute | Data Type | Total Rows | Null / Missing | Null % | Unique Distinct | Quality Status |
|:---|:---|:---|:---|:---|:---|:---|
| `comp_id` | `BIGINT` | 6,413 | 0 | 0.0% | 140 | Clean |
| `comp_name` | `VARCHAR` | 6,413 | 0 | 0.0% | 140 | Clean |
| `team_id` | `BIGINT` | 6,413 | 0 | 0.0% | 38 | Clean |
| `team_name` | `VARCHAR` | 6,413 | 0 | 0.0% | 38 | Clean |
| `player_id` | `BIGINT` | 6,413 | 0 | 0.0% | 1,217 | Clean |
| `player_name` | `VARCHAR` | 6,413 | 0 | 0.0% | 1,210 | Clean |

### Dataset: `ball_by_ball` (33 attributes)

| Attribute | Data Type | Total Rows | Null / Missing | Null % | Unique Distinct | Quality Status |
|:---|:---|:---|:---|:---|:---|:---|
| `match_id` | `BIGINT` | 200,999 | 0 | 0.0% | 867 | Clean |
| `innings` | `BIGINT` | 200,999 | 0 | 0.0% | 4 | Clean |
| `overid` | `BIGINT` | 200,999 | 0 | 0.0% | 20 | Clean |
| `over_ball_num` | `BIGINT` | 200,999 | 0 | 0.0% | 13 | Clean |
| `innings_ball_num` | `BIGINT` | 200,999 | 0 | 0.0% | 136 | Clean |
| `batting_team_id` | `BIGINT` | 200,999 | 0 | 0.0% | 38 | Clean |
| `bowling_team_id` | `BIGINT` | 200,999 | 0 | 0.0% | 38 | Clean |
| `striker_id` | `BIGINT` | 200,999 | 0 | 0.0% | 888 | Clean |
| `striker_name` | `VARCHAR` | 200,999 | 0 | 0.0% | 885 | Clean |
| `non_striker_id` | `BIGINT` | 200,999 | 0 | 0.0% | 867 | Clean |
| `non_striker_name` | `VARCHAR` | 200,999 | 0 | 0.0% | 864 | Clean |
| `bowler_id` | `BIGINT` | 200,999 | 0 | 0.0% | 647 | Clean |
| `bowler_name` | `VARCHAR` | 200,999 | 0 | 0.0% | 646 | Clean |
| `batting_type` | `VARCHAR` | 200,999 | 0 | 0.0% | 2 | Clean |
| `bowling_type` | `VARCHAR` | 200,999 | 0 | 0.0% | 12 | Clean |
| `batting_order` | `BIGINT` | 200,999 | 0 | 0.0% | 13 | Clean |
| `runs` | `BIGINT` | 200,999 | 0 | 0.0% | 7 | Clean |
| `is_four` | `BOOLEAN` | 200,999 | 0 | 0.0% | 2 | Clean |
| `is_six` | `BOOLEAN` | 200,999 | 0 | 0.0% | 2 | Clean |
| `is_wicket` | `BOOLEAN` | 200,999 | 0 | 0.0% | 2 | Clean |
| `dismissal_type_id` | `BIGINT` | 200,999 | 190,118 | 94.59% | 8 | High Nullability (Inspect) |
| `dismissal_type` | `VARCHAR` | 200,999 | 190,118 | 94.59% | 9 | Expected Sparse (Event-based) |
| `dismissed_player_id` | `BIGINT` | 200,999 | 190,107 | 94.58% | 814 | Clean |
| `extras_type` | `VARCHAR` | 200,999 | 189,167 | 94.11% | 7 | High Nullability (Inspect) |
| `extras1_runs` | `BIGINT` | 200,999 | 0 | 0.0% | 6 | Clean |
| `extras_2_runs` | `BIGINT` | 200,999 | 0 | 0.0% | 3 | Clean |
| `pace_or_spin` | `VARCHAR` | 200,999 | 0 | 0.0% | 2 | Clean |
| `bowl_speed` | `DOUBLE` | 200,999 | 0 | 0.0% | 1,033 | Clean |
| `stroke` | `VARCHAR` | 200,999 | 6,158 | 3.06% | 31 | Clean |
| `delivery_style` | `VARCHAR` | 200,999 | 391 | 0.19% | 35 | Clean |
| `over_or_around` | `VARCHAR` | 200,999 | 407 | 0.2% | 2 | Clean |
| `on_or_off` | `VARCHAR` | 200,999 | 0 | 0.0% | 2 | Clean |
| `delivery_ist_time` | `TIMESTAMP` | 200,999 | 0 | 0.0% | 200,826 | Clean |

