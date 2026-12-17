from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.agents.llm import build_llm
from app.agents.orchestrator import Orchestrator
from app.auth import Principal, get_principal
from app.config import settings
from app.db.session import init_db
from app.monitoring import setup_logging
from app.telemetry import add_access_log, setup_telemetry
from app.tools.registry import TOOLS

setup_logging()
setup_telemetry()
STATIC_DIR = Path(__file__).parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    app.state.orchestrator = Orchestrator(build_llm())
    yield


app = FastAPI(
    title="Enterprise AI Agent Platform",
    version="0.4.0",
    description="Multi-agent operations API with role-based tool access and audit logging.",
    lifespan=lifespan,
)
add_access_log(app)


class QueryIn(BaseModel):
    question: str = Field(min_length=3, max_length=2000)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/config.json", include_in_schema=False)
def client_config() -> dict:
    """Public settings the dashboard needs to start sign-in. Contains no secrets."""
    if settings.auth_mode == "entra":
        return {
            "authMode": "entra",
            "tenantId": settings.entra_tenant_id,
            "clientId": settings.entra_client_id,
            "scope": f"api://{settings.entra_client_id}/access_as_user",
        }
    return {"authMode": "apikey"}


@app.get("/", include_in_schema=False)
def dashboard() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/v1/tools")
def list_tools(principal: Principal = Depends(get_principal)) -> dict:
    return {
        "tools": [
            {"name": t.name, "description": t.description}
            for t in TOOLS.values()
            if principal.role in t.allowed_roles
        ]
    }


@app.post("/v1/agent/query")
def query(body: QueryIn, request: Request, principal: Principal = Depends(get_principal)) -> dict:
    return request.app.state.orchestrator.handle(body.question, role=principal.role, actor=principal.actor)
