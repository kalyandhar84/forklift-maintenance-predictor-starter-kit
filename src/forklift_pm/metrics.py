from __future__ import annotations

from pathlib import Path
import pandas as pd


def maintenance_metrics(path: str | Path) -> dict:
    df = pd.read_csv(path)
    metrics = {
        "rows": int(len(df)),
        "asset_count": int(df["equipment_id"].nunique()) if "equipment_id" in df else 0,
        "risk_level_counts": df["risk_level"].value_counts().to_dict() if "risk_level" in df else {},
        "primary_subsystem_counts": df["primary_subsystem"].value_counts().to_dict() if "primary_subsystem" in df else {}
    }
    if "risk_score" in df:
        metrics["average_risk_score"] = round(float(pd.to_numeric(df["risk_score"], errors="coerce").mean()), 4)
        latest = df.sort_values("event_time") if "event_time" in df else df
        latest_by_asset = latest.groupby("equipment_id", as_index=False).tail(1) if "equipment_id" in latest else latest
        metrics["latest_high_risk_assets"] = latest_by_asset[latest_by_asset["risk_score"] >= 0.68]["equipment_id"].tolist() if "equipment_id" in latest_by_asset else []
    return metrics


def format_metrics(metrics: dict) -> str:
    lines = ["Forklift Maintenance Metrics", ""]
    lines.append(f"Rows: {metrics.get('rows', 0)}")
    lines.append(f"Asset count: {metrics.get('asset_count', 0)}")
    if "average_risk_score" in metrics:
        lines.append(f"Average risk score: {metrics['average_risk_score']}")
    lines.append("")
    lines.append("Risk levels:")
    for key, value in metrics.get("risk_level_counts", {}).items():
        lines.append(f"  {key}: {value}")
    lines.append("")
    lines.append("Primary subsystems:")
    for key, value in metrics.get("primary_subsystem_counts", {}).items():
        lines.append(f"  {key}: {value}")
    high_risk = metrics.get("latest_high_risk_assets", [])
    if high_risk:
        lines.append("")
        lines.append("Latest high risk assets:")
        for asset in high_risk[:20]:
            lines.append(f"  {asset}")
    return "\n".join(lines)
