import json
import logging
import re
import time
from dataclasses import dataclass, field

from app.agents.llm import LLM
from app.tools.executor import execute_tool
from app.tools.registry import TOOLS

log = logging.getLogger("orchestrator")
MAX_STEPS = 5

OPERATIONS_PROMPT = (
    "You are the Operations agent for a logistics site. Diagnose devices and services with the tools. "
    "Report current status, recent errors and one concrete next step. Never invent data; "
    "if a tool returns an error, say so."
)
ORDERS_PROMPT = (
    "You are the Orders agent. Answer order status questions using the tools only. "
    "Never invent order data."
)


@dataclass
class AgentAnswer:
    agent: str
    text: str
    trace: list = field(default_factory=list)


class Specialist:
    """One agent with its own instructions and a restricted tool set, running a bounded tool loop."""

    def __init__(self, name: str, system_prompt: str, tool_names: list[str], llm: LLM) -> None:
        self.name = name
        self.system_prompt = system_prompt
        self.tool_names = tool_names
        self.llm = llm

    def run(self, question: str, role: str, actor: str) -> AgentAnswer:
        schemas = [
            TOOLS[n].schema()
            for n in self.tool_names
            if n in TOOLS and role in TOOLS[n].allowed_roles
        ]
        messages: list[dict] = [{"role": "user", "content": question}]
        trace: list[dict] = []

        for _ in range(MAX_STEPS):
            resp = self.llm.complete(self.system_prompt, messages, schemas)
            if not resp["tool_calls"]:
                return AgentAnswer(self.name, resp["content"], trace)

            messages.append({
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {"id": c["id"], "type": "function",
                     "function": {"name": c["name"], "arguments": json.dumps(c["arguments"])}}
                    for c in resp["tool_calls"]
                ],
            })
            for c in resp["tool_calls"]:
                result = execute_tool(c["name"], c["arguments"], role, actor)
                trace.append({"tool": c["name"], "arguments": c["arguments"], "result": result})
                messages.append({"role": "tool", "tool_call_id": c["id"], "content": json.dumps(result, default=str)})

        return AgentAnswer(self.name, "Stopped: step limit reached without a final answer.", trace)


class Orchestrator:
    """Routes a question to the right specialist agents and merges their answers."""

    def __init__(self, llm: LLM) -> None:
        self.specialists = {
            "operations": Specialist(
                "operations", OPERATIONS_PROMPT,
                ["list_devices", "get_device_status", "get_service_errors", "request_device_restart"], llm,
            ),
            "orders": Specialist("orders", ORDERS_PROMPT, ["get_order_status"], llm),
        }

    @staticmethod
    def route(question: str) -> list[str]:
        chosen = []
        if re.search(r"\bORD-\d+\b", question, re.I) or re.search(r"\border", question, re.I):
            chosen.append("orders")
        if re.search(r"\bDEV-\d+\b", question, re.I) or re.search(
            r"device|system|service|error|log|restart|fail|line|conveyor|sorter|palletizer", question, re.I
        ):
            chosen.append("operations")
        return chosen or ["operations"]

    def handle(self, question: str, role: str, actor: str) -> dict:
        started = time.perf_counter()
        names = self.route(question)
        answers = [self.specialists[n].run(question, role, actor) for n in names]
        latency_ms = int((time.perf_counter() - started) * 1000)
        log.info("query actor=%s role=%s route=%s latency_ms=%d", actor, role, names, latency_ms)
        return {
            "route": names,
            "answer": "\n\n".join(f"[{a.agent}] {a.text}" for a in answers),
            "agents": [{"agent": a.agent, "answer": a.text, "tool_trace": a.trace} for a in answers],
        }
