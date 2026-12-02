"""
ATHLETE SPIDER SENSE - Phase 4 ML Training & Evaluation Pipeline (Chonburi Field Data).

This script is ready to run once real field telemetry with verified Ground-Truth labels
(from sports science coaches / standard WBGT + clinical/RPE records) is collected.
It does NOT fabricate accuracy or synthetic medical labels.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple
import csv


REQUIRED_COLUMNS = [
    "athlete_id",
    "timestamp",
    "hr",
    "spo2",
    "temperature",
    "humidity",
    "heat_index",
    "motion_g",
    "hr_trend",
    "activity_duration",
    "sensor_quality",
    "risk_label",  # Ground truth: 0=NORMAL, 1=WARNING, 2=HIGH_RISK
]

FEATURE_COLUMNS = [
    "hr",
    "spo2",
    "temperature",
    "humidity",
    "heat_index",
    "motion_g",
    "hr_trend",
    "activity_duration",
    "sensor_quality",
]


@dataclass
class EvaluationSummary:
    model_name: str
    macro_f1: float
    high_risk_recall: float
    high_risk_fnr: float
    confusion_matrix: List[List[int]]


def load_field_dataset(csv_path: str) -> Tuple[List[List[float]], List[int], List[str]]:
    """Loads and validates real field CSV data, filtering out low-SQI rows."""
    X: List[List[float]] = []
    y: List[int] = []
    groups: List[str] = []

    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"Dataset missing required columns: {missing}")

        for row in reader:
            sqi = float(row["sensor_quality"])
            if sqi < 60.0:
                continue  # Exclude unreliable sensor readings from training
            X.append([float(row[col]) for col in FEATURE_COLUMNS])
            y.append(int(row["risk_label"]))
            groups.append(row["athlete_id"])

    if len(set(groups)) < 2:
        raise ValueError("Need at least 2 distinct athlete_ids for GroupKFold anti-leakage validation.")
    return X, y, groups


def train_and_evaluate_group_cv(csv_path: str) -> Dict[str, EvaluationSummary]:
    """Trains LogisticRegression, RandomForest, and optional XGBoost using GroupKFold."""
    try:
        import numpy as np
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.linear_model import LogisticRegression
        from sklearn.metrics import confusion_matrix, f1_score, recall_score
        from sklearn.model_selection import GroupKFold
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
    except ImportError as exc:
        raise RuntimeError(
            "scikit-learn and numpy are required for Phase 4 ML training. "
            "Install with: pip install scikit-learn numpy xgboost"
        ) from exc

    X_list, y_list, groups = load_field_dataset(csv_path)
    X = np.array(X_list, dtype=float)
    y = np.array(y_list, dtype=int)
    groups_arr = np.array(groups)

    models = {
        "LogisticRegression": make_pipeline(
            StandardScaler(), LogisticRegression(max_iter=1000, class_weight="balanced")
        ),
        "RandomForest": RandomForestClassifier(
            n_estimators=200, max_depth=8, class_weight="balanced", random_state=42
        ),
    }

    try:
        from xgboost import XGBClassifier
        models["XGBoost"] = XGBClassifier(
            n_estimators=200, max_depth=5, learning_rate=0.05, eval_metric="mlogloss", random_state=42
        )
    except ImportError:
        pass  # XGBoost is optional if not installed

    n_splits = min(5, len(set(groups)))
    gkf = GroupKFold(n_splits=n_splits)
    results: Dict[str, EvaluationSummary] = {}

    for name, clf in models.items():
        y_true_all: List[int] = []
        y_pred_all: List[int] = []
        for train_idx, val_idx in gkf.split(X, y, groups_arr):
            clf.fit(X[train_idx], y[train_idx])
            preds = clf.predict(X[val_idx])
            y_true_all.extend(y[val_idx].tolist())
            y_pred_all.extend(preds.tolist())

        cm = confusion_matrix(y_true_all, y_pred_all, labels=[0, 1, 2])
        macro_f1 = float(f1_score(y_true_all, y_pred_all, average="macro", zero_division=0))
        recalls = recall_score(y_true_all, y_pred_all, labels=[0, 1, 2], average=None, zero_division=0)
        hr_recall = float(recalls[2])
        results[name] = EvaluationSummary(
            model_name=name,
            macro_f1=macro_f1,
            high_risk_recall=hr_recall,
            high_risk_fnr=1.0 - hr_recall,
            confusion_matrix=cm.tolist(),
        )

    return results
