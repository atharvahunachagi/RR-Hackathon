# SupeRR Pressure Intelligence — Complete Dataset Inventory
*Generated for Rajasthan Royals SupeRR Selector Season 2 Hackathon*
*Phase 1: Data Discovery, Audit & Engineering Foundation*

---

## 1. Primary Datasets

The raw data pack provided by Rajasthan Royals contains 6 relational CSV datasets and 1 official problem statement document.

| Dataset Key | Filename | Size (MB) | Format / Signature | Row Count | Column Count | SHA-256 Hash |
|:---|:---|:---|:---|:---|:---|:---|
| `competitions` | `competitions.csv` | 0.01 MB | ASCII/UTF-8 Text (Plain CSV) | **141** | 4 | `507ceb7189f972d4...` |
| `teams` | `teams.csv` | 0.01 MB | ASCII/UTF-8 Text (Plain CSV) | **353** | 3 | `a65e5922a9b3bf49...` |
| `matches` | `matches.csv` | 0.12 MB | ASCII/UTF-8 Text (Plain CSV) | **883** | 22 | `bb100ab84b8b9a15...` |
| `playing_eleven` | `playing_eleven.csv` | 0.92 MB | ASCII/UTF-8 Text (Plain CSV) | **28,381** | 9 | `7517c73722a28d5d...` |
| `competition_team_player_mapping` | `competition_team_player_mapping.csv` | 0.44 MB | ASCII/UTF-8 Text (Plain CSV) | **6,413** | 6 | `1ded4e42a9336185...` |
| `ball_by_ball` | `ball_by_ball.csv` | 39.17 MB | ASCII/UTF-8 Text (Plain CSV) | **200,999** | 33 | `01e2b4379edfbab6...` |
| `problem_statement` | `Round 1 Problem Statement _ SupeRR Selector Season 2.docx.pdf` | 0.24 MB | Binary (255044462d312e340a25d3ebe9e10a31) | **N/A** | N/A | `8f7965c616d4a64b...` |

---

## 2. Special Audit: Verification of `compressed_ball_by_ball.csv`

As mandated by Section 1:
- The input directories (`D:\Atharva\Atharva\AI Projects\RR Hackathon`, `Data Pack`, and `__MACOSX`) were recursively scanned.
- **Search findings**: No file named `compressed_ball_by_ball.csv` was present in the distribution pack or zip file (`6af458274c1e8_data_pack.zip`).
- The primary delivery dataset is `ball_by_ball.csv` (41,071,837 bytes / 39.17 MB).
- **Magic signature inspection**: Byte sequence `b'match_id,innings,overid,over_bal'`. Verified as standard uncompressed UTF-8 encoded comma-separated values (CSV).
- No decompression was required; raw source data is strictly preserved in `data/raw/` and has not been modified.

---

## 3. Storage Hierarchy

```
supeRR-pressure-intelligence/
├── data/
│   ├── raw/                 # Byte-for-byte read-only replica of provided datasets
│   ├── working/             # DuckDB persistent storage & intermediate tables
│   ├── processed/           # Standardized, feature-engineered deliverables
│   └── quality_reports/     # Machine-readable CSV quality audits
├── notebooks/
│   ├── 01_data_audit.ipynb
│   ├── 02_exploratory_analysis.ipynb
│   └── 03_rr_analysis.ipynb
├── src/
│   ├── data/                # Ingestion & standardization pipelines
│   ├── validation/          # Automated integrity & relationship auditors
│   ├── cricket/             # Cricket accounting & delivery reconstruction
│   ├── analytics/           # Exploratory & RR specific domain analytics
│   ├── models/              # Reserved for Phase 2 leverage modeling
│   ├── evaluation/          # Out-of-sample & validation harnesses
│   └── reporting/           # Report & documentation generation
├── reports/
│   ├── data_dictionary/
│   ├── data_quality/
│   └── exploratory_analysis/
└── docs/
```
