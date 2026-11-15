# SupeRR Pressure Intelligence — Competition Coverage Report (2022–2026)
*Categorization & Temporal Distribution of Available Data*

---

## 1. Classification Methodology

In strict compliance with Section 5:
- We did **NOT** assume that `match_format = 'T20'` equates to the IPL.
- A regex classification separates:
  1. **Indian Premier League (IPL)**: Franchise tournament editions (`comp_name ILIKE '%IPL%'`).
  2. **T20 Internationals (T20I)**: Official ICC bilateral series and tournaments (`match_format = 'T20I'`).
  3. **Other T20 Competitions**: Specifically `Mens T20 Emerging Teams Asia Cup 2024` (comp_id 2670) and `Asia Cup Rising Stars 2025` (comp_id 3289), which carry `match_format = 'T20'` but are developmental representative tournaments.

---

## 2. Coverage Matrix by Category and Season

| Competition Category | Season | Competitions Count | Scheduled Matches | Played Matches (BBB available) | Date Range |
|:---|:---|:---|:---|:---|:---|
| **Indian Premier League (IPL)** | 2022 | 1 | 74 | 74.0 | 2022-03-26 00:00:00 to 2022-05-29 00:00:00 |
| **Indian Premier League (IPL)** | 2023 | 1 | 74 | 73.0 | 2023-03-31 00:00:00 to 2023-05-29 00:00:00 |
| **Indian Premier League (IPL)** | 2024 | 1 | 74 | 71.0 | 2024-03-22 00:00:00 to 2024-05-26 00:00:00 |
| **Indian Premier League (IPL)** | 2025 | 1 | 75 | 74.0 | 2025-03-22 00:00:00 to 2025-06-03 00:00:00 |
| **Indian Premier League (IPL)** | 2026 | 1 | 74 | 74.0 | 2026-03-28 00:00:00 to 2026-05-31 00:00:00 |
| **Other T20 League / Tournament** | 2024 | 1 | 15 | 15.0 | 2024-10-18 00:00:00 to 2024-10-27 00:00:00 |
| **Other T20 League / Tournament** | 2025 | 1 | 15 | 15.0 | 2025-11-14 00:00:00 to 2025-11-23 00:00:00 |
| **T20 International (T20I)** | 2022 | 24 | 94 | 93.0 | 2022-01-22 00:00:00 to 2022-10-14 00:00:00 |
| **T20 International (T20I)** | 2022/23 | 3 | 12 | 12.0 | 2022-09-28 00:00:00 to 2022-11-22 00:00:00 |
| **T20 International (T20I)** | 2023 | 19 | 63 | 62.0 | 2023-01-03 00:00:00 to 2023-12-31 00:00:00 |
| **T20 International (T20I)** | 2023/24 | 1 | 3 | 3.0 | 2023-12-07 00:00:00 to 2023-12-10 00:00:00 |
| **T20 International (T20I)** | 2024 | 31 | 109 | 104.0 | 2024-01-11 00:00:00 to 2024-12-20 00:00:00 |
| **T20 International (T20I)** | 2024/25 | 1 | 3 | 3.0 | 2024-12-28 00:00:00 to 2025-01-02 00:00:00 |
| **T20 International (T20I)** | 2025 | 31 | 126 | 121.0 | 2025-01-22 00:00:00 to 2025-12-19 00:00:00 |
| **T20 International (T20I)** | 2026 | 24 | 72 | 70.0 | 2026-01-07 00:00:00 to 2026-11-01 00:00:00 |

---

## 3. Key Observations for Pressure Modeling
1. **IPL Coverage**: Exactly 5 seasons (2022, 2023, 2024, 2025, 2026) with 74 matches per season in 2022, 2023, 2026 and 14-16 RR games per season.
2. **T20I Coverage**: Over 400 international matches spanning bilateral series and ICC events across 20+ countries.
3. **Season Labels**: Original raw season labels (`2022`, `2022/23`, `2023`, `2023/24`, `2024`, `2024/25`, `2025`, `2026`) are preserved exactly as supplied.
