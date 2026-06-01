from __future__ import annotations

from .prompts import maintenance_agent_system_prompt, build_prediction_prompt


def build_azure_openai_request(asset_context: str, retrieved_context: str, deployment_name: str = "gpt-4.1") -> dict:
    return {
        "deployment_name": deployment_name,
        "messages": [
            {"role": "system", "content": maintenance_agent_system_prompt()},
            {"role": "user", "content": build_prediction_prompt(asset_context, retrieved_context)}
        ],
        "temperature": 0.2,
        "response_format": {"type": "json_object"}
    }


def build_openai_agents_handoff_plan() -> dict:
    return {
        "agents": [
            "maintenance_triage_agent",
            "parts_planning_agent",
            "safety_review_agent",
            "production_scheduling_agent"
        ],
        "handoffs": [
            {"from": "maintenance_triage_agent", "to": "parts_planning_agent", "when": "part replacement is likely"},
            {"from": "maintenance_triage_agent", "to": "safety_review_agent", "when": "lockout review or safety related defect appears"},
            {"from": "maintenance_triage_agent", "to": "production_scheduling_agent", "when": "downtime affects planned shifts"}
        ]
    }
