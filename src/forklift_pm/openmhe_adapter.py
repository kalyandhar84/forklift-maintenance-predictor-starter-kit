from __future__ import annotations

import json
from pathlib import Path
import pandas as pd


def openmhe_jsonl_to_telemetry_csv(input_jsonl: str | Path, output_csv: str | Path) -> pd.DataFrame:
    rows = []
    for line in Path(input_jsonl).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        event = json.loads(line)
        payload = event.get("payload", {})
        equipment = event.get("equipment", {})
        rows.append({
            "event_time": event.get("event_time"),
            "equipment_id": equipment.get("equipment_id", event.get("equipment_id", "unknown")),
            "site_id": event.get("site_id", "unknown"),
            "equipment_type": equipment.get("equipment_type", "unknown"),
            "powertrain": payload.get("powertrain", "unknown"),
            "hour_meter": payload.get("hour_meter", 0),
            "utilization_minutes": payload.get("utilization_minutes", 0),
            "lift_cycles": payload.get("lift_cycles", 0),
            "impacts_count": payload.get("impacts_count", 0),
            "fault_count": payload.get("fault_count", 0),
            "battery_soc_pct": payload.get("battery_soc_pct", 100),
            "battery_soh_pct": payload.get("battery_soh_pct", 100),
            "battery_temp_c": payload.get("battery_temp_c", 25),
            "hydraulic_pressure_bar": payload.get("hydraulic_pressure_bar", 180),
            "motor_temp_c": payload.get("motor_temp_c", 50),
            "controller_temp_c": payload.get("controller_temp_c", 48),
            "vibration_rms_mm_s": payload.get("vibration_rms_mm_s", 2)
        })
    df = pd.DataFrame(rows)
    Path(output_csv).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_csv, index=False)
    return df
