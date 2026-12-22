"""OAuth protected resource discovery."""

from fastapi import APIRouter

from core.config import Settings


router = APIRouter(
    tags=["OAuth metadata"],
)

settings = Settings()


@router.get("/.well-known/oauth-protected-resource/mcp")
@router.get("/.well-known/oauth-protected-resource")
def protected_resource_metadata():
    return {
        "resource": settings.oauth_resource,
        "authorization_servers": [
            settings.oauth_issuer,
        ],
        "scopes_supported": [
            "openid",
            "groups",
            "offline_access",
        ],
        "bearer_methods_supported": [
            "header",
        ],
        "resource_name": "Metallurgy Gateway",
    }
