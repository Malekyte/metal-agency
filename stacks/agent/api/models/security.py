from datetime import datetime
from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, AwareDatetime


class Operation(StrEnum):

    HEALTH_READ = "health.read"

    HEALTH_DATABASE_READ = "health.database.read"

    DOCUMENTS_SEARCH = "documents.search"
    DOCUMENTS_READ = "documents.read"
    DOCUMENTS_DOWNLOAD = "documents.download"


class SecurityModel(BaseModel):

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
    )


class AuthenticatedPrincipal(SecurityModel):

    issuer: str
    subject: str

    audiences: frozenset[str]

    groups: frozenset[str] = frozenset()
    scopes: frozenset[str] = frozenset()

    issued_at: AwareDatetime
    expires_at: AwareDatetime


class ExecutionPersona(SecurityModel):

    persona_id: str
    display_name: str

    enabled: bool = False

    allowed_operations: frozenset[Operation] = frozenset()


class PersonaDelegation(SecurityModel):

    issuer: str
    subject: str
    persona_id: str

    enabled: bool = False

    required_groups: frozenset[str] = frozenset()


class AuthorizationContext(SecurityModel):

    request_id: UUID

    principal: AuthenticatedPrincipal
    persona: ExecutionPersona

    operation: Operation

    authorized_at: AwareDatetime
