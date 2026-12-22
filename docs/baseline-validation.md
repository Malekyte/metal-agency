# Agency baseline validation

## Capture results

- Managed deployment artifacts: 30.
- Production Python source files: 22.
- Byte-identical runtime Python source files: 20.
- Whitespace-only runtime differences: 1.
- Runtime source differences beyond verified whitespace: 0.
- Unavailable runtime file: tests/__init__.py.
- Installed Python packages recorded: 39.

The unavailable file is an empty test package initializer.
Its absence does not establish a runtime application source
difference.

The original source verification results are preserved in
configs/runtime/source-verification.tsv.

The Dockerfile copies the application build context.
The .dockerignore explicitly excludes tests/, confirming
that the empty initializer is intentionally absent.

## Completed checks

- Captured file comparison against production.
- Production ownership and mode validation.
- Python syntax parsing.
- Production Compose configuration validation.
- Tunnel systemd unit validation.
- Local tunnel binary checksum verification.
- Initial repository secret scan.

## Limitations

The tests directory contains no substantive automated tests.

Python syntax validation is not application functional testing.

Source comparison does not prove image reproducibility,
dependency integrity or absence of additional image content.

The installed package inventory is observational.

No production rebuild, restart or deployment was performed.

## Source formatting correction

Trailing whitespace on line 78 of core/authentication.py
was removed from both production source and repository source.

The corrected source compiles successfully and its Python
abstract syntax tree is identical to the original source
and the running container source.

The existing container image retains the original whitespace.
No functional source differences were identified.

The correction will be incorporated into the next authorized
gateway image build.

No Git whitespace validation exemptions are established.
