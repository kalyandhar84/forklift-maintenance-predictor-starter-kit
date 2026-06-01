from pathlib import Path
from forklift_pm.simulator import SimulationConfig, generate_telemetry
from forklift_pm.models import train_classifier, predict


def test_train_and_predict(tmp_path):
    data_path = tmp_path / "telemetry.csv"
    model_path = tmp_path / "model.joblib"
    predictions_path = tmp_path / "predictions.csv"
    df = generate_telemetry(SimulationConfig(assets=10, days=8, events_per_day=2, seed=21))
    df.to_csv(data_path, index=False)
    metrics = train_classifier(data_path, model_path, target="label_failure_7d")
    assert model_path.exists()
    assert metrics["rows"] == len(df)
    predictions = predict(data_path, model_path, predictions_path)
    assert predictions_path.exists()
    assert "risk_score" in predictions.columns
    assert predictions["risk_score"].between(0, 1).all()
