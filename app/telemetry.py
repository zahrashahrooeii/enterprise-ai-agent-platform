import logging
import time

from fastapi import FastAPI, Request

from app.config import settings

log = logging.getLogger("http")


def setup_telemetry() -> None:
    """Send traces and logs to Application Insights when a connection string is configured."""
    conn = settings.appinsights_connection_string
    if not conn:
        log.info("telemetry disabled: APPLICATIONINSIGHTS_CONNECTION_STRING is not set")
        return
    try:
        from azure.monitor.opentelemetry import configure_azure_monitor

        configure_azure_monitor(connection_string=conn)
        log.info("azure monitor telemetry enabled")
    except Exception:
        log.exception("telemetry setup failed; continuing without it")


def add_access_log(app: FastAPI) -> None:
    @app.middleware("http")
    async def access_log(request: Request, call_next):
        started = time.perf_counter()
        response = await call_next(request)
        latency_ms = int((time.perf_counter() - started) * 1000)
        log.info(
            "request method=%s path=%s status=%d latency_ms=%d",
            request.method, request.url.path, response.status_code, latency_ms,
        )
        return response
