from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import accuracy_score, average_precision_score, mean_absolute_error, roc_auc_score
from sklearn.model_selection import train_test_split
from .features import FEATURE_COLUMNS, add_derived_features, build_feature_matrix
from .prediction import score_dataframe
from .io import ensure_parent


def train_classifier(input_csv: str | Path, model_path: str | Path, target: str = "label_failure_7d") -> dict[str, Any]:
    df = pd.read_csv(input_csv)
    if target not in df.columns:
        raise ValueError(f"Target column not found: {target}")
    X = build_feature_matrix(df)
    y = pd.to_numeric(df[target], errors="coerce").fillna(0).astype(int)
    stratify = y if y.nunique() > 1 and y.value_counts().min() >= 2 else None
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=stratify)
    model = RandomForestClassifier(n_estimators=120, max_depth=9, min_samples_leaf=4, random_state=42, class_weight="balanced")
    model.fit(X_train, y_train)
    probabilities = model.predict_proba(X_test)[:, 1] if hasattr(model, "predict_proba") else model.predict(X_test)
    predictions = (probabilities >= 0.5).astype(int)
    metrics = {
        "target": target,
        "rows": int(len(df)),
        "positive_rate": round(float(y.mean()), 4),
        "accuracy": round(float(accuracy_score(y_test, predictions)), 4),
        "average_precision": round(float(average_precision_score(y_test, probabilities)), 4) if y_test.nunique() > 1 else None,
        "roc_auc": round(float(roc_auc_score(y_test, probabilities)), 4) if y_test.nunique() > 1 else None
    }
    artifact = {
        "kind": "classifier",
        "target": target,
        "feature_columns": FEATURE_COLUMNS,
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "model": model,
        "metrics": metrics
    }
    ensure_parent(model_path)
    joblib.dump(artifact, model_path)
    return metrics


def train_rul_regressor(input_csv: str | Path, model_path: str | Path, target: str = "remaining_useful_hours_est") -> dict[str, Any]:
    df = pd.read_csv(input_csv)
    if target not in df.columns:
        raise ValueError(f"Target column not found: {target}")
    X = build_feature_matrix(df)
    y = pd.to_numeric(df[target], errors="coerce").fillna(df[target].median())
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)
    model = RandomForestRegressor(n_estimators=100, max_depth=10, min_samples_leaf=4, random_state=42)
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    metrics = {
        "target": target,
        "rows": int(len(df)),
        "mean_absolute_error_hours": round(float(mean_absolute_error(y_test, preds)), 4)
    }
    artifact = {
        "kind": "regressor",
        "target": target,
        "feature_columns": FEATURE_COLUMNS,
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "model": model,
        "metrics": metrics
    }
    ensure_parent(model_path)
    joblib.dump(artifact, model_path)
    return metrics


def load_model(model_path: str | Path) -> dict[str, Any]:
    return joblib.load(model_path)


def predict(input_csv: str | Path, model_path: str | Path, output_csv: str | Path) -> pd.DataFrame:
    df = pd.read_csv(input_csv)
    artifact = load_model(model_path)
    if artifact.get("kind") != "classifier":
        raise ValueError("Prediction expects a classifier artifact")
    X = build_feature_matrix(df)
    model = artifact["model"]
    probabilities = model.predict_proba(X)[:, 1].tolist() if hasattr(model, "predict_proba") else model.predict(X).tolist()
    scored = score_dataframe(df, probabilities)
    enriched = add_derived_features(df)
    selected = ["event_time", "equipment_id", "site_id", "equipment_type", "powertrain", "hour_meter"]
    context = enriched[[col for col in selected if col in enriched.columns]].reset_index(drop=True)
    out = pd.concat([context, scored.drop(columns=[col for col in context.columns if col in scored.columns], errors="ignore")], axis=1)
    out["ml_failure_probability"] = [round(float(value), 4) for value in probabilities]
    ensure_parent(output_csv)
    out.to_csv(output_csv, index=False)
    return out


def top_feature_importance(model_path: str | Path, limit: int = 10) -> list[dict[str, Any]]:
    artifact = load_model(model_path)
    model = artifact["model"]
    if not hasattr(model, "feature_importances_"):
        return []
    pairs = sorted(zip(artifact["feature_columns"], model.feature_importances_), key=lambda item: item[1], reverse=True)
    return [{"feature": feature, "importance": round(float(value), 6)} for feature, value in pairs[:limit]]
