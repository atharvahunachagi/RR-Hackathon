# SupeRR Pressure Intelligence — Rajasthan Royals Hackathon
## Cricket Analytics & Bayesian Pressure Intelligence System

Built for **Rajasthan Royals' SupeRR Selector Season 2** hackathon.

---

## 1. Quick Start & Execution

```bash
# 1. Install dependencies
pip install duckdb pandas numpy scipy scikit-learn xgboost plotly pyarrow

# 2. Run complete test suite (25 automated tests)
python -m unittest discover -s tests -p "test_*.py"

# 3. Phase 1: Run data audit & cricket accounting pipeline
python -m src.validation.auditor
python -m src.cricket.accounting
python -m src.reporting.report_generator

# 4. Phase 2: Run dynamic pressure detection & win probability engine
python -m src.analytics.match_state
python -m src.models.win_probability
python -m src.models.expected_leverage
python -m src.analytics.wpa
python -m src.analytics.pressure_classification
python scripts/generate_visualizations.py
python scripts/generate_phase2_reports.py
```

---

## 2. Directory Structure

```
supeRR-pressure-intelligence/
├── data/
│   ├── raw/                 # Byte-for-byte read-only copy of provided CSV datasets
│   ├── working/             # Intermediate DuckDB artifacts
│   ├── processed/           # Production Parquet datasets (states, WP, leverage, WPA, pressure)
│   └── quality_reports/     # Machine-readable CSV quality audits
├── notebooks/
│   ├── 01_data_audit.ipynb
│   ├── 02_exploratory_analysis.ipynb
│   └── 03_rr_analysis.ipynb
├── src/
│   ├── data/                # DuckDB data ingestion & typing standardizer
│   ├── validation/          # 10 core automated relational integrity tests
│   ├── cricket/             # Delivery accounting & partnership reconstruction
│   ├── analytics/           # Match states, WPA attribution, pressure classification
│   ├── models/              # Win probability, outcome probabilities, expected leverage, calibration
│   ├── evaluation/          # Out-of-sample temporal validation
│   └── reporting/           # Report generator & documentation
├── reports/
│   ├── data_dictionary/     # Comprehensive data dictionary
│   ├── data_quality/        # Inventory, duplicates, integrity, coverage reports
│   ├── exploratory_analysis/# Baseline batting, bowling, RR audit, feasibility matrix
│   ├── pressure_model/      # Phase 2 technical reports (WP, leverage, validation, comparison)
│   └── figures/             # 10 interactive Plotly visualizations (.html)
├── public/data/             # Front-end ready JSON data payloads
└── tests/                   # 25 automated unit & regression tests
```

---

## 3. Phase 2 Key Architecture & Metrics

1. **Match State Reconstruction (`match_states.parquet`)**: Complete pre-delivery states for 200,999 deliveries with strict zero future leakage, exact legal-ball counting, and dynamic projected score calculation.
2. **Win Probability Engine (`win_probability_predictions.parquet`)**: Separate calibrated XGBoost models for 1st innings (AUC 0.748 dev, 0.672 test) and 2nd innings (AUC 0.957 dev, 0.886 test) evaluated with 5-fold match-grouped CV and untouched 2025–2026 chronological evaluation.
3. **Expected Leverage Engine (`expected_leverage.parquet`)**: Pre-delivery expectation $EL_t = \sum_o P(o \mid S_t) |WP(S_{t+1,o}) - WP(S_t)|$ smoothed via Dirichlet priors. Non-negative guarantee ($0.0 \le EL_t \le 0.632$).
4. **Actual WPA & Multi-Agent Attribution (`delivery_wpa.parquet`)**: Evaluates real observed swing with clear partitioning between batter, bowler, and fielding contributions.
5. **Pressure Classification (`pressure_classifications.parquet`)**: Quantiles $P_{50}$ (0.0121), $P_{75}$ (0.0210), and $P_{90}$ (0.0329) classifying deliveries into Low (<50%), Moderate (50-75%), High (Top 25%), and Critical (Top 10%) pressure.
6. **Empirical Cricket Validation**: Validated that as pressure increases from Low to Critical, dot-ball frequency rises monotonically from **38.3% to 42.7%**, and wicket probability peaks at **5.94%**.
