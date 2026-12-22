# Changelog

## [0.4.0]

### Added

- Initial Agency repository production baseline.
- Existing gateway API v0.4.0 source and MCP implementation.
- Application authentication and authorization implementation.
- Tunnel client installation references.
- Tunnel systemd service and storage isolation drop-in.
- Legacy ingress deployment configuration.
- Deployment manifest and runtime inventory.
- Architecture, dependency, authorization and recovery documentation.

### Fixed

- Removed trailing whitespace from authentication.py.
- Verified unchanged Python syntax tree and runtime behavior at the source level.

### Security

- Preserved dedicated tunnel UID/GID 20001:20001.
- Preserved systemd storage isolation.
- Excluded populated credentials and sensitive runtime data.

### Validation

- Captured production deployment artifacts verified.
- Application Python source compared with running gateway.
- Empty test initializer runtime exception recorded.
- Python syntax and production configuration validated.

### Limitations

- Initial repository capture of an existing production release.
- No application version increment or production rebuild.
- Automated testing and reproducible build work remain outstanding.
