"""Framework-independent security exceptions."""

from enum import StrEnum


class SecurityErrorCode(StrEnum):
    MISSING_TOKEN = "missing_token"
    INVALID_TOKEN = "invalid_token"
    INVALID_SIGNATURE = "invalid_signature"
    INVALID_ISSUER = "invalid_issuer"
    INVALID_AUDIENCE = "invalid_audience"
    INVALID_TOKEN_PURPOSE = "invalid_token_purpose"
    INVALID_TOKEN_LIFETIME = "invalid_token_lifetime"
    INVALID_PRINCIPAL = "invalid_principal"
    INACTIVE_TOKEN = "inactive_token"
    INSUFFICIENT_SCOPE = "insufficient_scope"
    IDENTITY_PROVIDER_UNAVAILABLE = "identity_provider_unavailable"
    DELEGATION_DENIED = "delegation_denied"
    PERSONA_DISABLED = "persona_disabled"
    OPERATION_DENIED = "operation_denied"


class SecurityError(Exception):
    """Base exception for security enforcement failures."""

    def __init__(self, code: SecurityErrorCode):
        self.code = code
        super().__init__(code.value)


class AuthenticationError(SecurityError):
    """The supplied identity could not be authenticated."""


class AuthorizationError(SecurityError):
    """The authenticated identity lacks required permissions."""


class IdentityProviderUnavailable(SecurityError):
    """The trusted identity provider could not be consulted."""
