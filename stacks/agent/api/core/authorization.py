"""Deny-by-default Metallurgy operation authorization."""

from datetime import UTC, datetime
from uuid import UUID

from core.personas import PERSONAS, DELEGATIONS

from core.security_errors import (
    AuthorizationError,
    SecurityErrorCode,
)

from models.security import (
    AuthenticatedPrincipal,
    AuthorizationContext,
    Operation,
)


class AuthorizationService:

    def authorize(
        self,
        principal: AuthenticatedPrincipal,
        operation: Operation,
        request_id: UUID,
    ) -> AuthorizationContext:

        matches = [
            delegation
            for delegation in DELEGATIONS
            if delegation.enabled
            and delegation.issuer == principal.issuer
            and delegation.subject == principal.subject
            and delegation.required_groups.issubset(
                principal.groups
            )
        ]

        if len(matches) != 1:
            raise AuthorizationError(
                SecurityErrorCode.DELEGATION_DENIED
            )

        persona = PERSONAS.get(matches[0].persona_id)

        if persona is None or not persona.enabled:
            raise AuthorizationError(
                SecurityErrorCode.PERSONA_DISABLED
            )

        if operation not in persona.allowed_operations:
            raise AuthorizationError(
                SecurityErrorCode.OPERATION_DENIED
            )

        return AuthorizationContext(
            request_id=request_id,
            principal=principal,
            persona=persona,
            operation=operation,
            authorized_at=datetime.now(UTC),
        )
