# Versioning

The spec and its fixtures are released together and tagged `vMAJOR.MINOR.PATCH`, for example `v2.1.0`.

- **MAJOR**: a change that makes a valid document invalid, or reads it as a different value.
- **MINOR**: new syntax or new rules that old documents still satisfy (2.1 added the typed marker and standalone values; every 2.0 document is a valid 2.1 document).
- **PATCH**: clarifications, new fixtures for rules that already exist, and fixes to fixtures that were wrong.

Each implementation pins the spec version it passes (a git submodule at `spec/`) and says so in its README. An implementation release may not claim a spec version whose fixtures it does not pass.
