# Integrations

## Copilot Studio (custom connector)

The API publishes an OpenAPI description at `/openapi.json`.

1. In Copilot Studio, add an action or a custom connector and import `/openapi.json` from the deployed API URL.
2. For authentication, choose OAuth 2.0 with Microsoft Entra ID, using the same app registration and the scope `api://<client-id>/access_as_user`.
3. Call `POST /v1/agent/query` with a body of `{"question": "..."}`.
4. Test with a viewer user first. Admin-only tools must not be available to them.

## Azure AI Foundry / Azure OpenAI

Set these environment variables to let the agents use a deployed model instead of the offline rule engine:

- `LLM_PROVIDER=azure_openai`
- `AZURE_OPENAI_ENDPOINT`
- `AZURE_OPENAI_API_KEY`
- `AZURE_OPENAI_DEPLOYMENT`

This uses the chat completions tool-calling interface. Foundry Agent Service (hosted agents and threads) is not implemented in this repository.

## MCP

Run `python -m app.mcp_server` to expose read-only tools to MCP clients. Restart requests are not available over MCP.
