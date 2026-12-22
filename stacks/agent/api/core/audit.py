"""Structured Metallurgy security audit events."""

import json
import logging

from datetime import UTC, datetime


logger = logging.getLogger("metallurgy.audit")
logger.setLevel(logging.INFO)

if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)

logger.propagate = False


def audit_event(
    *,
    request_id,
    operation,
    outcome,
    principal=None,
    persona=None,
    reason=None,
    status_code=None,
    duration_ms=None,
):
    event = {
        "timestamp": datetime.now(UTC).isoformat(),
        "event": "metallurgy.security",
        "request_id": str(request_id),
        "operation": (
            operation.value if operation else None
        ),
        "outcome": outcome,
        "principal_issuer": (
            principal.issuer if principal else None
        ),
        "principal_subject": (
            principal.subject if principal else None
        ),
        "persona_id": (
            persona.persona_id if persona else None
        ),
        "reason": reason,
        "status_code": status_code,
        "duration_ms": duration_ms,
    }

    logger.info(
        json.dumps(event, separators=(",", ":"))
    )
