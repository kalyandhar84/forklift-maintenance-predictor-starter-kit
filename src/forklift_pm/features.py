from __future__ import annotations

import numpy as np
import pandas as pd

FEATURE_COLUMNS = [
    "hour_meter",
    "utilization_minutes",
    "idle_minutes",
    "travel_distance_m",
    "lift_cycles",
    "avg_load_weight_kg",
    "max_lift_height_m",
    "impacts_count",
    "harsh_brake_count",
    "fault_count",
    "battery_soc_pct",
    "battery_soh_pct",
    "battery_voltage_v",
    "battery_current_a",
    "battery_temp_c",
    "charge_cycles",
    "hydraulic_pressure_bar",
    "hydraulic_fluid_temp_c",
    "hydraulic_leak_flag",
    "mast_chain_stretch_mm",
    "tire_wear_pct",
    "brake_temp_c",
    "motor_temp_c",
    "controller_temp_c",
    "vibration_rms_mm_s",
    "ambient_temp_c",
    "floor_condition_score",
    "service_overdue_hours",
    "days_since_last_pm",
    "fault_code_count",
    "utilization_ratio",
    "impact_rate_per_hour",
    "lift_cycle_rate_per_hour",
    "battery_stress_index",
    "hydraulic_stress_index",
    "mechanical_stress_index",
    "thermal_stress_index",
    "maintenance_debt_index"
]


def _safe_numeric(series: pd.Series, default: float = 0.0) -> pd.Series:
    return pd.to_numeric(series, errors="coerce").fillna(default)


def add_derived_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in [
        "hour_meter", "utilization_minutes", "idle_minutes", "travel_distance_m", "lift_cycles",
        "avg_load_weight_kg", "max_lift_height_m", "impacts_count", "harsh_brake_count",
        "fault_count", "battery_soc_pct", "battery_soh_pct", "battery_voltage_v", "battery_current_a",
        "battery_temp_c", "charge_cycles", "hydraulic_pressure_bar", "hydraulic_fluid_temp_c",
        "hydraulic_leak_flag", "mast_chain_stretch_mm", "tire_wear_pct", "brake_temp_c",
        "motor_temp_c", "controller_temp_c", "vibration_rms_mm_s", "ambient_temp_c",
        "floor_condition_score", "service_overdue_hours", "days_since_last_pm"
    ]:
        if col not in out.columns:
            out[col] = 0.0
        out[col] = _safe_numeric(out[col])
    if "active_fault_codes" not in out.columns:
        out["active_fault_codes"] = ""
    out["fault_code_count"] = out["active_fault_codes"].fillna("").astype(str).apply(lambda value: 0 if value.strip() == "" else len(value.split("|")))
    hours = np.maximum(out["utilization_minutes"] / 60.0, 0.1)
    out["utilization_ratio"] = out["utilization_minutes"] / np.maximum(out["utilization_minutes"] + out["idle_minutes"], 1)
    out["impact_rate_per_hour"] = out["impacts_count"] / hours
    out["lift_cycle_rate_per_hour"] = out["lift_cycles"] / hours
    out["battery_stress_index"] = np.maximum.reduce([
        (100 - out["battery_soh_pct"]) / 60,
        np.maximum(0, out["battery_temp_c"] - 35) / 30,
        np.maximum(0, 25 - out["battery_soc_pct"]) / 25,
        np.maximum(0, out["charge_cycles"] - 1200) / 1600
    ]).clip(0, 1)
    out["hydraulic_stress_index"] = np.maximum.reduce([
        np.maximum(0, 155 - out["hydraulic_pressure_bar"]) / 75,
        np.maximum(0, out["hydraulic_fluid_temp_c"] - 65) / 40,
        out["hydraulic_leak_flag"].clip(0, 1)
    ]).clip(0, 1)
    out["mechanical_stress_index"] = np.maximum.reduce([
        out["mast_chain_stretch_mm"] / 10,
        out["tire_wear_pct"] / 100,
        out["impact_rate_per_hour"] / 2,
        out["harsh_brake_count"] / 10,
        out["vibration_rms_mm_s"] / 14
    ]).clip(0, 1)
    out["thermal_stress_index"] = np.maximum.reduce([
        np.maximum(0, out["battery_temp_c"] - 40) / 30,
        np.maximum(0, out["motor_temp_c"] - 80) / 40,
        np.maximum(0, out["controller_temp_c"] - 75) / 40,
        np.maximum(0, out["brake_temp_c"] - 85) / 80
    ]).clip(0, 1)
    out["maintenance_debt_index"] = np.maximum.reduce([
        out["service_overdue_hours"] / 160,
        out["days_since_last_pm"] / 120,
        out["fault_count"] / 8,
        out["fault_code_count"] / 6
    ]).clip(0, 1)
    return out


def build_feature_matrix(df: pd.DataFrame) -> pd.DataFrame:
    enriched = add_derived_features(df)
    for col in FEATURE_COLUMNS:
        if col not in enriched.columns:
            enriched[col] = 0.0
    return enriched[FEATURE_COLUMNS].replace([np.inf, -np.inf], np.nan).fillna(0.0)
