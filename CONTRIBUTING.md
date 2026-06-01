# Contributing

Thank you for improving this project.

## Contribution areas

1. Add new telemetry fields that are vendor neutral.
2. Add failure modes and maintenance playbooks.
3. Improve model evaluation and explainability.
4. Add adapters for CMMS, EAM, WMS, and IoT platforms.
5. Add MCP, A2A, Azure AI, and OpenAI agent examples.
6. Improve dashboard and reporting experiences.

## Development flow

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,dashboard,api]"
pytest
```

## Safety note

Do not contribute content that looks like certified repair guidance unless it references approved company or OEM processes. This repository should remain a starter kit and not a maintenance authority.
