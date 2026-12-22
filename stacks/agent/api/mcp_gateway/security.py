"""Request-local MCP identity and operation authorization."""

from contextvars import ContextVar
from dataclasses import dataclass
from time import monotonic
from typing import Callable
from uuid import UUID, uuid4

from mcp.server.fastmcp.exceptions import ToolError

from core.authorization import AuthorizationService
from core.audit import audit_event
from core.security_errors import AuthorizationError

from models.security import (
    AuthenticatedPrincipal,
    Operation,
)


@dataclass(frozen=True)
class MCPIdentity:
    request_id: UUID
    principal: AuthenticatedPrincipal


mcp_identity: ContextVar[MCPIdentity | None] = ContextVar(
    "mcp_identity",
    default=None,
)


authorization = AuthorizationService()


def execute_operation(
    operation: Operation,
    function: Callable,
    *args,
    **kwargs,
):
    started = monotonic()
    identity = mcp_identity.get()
    request_id = uuid4()

    principal = None
    persona = None
    outcome = "denied"
    reason = None
    status_code = 403

    try:
        if identity is None:
            reason = "missing_mcp_identity"
            raise ToolError("Authentication required")

        principal = identity.principal

        context = authorization.authorize(
            principal=principal,
            operation=operation,
            request_id=request_id,
        )

        persona = context.persona

        result = function(*args, **kwargs)

        outcome = "allowed"
        status_code = 200

        return result

    except AuthorizationError as exc:
        reason = exc.code.value

        raise ToolError("Access denied") from None

    except ToolError:
        raise

    except Exception:
        outcome = "execution_error"
        reason = "backend_operation_failed"
        status_code = 502

        raise ToolError(
            "Backend operation failed"
        ) from None

    finally:
        audit_event(
            request_id=request_id,
            operation=operation,
            outcome=outcome,
            principal=principal,
            persona=persona,
            reason=reason,
            status_code=status_code,
            duration_ms=round(
                (monotonic() - started) * 1000,
                2,
            ),
        )
