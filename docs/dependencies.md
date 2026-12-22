# Agency external dependencies

External dependencies are required for deployment but are
not necessarily stored in this repository.

## ENV files

| Path | Consumer | Required | Ownership | Mode | Provisioning owner |
|---|---|---|---|---|---|
| /opt/stacks/agent/agent.env | Gateway API | Yes | root:root | 0600 | Agency |

The populated ENV file is sensitive and excluded from Git.
A sanitized ENV template has not yet been established.

## Other sensitive dependencies

| Path | Consumer | Ownership | Mode |
|---|---|---|---|
| /etc/metallurgy/tunnel/openai-api-key | Tunnel service | root:root | 0600 |

The tunnel credential is delivered through systemd
LoadCredential and must not be embedded in source code.

## Host identities and directories

| Path or identity | Required configuration |
|---|---|
| metallurgy-tunnel | UID/GID 20001:20001 |
| /var/lib/metallurgy-tunnel | 20001:20001, 0700 |
| /etc/metallurgy/tunnel | 0:20001, 0750 |

Security maintains the authoritative identity allocation
and sensitive filesystem permission registries.

## Installed binary dependencies

The tunnel client distribution is installed under:

/opt/tunnel-client/v0.0.23/

The current symlink selects the installed version.

The distribution includes the tunnel client, cloudflared
and associated license and manifest files.

Version and observed binary checksums are recorded under
configs/tunnel. These checksums are local integrity references,
not independently authenticated vendor signatures.

## Container build dependencies

The gateway Dockerfile and requirements.txt define its
declared build dependencies.

The observed installed Python packages and production
image identity are recorded under configs/runtime.

The installed package inventory is not a dependency lockfile.

## Cross-domain dependencies

- Infrastructure: Docker, backend network, host networking,
  systemd platform and shared monitoring.
- Security: Authentik OAuth provider, NPM gateway routing,
  DNS resolution, TLS certificates and identity allocation.
- Database: PostgreSQL home_data, agent_kilo access grants
  and restricted Paperless document permissions.
- OpenAI: registered tunnel and authorized MCP connector.

These dependencies must be provisioned before operational
acceptance of a restored gateway.
