# Agency recovery runbook

## Prerequisites

- Approved Agency repository release.
- Required external dependencies.
- Security identity allocation and permission standards.
- Operational Security and Database dependencies.

## Gateway recovery

1. Restore approved source and deployment configuration
   using the deployment manifest.
2. Provision the protected external ENV file.
3. Validate Compose configuration.
4. Identify or build the approved gateway image.
5. Verify image identity and application compatibility.
6. Deploy only after explicit production authorization.
7. Validate local and HTTPS gateway health.
8. Validate OAuth resource discovery.
9. Validate authenticated MCP operations.

A source snapshot alone does not guarantee reconstruction
of the exact historical container image.

## Tunnel recovery

1. Install the approved tunnel client distribution.
2. Verify version and trusted distribution integrity.
3. Validate the allocated service identity.
4. Provision the protected tunnel credential.
5. Restore the systemd unit and storage isolation drop-in.
6. Validate unit configuration and directory permissions.
7. Enable and start the service after authorization.
8. Verify health, readiness and authenticated connectivity.

Do not recursively change ownership of application storage.

## Rollback

Gateway rollback requires a known compatible previous
image and its associated configuration.

Tunnel rollback requires the previous approved service
configuration, binary distribution and credential compatibility.

The tunnel identity migration rollback reference is:

/var/backups/metallurgy/tunnel/20261221T022817Z-identity-migration

Restoring the previous UID would reintroduce the known
identity collision and is not an approved steady state.

Full clean-host recovery and image restoration have not
yet been independently tested.
