"""MCP server exposing read-only operational tools to any MCP client (e.g. Copilot Studio, IDEs, other agents).
Write actions such as restarts are intentionally not exposed over MCP."""
from mcp.server.fastmcp import FastMCP

from app.db.session import init_db
from app.tools import services

mcp = FastMCP("enterprise-ops")


@mcp.tool()
def list_devices(site: str | None = None) -> dict:
    """List devices, optionally filtered by site."""
    return services.list_devices(site)


@mcp.tool()
def get_device_status(device_id: str) -> dict:
    """Get the current status of one device."""
    return services.get_device_status(device_id)


@mcp.tool()
def get_service_errors(device_id: str, limit: int = 10) -> dict:
    """Get recent ERROR and CRITICAL service logs for a device."""
    return services.get_service_errors(device_id, limit)


@mcp.tool()
def get_order_status(order_id: str) -> dict:
    """Get the status of one order."""
    return services.get_order_status(order_id)


if __name__ == "__main__":
    init_db()
    mcp.run()
