import hashlib
import hmac

from fastapi import Header, HTTPException, status

from app.core.settings import settings


def current_tenant(authorization: str = Header(default="")) -> str:
    """Resolve the tenant from its API key. Clients never choose a tenant ID."""
    if not settings.TENANT_API_KEYS:
        return "local"
    digest = hashlib.sha256(authorization.removeprefix("Bearer ").encode()).hexdigest()
    matches = [
        tenant for tenant, expected in settings.TENANT_API_KEYS.items() if hmac.compare_digest(digest, expected)
    ]
    if not matches:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid API key", {"WWW-Authenticate": "Bearer"})
    return matches[0]
