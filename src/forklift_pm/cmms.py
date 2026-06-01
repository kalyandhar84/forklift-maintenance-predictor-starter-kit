from __future__ import annotations

import pandas as pd


def prediction_to_work_order(row: pd.Series | dict) -> dict:
    get = row.get if hasattr(row, "get") else lambda key, default=None: default
    risk_level = get("risk_level", "watch")
    subsystem = get("primary_subsystem", "unknown")
    priority = "critical" if risk_level == "lockout_review" else "high" if risk_level == "urgent" else "medium" if risk_level == "plan_service" else "low"
    return {
        "asset_id": get("equipment_id", "unknown"),
        "priority": priority,
        "problem_code": f"{str(subsystem).upper()}_PREDICTIVE_RISK",
        "short_description": f"Predictive maintenance review for {subsystem}",
        "description": get("recommended_action", "Review asset condition"),
        "source_system": "forklift-maintenance-predictor",
        "risk_score": get("risk_score", None),
        "risk_level": risk_level
    }
