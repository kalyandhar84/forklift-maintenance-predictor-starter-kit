.PHONY: install test demo clean

install:
	python -m pip install -e ".[dev,dashboard,api]"

test:
	pytest

demo:
	forkliftpm simulate --assets 20 --days 20 --output data/synthetic_telemetry.csv --work-orders data/synthetic_work_orders.csv
	forkliftpm train data/synthetic_telemetry.csv --model artifacts/forklift_failure_model.joblib --target label_failure_7d
	forkliftpm predict data/synthetic_telemetry.csv --model artifacts/forklift_failure_model.joblib --output data/predictions.csv
	forkliftpm dashboard data/predictions.csv --output reports/maintenance_dashboard.html

clean:
	rm -rf .pytest_cache build dist *.egg-info artifacts/*.joblib reports/*.html reports/*.md
