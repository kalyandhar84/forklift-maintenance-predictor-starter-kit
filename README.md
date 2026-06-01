# Forklift Maintenance Predictor Starter Kit

Predict forklift failures before downtime hits the dock.

Forklift Maintenance Predictor Starter Kit is an open source reference project for predictive maintenance in material handling operations. It gives reliability engineers, warehouse technology teams, manufacturing AI builders, and enterprise architects a practical foundation for turning forklift telemetry, inspection results, work orders, fault codes, battery data, and utilization signals into explainable maintenance predictions.

This project is intentionally practical. It is not a replacement for OEM service guidance, technician judgment, OSHA requirements, or a production CMMS. It is a starter kit that helps teams prototype the missing open layer between mixed fleet telemetry and enterprise maintenance intelligence.

## Why this project matters

Forklift maintenance is usually trapped across separate systems.

| Data source | Typical problem |
| --- | --- |
| OEM telematics | Useful but vendor specific |
| Daily inspections | Critical but often form based and disconnected |
| CMMS or EAM | Work orders exist but lack sensor context |
| Battery systems | Health data is valuable but isolated |
| Fault codes | Codes are hard to normalize across makes and models |
| WMS or WES | Task pressure is not connected to equipment degradation |
| Safety events | Impacts and harsh motion rarely feed maintenance models |

This kit provides a reusable reference architecture for those gaps.

## What you get

| Area | Included |
| --- | --- |
| Synthetic forklift data | Fleet telemetry, work orders, failure labels, RUL estimates, subsystem degradation |
| Feature engineering | Battery stress, hydraulic stress, mechanical stress, maintenance debt, thermal risk, impact rate |
| Baseline prediction | Rule based risk scoring and scikit learn Random Forest training |
| Explainability | Human readable reasons, subsystem risk, recommended actions, top model features |
| RAG starter | Local maintenance knowledge base with retrieval for fault triage and service guidance |
| Enterprise AI agents | Reliability agent prompts, work order brief generator, escalation suggestions |
| MCP starter | Local tool server that exposes scoring, RAG, and brief generation to AI tools |
| A2A starter | Agent card for maintenance triage collaboration with other agents |
| Azure AI and OpenAI | Prompt templates and integration stubs for governed enterprise pilots |
| Manufacturing AI | Plant floor reliability use cases, CMMS integration, governance, and MLOps guidance |
| Dashboard | Static HTML report and optional Streamlit dashboard |
| API | Optional FastAPI service for local scoring demos |
| Tests | Pytest coverage for simulator, features, model pipeline, RAG, validation, and agent briefs |

## Quick start

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev,dashboard,api]"
```

### macOS or Linux

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev,dashboard,api]"
```

## Run the full demo

Generate synthetic forklift telemetry.

```powershell
forkliftpm simulate --assets 20 --days 20 --output data\synthetic_telemetry.csv --work-orders data\synthetic_work_orders.csv
```

Train a maintenance failure model.

```powershell
forkliftpm train data\synthetic_telemetry.csv --model artifacts\forklift_failure_model.joblib --target label_failure_7d
```

Predict maintenance risk.

```powershell
forkliftpm predict data\synthetic_telemetry.csv --model artifacts\forklift_failure_model.joblib --output data\predictions.csv
```

Generate a dashboard.

```powershell
forkliftpm dashboard data\predictions.csv --output reports\maintenance_dashboard.html
start reports\maintenance_dashboard.html
```

Ask the local RAG knowledge base.

```powershell
forkliftpm rag "battery temperature is high and state of health is dropping" --limit 3
```

Create an AI ready maintenance brief.

```powershell
forkliftpm brief data\predictions.csv --equipment-id FLT-001 --output reports\flt-001-brief.md
```

Run tests.

```powershell
pytest
```

## What the model predicts

The starter kit supports three styles of maintenance intelligence.

| Prediction | Purpose |
| --- | --- |
| Failure within 24 hours | Find urgent assets that need immediate review |
| Failure within 7 days | Plan service before operations are disrupted |
| Remaining useful operating hours | Estimate how much useful time remains before maintenance risk becomes high |

The first model is intentionally simple and explainable. It uses forklift specific stress signals before advanced algorithms are introduced.

## Core telemetry signals

| Category | Example signals |
| --- | --- |
| Utilization | Hour meter, shift runtime, lift cycles, travel distance, idle minutes |
| Battery | SOC, SOH, voltage, current, battery temperature, charge cycles |
| Hydraulic | Pressure, fluid temperature, leak flag, pump runtime |
| Mechanical | Mast chain stretch, tire wear, impacts, harsh braking, vibration |
| Drive system | Motor temperature, controller temperature, fault count |
| Maintenance | Days since PM, service overdue hours, work order history |
| Environment | Ambient temperature, floor condition score, operating zone |

## AI focus areas

### Enterprise AI Agents

Use the project as a local tool layer for a maintenance triage agent. The agent can explain asset risk, generate a work order brief, retrieve playbook guidance, and recommend escalation to reliability, safety, or operations teams.

### Model Context Protocol

The repo includes a small MCP style server under `src/forklift_pm/mcp_server.py`. It exposes tools for scoring telemetry, searching the maintenance knowledge base, and generating technician ready summaries. The goal is to make forklift maintenance intelligence available to agentic IDEs and enterprise chat experiences.

### Agent to Agent

The repo includes an A2A agent card under `src/forklift_pm/a2a/agent_card.json`. It describes maintenance skills so a reliability agent can collaborate with a safety agent, parts agent, CMMS agent, or production scheduling agent.

### RAG Architectures

The knowledge base under `knowledge_base/` provides retrieval ready markdown content for battery, hydraulic, mast, tire, brake, charger, inspection, and fault code triage. It can be replaced with OEM manuals, maintenance SOPs, CMMS history, or approved internal knowledge.

### Azure AI and OpenAI

The project includes prompt builders and integration stubs for Azure AI Foundry, Azure OpenAI, OpenAI agents, and governed enterprise deployments. API keys are not required to run the local demo.

### Manufacturing AI

The design maps to common plant and warehouse scenarios such as downtime avoidance, maintenance planning, dock flow continuity, production line support, equipment safety readiness, spare parts planning, and reliability engineering.

## Repository layout

```text
forklift-maintenance-predictor-starter-kit/
  src/forklift_pm/          Python package and CLI
  schemas/v0.1.0/           JSON schemas for telemetry and predictions
  examples/                 Sample telemetry, assets, work orders, and requests
  knowledge_base/           Local RAG maintenance playbooks
  dashboards/               Optional Streamlit dashboard
  docs/                     Architecture, AI, MCP, A2A, RAG, Azure, CMMS guidance
  tests/                    Pytest suite
  data/                     Generated demo data
  reports/                  Generated dashboards and briefs
```

## Roadmap for contributors

| Track | Good first contribution |
| --- | --- |
| Data | Add vendor neutral fault code normalization examples |
| ML | Add survival modeling or RUL regression baselines |
| RAG | Add chunking, citations, and vector database adapters |
| Agents | Add OpenAI Agents SDK and Azure AI Foundry sample workflows |
| MCP | Replace the local JSON line server with a full MCP SDK implementation |
| A2A | Add agent execution examples and maintenance triage tasks |
| Cloud | Add Azure Event Hubs, Fabric, Databricks, and IoT Hub pipelines |
| CMMS | Add ServiceNow, Maximo, SAP PM, and MaintainX adapter patterns |
| Visualization | Add Power BI and Grafana starters |
| Manufacturing | Add production impact scoring and line stoppage risk |

## Safety and maintenance disclaimer

This project is a community reference implementation. It is not a safety standard, diagnostic authority, maintenance manual, OEM approved repair procedure, or regulatory compliance system. Always follow OEM manuals, qualified technician guidance, company policy, and applicable regulations before operating or repairing powered industrial trucks.

## License

MIT License. See `LICENSE`.

## Research backed design

The project design is based on public signals from forklift telematics, powered industrial truck inspection guidance, open predictive maintenance datasets, and current enterprise AI integration patterns.

| Research area | Why it matters to this repo |
| --- | --- |
| Forklift telematics | Public vendor materials show that fleets already capture utilization, location, impacts, diagnostic codes, periodic maintenance, operator behavior, and maintenance needs. The open gap is a reusable prediction and action layer. |
| OSHA and NIOSH inspection guidance | Inspection defects and unsafe operating condition rules must be treated as hard operational constraints, not just model features. |
| Public predictive maintenance datasets | Real industrial failure data is hard to publish, so synthetic starter data and clear validation limitations are important. |
| MCP and A2A | Maintenance intelligence needs to be callable by enterprise agents and shared across specialized agents. |
| Azure AI and OpenAI | Enterprise deployments need governed agents, retrieval, model orchestration, observability, and human approval workflows. |

See `docs/research_bibliography.md` for the source map.
