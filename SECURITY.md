# Agency security policy

## Security boundaries

Agency implements application authentication, authorization,
agent delegation and operation-level access controls.

Security and Database provide independent upstream and
downstream security boundaries.

## Sensitive information

Never commit populated ENV files, API keys, OAuth secrets,
bearer tokens, document contents, database exports or
unredacted operational logs.

## Verified baseline controls

- Gateway runs as non-root UID/GID 10001:10001.
- Gateway is not a privileged container.
- Gateway host port is restricted to loopback.
- Tunnel uses dedicated UID/GID 20001:20001.
- Tunnel effective capabilities are empty.
- Tunnel uses NoNewPrivileges and filesystem protections.
- Tunnel application, backup and Docker storage isolation
  was operationally validated during Security remediation.

## Outstanding security work

- Comprehensive positive and negative authorization tests.
- Token refresh and revocation acceptance.
- Dependency vulnerability assessment.
- Automated application security testing.
- Image digest pinning and reproducible builds.
- Gateway read-only root filesystem assessment.
- Legacy ingress retirement.
- Audit event correlation and monitoring.
- Clean-host recovery and rollback testing.

Secret scanning and operational health validation do not
constitute complete security accreditation.
