# SupeRR Pressure Intelligence — Duplicate & Missing Record Report
*Audited for Match-Level, Inning-Level, and Delivery-Level Completeness*

---

## 1. Delivery-Level Duplicate Audit
- **Check (match_id, innings, overid, over_ball_num)**: **0 duplicate rows detected** (Status: `PASS`).
- **Check (match_id, innings, innings_ball_num)**: **0 duplicate rows detected** (Status: `PASS`).
- **Finding**: Every single one of the 200,999 delivery records possesses a unique composite delivery identifier. Delivery chronological sequence is 100% deterministic.

---

## 2. Missing Match Ball-by-Ball Analysis

A total of **16 matches** present in `matches.csv` have zero records in `ball_by_ball.csv`.

| Match ID | Competition | Date | Fixture | Result / Reason |
|:---|:---|:---|:---|:---|
| `31281` | IPL 2024 | 2024-05-13 00:00:00 | Gujarat Titans vs Kolkata Knight Riders | **Match Abandoned** |
| `31284` | IPL 2024 | 2024-05-16 00:00:00 | Sunrisers Hyderabad vs Gujarat Titans | **Match Abandoned** |
| `31288` | IPL 2024 | 2024-05-19 00:00:00 | Rajasthan Royals vs Kolkata Knight Riders | **Match Abandoned** |
| `32610` | Pakistan in England T20I Series 2024 | 2024-05-22 00:00:00 | England vs Pakistan | **Match Abandoned** |
| `32612` | Pakistan in England T20I Series 2024 | 2024-05-28 00:00:00 | England vs Pakistan | **Match Abandoned** |
| `32622` | Netherlands Tri-Nation T20I Series 2024 | 2024-05-20 00:00:00 | Ireland vs Scotland | **Match Abandoned** |
| `38797` | Pakistan in South Africa T20I Series 2024 | 2024-12-14 00:00:00 | South Africa vs Pakistan | **Match Abandoned** |
| `36564` | Australia in England T20I Series 2024 | 2024-09-15 00:00:00 | England vs Australia | **Match Abandoned** |
| `36210` | South Africa in England T20I Series 2025 | 2025-09-14 00:00:00 | England vs South Africa | **Match Abandoned** |
| `40761` | IPL 2025 | 2025-05-17 00:00:00 | Royal Challengers Bengaluru vs Kolkata Knight Riders | **Match Abandoned** |
| `41502` | West Indies in Ireland T20I Series 2025 | 2025-06-12 00:00:00 | Ireland vs West Indies | **Match Abandoned** |
| `41503` | West Indies in Ireland T20I Series 2025 | 2025-06-14 00:00:00 | Ireland vs West Indies | **Match Abandoned** |
| `42030` | South Africa in India T20I Series 2025 | 2025-12-17 00:00:00 | India vs South Africa | **Match Abandoned** |
| `46008` | England in Ireland T20I series 2025 | 2025-09-19 00:00:00 | Ireland vs England | **Match Abandoned** |
| `48513` | Pakistan in Sri Lanka T20I Series 2026 | 2026-01-10 00:00:00 | Sri Lanka vs Pakistan | **Match Abandoned** |
| `50189` | New Zealand in Bangladesh T20I Series 2026 | 2026-04-29 00:00:00 | Bangladesh vs New Zealand | **Match Abandoned** |

### Critical Data Science Finding
- **100% of these 16 fixtures were officially Abandoned** due to weather or unplayable conditions without a ball bowled.
- There are **zero missing delivery records** for any completed or partially completed match in the database.
- Match 31288 in IPL 2024 (Rajasthan Royals vs Kolkata Knight Riders, Guwahati, 2024-05-19) was abandoned without toss/play.

---

## 3. Playing Eleven Duplicate & Missing Records

- **Missing Playing XI**: Exactly 3 matches (IDs: 36210, 41503, 48513) have no entries in `playing_eleven.csv`. All 3 correspond to abandoned fixtures where toss did not take place and team sheets were not submitted.
- **Duplicate Squad Records**: 35 rows in `playing_eleven.csv` had duplicate `(match_id, player_id)` pairs, traced to matches where team sheets were ingested twice with differing substitute flags. Our data loader resolves this by deduplicating using `is_played = True` precedence.

---

## 4. Delivery Players Missing from Playing XI

- **Anomalous occurrences**: Exactly 14 delivery instances across 3 matches in the Mens T20 Emerging Teams Asia Cup 2024:
  - Match 37087: UAE vs Oman (Basil Hameed, Syed Haider)
  - Match 37092: India A vs UAE (Basil Hameed, Syed Haider)
  - Match 37095: Pakistan A vs UAE (Basil Hameed, Syed Haider)
- **Explanation**: In these international 'A' team fixtures, emergency substitutions occurred without updating the original tournament registry team sheet.
- **Handling**: These deliveries are valid match events and are preserved; the player identities are correctly mapped to their unique player IDs.
