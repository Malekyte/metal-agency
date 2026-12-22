# Agency architecture

Agency is a peer functional domain within Metallurgy.

## Runtime communication

The primary external agent communication path is:

1. ChatGPT MCP client.
2. OpenAI tunnel infrastructure.
3. Metallurgy tunnel host service.
4. Private HTTPS gateway through Nginx Proxy Manager.
5. Metallurgy Gateway API.
6. Authorized PostgreSQL and Paperless operations.

Authentik provides OAuth authentication and token issuance.
The gateway performs application-level token validation,
authorization and agent delegation.

## Gateway runtime

- Container: metallurgy-api
- Compose project directory: /opt/stacks/agent
- Container working directory: /app
- Host binding: 127.0.0.1:8080
- Docker network: backend
- Runtime UID/GID: 10001:10001
- Restart policy: unless-stopped

The observed container has no persistent mounts.

## Tunnel runtime

The tunnel is a dedicated systemd host service using the
metallurgy-tunnel account with UID/GID 20001:20001.

Systemd provides credential delivery, capability restrictions,
filesystem protection and application storage isolation.

## Legacy ingress

The existing ingress stack is retained as a managed deployment
artifact pending an authorized retirement procedure.

It is not the intended primary MCP communication path.

## Domain ownership

Agency owns gateway source, application authorization,
agent operation definitions and tunnel implementation.

Security owns identity providers, reverse proxy configuration
and security allocation standards.

Database owns database grants and Paperless access grants.

Infrastructure owns shared networks, platform services and
shared monitoring collection.

Reporting owns presentation of operational monitoring data.
