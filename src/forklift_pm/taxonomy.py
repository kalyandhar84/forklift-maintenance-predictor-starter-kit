from __future__ import annotations

FAILURE_TAXONOMY = {
    "battery": {
        "name": "Battery and energy system",
        "signals": ["battery_soc_pct", "battery_soh_pct", "battery_temp_c", "battery_voltage_v", "charge_cycles"],
        "failure_modes": ["capacity fade", "thermal stress", "charging anomaly", "voltage sag"],
        "recommended_actions": [
            "Inspect battery condition and charger behavior",
            "Review opportunity charging policy and high temperature events",
            "Check connectors, cables, watering process, and battery room practices"
        ]
    },
    "hydraulic": {
        "name": "Hydraulic system",
        "signals": ["hydraulic_pressure_bar", "hydraulic_fluid_temp_c", "hydraulic_leak_flag", "lift_cycles"],
        "failure_modes": ["pressure drop", "fluid overheating", "leak", "pump wear"],
        "recommended_actions": [
            "Inspect hoses, cylinders, seals, fluid level, and pump behavior",
            "Check for leak evidence and compare pressure against normal operating range",
            "Plan service before lift performance affects operations"
        ]
    },
    "mast": {
        "name": "Mast, carriage, forks, and chains",
        "signals": ["mast_chain_stretch_mm", "lift_cycles", "avg_load_weight_kg", "impacts_count"],
        "failure_modes": ["chain stretch", "fork wear", "carriage wear", "load handling stress"],
        "recommended_actions": [
            "Inspect mast chains, rollers, forks, carriage, and lift alignment",
            "Review load profile and high lift cycle routes",
            "Escalate if chain stretch or fork defects affect safe operation"
        ]
    },
    "tires_brakes": {
        "name": "Tires, brakes, steering, and floor contact",
        "signals": ["tire_wear_pct", "brake_temp_c", "harsh_brake_count", "floor_condition_score"],
        "failure_modes": ["tire wear", "brake overheating", "steering stress", "floor damage effect"],
        "recommended_actions": [
            "Inspect tires, brakes, steering response, and floor impact areas",
            "Review harsh braking and route conditions",
            "Plan parts before wear creates safety or productivity issues"
        ]
    },
    "motor_controller": {
        "name": "Drive motor, controller, and electrical system",
        "signals": ["motor_temp_c", "controller_temp_c", "vibration_rms_mm_s", "fault_count"],
        "failure_modes": ["motor thermal stress", "controller overheating", "communication fault", "bearing wear"],
        "recommended_actions": [
            "Inspect motor, controller, cables, fans, sensors, and diagnostic codes",
            "Review high temperature duty cycles and fault code patterns",
            "Schedule diagnostic review for repeated electrical faults"
        ]
    },
    "charger": {
        "name": "Charger and charging infrastructure",
        "signals": ["battery_current_a", "battery_voltage_v", "battery_temp_c", "charge_cycles"],
        "failure_modes": ["charge interruption", "connector wear", "overtemperature", "power quality issue"],
        "recommended_actions": [
            "Inspect charger sessions, connectors, cables, and charge completion history",
            "Compare charger behavior across assets and shifts",
            "Escalate if charging problems threaten shift coverage"
        ]
    }
}


def known_subsystems() -> list[str]:
    return list(FAILURE_TAXONOMY.keys())


def actions_for_subsystem(subsystem: str) -> list[str]:
    return FAILURE_TAXONOMY.get(subsystem, FAILURE_TAXONOMY["motor_controller"])["recommended_actions"]
