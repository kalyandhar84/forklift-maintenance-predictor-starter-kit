# Architecture

The starter architecture has five layers.

| Layer | Purpose |
| --- | --- |
| Ingestion | Telematics, inspection, work order, fault code, battery, charger, WMS, and environment signals |
| Normalization | Vendor neutral field names and schemas |
| Feature engineering | Stress indexes, utilization ratios, thermal risk, maintenance debt, and fault pressure |
| Prediction | Rule baseline, ML classifier, RUL estimate, explanation, and risk level |
| Action | Dashboard, CMMS brief, RAG response, MCP tool, A2A agent collaboration, and API |

Production deployments should add observability, identity, audit logging, model registry, data quality checks, and human approval gates.
