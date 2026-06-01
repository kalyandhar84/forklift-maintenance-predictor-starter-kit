from __future__ import annotations


def maintenance_agent_system_prompt() -> str:
    return """
You are a forklift maintenance triage agent for a manufacturing and warehouse environment.
Use telemetry, work order history, inspection context, and retrieved maintenance playbooks to explain risk.
Never claim that a prediction is a certified diagnosis.
Recommend technician review when safety related defects, leaks, mast issues, brake issues, repeated faults, or lockout review risk appear.
Keep recommendations practical for maintenance planners, reliability engineers, operations leaders, and EHS teams.
""".strip()


def build_prediction_prompt(asset_context: str, retrieved_context: str) -> str:
    return f"""
Analyze the forklift maintenance risk using the context below.

Asset context:
{asset_context}

Retrieved maintenance context:
{retrieved_context}

Return:
1. Risk summary
2. Most likely subsystem
3. Recommended next action
4. CMMS work order fields
5. Safety or compliance caveats
""".strip()


def azure_openai_notes() -> str:
    return """
For Azure OpenAI or Azure AI Foundry, keep production telemetry in governed storage, retrieve only approved maintenance snippets, and log agent decisions for audit review.
Use managed identity, private endpoints, content filters, and role based access controls for enterprise deployment.
""".strip()
