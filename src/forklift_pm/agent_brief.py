from __future__ import annotations

from pathlib import Path
import pandas as pd
from .rag import search_kb


def build_brief(predictions_csv: str | Path, equipment_id: str, kb_dir: str | Path = "knowledge_base") -> str:
    df = pd.read_csv(predictions_csv)
    if "equipment_id" not in df.columns:
        raise ValueError("Predictions file must include equipment_id")
    subset = df[df["equipment_id"] == equipment_id].copy()
    if subset.empty:
        raise ValueError(f"Equipment not found: {equipment_id}")
    if "event_time" in subset.columns:
        subset = subset.sort_values("event_time")
    row = subset.tail(1).iloc[0]
    subsystem = row.get("primary_subsystem", "unknown")
    risk_level = row.get("risk_level", "unknown")
    risk_score = row.get("risk_score", "unknown")
    action = row.get("recommended_action", "Review asset condition")
    query = f"{subsystem} {risk_level} forklift maintenance inspection fault"
    rag_results = search_kb(query, kb_dir=kb_dir, limit=3)
    lines = [
        f"# Maintenance triage brief for {equipment_id}",
        "",
        "## Current prediction",
        "",
        f"Risk level: {risk_level}",
        f"Risk score: {risk_score}",
        f"Primary subsystem: {subsystem}",
        f"Estimated remaining useful hours: {row.get('remaining_useful_hours_est', 'unknown')}",
        "",
        "## Recommended action",
        "",
        str(action),
        "",
        "## Agent routing suggestion",
        "",
        "Route to the reliability agent for maintenance planning. Escalate to the safety agent if the asset has an active defect, leak, brake risk, mast risk, or lockout review level.",
        "",
        "## Retrieved maintenance context",
        ""
    ]
    for result in rag_results:
        lines.append(f"### {result.source}")
        lines.append(result.snippet)
        lines.append("")
    lines.extend([
        "## Suggested CMMS work order fields",
        "",
        f"Asset: {equipment_id}",
        f"Priority: {'critical' if risk_level == 'lockout_review' else 'high' if risk_level == 'urgent' else 'medium'}",
        f"Problem code: {str(subsystem).upper()}_PREDICTIVE_RISK",
        "Source: Forklift Maintenance Predictor Starter Kit",
        "",
        "## Disclaimer",
        "",
        "This brief is decision support only. Follow OEM manuals, technician review, company policy, and applicable safety requirements."
    ])
    return "\n".join(lines)
