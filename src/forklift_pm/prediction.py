from __future__ import annotations

import math
from typing import Any
import pandas as pd
from .features import add_derived_features
from .taxonomy import actions_for_subsystem


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    if value is None or math.isnan(float(value)):
        return low
    return max(low, min(high, float(value)))


def risk_level(score: float) -> str:
    if score >= 0.85:
        return "lockout_review"
    if score >= 0.68:
        return "urgent"
    if score >= 0.48:
        return "plan_service"
    if score >= 0.28:
        return "watch"
    return "normal"


def _get(row: pd.Series | dict[str, Any], key: str, default: float = 0.0) -> float:
    try:
        value = row.get(key, default)
    except AttributeError:
        value = default
    try:
        return float(value)
    except Exception:
        return default


def subsystem_scores(row: pd.Series | dict[str, Any]) -> dict[str, float]:
    battery = max(
        (100 - _get(row, "battery_soh_pct", 100)) / 60,
        max(0, _get(row, "battery_temp_c") - 35) / 30,
        max(0, 25 - _get(row, "battery_soc_pct", 100)) / 25,
        max(0, _get(row, "charge_cycles") - 1200) / 1600
    )
    hydraulic = max(
        max(0, 155 - _get(row, "hydraulic_pressure_bar", 180)) / 75,
        max(0, _get(row, "hydraulic_fluid_temp_c") - 65) / 40,
        _get(row, "hydraulic_leak_flag")
    )
    mast = max(
        _get(row, "mast_chain_stretch_mm") / 10,
        _get(row, "impacts_count") / 8,
        max(0, _get(row, "avg_load_weight_kg") - 2600) / 1800
    )
    tires_brakes = max(
        _get(row, "tire_wear_pct") / 100,
        max(0, _get(row, "brake_temp_c") - 85) / 80,
        _get(row, "harsh_brake_count") / 10,
        max(0, 55 - _get(row, "floor_condition_score", 80)) / 55
    )
    motor_controller = max(
        max(0, _get(row, "motor_temp_c") - 80) / 40,
        max(0, _get(row, "controller_temp_c") - 75) / 40,
        _get(row, "vibration_rms_mm_s") / 14,
        _get(row, "fault_count") / 8
    )
    charger = max(
        max(0, abs(_get(row, "battery_current_a")) - 320) / 240,
        max(0, _get(row, "battery_temp_c") - 42) / 22
    )
    return {
        "battery": clamp(battery),
        "hydraulic": clamp(hydraulic),
        "mast": clamp(mast),
        "tires_brakes": clamp(tires_brakes),
        "motor_controller": clamp(motor_controller),
        "charger": clamp(charger)
    }


def explain_row(row: pd.Series | dict[str, Any]) -> list[str]:
    reasons = []
    if _get(row, "battery_soh_pct", 100) < 72:
        reasons.append("Battery state of health is below the starter kit watch threshold")
    if _get(row, "battery_temp_c") > 42:
        reasons.append("Battery temperature is elevated and may indicate charging or duty cycle stress")
    if _get(row, "hydraulic_pressure_bar", 180) < 145:
        reasons.append("Hydraulic pressure is below expected range for the synthetic baseline")
    if _get(row, "hydraulic_leak_flag") >= 1:
        reasons.append("Hydraulic leak flag is active")
    if _get(row, "mast_chain_stretch_mm") > 6:
        reasons.append("Mast chain stretch is high and should be inspected")
    if _get(row, "tire_wear_pct") > 75:
        reasons.append("Tire wear is high and can affect safety and productivity")
    if _get(row, "brake_temp_c") > 105:
        reasons.append("Brake temperature is elevated after operation")
    if _get(row, "motor_temp_c") > 92:
        reasons.append("Motor temperature is elevated")
    if _get(row, "controller_temp_c") > 88:
        reasons.append("Controller temperature is elevated")
    if _get(row, "vibration_rms_mm_s") > 8:
        reasons.append("Vibration level is above normal synthetic baseline")
    if _get(row, "fault_count") >= 3:
        reasons.append("Multiple active or recent fault events were observed")
    if _get(row, "service_overdue_hours") > 80:
        reasons.append("Preventive maintenance is overdue based on operating hours")
    if not reasons:
        reasons.append("No major risk driver crossed the starter kit thresholds")
    return reasons


def heuristic_prediction(row: pd.Series | dict[str, Any], ml_probability: float | None = None) -> dict[str, Any]:
    scores = subsystem_scores(row)
    primary_subsystem = max(scores, key=scores.get)
    subsystem_score = scores[primary_subsystem]
    debt = max(0.0, min(1.0, _get(row, "service_overdue_hours") / 160))
    fault_pressure = max(0.0, min(1.0, _get(row, "fault_count") / 8))
    combined = max(subsystem_score, 0.70 * subsystem_score + 0.18 * debt + 0.12 * fault_pressure)
    if ml_probability is not None:
        combined = max(combined * 0.55 + ml_probability * 0.45, ml_probability * 0.75)
    combined = clamp(combined)
    actions = actions_for_subsystem(primary_subsystem)
    level = risk_level(combined)
    if level in {"urgent", "lockout_review"}:
        recommended_action = actions[0] + ". Escalate for technician review before the next production critical shift."
    elif level == "plan_service":
        recommended_action = actions[1] + ". Plan service in the next maintenance window."
    elif level == "watch":
        recommended_action = "Monitor trend and compare against the next shift. " + actions[2]
    else:
        recommended_action = "Continue normal inspections and planned maintenance."
    rul = max(2.0, (1 - combined) * 300)
    return {
        "event_time": row.get("event_time", "") if hasattr(row, "get") else "",
        "equipment_id": row.get("equipment_id", "unknown") if hasattr(row, "get") else "unknown",
        "risk_score": round(combined, 4),
        "risk_level": level,
        "primary_subsystem": primary_subsystem,
        "remaining_useful_hours_est": round(rul, 2),
        "recommended_action": recommended_action,
        "explanations": explain_row(row),
        **{f"risk_{key}": round(value, 4) for key, value in scores.items()}
    }


def score_dataframe(df: pd.DataFrame, ml_probabilities: list[float] | None = None) -> pd.DataFrame:
    enriched = add_derived_features(df)
    rows = []
    for index, row in enriched.iterrows():
        probability = None if ml_probabilities is None else float(ml_probabilities[index])
        rows.append(heuristic_prediction(row, probability))
    return pd.DataFrame(rows)
