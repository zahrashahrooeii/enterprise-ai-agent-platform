import logging
from dataclasses import dataclass
from functools import lru_cache

from fastapi import Header, HTTPException

from app.config import settings

log = logging.getLogger("auth")

# If a user holds several app roles, the most privileged one wins.
ROLE_PRIORITY = ("admin", "viewer")


@dataclass(frozen=True)
class Principal:
    actor: str
    role: str


def _parse_keys(raw: str) -> dict[str, Principal]:
    keys = {}
    for entry in raw.split(","):
        entry = entry.strip()
        if not entry:
            continue
        actor, key, role = entry.split(":")
        keys[key] = Principal(actor=actor, role=role)
    return keys


API_KEYS = _parse_keys(settings.api_keys)


def role_from_claims(claims: dict) -> str | None:
    """Map the Entra 'roles' claim (App Roles assigned to the user) to an application role."""
    granted = claims.get("roles", [])
    for role in ROLE_PRIORITY:
        if role in granted:
            return role
    return None


def principal_from_claims(claims: dict) -> Principal | None:
    role = role_from_claims(claims)
    if role is None:
        return None
    actor = claims.get("preferred_username") or claims.get("oid") or claims.get("sub") or "unknown"
    return Principal(actor=str(actor), role=role)


@lru_cache(maxsize=1)
def _jwks_client():
    import jwt

    return jwt.PyJWKClient(f"https://login.microsoftonline.com/{settings.entra_tenant_id}/discovery/v2.0/keys")


def verify_entra_token(token: str) -> dict:
    import jwt

    signing_key = _jwks_client().get_signing_key_from_jwt(token).key
    return jwt.decode(
        token,
        signing_key,
        algorithms=["RS256"],
        audience=settings.entra_client_id,
        issuer=f"https://login.microsoftonline.com/{settings.entra_tenant_id}/v2.0",
    )


def get_principal(
    authorization: str = Header(default=""),
    x_api_key: str = Header(default=""),
) -> Principal:
    if settings.auth_mode == "entra":
        if not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="bearer token required")
        try:
            claims = verify_entra_token(authorization.removeprefix("Bearer ").strip())
        except Exception:
            log.warning("rejected token")
            raise HTTPException(status_code=401, detail="invalid token")
        principal = principal_from_claims(claims)
        if principal is None:
            raise HTTPException(status_code=403, detail="no application role assigned")
        return principal

    principal = API_KEYS.get(x_api_key)
    if principal is None:
        raise HTTPException(status_code=401, detail="invalid API key")
    return principal
