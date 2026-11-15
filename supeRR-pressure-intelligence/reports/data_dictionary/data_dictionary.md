# SupeRR Pressure Intelligence — Comprehensive Data Dictionary
*Official Field Reference Guide for Rajasthan Royals SupeRR Selector Season 2*

This document provides a complete technical explanation of every table, field, data type, nullability constraint, domain values, and analytical usage rules.

---

## Table: `competitions`
**Description:** Metadata for leagues and international tournaments (IPL, T20Is, Asia Cups) from 2022 to 2026.  
**Row Count:** 141 | **Column Count:** 4

| Column Name | Data Type | Null Count | Null % | Unique Values | Description & Cricket Rules |
|:---|:---|:---|:---|:---|:---|
| `comp_id` | `BIGINT` | 0 | 0.0% | 141 | Unique identifier for the competition or bilateral series. |
| `comp_name` | `VARCHAR` | 0 | 0.0% | 141 | Official tournament or series name. |
| `match_format` | `VARCHAR` | 0 | 0.0% | 2 | Format of cricket ('T20' for franchise/domestic league, 'T20I' for international fixtures). |
| `season` | `VARCHAR` | 0 | 0.0% | 8 | Year/season label as officially designated (e.g., '2022', '2022/23', '2026'). |

## Table: `teams`
**Description:** Listing of participating teams across competitions.  
**Row Count:** 353 | **Column Count:** 3

| Column Name | Data Type | Null Count | Null % | Unique Values | Description & Cricket Rules |
|:---|:---|:---|:---|:---|:---|
| `comp_id` | `BIGINT` | 0 | 0.0% | 141 | Unique identifier for the competition or bilateral series. |
| `team_id` | `BIGINT` | 0 | 0.0% | 38 | Unique identifier for a cricket team/franchise. |
| `team_name` | `VARCHAR` | 0 | 0.0% | 38 | Official franchise or national team name (e.g., 'Rajasthan Royals', 'India'). |

## Table: `matches`
**Description:** Match-level context, dates, venues, captains, toss decisions, revised targets, and match outcomes.  
**Row Count:** 883 | **Column Count:** 22

| Column Name | Data Type | Null Count | Null % | Unique Values | Description & Cricket Rules |
|:---|:---|:---|:---|:---|:---|
| `match_id` | `BIGINT` | 0 | 0.0% | 883 | Unique identifier for the match. |
| `comp_id` | `BIGINT` | 0 | 0.0% | 138 | Unique identifier for the competition or bilateral series. |
| `match_number` | `BIGINT` | 0 | 0.0% | 75 | Match number within the tournament or bilateral series. |
| `match_date` | `DATE` | 0 | 0.0% | 686 | Scheduled date of the fixture (YYYY-MM-DD). |
| `stage` | `VARCHAR` | 0 | 0.0% | 7 | Tournament phase ('League', 'Playoffs', 'Final', etc.). |
| `venue_id` | `BIGINT` | 0 | 0.0% | 98 | Unique identifier for the host cricket ground. |
| `venue_country` | `VARCHAR` | 0 | 0.0% | 17 | Country where the match took place. |
| `home_team_id` | `BIGINT` | 0 | 0.0% | 36 | Team ID designated as the home team. |
| `home_team` | `VARCHAR` | 0 | 0.0% | 36 | Team name designated as the home team. |
| `away_team_id` | `BIGINT` | 0 | 0.0% | 36 | Team ID designated as the away team. |
| `away_team` | `VARCHAR` | 0 | 0.0% | 36 | Team name designated as the away team. |
| `home_team_captain_id` | `BIGINT` | 44 | 4.98% | 89 | Player ID of the home team captain. |
| `away_team_captain_id` | `BIGINT` | 45 | 5.1% | 98 | Player ID of the away team captain. |
| `toss_win_team_id` | `BIGINT` | 15 | 1.7% | 37 | Team ID that won the pre-match coin toss. |
| `toss_opted` | `VARCHAR` | 15 | 1.7% | 2 | Decision made by toss winner ('bat' or 'bowl'). |
| `man_of_the_match` | `BIGINT` | 0 | 0.0% | 293 | Player ID awarded Player of the Match. |
| `first_inn_revised_overs` | `BIGINT` | 858 | 97.17% | 13 | Revised overs allocated to 1st innings if shortened by weather/stoppage. |
| `second_inn_revised_overs` | `BIGINT` | 858 | 97.17% | 12 | Revised overs allocated to 2nd innings if shortened by weather/stoppage. |
| `revised_target` | `BIGINT` | 860 | 97.4% | 23 | DLS / adjusted run target set for the team batting second. |
| `knock_out` | `BIGINT` | 0 | 0.0% | 2 | Boolean indicator (1/0) indicating whether the match is a knockout / playoff game. |
| `win_team_id` | `BIGINT` | 41 | 4.64% | 36 | Team ID of the winning team (NULL if match abandoned / no result). |
| `result` | `VARCHAR` | 0 | 0.0% | 670 | Official match outcome summary string (e.g., 'Rajasthan Royals Won by 15 runs'). |

## Table: `playing_eleven`
**Description:** Match-day squad submissions, including playing XI, impact player substitutions, captaincy, and wicketkeeping.  
**Row Count:** 28,381 | **Column Count:** 9

| Column Name | Data Type | Null Count | Null % | Unique Values | Description & Cricket Rules |
|:---|:---|:---|:---|:---|:---|
| `match_id` | `BIGINT` | 0 | 0.0% | 880 | Unique identifier for the match. |
| `team_id` | `BIGINT` | 0 | 0.0% | 38 | Unique identifier for a cricket team/franchise. |
| `player_id` | `BIGINT` | 0 | 0.0% | 1,082 | Unique identifier for a player. |
| `batting_order` | `BIGINT` | 8,678 | 30.58% | 13 | Designated batting lineup position (1 through 11). |
| `is_played` | `BOOLEAN` | 0 | 0.0% | 2 | Boolean flag indicating if the player actually participated on the field (True) or was an unused squad substitute (False). |
| `is_captain` | `BOOLEAN` | 8,667 | 30.54% | 2 | Boolean flag indicating team captaincy for the fixture. |
| `is_wk` | `BOOLEAN` | 8,667 | 30.54% | 2 | Boolean flag indicating designated wicketkeeper. |
| `is_impact` | `BIGINT` | 0 | 0.0% | 2 | Integer flag (1/0) indicating an Impact Player substituted IN to play. |
| `is_impact_off` | `BIGINT` | 0 | 0.0% | 2 | Integer flag (1/0) indicating a player substituted OUT via the Impact Player rule. |

## Table: `competition_team_player_mapping`
**Description:** Official roster registry mapping player IDs and names to specific teams within each competition.  
**Row Count:** 6,413 | **Column Count:** 6

| Column Name | Data Type | Null Count | Null % | Unique Values | Description & Cricket Rules |
|:---|:---|:---|:---|:---|:---|
| `comp_id` | `BIGINT` | 0 | 0.0% | 140 | Unique identifier for the competition or bilateral series. |
| `comp_name` | `VARCHAR` | 0 | 0.0% | 140 | Official tournament or series name. |
| `team_id` | `BIGINT` | 0 | 0.0% | 38 | Unique identifier for a cricket team/franchise. |
| `team_name` | `VARCHAR` | 0 | 0.0% | 38 | Official franchise or national team name (e.g., 'Rajasthan Royals', 'India'). |
| `player_id` | `BIGINT` | 0 | 0.0% | 1,217 | Unique identifier for a player. |
| `player_name` | `VARCHAR` | 0 | 0.0% | 1,210 | Official player name as recorded in registry. |

## Table: `ball_by_ball`
**Description:** Delivery-level match event records detailing runs, extras, dismissals, delivery style, ball speed, and timestamps.  
**Row Count:** 200,999 | **Column Count:** 33

| Column Name | Data Type | Null Count | Null % | Unique Values | Description & Cricket Rules |
|:---|:---|:---|:---|:---|:---|
| `match_id` | `BIGINT` | 0 | 0.0% | 867 | Unique identifier for the match. |
| `innings` | `BIGINT` | 0 | 0.0% | 4 | Innings index (1: 1st innings, 2: 2nd innings / chase, 3 & 4: Super Over). |
| `overid` | `BIGINT` | 0 | 0.0% | 20 | Over number (1-indexed: Over 1 to Over 20). |
| `over_ball_num` | `BIGINT` | 0 | 0.0% | 13 | Delivery sequence within the over (1 to 11, including re-bowled deliveries). |
| `innings_ball_num` | `BIGINT` | 0 | 0.0% | 136 | Chronological delivery sequence number within the innings (1 to 136). |
| `batting_team_id` | `BIGINT` | 0 | 0.0% | 38 | Team ID of the team currently batting. |
| `bowling_team_id` | `BIGINT` | 0 | 0.0% | 38 | Team ID of the team currently bowling / fielding. |
| `striker_id` | `BIGINT` | 0 | 0.0% | 888 | Player ID of the batter facing the delivery. |
| `striker_name` | `VARCHAR` | 0 | 0.0% | 885 | Name of the batter facing the delivery. |
| `non_striker_id` | `BIGINT` | 0 | 0.0% | 867 | Player ID of the batter at the non-striker's end. |
| `non_striker_name` | `VARCHAR` | 0 | 0.0% | 864 | Name of the batter at the non-striker's end. |
| `bowler_id` | `BIGINT` | 0 | 0.0% | 647 | Player ID of the bowler delivering the ball. |
| `bowler_name` | `VARCHAR` | 0 | 0.0% | 646 | Name of the bowler delivering the ball. |
| `batting_type` | `VARCHAR` | 0 | 0.0% | 2 | Batting stance / hand ('RHB' or 'LHB'). |
| `bowling_type` | `VARCHAR` | 0 | 0.0% | 12 | Bowling classification (e.g., 'Right-arm fast-medium', 'Leg break'). |
| `batting_order` | `BIGINT` | 0 | 0.0% | 13 | Designated batting lineup position (1 through 11). |
| `runs` | `BIGINT` | 0 | 0.0% | 7 | Runs scored directly off the bat by the striker (0, 1, 2, 3, 4, 6). |
| `is_four` | `BOOLEAN` | 0 | 0.0% | 2 | Boolean indicator whether delivery resulted in a 4 off the bat. |
| `is_six` | `BOOLEAN` | 0 | 0.0% | 2 | Boolean indicator whether delivery resulted in a 6 off the bat. |
| `is_wicket` | `BOOLEAN` | 0 | 0.0% | 2 | Boolean indicator whether a dismissal occurred on this delivery. |
| `dismissal_type_id` | `BIGINT` | 190,118 | 94.59% | 8 | Numeric classification code for dismissal. |
| `dismissal_type` | `VARCHAR` | 190,118 | 94.59% | 9 | Official dismissal descriptor (Caught, Bowled, LBW, RunOut, Stump, Hit Wicket, Retire Out, Obstructing the field). |
| `dismissed_player_id` | `BIGINT` | 190,107 | 94.58% | 814 | Player ID of the dismissed batter. |
| `extras_type` | `VARCHAR` | 189,167 | 94.11% | 7 | Type of extras ('wide', 'Overstep', 'other', 'legbyes', 'byes', 'Penalty', or 'None'). |
| `extras1_runs` | `BIGINT` | 0 | 0.0% | 6 | Primary extra run component (e.g. 1 run wide penalty, 1 run no-ball penalty, bye runs). |
| `extras_2_runs` | `BIGINT` | 0 | 0.0% | 3 | Secondary extra run component (e.g. byes/leg-byes conceded off a no-ball). |
| `pace_or_spin` | `VARCHAR` | 0 | 0.0% | 2 | High-level bowling family ('Pace' or 'Spin'). |
| `bowl_speed` | `DOUBLE` | 0 | 0.0% | 1,033 | Recorded delivery speed in km/h (0.0 if not captured). |
| `stroke` | `VARCHAR` | 6,158 | 3.06% | 31 | Batting stroke played (e.g., 'Cover Drive', 'Pull shot', 'Flick', 'Slog', 'None'). |
| `delivery_style` | `VARCHAR` | 391 | 0.19% | 35 | Bowler delivery variation (e.g., 'Out Swing', 'Yorker', 'Beamer', 'Slower ball', 'None'). |
| `over_or_around` | `VARCHAR` | 407 | 0.2% | 2 | Bowler bowling angle ('Over' or 'Around' the wicket). |
| `on_or_off` | `VARCHAR` | 0 | 0.0% | 2 | Wicket zone orientation ('On-side' or 'Off-side'). |
| `delivery_ist_time` | `TIMESTAMP` | 0 | 0.0% | 200,826 | Indian Standard Time timestamp of delivery capture. |
