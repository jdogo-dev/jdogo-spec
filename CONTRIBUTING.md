# Contributing to the JDogo specification

Thank you for helping. The spec is small on purpose, and every rule has to be testable.

**To propose a change**, open an issue first (use the "Spec change" form) describing the problem, the proposed rule, and documents that would read differently. Then open a pull request that:

1. Changes the rule in `SPEC_2.1.md` (or adds a numbered rule), written so it can be tested.
2. Adds or updates fixtures in `fixtures/` that test it, with a `"spec"` field naming the rule.
3. Updates `CHANGELOG.md` and, if needed, the grammar in `grammar/`.
4. Passes `python3 scripts/check_spec_refs.py`.

Implementations follow in their own repositories after the change is merged, each pinning the new spec version. Clarifications and new fixtures for existing rules are welcome at any time.

By contributing you agree that your contribution is licensed under the Apache License 2.0.
