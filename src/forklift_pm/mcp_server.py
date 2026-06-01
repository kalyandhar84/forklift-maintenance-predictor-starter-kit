from __future__ import annotations

import json
import sys
from pathlib import Path
import pandas as pd
from .prediction import heuristic_prediction
from .rag import search_kb
from .agent_brief import build_brief

TOOLS = [
    {
        "name": "score_telemetry_row",
        "description": "Score one forklift telemetry row and return explainable maintenance risk",
        "input_schema": {"type": "object", "additionalProperties": True}
    },
    {
        "name": "query_maintenance_kb",
        "description": "Search the local forklift maintenance knowledge base",
        "input_schema": {"type": "object", "properties": {"query": {"type": "string"}, "limit": {"type": "integer"}}}
    },
    {
        "name": "generate_work_order_brief",
        "description": "Generate a markdown maintenance brief from a predictions CSV and equipment id",
        "input_schema": {"type": "object", "properties": {"predictions_csv": {"type": "string"}, "equipment_id": {"type": "string"}}}
    }
]


def list_tools() -> list[dict]:
    return TOOLS


def call_tool(name: str, arguments: dict) -> dict:
    if name == "score_telemetry_row":
        return heuristic_prediction(arguments)
    if name == "query_maintenance_kb":
        query = arguments.get("query", "")
        limit = int(arguments.get("limit", 3))
        results = search_kb(query, kb_dir=arguments.get("kb_dir", "knowledge_base"), limit=limit)
        return {"results": [result.__dict__ for result in results]}
    if name == "generate_work_order_brief":
        brief = build_brief(arguments["predictions_csv"], arguments["equipment_id"], kb_dir=arguments.get("kb_dir", "knowledge_base"))
        return {"brief": brief}
    raise ValueError(f"Unknown tool: {name}")


def handle_message(message: dict) -> dict:
    method = message.get("method")
    request_id = message.get("id")
    try:
        if method == "tools/list":
            result = {"tools": list_tools()}
        elif method == "tools/call":
            params = message.get("params", {})
            result = call_tool(params.get("name", ""), params.get("arguments", {}))
        else:
            raise ValueError(f"Unsupported method: {method}")
        return {"jsonrpc": "2.0", "id": request_id, "result": result}
    except Exception as exc:
        return {"jsonrpc": "2.0", "id": request_id, "error": {"message": str(exc)}}


def main() -> None:
    for line in sys.stdin:
        if not line.strip():
            continue
        response = handle_message(json.loads(line))
        sys.stdout.write(json.dumps(response) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
