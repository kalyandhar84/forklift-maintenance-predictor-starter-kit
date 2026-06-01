from forklift_pm.simulator import SimulationConfig, generate_telemetry, generate_work_orders


def test_simulator_generates_rows():
    df = generate_telemetry(SimulationConfig(assets=3, days=2, events_per_day=2, seed=7))
    assert len(df) == 12
    assert {"equipment_id", "battery_temp_c", "label_failure_7d"}.issubset(df.columns)


def test_work_orders_generate():
    df = generate_telemetry(SimulationConfig(assets=4, days=3, events_per_day=2, seed=9))
    wo = generate_work_orders(df, seed=9)
    assert len(wo) > 0
    assert {"work_order_id", "equipment_id", "priority"}.issubset(wo.columns)
