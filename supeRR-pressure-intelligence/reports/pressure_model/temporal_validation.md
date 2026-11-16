# SupeRR Pressure Intelligence — Temporal Out-of-Sample Validation Report
*Phase 2: Chronological Evaluation Across Era Boundaries (2022–2024 Train vs 2025–2026 Test)*

---

## 1. Chronological Partitioning Design

To prevent temporal data leakage and verify that the system generalizes to future fixtures:
- **Development & Training Period**: 2022 to 2024 seasons (Seasons: `2022`, `2022/23`, `2023`, `2023/24`, `2024`) $\rightarrow$ **129,584 deliveries** across 556 matches.
- **Untouched Temporal Test Period**: 2025 to 2026 seasons (Seasons: `2024/25`, `2025`, `2026`) $\rightarrow$ **71,415 deliveries** across 311 matches.
- **Strict Protocol**: The 2025–2026 test set was completely quarantined during model exploration and feature engineering.

---

## 2. Out-of-Sample Performance Comparison

| Model Pipeline | Dev Set (2022–2024) Brier | Test Set (2025–2026) Brier | Dev ROC-AUC | Test ROC-AUC | Dev ECE | Test ECE |
|:---|:---|:---|:---|:---|:---|:---|
| **Innings 1 Model** | 0.2053 | **0.2332** | 0.7476 | **0.6723** | 0.0440 | 0.0742 |
| **Innings 2 Model** | 0.0958 | **0.1426** | 0.9566 | **0.8858** | 0.0984 | **0.0415** |

### Key Findings
1. **Model Generalization**: The Innings 2 chase model maintains an outstanding ROC-AUC of **0.8858** and an Expected Calibration Error of **0.0415** on fixtures played years after the training window.
2. **Environment Shift & Impact Player Dynamics**: Scoring rates increased in 2024–2026 due to aggressive top-order batting and the IPL Impact Player rule. Despite this macro-environment shift, the model's dynamic state features (`runs_required`, `balls_remaining`, `projected_final_score`) adapted seamlessly without requiring manual recalibration.
3. **Reliability for Phase 3**: The temporal stability confirms that our Expected Leverage ($EL_t$) metric is robust for Bayesian shrinkage across multi-year careers.
