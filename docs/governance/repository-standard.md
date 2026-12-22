# Metallurgy Repository Governance Standard

Status: Active
Established: 2026-12-20
Standard version: 1.0

## 1. Purpose

Establish consistent repository management, security,
versioning, and release practices across Metallurgy's
independent functional domains.

## 2. Platform Constraints

Metallurgy uses GitHub Free with personally owned private
repositories.

Paid GitHub capabilities are optional enhancements and
are not prerequisites for production operation.

## 3. Functional Domains

The following domains operate as independent peers:

- Infrastructure: metal-infrastructure
- Database: metal-database
- Reporting: metal-reporting
- Security: metal-security
- Agency: metal-agency
- Development: gallium

The Metallurgy GitHub Project provides centralized
planning and coordination.

Repository ownership does not establish operational
authority over another functional domain.

## 4. Repository Configuration

- Private repository visibility.
- Main default branch.
- Squash-only pull request merging.
- Pull request title and description as commit message.
- Automatic deletion of merged feature branches.
- Manual merge authorization.
- Release immutability enabled where available.
- Optional repository features disabled unless required.
- Projects integration retained.

## 5. Development Lifecycle

1. Synchronize the local main branch.
2. Create a short-lived feature branch.
3. Implement and validate the proposed changes.
4. Commit changes using descriptive commit messages.
5. Publish the feature branch.
6. Create and review a pull request.
7. Squash merge the approved pull request.
8. Synchronize the local main branch.
9. Create a release tag when appropriate.
10. Publish release documentation.

Direct changes to main are prohibited by procedure
except for documented emergency recovery operations.

## 6. Version and Release Management

Each functional domain maintains independent semantic
versioning.

- MAJOR: incompatible changes.
- MINOR: backward-compatible functional additions.
- PATCH: backward-compatible corrections and maintenance.

Release tags use the format vMAJOR.MINOR.PATCH.

Published release tags must not be moved or reused.

Cross-domain production releases will identify exact
approved component versions and artifact digests.

Architecture checkpoints are separate from component
release versions.

## 7. GitHub Actions Security

- Permit GitHub-authored actions.
- Require explicit authorization for external actions.
- Require full-length commit SHA pinning for actions.
- Pin reusable workflow references by procedure.
- Retain workflow records and artifacts for 30 days.
- Disable fork pull request workflows.
- Default workflow token permissions to read-only.
- Grant additional permissions only when required.
- Disable automated pull request creation and approval
  through the repository Actions setting.
- Disable cross-repository workflow access by default.
- Do not authorize general-purpose production runners.
- Do not store production credentials in workflows
  without an approved security design.

## 8. Dependency Security

- Enable the dependency graph.
- Enable Dependabot alerts.
- Enable Dependabot security updates.
- Enable grouped security updates.
- Use standard GitHub-hosted Dependabot runners.
- Introduce scheduled version updates after dependency
  and container version management is established.

Automated dependency proposals require review before
merging and production deployment.

## 9. Credential Management

- Never commit production credentials.
- Maintain sanitized environment templates.
- Use dedicated repository SSH identities.
- Restrict private key access and protect keys with
  passphrases where operationally appropriate.
- Scan proposed release contents for secrets.
- Rotate credentials when exposure is suspected.
- Maintain production credentials outside Git.

## 10. Production Authorization

Repository write access must not automatically grant
production deployment authority.

Production deployment will require independently
authorized releases, artifact integrity verification,
and controlled server-side execution.

Repository changes do not automatically modify
installed production configurations.

## 11. Platform Limitations

The current GitHub account configuration does not
enforce branch and tag rulesets on private repositories.

Consequently, mandatory pull requests, force push
restrictions, branch deletion protection, and general
tag protection remain procedural controls.

These limitations introduce residual risk.

Compensating controls include:

- Restricted repository access.
- Dedicated repository identities.
- Immutable published releases.
- Release commit and artifact verification.
- Automated validation and secret scanning.
- Independent production authorization.
- Server-side deployment and security audit records.

Planned compensating controls must not be represented
as implemented until operationally validated.

## 12. Governance Maintenance

Repository configuration changes must be documented.

Exceptions require an explicit operational justification.

This standard may be adopted by each functional domain
without introducing hierarchical dependencies.
