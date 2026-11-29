# Changelog

## [Unreleased]
- `fixtures/instruction_vectors.json`: the compute routing instruction every SDK must send byte for byte. Each implementation checks its own constant against it, instead of reading the other languages' source code.

## [2.1.0] - 2026-11-29
- `SPEC_2.1.md`: typed marker, standalone values, whitespace, numbers, text encoding, media types, context wire format, MCP results and reading rules. Each rule cites a fixture tagged with its number, or a named test.
- Fixtures: `value_vectors.json`, `number_vectors.json`, `read_vectors.json`, `context_vectors.json` and `optimizer_receipt_vectors.json` added; all fixtures moved to `fixtures/`.
- `scripts/check_spec_refs.py` checks the citations.

## [2.0.0] - 2026-11-26
- `SPEC_2.0.md` rewritten to match the codecs, with its EBNF grammar.
