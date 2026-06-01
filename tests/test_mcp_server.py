from forklift_pm.mcp_server import handle_message


def test_mcp_list_tools():
    response = handle_message({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    assert "result" in response
    assert len(response["result"]["tools"]) >= 3


def test_mcp_score_tool():
    response = handle_message({
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {
            "name": "score_telemetry_row",
            "arguments": {
                "equipment_id": "FLT-001",
                "battery_soh_pct": 62,
                "battery_temp_c": 50,
                "service_overdue_hours": 100
            }
        }
    })
    assert response["result"]["risk_score"] > 0
