from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import random
import math
import pandas as pd

SUBSYSTEMS = ["battery", "hydraulic", "mast", "tires_brakes", "motor_controller", "charger"]
EQUIPMENT_TYPES = ["counterbalance_forklift", "reach_truck", "order_picker", "pallet_jack", "tow_tractor"]
POWERTRAINS = ["electric", "electric", "electric", "lpg", "diesel"]


@dataclass
class SimulationConfig:
    assets: int = 20
    days: int = 20
    events_per_day: int = 3
    seed: int = 42
    site_id: str = "site-001"


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _risk_probability(risk: float, rng: random.Random, base: float) -> int:
    probability = _clamp(base + risk * 0.45, 0, 0.95)
    return int(rng.random() < probability)


def generate_asset_profiles(config: SimulationConfig) -> pd.DataFrame:
    rng = random.Random(config.seed)
    rows = []
    for idx in range(1, config.assets + 1):
        equipment_type = rng.choice(EQUIPMENT_TYPES)
        powertrain = "electric" if equipment_type in {"reach_truck", "order_picker", "pallet_jack"} else rng.choice(POWERTRAINS)
        commissioned_year = rng.randint(2015, 2025)
        rated_capacity_kg = rng.choice([1600, 1800, 2000, 2500, 3000, 3500, 4500])
        rows.append({
            "equipment_id": f"FLT-{idx:03d}",
            "site_id": config.site_id,
            "equipment_type": equipment_type,
            "powertrain": powertrain,
            "commissioned_year": commissioned_year,
            "rated_capacity_kg": rated_capacity_kg,
            "maintenance_policy": rng.choice(["hours_based", "risk_based", "hybrid"]),
            "base_hour_meter": rng.randint(500, 12000)
        })
    return pd.DataFrame(rows)


def _subsystem_risks(row: dict) -> dict[str, float]:
    battery = 0.0
    if row["powertrain"] == "electric":
        battery = max(
            (100 - row["battery_soh_pct"]) / 45,
            max(0, row["battery_temp_c"] - 35) / 25,
            max(0, row["charge_cycles"] - 1200) / 1200,
            max(0, 25 - row["battery_soc_pct"]) / 25
        )
    hydraulic = max(
        max(0, 155 - row["hydraulic_pressure_bar"]) / 70,
        max(0, row["hydraulic_fluid_temp_c"] - 65) / 35,
        float(row["hydraulic_leak_flag"]) * 0.85
    )
    mast = max(
        row["mast_chain_stretch_mm"] / 9,
        max(0, row["avg_load_weight_kg"] - 2600) / 1800,
        row["impacts_count"] / 8
    )
    tires_brakes = max(
        row["tire_wear_pct"] / 100,
        max(0, row["brake_temp_c"] - 85) / 80,
        row["harsh_brake_count"] / 9,
        max(0, 55 - row["floor_condition_score"]) / 55
    )
    motor_controller = max(
        max(0, row["motor_temp_c"] - 80) / 35,
        max(0, row["controller_temp_c"] - 75) / 35,
        row["vibration_rms_mm_s"] / 12,
        row["fault_count"] / 8
    )
    charger = 0.0
    if row["powertrain"] == "electric":
        charger = max(
            max(0, abs(row["battery_current_a"]) - 320) / 220,
            max(0, row["battery_temp_c"] - 42) / 20
        )
    return {
        "battery": _clamp(battery, 0, 1),
        "hydraulic": _clamp(hydraulic, 0, 1),
        "mast": _clamp(mast, 0, 1),
        "tires_brakes": _clamp(tires_brakes, 0, 1),
        "motor_controller": _clamp(motor_controller, 0, 1),
        "charger": _clamp(charger, 0, 1)
    }


def generate_telemetry(config: SimulationConfig) -> pd.DataFrame:
    rng = random.Random(config.seed)
    profiles = generate_asset_profiles(config)
    start = datetime(2026, 1, 1, 6, 0, tzinfo=timezone.utc)
    rows = []
    for _, asset in profiles.iterrows():
        hour_meter = float(asset["base_hour_meter"])
        health = {subsystem: rng.uniform(0.05, 0.45) for subsystem in SUBSYSTEMS}
        if asset["powertrain"] != "electric":
            health["battery"] = 0.02
            health["charger"] = 0.01
        for day in range(config.days):
            for event_idx in range(config.events_per_day):
                ts = start + timedelta(days=day, hours=event_idx * 8)
                utilization = rng.uniform(120, 460)
                idle = max(0, 480 - utilization + rng.uniform(-25, 45))
                lift_cycles = int(max(0, rng.gauss(125, 35) + utilization * 0.18))
                impacts = max(0, int(rng.random() < (0.04 + health["mast"] * 0.18)) + int(rng.random() < 0.03))
                harsh_brake = max(0, int(rng.gauss(1 + health["tires_brakes"] * 5, 1.2)))
                fault_count = max(0, int(rng.random() < (0.03 + max(health.values()) * 0.20)) + int(rng.random() < 0.04))
                powertrain = asset["powertrain"]
                battery_soc = 100.0
                battery_soh = 100.0
                battery_voltage = 0.0
                battery_current = 0.0
                battery_temp = rng.uniform(18, 31)
                charge_cycles = int((hour_meter / 8) + rng.randint(0, 400))
                if powertrain == "electric":
                    battery_soc = _clamp(rng.gauss(62 - utilization / 14 - health["battery"] * 18, 12), 4, 100)
                    battery_soh = _clamp(96 - health["battery"] * 45 - hour_meter / 900, 40, 100)
                    battery_voltage = _clamp(rng.gauss(48 - health["battery"] * 5, 2.8), 36, 82)
                    battery_current = _clamp(rng.gauss(180 + utilization / 4 + health["charger"] * 160, 55), 20, 560)
                    battery_temp = _clamp(rng.gauss(27 + health["battery"] * 24 + utilization / 45, 4), 15, 65)
                row = {
                    "event_time": ts.isoformat().replace("+00:00", "Z"),
                    "equipment_id": asset["equipment_id"],
                    "site_id": asset["site_id"],
                    "equipment_type": asset["equipment_type"],
                    "powertrain": powertrain,
                    "shift_id": f"S{event_idx + 1}",
                    "hour_meter": round(hour_meter, 2),
                    "utilization_minutes": round(utilization, 2),
                    "idle_minutes": round(idle, 2),
                    "travel_distance_m": round(max(100, rng.gauss(utilization * 55, 2200)), 2),
                    "lift_cycles": lift_cycles,
                    "avg_load_weight_kg": round(_clamp(rng.gauss(asset["rated_capacity_kg"] * 0.58, 520), 50, asset["rated_capacity_kg"] * 1.10), 2),
                    "max_lift_height_m": round(_clamp(rng.gauss(4.5, 1.7), 0.5, 11.5), 2),
                    "impacts_count": impacts,
                    "harsh_brake_count": harsh_brake,
                    "fault_count": fault_count,
                    "active_fault_codes": "|".join(rng.sample(["BATT_TEMP", "HYD_PRESS", "MOTOR_TEMP", "CTRL_COMM", "BRAKE_WARN", "MAST_CHAIN"], k=min(fault_count, 3))) if fault_count else "",
                    "battery_soc_pct": round(battery_soc, 2),
                    "battery_soh_pct": round(battery_soh, 2),
                    "battery_voltage_v": round(battery_voltage, 2),
                    "battery_current_a": round(battery_current, 2),
                    "battery_temp_c": round(battery_temp, 2),
                    "charge_cycles": charge_cycles,
                    "hydraulic_pressure_bar": round(_clamp(rng.gauss(185 - health["hydraulic"] * 60, 14), 80, 230), 2),
                    "hydraulic_fluid_temp_c": round(_clamp(rng.gauss(47 + health["hydraulic"] * 35 + utilization / 55, 6), 20, 105), 2),
                    "hydraulic_leak_flag": int(rng.random() < health["hydraulic"] * 0.10),
                    "mast_chain_stretch_mm": round(_clamp(rng.gauss(1.5 + health["mast"] * 7, 1.2), 0, 12), 2),
                    "tire_wear_pct": round(_clamp(rng.gauss(20 + health["tires_brakes"] * 68 + day * 0.15, 8), 0, 100), 2),
                    "brake_temp_c": round(_clamp(rng.gauss(48 + health["tires_brakes"] * 60 + harsh_brake * 4, 9), 20, 155), 2),
                    "motor_temp_c": round(_clamp(rng.gauss(52 + health["motor_controller"] * 52 + utilization / 22, 7), 20, 130), 2),
                    "controller_temp_c": round(_clamp(rng.gauss(48 + health["motor_controller"] * 48 + utilization / 28, 7), 20, 125), 2),
                    "vibration_rms_mm_s": round(_clamp(rng.gauss(2.1 + health["motor_controller"] * 8 + impacts * 0.45, 1.0), 0.2, 16), 2),
                    "ambient_temp_c": round(_clamp(rng.gauss(24, 5), -5, 45), 2),
                    "floor_condition_score": round(_clamp(rng.gauss(82 - health["tires_brakes"] * 34, 10), 10, 100), 2),
                    "service_overdue_hours": round(max(0, rng.gauss(health["motor_controller"] * 110 + health["hydraulic"] * 120 - 20, 45)), 2),
                    "days_since_last_pm": int(max(1, rng.gauss(25 + max(health.values()) * 75, 16)))
                }
                risks = _subsystem_risks(row)
                primary = max(risks, key=risks.get)
                max_risk = risks[primary]
                row["label_failure_24h"] = _risk_probability(max_risk, rng, -0.05)
                row["label_failure_7d"] = _risk_probability(max_risk, rng, 0.02)
                row["label_failed_subsystem"] = primary if row["label_failure_7d"] else "none"
                row["remaining_useful_hours_est"] = round(_clamp((1 - max_risk) * 260 + rng.gauss(0, 18), 2, 400), 2)
                for subsystem, risk in risks.items():
                    row[f"risk_{subsystem}"] = round(risk, 4)
                rows.append(row)
                hour_meter += utilization / 60
                for subsystem in health:
                    drift = rng.uniform(0.0005, 0.005) + utilization / 250000
                    if subsystem == "mast":
                        drift += impacts * 0.003
                    if subsystem == "tires_brakes":
                        drift += harsh_brake * 0.001
                    if subsystem == "battery" and powertrain == "electric":
                        drift += max(0, 30 - battery_soc) / 8000
                    health[subsystem] = _clamp(health[subsystem] + drift, 0, 0.98)
    return pd.DataFrame(rows)


def generate_work_orders(telemetry: pd.DataFrame, seed: int = 42) -> pd.DataFrame:
    rng = random.Random(seed + 500)
    failures = telemetry[telemetry["label_failure_7d"] == 1].copy()
    if failures.empty:
        failures = telemetry.sample(min(10, len(telemetry)), random_state=seed).copy()
    rows = []
    for idx, row in failures.sample(min(80, len(failures)), random_state=seed).reset_index(drop=True).iterrows():
        opened_at = row["event_time"]
        close_days = rng.choice([None, 1, 2, 3, 5])
        closed_at = None
        if close_days is not None:
            dt = datetime.fromisoformat(opened_at.replace("Z", "+00:00")) + timedelta(days=close_days)
            closed_at = dt.isoformat().replace("+00:00", "Z")
        subsystem = row.get("label_failed_subsystem", "unknown")
        rows.append({
            "work_order_id": f"WO-{idx + 1:05d}",
            "equipment_id": row["equipment_id"],
            "opened_at": opened_at,
            "closed_at": closed_at,
            "priority": "critical" if row.get("label_failure_24h", 0) else rng.choice(["medium", "high"]),
            "status": "closed" if closed_at else "open",
            "subsystem": subsystem,
            "problem_code": f"{str(subsystem).upper()}_RISK",
            "labor_hours": round(rng.uniform(0.5, 8.0), 2),
            "parts_used": rng.choice(["none", "battery connector", "hydraulic hose", "brake pads", "mast chain", "controller fan"]),
            "notes": f"Generated work order for {subsystem} risk on {row['equipment_id']}"
        })
    return pd.DataFrame(rows)
