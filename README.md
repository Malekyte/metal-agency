# Metallurgy Agency

Agency is the Metallurgy functional domain responsible for
agent connectivity, gateway APIs, MCP tools, application-level
authorization and agent operation execution.

## Production baseline

- Gateway API: v0.4.0
- Tunnel client: v0.0.23
- Host: metallurgy
- Gateway runtime identity: 10001:10001
- Tunnel host identity: 20001:20001

## Repository structure

| Path | Purpose |
|---|---|
| stacks/agent | Gateway API source and build configuration |
| stacks/ingress | Existing legacy ingress configuration |
| hosts/metallurgy | Host deployment artifacts and manifest |
| configs/runtime | Observed gateway runtime references |
| configs/tunnel | Tunnel installation and security references |
| docs | Dependencies, architecture and operational governance |

## Documentation

- [Architecture](docs/architecture.md)
- [External dependencies](docs/dependencies.md)
- [Authorization model](docs/authorization.md)
- [Recovery runbook](docs/runbooks/recovery.md)
- [Repository governance](docs/governance/repository-standard.md)
- [Security policy](SECURITY.md)
- [Release history](CHANGELOG.md)

## Deployment

The deployment manifest records managed file destinations,
ownership and permissions.

Runtime reference files are descriptive evidence and must
not be deployed as configuration.

Production deployment requires explicit authorization.
Repository publication does not initiate deployment.

Populated credentials, application data, container images
and tunnel binaries are excluded from version control.
