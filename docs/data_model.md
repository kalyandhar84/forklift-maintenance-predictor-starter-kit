# Data model

The starter kit models forklift maintenance data as row based telemetry for simplicity.

Core entities:

1. Asset profile
2. Telemetry event
3. Work order
4. Prediction result
5. Failure taxonomy
6. Maintenance knowledge document

Production teams can map these to a lakehouse model with bronze raw telemetry, silver normalized signals, gold asset health scores, and serving APIs.
