"""Centralized REST security enforcement."""

import re

from time import monotonic
from uuid import uuid4

from starlette.concurrency import run_in_threadpool
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from core.authentication import AuthenticationService
from core.authorization import AuthorizationService
from core.audit import audit_event
from core.config import Settings

from core.security_errors import (
    AuthenticationError,
    AuthorizationError,
    IdentityProviderUnavailable,
    SecurityErrorCode,
)

from models.security import Operation

from mcp_gateway.security import (
    MCPIdentity,
    mcp_identity,
)


ROUTES = (
    (
        re.compile(r"/health/database"),
        Operation.HEALTH_DATABASE_READ,
    ),
    (
        re.compile(r"/documents/search"),
        Operation.DOCUMENTS_SEARCH,
    ),
    (
        re.compile(r"/documents/[0-9]+"),
        Operation.DOCUMENTS_READ,
    ),
    (
        re.compile(r"/documents/[0-9]+/download"),
        Operation.DOCUMENTS_DOWNLOAD,
    ),
)


def classify_operation(method, path):
    if method != "GET":
        return None

    for pattern, operation in ROUTES:
        if pattern.fullmatch(path):
            return operation

    return None


class SecurityMiddleware(BaseHTTPMiddleware):

    def __init__(self, app, settings: Settings):
        super().__init__(app)

        self.authentication = AuthenticationService(
            settings
        )
        self.authorization = AuthorizationService()
        self.resource_metadata = (
            settings.oauth_resource.rstrip("/")
            .removesuffix("/mcp")
            + "/.well-known/oauth-protected-resource/mcp"
        )

    async def dispatch(self, request, call_next):

        request_id = uuid4()
        started = monotonic()

        path = request.scope["path"]
        method = request.method

        # Public liveness endpoint only.
        if method == "GET" and path == "/health":
            return await call_next(request)

        if method == "GET" and path in {
            "/.well-known/oauth-protected-resource",
            "/.well-known/oauth-protected-resource/mcp",
        }:
            return await call_next(request)

        is_mcp = (
            path == "/mcp"
            and method in {"GET", "POST", "DELETE"}
        )

        operation = (
            Operation.HEALTH_READ
            if is_mcp
            else classify_operation(method, path)
        )

        principal = None
        persona = None
        reason = None

        try:
            if operation is None:
                raise AuthorizationError(
                    SecurityErrorCode.OPERATION_DENIED
                )

            headers = request.headers.getlist(
                "authorization"
            )

            if not headers:
                raise AuthenticationError(
                    SecurityErrorCode.MISSING_TOKEN
                )

            if len(headers) != 1:
                raise AuthenticationError(
                    SecurityErrorCode.INVALID_TOKEN
                )

            parts = headers[0].split()

            if (
                len(parts) != 2
                or parts[0].lower() != "bearer"
            ):
                raise AuthenticationError(
                    SecurityErrorCode.INVALID_TOKEN
                )

            principal = await run_in_threadpool(
                self.authentication.authenticate,
                parts[1],
            )

            context = self.authorization.authorize(
                principal=principal,
                operation=operation,
                request_id=request_id,
            )

            persona = context.persona

            request.state.authorization = context
            request.state.request_id = request_id

            if is_mcp:
                identity_token = mcp_identity.set(
                    MCPIdentity(
                        request_id=request_id,
                        principal=principal,
                    )
                )

                try:
                    response = await call_next(request)
                finally:
                    mcp_identity.reset(identity_token)
            else:
                response = await call_next(request)

            outcome = (
                "allowed"
                if response.status_code < 400
                else "execution_error"
            )

        except AuthenticationError as exc:
            reason = exc.code.value
            outcome = "denied"

            challenge = 'Bearer realm="metallurgy"'

            if is_mcp:
                challenge += (
                    f', resource_metadata="{self.resource_metadata}"'
                    ', scope="openid groups"'
                )

            if exc.code != SecurityErrorCode.MISSING_TOKEN:
                challenge += ', error="invalid_token"'

            response = JSONResponse(
                status_code=401,
                content={"detail": "Authentication required"},
                headers={
                    "WWW-Authenticate": challenge,
                },
            )

        except AuthorizationError as exc:
            reason = exc.code.value
            outcome = "denied"

            headers = {}

            if exc.code == SecurityErrorCode.INSUFFICIENT_SCOPE:
                headers["WWW-Authenticate"] = (
                    'Bearer error="insufficient_scope", '
                    'scope="openid groups"'
                )

            response = JSONResponse(
                status_code=403,
                content={"detail": "Access denied"},
                headers=headers,
            )

        except IdentityProviderUnavailable as exc:
            reason = exc.code.value
            outcome = "unavailable"

            response = JSONResponse(
                status_code=503,
                content={
                    "detail": "Authentication service unavailable"
                },
            )

        except Exception:
            reason = "internal_error"
            outcome = "error"

            response = JSONResponse(
                status_code=500,
                content={"detail": "Internal server error"},
            )

        response.headers["X-Request-ID"] = str(request_id)
        response.headers["Cache-Control"] = "no-store"

        audit_event(
            request_id=request_id,
            operation=operation,
            outcome=outcome,
            principal=principal,
            persona=persona,
            reason=reason,
            status_code=response.status_code,
            duration_ms=round(
                (monotonic() - started) * 1000,
                2,
            ),
        )

        return response
