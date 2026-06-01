from forklift_pm.simulator import SimulationConfig, generate_telemetry
from forklift_pm.prediction import score_dataframe
from forklift_pm.agent_brief import build_brief


def test_agent_brief(tmp_path):
    df = generate_telemetry(SimulationConfig(assets=3, days=2, events_per_day=2, seed=31))
    scored = score_dataframe(df)
    predictions = df[["event_time", "equipment_id", "site_id", "equipment_type", "powertrain", "hour_meter"]].join(scored.drop(columns=["event_time", "equipment_id"], errors="ignore"))
    path = tmp_path / "predictions.csv"
    predictions.to_csv(path, index=False)
    asset = predictions["equipment_id"].iloc[0]
    brief = build_brief(path, asset, kb_dir="knowledge_base")
    assert asset in brief
    assert "Recommended action" in brief
