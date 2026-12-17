import json
import logging

from app.tools import services
from app.tools.registry import TOOLS

log = logging.getLogger("tools")


def execute_tool(name: str, arguments: dict, role: str, actor: str) -> dict:
    tool = TOOLS.get(name)
    if tool is None:
        return {"error": f"unknown tool: {name}"}
    if role not in tool.allowed_roles:
        services.write_audit(actor, "tool_denied", name)
        return {"error": f"role '{role}' may not use {name}"}
    try:
        result = tool.handler(**arguments)
    except TypeError as exc:
        return {"error": f"invalid arguments for {name}: {exc}"}
    except Exception:
        log.exception("tool %s failed", name)
        return {"error": f"{name} failed; see service logs"}
    services.write_audit(actor, "tool_called", f"{name} {json.dumps(arguments)}")
    return result
