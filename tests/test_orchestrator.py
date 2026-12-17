from app.agents.llm import RulesLLM
from app.agents.orchestrator import Orchestrator
from app.tools.executor import execute_tool

orch = Orchestrator(RulesLLM())


def test_device_question_uses_status_and_errors():
    out = orch.handle("Why is DEV-101 failing?", role="viewer", actor="test")
    assert out["route"] == ["operations"]
    tools = [t["tool"] for a in out["agents"] for t in a["tool_trace"]]
    assert "get_device_status" in tools and "get_service_errors" in tools
    assert "Diverter 3 timeout" in out["answer"]


def test_order_question_routes_to_orders_agent():
    out = orch.handle("What is the status of ORD-2001?", role="viewer", actor="test")
    assert out["route"] == ["orders"]
    assert "in_transit" in out["answer"]


def test_unknown_device_is_reported():
    out = orch.handle("status of DEV-999", role="viewer", actor="test")
    assert "not found" in out["answer"]


def test_viewer_cannot_request_restart():
    result = execute_tool("request_device_restart", {"device_id": "DEV-101"}, role="viewer", actor="test")
    assert "error" in result


def test_admin_can_request_restart():
    result = execute_tool("request_device_restart", {"device_id": "DEV-101"}, role="admin", actor="test")
    assert "error" not in result
