from forklift_pm.simulator import SimulationConfig, generate_telemetry
from forklift_pm.features import add_derived_features, build_feature_matrix, FEATURE_COLUMNS


def test_feature_matrix_has_expected_columns():
    df = generate_telemetry(SimulationConfig(assets=2, days=2, events_per_day=2, seed=11))
    features = build_feature_matrix(df)
    assert list(features.columns) == FEATURE_COLUMNS
    assert features.isna().sum().sum() == 0


def test_derived_features_are_bounded():
    df = generate_telemetry(SimulationConfig(assets=2, days=1, events_per_day=2, seed=12))
    enriched = add_derived_features(df)
    assert enriched["battery_stress_index"].between(0, 1).all()
    assert enriched["maintenance_debt_index"].between(0, 1).all()
