import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    # SQLite for local development; use PostgreSQL in Docker/production.
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./platform.db")
    # "rules" = deterministic offline agent, "azure_openai" = real LLM via Azure AI Foundry / Azure OpenAI.
    llm_provider: str = os.getenv("LLM_PROVIDER", "rules")
    azure_openai_endpoint: str = os.getenv("AZURE_OPENAI_ENDPOINT", "")
    azure_openai_api_key: str = os.getenv("AZURE_OPENAI_API_KEY", "")
    azure_openai_deployment: str = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o")
    # "apikey" for local development, "entra" for Microsoft Entra ID bearer tokens in production.
    auth_mode: str = os.getenv("AUTH_MODE", "apikey")
    # Format: name:key:role,name:key:role (apikey mode only)
    api_keys: str = os.getenv("API_KEYS", "admin:dev-admin-key:admin,viewer:dev-viewer-key:viewer")
    entra_tenant_id: str = os.getenv("ENTRA_TENANT_ID", "")
    entra_client_id: str = os.getenv("ENTRA_CLIENT_ID", "")
    appinsights_connection_string: str = os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING", "")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()
