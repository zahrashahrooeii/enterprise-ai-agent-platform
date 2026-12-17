import json
import re
from typing import Protocol

from app.config import settings


class LLM(Protocol):
    def complete(self, system: str, messages: list[dict], tools: list[dict]) -> dict:
        """Return {"content": str, "tool_calls": [{"id", "name", "arguments"}]}."""


class RulesLLM:
    """Deterministic offline agent. Used for local runs, demos and tests."""

    def complete(self, system: str, messages: list[dict], tools: list[dict]) -> dict:
        names = {t["function"]["name"] for t in tools}
        last = messages[-1]
        if last["role"] == "tool":
            return {"content": self._summarize(messages), "tool_calls": []}

        question = last["content"]
        lowered = question.lower()
        calls: list[dict] = []

        def add(name: str, **arguments) -> None:
            if name in names:
                calls.append({"id": f"call_{len(calls)}", "name": name, "arguments": arguments})

        for order_id in dict.fromkeys(m.upper() for m in re.findall(r"ORD-\d+", question, re.I)):
            add("get_order_status", order_id=order_id)
        for device_id in dict.fromkeys(m.upper() for m in re.findall(r"DEV-\d+", question, re.I)):
            add("get_device_status", device_id=device_id)
            add("get_service_errors", device_id=device_id, limit=10)
        if not re.search(r"DEV-\d+", question, re.I) and "devices" in lowered:
            add("list_devices")

        if not calls:
            return {
                "content": "Please include a device ID (e.g. DEV-101) or an order ID (e.g. ORD-2001).",
                "tool_calls": [],
            }
        return {"content": "", "tool_calls": calls}

    @staticmethod
    def _summarize(messages: list[dict]) -> str:
        lines = []
        for m in messages:
            if m["role"] != "tool":
                continue
            data = json.loads(m["content"])
            if "error" in data:
                lines.append(f"- Error: {data['error']}")
            elif "errors" in data:
                if not data["errors"]:
                    lines.append(f"- {data['device_id']}: no ERROR or CRITICAL logs recorded.")
                for e in data["errors"]:
                    lines.append(f"- {data['device_id']} [{e['level']}] {e['message']} ({e['at']})")
            elif "devices" in data:
                for d in data["devices"]:
                    lines.append(f"- {d['id']} {d['name']} ({d['site']}): {d['status']}")
            else:
                lines.append("- " + ", ".join(f"{k}: {v}" for k, v in data.items()))
        return "Here is what I found:\n" + "\n".join(lines)


class AzureOpenAILLM:
    """Real LLM via Azure OpenAI / Azure AI Foundry deployment."""

    def __init__(self) -> None:
        from openai import AzureOpenAI

        self.client = AzureOpenAI(
            api_key=settings.azure_openai_api_key,
            azure_endpoint=settings.azure_openai_endpoint,
            api_version="2024-10-21",
        )

    def complete(self, system: str, messages: list[dict], tools: list[dict]) -> dict:
        kwargs = {"tools": tools} if tools else {}
        resp = self.client.chat.completions.create(
            model=settings.azure_openai_deployment,
            messages=[{"role": "system", "content": system}] + messages,
            temperature=0,
            **kwargs,
        )
        msg = resp.choices[0].message
        calls = [
            {"id": c.id, "name": c.function.name, "arguments": json.loads(c.function.arguments or "{}")}
            for c in (msg.tool_calls or [])
        ]
        return {"content": msg.content or "", "tool_calls": calls}


def build_llm() -> LLM:
    if settings.llm_provider == "azure_openai":
        return AzureOpenAILLM()
    return RulesLLM()
