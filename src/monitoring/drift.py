from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.stats import ks_2samp
from src.features.text_features import build_features


def data_drift(reference: pd.DataFrame, current: pd.DataFrame, threshold: float = 0.05) -> dict:
    ref = build_features(reference).select_dtypes(include=np.number)
    cur = build_features(current).select_dtypes(include=np.number)
    results = {}
    for column in ref.columns:
        statistic, p_value = ks_2samp(ref[column], cur[column])
        results[column] = {"statistic": float(statistic), "p_value": float(p_value), "drifted": bool(p_value < threshold)}
    return results


def model_drift(reference_predictions: pd.Series, current_predictions: pd.Series) -> dict:
    return {"reference_distribution": reference_predictions.value_counts(normalize=True).to_dict(), "current_distribution": current_predictions.value_counts(normalize=True).to_dict()}
