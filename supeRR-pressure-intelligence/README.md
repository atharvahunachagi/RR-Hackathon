# SupeRR Pressure Intelligence — Rajasthan Royals Hackathon
## Phase 1: Data Discovery, Audit & Engineering Foundation

This repository houses the end-to-end data engineering, auditing, and analytical foundation for **SupeRR Pressure Intelligence**, built for Rajasthan Royals' SupeRR Selector Season 2 hackathon.

---

## 1. Quick Start & Execution

```bash
# 1. Install dependencies
pip install duckdb pandas numpy scipy scikit-learn plotly pypdf

# 2. Run automated validation & data audit pipeline
python -m src.validation.auditor

# 3. Run cricket accounting & innings reconciliation
python -m src.cricket.accounting

# 4. Generate all official markdown & CSV reports
python -m src.reporting.report_generator
```

---

## 2. Directory Structure

```
supeRR-pressure-intelligence/
├── data/
│   ├── raw/                 # Byte-for-byte read-only copy of provided CSV datasets
│   ├── working/             # Intermediate DuckDB artifacts
│   ├── processed/           # Standardized delivery table & match aggregates
│   └── quality_reports/     # Machine-readable CSV quality audits
├── notebooks/
│   ├── 01_data_audit.ipynb
│   ├── 02_exploratory_analysis.ipynb
│   └── 03_rr_analysis.ipynb
├── src/
│   ├── data/                # DuckDB data ingestion & typing standardizer
│   ├── validation/          # 10 core automated relational integrity tests
│   ├── cricket/             # Delivery accounting & partnership reconstruction
│   ├── analytics/           # RR franchise audit & exploratory analytics
│   ├── models/              # Reserved for Phase 2 pressure models
│   ├── evaluation/          # Reserved for Phase 2 out-of-sample validation
│   └── reporting/           # Report generator & documentation
├── reports/
│   ├── data_dictionary/     # Comprehensive data dictionary
│   ├── data_quality/        # Inventory, duplicates, integrity, coverage reports
│   └── exploratory_analysis/# Baseline batting, bowling, RR audit, feasibility matrix
├── public/data/             # Front-end ready data payloads
└── docs/                    # Architecture diagrams & methodology specs
```

---

## 3. Phase 1 Key Findings & Deliverables

1. **Dataset Inventory & Signatures**: All 6 CSV files verified; 200,999 delivery rows confirmed as plain UTF-8 CSV. Verified that `compressed_ball_by_ball.csv` was not present in the distribution.
2. **String Null Handling**: Uncovered and resolved the `'None'` string literal representation for `extras_type` in 189,167 rows.
3. **10/10 Integrity Validations Passed**: 0 unmapped players, 0 duplicate delivery keys, 16 missing matches confirmed as 100% abandoned rainouts.
4. **Disambiguation of Player Identities**: Discovered and preserved 7 distinct homonymous player pairs (e.g., Abdul Samad IND vs PAK; Rashid Khan AFG vs NEP).
5. **Cricket Delivery Correctness**: Built mathematically exact delivery accounting distinguishing legal balls, extras breakdown, bowler-credited wickets, and phase splits.
6. **Rajasthan Royals Audit**: Full tracking across 77 matches (56 unique players, season-by-season win/loss records, lineup depth, and phase performance).
7. **Phase 2 Feasibility Matrix**: 100% analytical readiness confirmed for Dynamic Leverage-Weighted Pressure Modeling, Expected Performance (xRuns/xWickets), Win Probability Added (WPA), and Bayesian Shrinkage.
