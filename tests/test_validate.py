from pathlib import Path
from forklift_pm.validate import validate_json_file


def test_validate_sample_request():
    errors = validate_json_file("schemas/v0.1.0/telemetry_event.schema.json", "examples/sample_prediction_request.json")
    assert errors == []
