"""Metallurgy API and production MCP gateway."""

import logging

from contextlib import asynccontextmanager

from fastapi import FastAPI

from core.config import get_settings
from core.security_middleware import SecurityMiddleware

from routers import health
from routers import documents
from routers import oauth_metadata

from mcp_gateway.server import mcp


settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with mcp.session_manager.run():
        yield


# Initialize the MCP session manager before startup.
mcp_app = mcp.streamable_http_app()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)


app.include_router(health.router)
app.include_router(documents.router)
app.include_router(oauth_metadata.router)


# The MCP application owns the /mcp endpoint.
# Register after the existing REST routes.
app.mount("/", mcp_app)


app.add_middleware(
    SecurityMiddleware,
    settings=settings,
)


logging.getLogger("uvicorn.access").disabled = True
