"""Registered Metallurgy execution personas and delegations."""

from models.security import (
    ExecutionPersona,
    PersonaDelegation,
    Operation,
)


KILO = ExecutionPersona(
    persona_id="kilo",
    display_name="Kilo",
    enabled=True,
    allowed_operations=frozenset({
        Operation.HEALTH_READ,
        Operation.HEALTH_DATABASE_READ,
        Operation.DOCUMENTS_SEARCH,
        Operation.DOCUMENTS_READ,
        Operation.DOCUMENTS_DOWNLOAD,
    }),
)


PERSONAS = {
    KILO.persona_id: KILO,
}


DELEGATIONS = (
    PersonaDelegation(
        issuer=(
            "https://auth.metal.sentinull.dev"
            "/application/o/metallurgy-gateway/"
        ),
        subject="545af848-5ac4-46bb-a216-37e8bf99db1e",
        persona_id="kilo",
        enabled=True,
        required_groups=frozenset({
            "agent-delegators",
        }),
    ),
)
