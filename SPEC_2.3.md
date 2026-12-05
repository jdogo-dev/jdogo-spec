# JDogo 2.3 addendum: identical bytes, prompt layout and compute

**Status:** normative addendum to [SPEC_2.0.md](SPEC_2.0.md), [SPEC_2.1.md](SPEC_2.1.md) and [SPEC_2.2.md](SPEC_2.2.md). **Version:** 2.3.1 (section 7 added in 2.3.1).

**Reference implementations:** Java (`jdogo-core`, `jdogo-ai`), Python (`sdk/python/jdogo`), TypeScript (`sdk/typescript/src`).

**What 2.3 changes.** It adds no header syntax. It narrows choices 2.1 left open, so that the same JSON gives the same bytes in every SDK. It also fixes how documents meant for a model are laid out, and adds two compute conditions.

**Compatibility.** Every 2.2 document reads as the same value under 2.3, and every 2.3 document is a valid 2.2 document. The key words MUST, MUST NOT, SHOULD and MAY are used as in RFC 2119, and rules cite their evidence as in 2.1.

**Why 2.3 exists.** The December 2026 benchmark found these differences. Java chose column forms from the first 64 rows, and spelled numbers and some escapes differently. As a result, 19 of the 206 shared encoder cases gave different compact bytes in Java than in Python and TypeScript. The shared tests had never compared them.

---

## 1. Compact numbers and strings

1.1. A finite number with no fractional part whose magnitude is below 10^15 MUST be written as an integer (`42.0` is written `42`), refining 2.1 rule 5.2. [test: sdk/java/jdogo-ai/src/test/java/com/jdogo/ai/LegibleVectorsTest.java::encoderVectorsMatch] [test: sdk/python/tests/test_legible.py::test_compact_bytes_match_every_sdk]

1.2. Negative zero MUST be written as `0`, refining 2.1 rule 5.3. [test: sdk/java/jdogo-core/src/test/java/com/jdogo/core/doc/JDogoStreamWriterTest.java::writerUsesTheCodecCellRules]

1.3. Any other number MUST be written with the shortest digits that read back as the same 64-bit float, laid out as ECMAScript's `Number.prototype.toString` lays them out: a plain decimal when 10^-7 < |x| < 10^21, otherwise `d.ddde+N` or `d.ddde-N`. The leading zero is then dropped as 2.1 rule 5.6 requires (`.0001`, `1e-7`, `1e+308`). [test: sdk/java/jdogo-ai/src/test/java/com/jdogo/ai/LegibleVectorsTest.java::encoderVectorsMatch] [test: sdk/python/tests/test_legible.py::test_compact_bytes_match_every_sdk]

1.4. In a quoted string, backspace and form feed MUST be written as `\b` and `\f`, as JSON writers write them. Other control characters are written as `\u00xx` in lowercase hex. This applies to compact and prompt documents. [test: sdk/java/jdogo-ai/src/test/java/com/jdogo/ai/LegibleVectorsTest.java::encoderVectorsMatch]

## 2. Compact column forms

2.1. A writer MUST choose each column's form (constant, dictionary, difference, time, prefix, suffix) from all of the column's values. A form chosen from a sample of the rows MUST NOT be used. [test: sdk/java/jdogo-ai/src/test/java/com/jdogo/ai/LegibleVectorsTest.java::encoderVectorsMatch] [test: sdk/python/tests/test_legible.py::test_compact_bytes_match_every_sdk]

2.2. **Collapse guard.** Removing a prefix or suffix MUST NOT leave a column whose cells equal another column's cells in half or more of the first 256 rows. An example is `user_77` becoming `77` next to an id of `77`. In that case the writer tries, in this order, prefix and suffix, then suffix only, then prefix only, and otherwise writes the plain values. The comparison uses each value's text as Java's `String.valueOf` writes it. It applies at every level of a nested table. [test: sdk/java/jdogo-core/src/test/java/com/jdogo/core/doc/DocCodecTest.java::collapseGuardAlsoAppliesToOptimizedEncoding] [test: sdk/python/tests/test_legible.py::test_compact_bytes_match_every_sdk]

2.3. A nested object or list of objects whose fields are all constant has no cells. It MUST be written as one constant value (`retry_policy={num_retries:3}`), not as a nested header. [test: sdk/java/jdogo-ai/src/test/java/com/jdogo/ai/LegibleVectorsTest.java::encoderVectorsMatch]

2.4. A document MUST depend only on the value being encoded. A writer MUST NOT reuse column forms decided for an earlier value, for example from a schema cache keyed by column names. [test: sdk/java/jdogo-ai/src/test/java/com/jdogo/ai/LegibleVectorsTest.java::encoderVectorsMatch] [test: sdk/python/tests/test_legible.py::test_compact_bytes_match_every_sdk]

2.5. The token estimate behind each column choice MUST count UTF-16 code units, as Java and TypeScript strings do, so that an emoji is two symbols. Under rule 1.1 a whole number written from a float follows the integer rule for the ditto mark `^`: used only when the value has two or more digits. [test: sdk/java/jdogo-ai/src/test/java/com/jdogo/ai/LegibleVectorsTest.java::encoderVectorsMatch] [test: sdk/python/tests/test_legible.py::test_compact_bytes_match_every_sdk]

## 3. Prompt layout (the key-preserving encoder used for models)

3.1. A string column whose values are all ISO-8601 dates or date-times (`2026-11-01`, `2026-11-01T08:05:51Z`, `...T08:05:51.123+02:00`) MUST keep its values whole. No prefix or suffix is removed, so a model can compare them with the times a question names. [test: sdk/python/tests/test_legible.py::test_vectors_are_byte_identical_to_java]

3.2. A list of 5 or more objects with at least 3 field names, where some field is missing from at least 20% of the rows, MUST use the `@:` hybrid rows of 2.1 when they are at most 1.5 times the length of the table form: the leading fields every row has are written as CSV, and every other field the row has as `name=value`. Models count named fields reliably; they miscount empty cells between commas. The dense variant keeps the table form. [test: sdk/python/tests/test_legible.py::test_vectors_are_byte_identical_to_java]

3.3. The instruction for a column with a hoisted prefix or suffix MUST describe the column rather than ask for an action: "In column C (header 'H'), every value starts with 'P'; the rows leave that part out." Told to "add" text, some models describe doing so instead of answering. [test: sdk/python/tests/test_legible.py::test_vectors_are_byte_identical_to_java]

3.4. In a counted prompt for a row table of 20 or more rows, each data row MUST be prefixed with its number and a dot (`1. `, `2. `, ...) by default; the header line is not numbered, and the instruction MUST end with: "Rows are numbered 1., 2., ... to help counting; the numbers are not part of the data, and answers should not quote rows." The numbers are layout only. An SDK MAY offer an option to turn numbering off (`number_rows` in Python, `numberRows` in TypeScript and Java). Benchmark run 2 found that numbering helps small models count (Qwen3.8 Flash +5.6 points, p 0.01; without it, 11 points behind JSON on new data because answers were cut off while counting) and leaves larger models unchanged, for 5–10% more input tokens; without the last clause of the note, a model quoted "Row 16: ..." before answering. [test: sdk/python/tests/test_cli_and_ai.py::test_grounding_conformance_vectors] [test: sdk/java/jdogo-ai/src/test/java/com/jdogo/ai/GroundingVectorsTest.java::promptsMatchByteForByte]

## 4. Compute

4.1. `x is null` is true when x is null or missing, as in 2.1. Two new conditions separate the cases: `x is missing` is true when the row has no field x at all, and `x is present` is true when the row has field x, whatever its value, null included. So "set to null" is `x is null and x is present`. For a nested path, a missing parent makes the field missing. [vector: fixtures/compute_vectors.json#eval_23_is_null_means_null_or_missing] [vector: fixtures/compute_vectors.json#eval_23_is_missing] [vector: fixtures/compute_vectors.json#eval_23_is_present] [vector: fixtures/compute_vectors.json#eval_23_explicit_null] [vector: fixtures/compute_vectors.json#eval_23_not_missing] [vector: fixtures/compute_vectors.json#eval_23_nested_missing] [vector: fixtures/compute_vectors.json#eval_23_missing_whole_parent]

4.2. `min(x)` and `max(x)` MUST accept a column of strings and compare them as text, which orders canonical UTC timestamps correctly. A column that mixes strings and numbers MUST be an error. [vector: fixtures/compute_vectors.json#eval_23_max_timestamp] [vector: fixtures/compute_vectors.json#eval_23_min_timestamp] [vector: fixtures/compute_vectors.json#eval_23_max_text] [vector: fixtures/compute_vectors.json#eval_23_min_text_where] [vector: fixtures/compute_vectors.json#eval_23_mixed_text_numbers]

4.3. A path whose first name is not a top-level field, but is a field of exactly one nested object or list of objects, MUST be read as that nested path (`city` as `customer.city`). If two or more nested fields have the name, it MUST be an unknown-column error. [vector: fixtures/compute_vectors.json#eval_23_leaf_resolves_to_nested] [vector: fixtures/compute_vectors.json#eval_23_leaf_in_count_distinct] [vector: fixtures/compute_vectors.json#eval_23_leaf_in_group_by] [vector: fixtures/compute_vectors.json#eval_23_ambiguous_leaf_is_an_error]

4.4. The schema card MUST count explicit nulls (`nulls: N`) apart from rows without the field (`missing: M`). A string column of more than 30 distinct ISO-8601 timestamps MUST be shown as `N timestamps, first..last`. [vector: fixtures/compute_vectors.json#schema_card_23_nulls_missing_timestamps]

4.5. Before a question goes into a compute or routing prompt, a trailing answer-format sentence MUST be removed. This covers "Respond with only …", "Reply only …" and "Answer only …". The prompt asks for an expression, and models obey the last instruction they read. A question that is only such a sentence is kept. [vector: fixtures/compute_vectors.json#compute_question_17] [vector: fixtures/compute_vectors.json#compute_question_18] [vector: fixtures/compute_vectors.json#compute_question_19] [vector: fixtures/compute_vectors.json#compute_question_20] [vector: fixtures/compute_vectors.json#compute_question_21]

4.6. The compute and routing instructions MUST be sent byte for byte as fixed in the fixture. They name the 4.1 conditions, text min/max and nested fields, and ask for an expression even when the schema card already shows the number. [vector: fixtures/instruction_vectors.json#compute_routing_instruction] [vector: fixtures/instruction_vectors.json#compute_instruction]

## 5. Context for models

5.1. An SDK that offers context sync MUST also offer a model view of snapshots and deltas (`format_for_model` in Python, `formatForModel` in TypeScript, `ContextModelView.format` in Java). It holds the same state and changes as the wire format without hashes, digests, tenant or timestamps; it is not a wire format and cannot be decoded or verified. A snapshot is written `SNAPSHOT v<version>` and then one `key = value` line per top-level field; a delta is written `DELTA v<base> -> v<target>` and then one line per mutation: `add path = value`, `set path = value` or `remove path`. Keys are written as wire keys (quoted unless simple), paths as on the wire, values as JDogo inline values, and a top-level null as `null`. In the wire form `~` marks both a replacement and a null (`~eta=~`), which a model read as "unchanged". Each case in `fixtures/context_vectors.json` holds the expected view in its `modelView` field, checked in every SDK. [test: sdk/python/tests/test_context.py::test_byte_for_byte_with_java]

5.2. The instruction placed before the model view MUST be sent byte for byte: "Context: the SNAPSHOT lists the state, one field = value per line (objects in {}, lists in [], ~ inside them is null). Each DELTA after it is applied in order: 'add path = value' adds a field, 'set path = value' replaces it, 'remove path' deletes it; a path names nested fields with dots, and null means the value is null." In the benchmark the model view used 17% fewer tokens than JSON with JSON Patch, at the same accuracy (216/216). [vector: fixtures/instruction_vectors.json#context_model_instruction]

## 6. Table-writing instructions (informative)

An SDK that asks a model to write a JDogo table is advised to give the exact header line and the value rules: one row per line in column order, `true`/`false`, `~` for missing or null, plain digits, double quotes around values with a comma or a double quote, and no code fences or prose. With these, 6 models wrote 120 of 120 tables that parsed exactly. Only the Python SDK ships an output parser (`JDogoOutputParser`); TypeScript and Java do not, so there is nothing to keep identical yet.

## 7. Round trips (2.3.1)

A writer's output should read back as the value it was given. These rules close four cases where every 2.3.0 SDK failed that. Each changes bytes only for values that did not read back before. The shared vectors in `round_trip_vectors.json` hold the exact bytes; every SDK writes them and reads them back to the same value.

7.1. In `@:` record lines, a list or object value ends at its closing bracket. A reader MUST NOT skip the space after it, which separates the next `name=value` field: `@:` then `a=[1] b=2` reads as `{"a": [1], "b": 2}`. [vector: fixtures/round_trip_vectors.json#record_line_list_then_field] [vector: fixtures/round_trip_vectors.json#record_line_object_then_field] [vector: fixtures/round_trip_vectors.json#record_line_list_then_field_reads] [vector: fixtures/round_trip_vectors.json#record_line_object_then_field_reads]

7.2. In a readable table, a prefix or suffix column whose remaining middle starts with `~` or `^` MUST write that middle quoted, as the compact writer does: bare, a reader takes it for null or "same as above". [vector: fixtures/round_trip_vectors.json#readable_affix_middle_tilde] [vector: fixtures/round_trip_vectors.json#readable_affix_middle_caret]

7.3. A string written at the top level (a whole document, or a standalone value) MUST be quoted when it starts with U+FEFF, which every reader drops as a byte-order mark, or with `!JDOGO/`, which the default readers take for typed JDogo. The rule applies only at the top level; inside a list or object such a string stays bare. [vector: fixtures/round_trip_vectors.json#top_string_byte_order_mark] [vector: fixtures/round_trip_vectors.json#top_string_byte_order_mark_value] [vector: fixtures/round_trip_vectors.json#top_string_byte_order_mark_readable] [vector: fixtures/round_trip_vectors.json#nested_byte_order_mark_stays_bare] [vector: fixtures/round_trip_vectors.json#top_string_typed_marker] [vector: fixtures/round_trip_vectors.json#top_string_typed_marker_doc]

7.4. `@:` record lines are readable text: a fraction between -1 and 1 MUST keep its leading zero (`0.5`, `-0.25`), as rule 5.6 of 2.1 requires of the readable encoder, so every record-line reader takes it as a number. Before 2.3.1 such a value was written `.5` and read back as the string ".5". A string such as ".5" is still written bare and still reads as a string. [vector: fixtures/round_trip_vectors.json#record_line_fraction_fields] [vector: fixtures/round_trip_vectors.json#record_line_fraction_leading_columns] [vector: fixtures/round_trip_vectors.json#record_line_string_point_five_stays_text] [vector: fixtures/round_trip_vectors.json#record_line_fraction_reads_as_number]
