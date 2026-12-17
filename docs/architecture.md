# Architecture

```mermaid
flowchart LR
  user[Operator in browser] -->|MSAL sign-in| entra[Microsoft Entra ID]
  user -->|Bearer token| api[FastAPI on Azure Container Apps]
  copilot[Copilot Studio] -->|OpenAPI connector| api
  mcpc[MCP client] -->|read-only tools| mcp[MCP server]
  api --> orch[Orchestrator]
  orch --> ops[Operations agent]
  orch --> ord[Orders agent]
  ops --> tools[Tool registry + role checks]
  ord --> tools
  tools --> db[(PostgreSQL / SQLite)]
  tools --> audit[(Audit events)]
  api --> ai[Application Insights]
  ops -.optional.-> aoai[Azure OpenAI / AI Foundry]
```

## Design decisions (ADRs)

**ADR-1: Several specialist agents instead of one.** Each agent has its own instructions and a restricted tool set, so a mistake in one area cannot call tools that belong to another.

**ADR-2: Authorisation in the tool layer, not in the prompt.** The model may ask for any tool, but the executor checks the caller's role before running it. A prompt cannot grant access.

**ADR-3: Bounded tool loop.** Each agent stops after `MAX_STEPS` tool rounds, which limits cost and prevents loops.

**ADR-4: Restart is a request, not an action.** The platform records the intent and leaves execution to the plant control system with operator confirmation.

**ADR-5: MCP exposes read-only tools.** External clients can read status and logs, but cannot change anything.

**ADR-6: Identity from Entra ID.** Users sign in with their work account, and their App Role (`admin` or `viewer`) decides what they can do.

## Known limitations

- Data is seeded sample data, not a live plant system.
- Restart requests are only recorded.
- The SQLite database in the container is not persistent. Use PostgreSQL for shared environments.
- The Copilot Studio and AI Foundry integrations are documented and use standard endpoints. They are not verified in a live tenant by this repository's tests.
