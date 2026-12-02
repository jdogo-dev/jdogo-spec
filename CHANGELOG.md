# Changelog

## [Unreleased]

## [2.2.0] - 2026-12-03
New syntax; every 2.1 document is a valid 2.2 document and reads as the same value. JDogo 2.3.0 (Python, TypeScript, Java) passes these fixtures.
- **Time columns:** `SPEC_2.2.md` adds the header forms `+t` and `+t3`, canonical UTC timestamps stored as differences in seconds or milliseconds (8 rules). Writers use them only when asked, and 2.1 readers reject them with their normal parse error. `fixtures/time_vectors.json` (26 cases) and the grammar's `Form` rule updated.
- CI checks the citations of `SPEC_2.2.md` too. The README lists Java's Maven Central package.

## [2.1.1] - 2026-12-02
Clarifications and fixtures only; text valid under 2.1.0 is valid under 2.1.1. JDogo 2.2.0 (Python, TypeScript, Java) passes these fixtures.
- **Rule 5.6:** the compact encoder writes fractional numbers between -1 and 1 without the leading zero (`.5`, `-.5`); the readable encoder keeps it (`0.5`). Readers accept both. Vectors in `number_vectors.json`.
- `fixtures/instruction_vectors.json`: the compute routing instruction every SDK must send byte for byte. Each implementation checks its own constant against it, instead of reading the other languages' source code.

## [2.1.0] - 2026-11-29
- `SPEC_2.1.md`: typed marker, standalone values, whitespace, numbers, text encoding, media types, context wire format, MCP results and reading rules. Each rule cites a fixture tagged with its number, or a named test.
- Fixtures: `value_vectors.json`, `number_vectors.json`, `read_vectors.json`, `context_vectors.json` and `optimizer_receipt_vectors.json` added; all fixtures moved to `fixtures/`.
- `scripts/check_spec_refs.py` checks the citations.

## [2.0.0] - 2026-11-26
- `SPEC_2.0.md` rewritten to match the codecs, with its EBNF grammar.
