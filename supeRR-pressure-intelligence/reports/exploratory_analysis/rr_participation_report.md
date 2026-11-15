# SupeRR Pressure Intelligence — Rajasthan Royals Data Audit & Participation Report
*Franchise Performance, Player Participation, Roles, and Innings Phases (2022–2026)*

---

## 1. Team Identification & Season Record

- **Team ID Validation**: Confirmed from `teams.csv` and `matches.csv` as **`team_id = 3`** across all 5 IPL seasons (comp_ids: 1358, 1715, 2193, 2725, 3298).
- **Match Coverage**: 77 scheduled matches; 76 played with full ball-by-ball data; 1 abandoned match (Match 31288 vs KKR in 2024).

### Season-by-Season Performance

| Season | Scheduled | Abandoned | Matches Played | RR Wins | RR Losses | Win % |
|:---|:---|:---|:---|:---|:---|:---|
| **2022** | 17 | 0.0 | 17.0 | 10.0 | 7.0 | **58.8%** |
| **2023** | 14 | 0.0 | 14.0 | 7.0 | 7.0 | **50.0%** |
| **2024** | 16 | 1.0 | 15.0 | 9.0 | 6.0 | **60.0%** |
| **2025** | 14 | 0.0 | 14.0 | 4.0 | 10.0 | **28.6%** |
| **2026** | 16 | 0.0 | 16.0 | 9.0 | 7.0 | **56.3%** |

---

## 2. RR Player Appearances, Roles & Lineup Positions

Across 5 seasons, **56 unique players** appeared in Rajasthan Royals playing XIs (`is_played = TRUE`).

### Top 20 Appearance Leaders

| Player ID | Player Name | Matches in XI | Captaincy | Wicketkeeping | Impact In | Impact Out | Avg Batting Order |
|:---|:---|:---|:---|:---|:---|:---|:---|
| `6819` | **Yashasvi Jaiswal** | 70 | 10 | 0 | 5 | 35 | 1.0 |
| `6423` | **Riyan Parag** | 68 | 110 | 0 | 10 | 0 | 4.6 |
| `3297` | **Shimron Hetmyer** | 63 | 0 | 0 | 10 | 15 | 5.6 |
| `7260` | **Dhruv Jurel** | 58 | 0 | 120 | 10 | 15 | 5.0 |
| `2258` | **Sanju Samson** | 56 | 212 | 212 | 4 | 8 | 3.1 |
| `1612` | **Yuzvendra Chahal** | 46 | 0 | 0 | 0 | 39 | 11.3 |
| `305` | **Ravichandran Ashwin** | 45 | 0 | 0 | 0 | 3 | 6.5 |
| `813` | **Jos Buttler** | 42 | 0 | 0 | 12 | 6 | 1.8 |
| `2320` | **Trent Boult** | 42 | 0 | 0 | 0 | 0 | 8.6 |
| `2411` | **Sandeep Sharma** | 39 | 0 | 0 | 0 | 16 | 10.6 |
| `6314` | **Devdutt Padikkal** | 28 | 0 | 0 | 6 | 2 | 3.4 |
| `3298` | **Jofra Archer** | 28 | 0 | 0 | 0 | 0 | 8.1 |
| `50284` | **Vaibhav Sooryavanshi** | 23 | 0 | 0 | 12 | 2 | 2.0 |
| `25139` | **Shubham Dubey** | 20 | 0 | 0 | 30 | 9 | 7.4 |
| `7312` | **Nandre Burger** | 19 | 0 | 0 | 9 | 0 | 10.2 |
| `8182` | **Donovan Ferreira** | 17 | 0 | 0 | 3 | 6 | 6.2 |
| `4489` | **Prasidh Krishna** | 17 | 0 | 0 | 0 | 0 | 9.8 |
| `6806` | **Tushar Deshpande** | 17 | 0 | 0 | 4 | 0 | 10.5 |
| `3653` | **Avesh Khan** | 16 | 0 | 0 | 0 | 0 | 9.7 |
| `152` | **Ravindra Jadeja** | 14 | 0 | 0 | 1 | 0 | 6.4 |

---

## 3. Rajasthan Royals Phase Performance

### Batting by Innings Phase

| Phase (Overs) | Deliveries | Balls Faced | Runs Off Bat | Fours | Sixes | Wickets Lost | Strike Rate | Dot Ball % |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|
| **Powerplay** | 2,852 | 2,749.0 | 4,260.0 | 531.0 | 216.0 | 98.0 | **154.97** | 46.7% |
| **Middle** | 4,177 | 4,033.0 | 5,521.0 | 398.0 | 267.0 | 191.0 | **136.9** | 32.1% |
| **Death** | 2,072 | 1,966.0 | 3,294.0 | 235.0 | 205.0 | 163.0 | **167.55** | 30.0% |

### Bowling by Innings Phase

| Phase (Overs) | Total Deliveries | Legal Balls | Runs Conceded | Wickets Taken | Fours Conceded | Sixes Conceded | Economy Rate | Strike Rate |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|
| **Powerplay** | 2,845 | 2,736.0 | 3,848.0 | 114.0 | 492.0 | 116.0 | **8.44** | 24.0 |
| **Middle** | 4,277 | 4,073.0 | 5,972.0 | 169.0 | 423.0 | 240.0 | **8.8** | 24.1 |
| **Death** | 2,250 | 2,080.0 | 3,710.0 | 145.0 | 267.0 | 217.0 | **10.7** | 14.34 |
