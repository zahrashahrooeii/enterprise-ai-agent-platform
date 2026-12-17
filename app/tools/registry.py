from dataclasses import dataclass
from typing import Any, Callable

from app.tools import services


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    parameters: dict
    handler: Callable[..., Any]
    allowed_roles: tuple[str, ...] = ("admin", "viewer")

    def schema(self) -> dict:
        return {
            "type": "function",
            "function": {"name": self.name, "description": self.description, "parameters": self.parameters},
        }


def _obj(properties: dict, required: list[str]) -> dict:
    return {"type": "object", "properties": properties, "required": required}


TOOLS: dict[str, Tool] = {t.name: t for t in [
    Tool(
        "list_devices",
        "List devices, optionally filtered by site.",
        _obj({"site": {"type": "string"}}, []),
        services.list_devices,
    ),
    Tool(
        "get_device_status",
        "Get the current status of one device.",
        _obj({"device_id": {"type": "string"}}, ["device_id"]),
        services.get_device_status,
    ),
    Tool(
        "get_service_errors",
        "Get recent ERROR and CRITICAL service logs for a device.",
        _obj({"device_id": {"type": "string"}, "limit": {"type": "integer", "minimum": 1, "maximum": 50}}, ["device_id"]),
        services.get_service_errors,
    ),
    Tool(
        "get_order_status",
        "Get the status of one order.",
        _obj({"order_id": {"type": "string"}}, ["order_id"]),
        services.get_order_status,
    ),
    Tool(
        "request_device_restart",
        "Record a restart request for a device. Admin only; operator confirmation is still required.",
        _obj({"device_id": {"type": "string"}}, ["device_id"]),
        services.request_device_restart,
        allowed_roles=("admin",),
    ),
]}
