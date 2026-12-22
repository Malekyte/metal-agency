# Gateway authorization model

## Authentication

The gateway uses OAuth bearer-token authentication through
the configured Authentik provider.

The application implementation is maintained in:

- stacks/agent/api/core/authentication.py
- stacks/agent/api/core/security_middleware.py
- stacks/agent/api/routers/oauth_metadata.py

## Authorization

Application-level operation authorization is maintained in:

- stacks/agent/api/core/authorization.py
- stacks/agent/api/core/personas.py
- stacks/agent/api/mcp_gateway/security.py

The authenticated human principal and delegated agent
persona are distinct security identities.

## Existing operation scope

The current gateway exposes database health and document
search and retrieval capabilities.

The gateway does not provide a general-purpose arbitrary
SQL execution tool.

Database and Paperless permissions remain independent
downstream authorization boundaries.

MCP tool annotations describe tool behavior but are not
a substitute for application authorization enforcement.

## Audit

Security audit behavior is maintained in:

- stacks/agent/api/core/audit.py

Audit records must avoid credentials, bearer tokens and
sensitive document content.

## Acceptance requirements

Before expanding agent capabilities, validate:

- Token issuer and audience enforcement.
- Token expiry and revocation behavior.
- Principal-to-persona delegation.
- Operation-level authorization.
- Downstream least privilege.
- Denial of unauthorized operations.
- Audit event completeness.

This document describes the intended security model.
The implementation is authoritative for current behavior.

Full positive and negative authorization testing has not
yet been completed as part of this baseline capture.
