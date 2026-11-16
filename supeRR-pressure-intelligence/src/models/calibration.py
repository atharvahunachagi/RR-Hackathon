"""Probability Calibration & Evaluation Metrics for SupeRR Pressure Intelligence."""
import numpy as np
import pandas as pd
from typing import Dict, Tuple, List
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score
from sklearn.calibration import calibration_curve


def calculate_expected_calibration_error(y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 10) -> float:
    """Calculate the Expected Calibration Error (ECE) across probability bins."""
    bin_edges = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    n = len(y_true)
    if n == 0:
        return 0.0

    for i in range(n_bins):
        bin_mask = (y_prob >= bin_edges[i]) & (y_prob < bin_edges[i + 1])
        if i == n_bins - 1:
            bin_mask = (y_prob >= bin_edges[i]) & (y_prob <= bin_edges[i + 1])
        
        bin_count = np.sum(bin_mask)
        if bin_count > 0:
            bin_acc = np.mean(y_true[bin_mask])
            bin_conf = np.mean(y_prob[bin_mask])
            ece += (bin_count / n) * np.abs(bin_acc - bin_conf)

    return float(ece)


def evaluate_probability_model(y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 10) -> Dict[str, float]:
    """Calculate comprehensive probabilistic evaluation metrics."""
    # Clip probabilities for stable log loss
    y_prob_clipped = np.clip(y_prob, 1e-7, 1 - 1e-7)
    
    brier = float(brier_score_loss(y_true, y_prob))
    ll = float(log_loss(y_true, y_prob_clipped))
    auc = float(roc_auc_score(y_true, y_prob)) if len(np.unique(y_true)) > 1 else 0.5
    ece = calculate_expected_calibration_error(y_true, y_prob, n_bins=n_bins)

    return {
        "brier_score": round(brier, 4),
        "log_loss": round(ll, 4),
        "roc_auc": round(auc, 4),
        "ece": round(ece, 4),
        "sample_size": int(len(y_true))
    }


def get_calibration_table(y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 10) -> pd.DataFrame:
    """Generate a binned calibration table."""
    prob_true, prob_pred = calibration_curve(y_true, y_prob, n_bins=n_bins, strategy="uniform")
    return pd.DataFrame({
        "bin_center_pred": np.round(prob_pred, 4),
        "observed_win_rate": np.round(prob_true, 4),
        "calibration_error": np.round(np.abs(prob_true - prob_pred), 4)
    })
