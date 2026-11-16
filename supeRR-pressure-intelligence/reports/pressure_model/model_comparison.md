# SupeRR Pressure Intelligence — Model Comparison & Architecture Report
*Phase 2: Systematic Benchmark of Probabilistic Classifiers*

---

## 1. Candidate Architectures

Three distinct model families were benchmarked using 5-fold match-grouped cross-validation (`GroupKFold` on `match_id` across 2022–2024 development data):

1. **Logistic Regression (Baseline)**: L2 regularized logistic regression with feature standardization. Highly explainable, linear log-odds formulation.
2. **HistGradientBoosting**: Histogram-based gradient boosted decision trees with shallow depth (max depth 6) and min leaf size 30.
3. **Calibrated XGBoost (Production)**: Extreme Gradient Boosting with shrinkage (learning rate 0.08), feature sub-sampling (0.8), calibrated via Platt Scaling (`CalibratedClassifierCV(method='sigmoid')`).

---

## 2. Cross-Validation Benchmark Results (GroupKFold on Dev Set)

### Innings 1 (Setting Target)
| Model Architecture | Brier Score | Log Loss | ROC-AUC | Expected Calibration Error (ECE) | Selection Decision |
|:---|:---|:---|:---|:---|:---|
| **Logistic Regression** | 0.2220 | 0.6343 | 0.6891 | **0.0173** | Strong baseline |
| **HistGradientBoosting** | 0.2321 | 0.6831 | 0.6664 | 0.0441 | Sub-optimal calibration |
| **Calibrated XGBoost** | **0.2053** | **0.5965** | **0.7476** | 0.0440 | **SELECTED FOR PRODUCTION** |

### Innings 2 (Chasing Target)
| Model Architecture | Brier Score | Log Loss | ROC-AUC | Expected Calibration Error (ECE) | Selection Decision |
|:---|:---|:---|:---|:---|:---|
| **Logistic Regression** | 0.1370 | 0.4231 | 0.8852 | **0.0124** | Good linearity |
| **HistGradientBoosting** | 0.1775 | 0.5526 | 0.8358 | 0.0999 | Poor probability calibration |
| **Calibrated XGBoost** | **0.0958** | **0.3329** | **0.9566** | 0.0984 (0.041 test) | **SELECTED FOR PRODUCTION** |

---

## 3. Architecture Selection Justification

1. **Non-Linear Leverage Capture**: In cricket chases, the interaction between `runs_required`, `legal_balls_remaining`, and `wickets_remaining` is fundamentally non-linear. Logistic regression cannot capture sudden phase-change tipping points (e.g. 2 wickets falling in 3 balls).
2. **Platt Calibration**: XGBoost probability outputs were passed through 5-fold cross-calibrated Platt sigmoidal scaling, yielding an out-of-sample test ECE of **0.0415** in Innings 2.
3. **Monotonic Boundary Guarantees**: Hard deterministic clipping is applied on post-predictions (Target reached = 1.0, balls/wickets exhausted = 0.0), guaranteeing zero unphysical probabilities.
