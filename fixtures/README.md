# Fixtures

Every implementation runs these files in its test suite. A case that one implementation fails is a bug in that implementation or in the spec, never something to skip.

| File | Cases | What it checks | Produced by |
|---|---:|---|---|
| `conformance_encode_vectors.json` | 203 | Reference encodings of the 200 playground shapes and live datasets; every SDK must decode each one to exactly the original value, and Python must encode them byte for byte. | Java tests |
| `conformance_wire_vectors.json` | 5 | Wire-level documents with their expected values. | Hand-written |
| `conformance_tests.json` | 5 | Basic encode and decode cases. | Hand-written |
| `value_vectors.json` | 22 | Standalone values (`encodeValue`) and JSON whitespace rules. | Java tests, hand-written whitespace cases |
| `expansion_vectors.json` | 36 | The expansion limit (spec 2.3.2 section 8): what each copy costs, the limit at its edge, and four documents that copy more than the default allows. | `scripts/build_expansion_vectors.py` |
| `number_vectors.json` | 5 + 5 | Number edge cases: NaN and Infinity written as `null`, out-of-range numbers rejected. | Hand-written |
| `read_vectors.json` | 12 | What the default readers return: byte-order mark, whitespace-only text, 1.x text, malformed input that must be an error. | Hand-written |
| `read_edge_cases.json` | 63 | The default readers on edge cases: JDogo 1.x text, escapes and surrogate pairs, every document kind, wrapped and unwrapped lists, dictionaries, affixes, differences, ditto marks, `\r\n` line endings, and malformed input that must be an error. | Python and TypeScript readers, checked in Java, Go, Dart and Swift |
| `api_vectors.json` | 56 | The public 3.0 calls: `encode` in each mode (compact, readable, typed) and with time columns, `decode` on edge cases, and the error class for invalid text, a safety limit or a bad argument. An `encodeErrors` case with `nest: n` means n lists around 1. Regenerate with `scripts/build_api_vectors.py --sdk <jdogo-python>`. | Python writes them; TypeScript and Java checked; the codec SDKs once they move to the 3.0 names |
| `round_trip_vectors.json` | 13 + 3 | Values that must survive a write and a read (spec 2.3 section 7): record lines with lists, objects and fractions, readable affix middles starting with `~` or `^`, top-level strings starting with a byte-order mark or `!JDOGO/`. | Java codec |
| `context_vectors.json` | 4 | Context sync snapshots, deltas and signed envelopes, byte for byte. | Java tests |
| `compute_vectors.json` | 210 | Compute expressions and their exact results, row references and checks. An `exact_value` (decimal digits, such as `"10999999999999989"`) must equal the result exactly as a decimal: a number, a digit string or a big integer all match, a rounded value does not. | Java tests; exact sums from jdogo-js 3.0.3 |
| `grounding_vectors.json` | 26 | Grounded counting prompts and their expected rewrites. | Java tests |
| `instruction_vectors.json` | 1 | Instruction text every SDK sends to models, byte for byte (`COMPUTE_ROUTING_INSTRUCTION`). | Python SDK constant |
| `time_vectors.json` | 12 + 2 + 12 | Spec 2.2 time columns (`+t`, `+t3`): exact encodings with the writer option on, decodes, and documents every reader must reject. | Python SDK, checked in Java and TypeScript |
| `optimizer_receipt_vectors.json` | 13 | `optimize()` choices and reasons, with o200k token counts. | `scripts/build_optimizer_vectors.py` in the jdogo hub |

Cases that a spec rule cites carry a `"spec"` field listing the rule numbers they test.
