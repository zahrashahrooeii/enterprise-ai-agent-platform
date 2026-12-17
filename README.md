# Enterprise AI Agent Platform

Multiple AI agents that answer operational questions by calling internal tools and services.

Example question: "Why is DEV-101 failing, and what is the status of ORD-2001?"

## Architecture

```
Client (dashboard / Copilot / MCP client)
   -> FastAPI  /v1/agent/query   (API key auth, role from key)
   -> Orchestrator               (routes question to specialist agents)
        -> Operations agent      (devices, service logs, restart requests)
        -> Orders agent          (order status)
   -> Tool registry + executor   (role checks, audit log)
   -> Services / PostgreSQL      (devices, orders, service logs, audit events)

MCP server (app/mcp_server.py)   read-only tools for external MCP clients
```

Key design points:
- Agents have restricted tool sets; each tool declares which roles may use it.
- Every tool call and denied call is written to `audit_events`.
- The tool loop is bounded (`MAX_STEPS`) so an agent cannot run forever.
- The LLM sits behind one interface: `rules` (offline, deterministic) or `azure_openai` (Azure AI Foundry deployment).

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m app.seed
uvicorn app.main:app --reload
```

Query:

```bash
curl -X POST localhost:8000/v1/agent/query \
  -H "X-API-Key: dev-viewer-key" -H "Content-Type: application/json" \
  -d '{"question": "Why is DEV-101 failing?"}'
```

## Run with Docker

```bash
docker compose up --build
```

## Use a real LLM

Set `LLM_PROVIDER=azure_openai`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY` and `AZURE_OPENAI_DEPLOYMENT`.

## MCP server

```bash
python -m app.mcp_server
```

## Tests

```bash
pytest -q
```

## Roadmap

- Replace `services.py` with real connectors (Azure AI Foundry agent tools, plant control APIs, ERP).
- Add authentication via Entra ID instead of static API keys.
- Add a web dashboard and Microsoft Copilot integration.
- Add OpenTelemetry tracing and CI/CD (GitHub Actions) with deployment to Azure Container Apps.
