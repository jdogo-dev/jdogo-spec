# JDogo 2.1 wire specification addendum

**Status:** normative addendum to [SPEC_2.0.md](SPEC_2.0.md). **Version:** 2.1.0.
**Reference implementations:** Java (`jdogo-core`, `jdogo-context-core`), Python (`sdk/python/jdogo`), TypeScript (`sdk/typescript/src`).

This addendum covers what 2.0 leaves out: standalone values, whitespace, numbers, text encoding, the typed marker, media types, the context wire format and MCP results. The key words MUST, MUST NOT, SHOULD and MAY are used as in RFC 2119.

**How rules are checked.** Every rule cites either a shared vector, `[vector: fixtures/file#case]`, that is tagged with the rule's number and runs in all three languages, or a named test, `[test: path::name]`. `scripts/check_spec_refs.py` fails if a rule has no citation, a cited vector does not exist or is not tagged with that rule, or a cited test name is not in the cited file.

---

## 1. Typed marker

1.1. A typed document is a document preceded by the line `!JDOGO/2 @doc`. Readers MUST remove that line and read the rest as an ordinary document. [test: sdk/python/tests/test_jdogo.py::test_typed_roundtrip] [test: jdogo-playground/src/test/java/com/jdogo/playground/PlaygroundServerTest.java::testEncodeReturnsTheSdkTextForEachMode]

## 2. Standalone values

A standalone value is one value written on its own, readable by itself: a context value, a tool payload. It is written like an inline value, with the quoting rules below. (Java `DocCodec.encodeValue`, Python `write_inline(v, False, True)`, TypeScript `doc.encodeValue`.)

2.1. A string that starts with `@` MUST be quoted, so it cannot be read as a document header. [vector: fixtures/value_vectors.json#starts_with_at] [vector: fixtures/value_vectors.json#starts_with_at_word]

2.2. A string equal to `true`, `false`, `null`, `~` or `^` MUST be quoted. [vector: fixtures/value_vectors.json#keyword_true] [vector: fixtures/value_vectors.json#keyword_null] [vector: fixtures/value_vectors.json#keyword_tilde] [vector: fixtures/value_vectors.json#keyword_ditto]

2.3. A string that reads as a number (`007`, `1e5`, `-42`) MUST be quoted. [vector: fixtures/value_vectors.json#number_like_leading_zero] [vector: fixtures/value_vectors.json#number_like_exponent] [vector: fixtures/value_vectors.json#number_like_negative]

2.4. An empty string, and a string containing `,` `[` `]` `{` `}` `"` `\` `;` or a control character, MUST be quoted as a JSON string literal. [vector: fixtures/value_vectors.json#empty] [vector: fixtures/value_vectors.json#comma] [vector: fixtures/value_vectors.json#bracket] [vector: fixtures/value_vectors.json#quotes] [vector: fixtures/value_vectors.json#line_break]

2.5. A string or key that starts or ends with a space or tab MUST be quoted, everywhere: values, table cells, keys, header names, prefixes and suffixes. (Readers ignore whitespace around unquoted text; see 3.) [vector: fixtures/value_vectors.json#leading_space] [vector: fixtures/value_vectors.json#trailing_space] [vector: fixtures/value_vectors.json#leading_tab] [vector: fixtures/value_vectors.json#key_with_edge_space]

2.6. Other strings are written bare, and a standalone list or object stays on one line. [vector: fixtures/value_vectors.json#plain_text_bare] [vector: fixtures/value_vectors.json#equals_sign_bare] [vector: fixtures/value_vectors.json#unicode_bare] [vector: fixtures/value_vectors.json#table_stays_on_one_line]

## 3. Whitespace

Any JSON text is a JDogo document and decodes to the same value, however it is formatted.

3.1. Spaces and tabs around values and around `,` `:` `[` `]` `{` `}` MUST be ignored. [vector: fixtures/value_vectors.json#json_spaces_after_separators] [vector: fixtures/value_vectors.json#json_spaces_everywhere] [vector: fixtures/value_vectors.json#inline_unquoted_spaced] [vector: fixtures/value_vectors.json#number_with_spaces]

3.2. Inside `[ ]` and `{ }`, and around a top-level value, line breaks MUST also be ignored, so indented JSON decodes. In a table, a line break outside brackets ends the row. [vector: fixtures/value_vectors.json#json_indented] [vector: fixtures/value_vectors.json#json_indented_list_of_objects]

3.3. In table rows and headers, spaces and tabs around cells, names and keyed-map keys MUST be ignored; a cell holding only whitespace is an empty cell (the field is absent). [vector: fixtures/value_vectors.json#table_with_spaces] [vector: fixtures/value_vectors.json#blank_cell_is_absent] [vector: fixtures/read_vectors.json#keyed_map_keys_ignore_spaces]

3.4. Whitespace inside unquoted text, and anything inside quotes, MUST be kept. [vector: fixtures/value_vectors.json#internal_spaces_kept] [vector: fixtures/value_vectors.json#quoted_spaces_kept]

## 4. Text encoding

4.1. Documents are UTF-8. A reader that receives bytes MUST reject invalid UTF-8 (including overlong forms and encoded surrogates) with its normal parse error; it MUST NOT replace bad bytes with U+FFFD. [test: sdk/java/jdogo-core/src/test/java/com/jdogo/core/doc/DocCodecTest.java::testSecurityHardeningDecoderCases] [test: sdk/python/tests/test_doc.py::test_security_decoder_cases]

## 5. Numbers

5.1. Integers of any size MUST round-trip exactly (Java `BigInteger`, Python `int`, TypeScript `bigint` beyond 2^53). [vector: fixtures/number_vectors.json#big_integer_exact] [vector: fixtures/number_vectors.json#big_negative_integer_exact]

5.2. A whole float and the equal integer (`5.0` and `5`) are the same value. Writers MAY use either form. [vector: fixtures/number_vectors.json#whole_float_equals_integer]

5.3. `-0` and `-0.0` read as zero. Writers MAY write negative zero as `0` or `-0.0`. [vector: fixtures/number_vectors.json#negative_zero_is_zero] [vector: fixtures/number_vectors.json#negative_zero_float_is_zero]

5.4. NaN, Infinity and -Infinity are not JSON numbers. Writers MUST write them as `null`, as `JSON.stringify` and pandas do; they MUST NOT write `NaN`, `Infinity` or a quoted string. [vector: fixtures/number_vectors.json#nan_top] [vector: fixtures/number_vectors.json#infinity_top] [vector: fixtures/number_vectors.json#negative_infinity_in_list] [vector: fixtures/number_vectors.json#nan_in_table] [vector: fixtures/number_vectors.json#nan_in_object]

5.5. A number too large for a 64-bit float (such as `1e999`) MUST be rejected with a parse error. [vector: fixtures/number_vectors.json#overflow_rejected] [vector: fixtures/number_vectors.json#negative_overflow_rejected] [vector: fixtures/number_vectors.json#overflow_in_table_rejected]

5.6. The compact encoder MUST write fractional numbers strictly between -1 and 1 (excluding 0) without the leading zero (`.5` and `-.5`). The readable encoder writes them with it (`0.5`, as Java's `Double.toString`), so its output stays the same in every SDK. Readers MUST accept both spellings. [vector: fixtures/number_vectors.json#half] [vector: fixtures/number_vectors.json#negative_half] [vector: fixtures/number_vectors.json#fractional_in_object] [vector: fixtures/number_vectors.json#point_five] [vector: fixtures/number_vectors.json#negative_point_five]

## 6. Media types

6.1. HTTP services MUST recognise `application/jdogo`, `application/jdogo+compact`, `application/jdogo+typed` and `application/x-jdogo`, with or without parameters such as `charset`. [test: sdk/python/tests/test_middleware.py::test_media_type_detection] [test: sdk/java/jdogo-integrations/jdogo-spring-boot-starter/src/test/java/com/jdogo/spring/boot/JDogoAutoConfigurationContextTest.java::mediaTypes]

6.2. A service MUST keep answering JSON to clients that do not ask for a JDogo type; in Spring MVC the JDogo converter is placed after the JSON converter. [test: sdk/java/jdogo-integrations/jdogo-spring-boot-starter/src/test/java/com/jdogo/spring/boot/JDogoAutoConfigurationContextTest.java::appendsConverterAfterTheDefaults]

6.3. Request and response bodies MUST be 2.x documents, so services in different languages read each other. [test: sdk/java/jdogo-integrations/jdogo-spring-boot-starter/src/test/java/com/jdogo/spring/boot/JDogoAutoConfigurationContextTest.java::speaksTheSameDocumentsAsThePythonAndTypeScriptMiddleware]

## 7. Context wire format

7.0. All three languages MUST write the same bytes for the same snapshot, delta and envelope; `context_vectors.json` holds the reference text. [test: sdk/java/jdogo-context/jdogo-context-core/src/test/java/com/jdogo/context/core/ContextWireTest.java::sharedVectors] [test: sdk/python/tests/test_context.py::test_byte_for_byte_with_java]

### 7.1 Identifiers

7.1.1. Tenant and context IDs MUST match `[A-Za-z0-9][A-Za-z0-9._@-]{0,127}`; anything else is rejected, so an ID cannot add or change header fields. [test: sdk/java/jdogo-context/jdogo-context-core/src/test/java/com/jdogo/context/core/ContextWireTest.java::idsAreChecked] [test: sdk/python/tests/test_context.py::test_wrong_base_and_ids]

### 7.2 Keys and paths

7.2.1. A key, or a part of a path, is written bare only when it matches `[A-Za-z_$][A-Za-z0-9_$-]*`. Any other key (digits first, non-ASCII letters, `.`, `=`, spaces, `@`) MUST be written as a JSON string. [test: sdk/java/jdogo-context/jdogo-context-core/src/test/java/com/jdogo/context/core/ContextWireTest.java::quotedPaths] [test: sdk/python/tests/test_context.py::test_paths]

7.2.2. A path is its parts joined with `.`: `nested."k.1".v` has the three parts `nested`, `k.1` and `v`. [test: sdk/java/jdogo-context/jdogo-context-core/src/test/java/com/jdogo/context/core/ContextWireTest.java::quotedPaths] [test: sdk/python/tests/test_context.py::test_paths]

### 7.3 Snapshots

```
!JDOGO/2 @mode SNAPSHOT @context <id> @tenant <id> @version <n> @time <epoch ms> @hash <sha256 hex>
<key>=<value>
...
@end
```

7.3.1. Each state entry is one line, `<key>=<value>`, in the state's own order; the key follows 7.2.1 and the value is a standalone value (section 2). [test: sdk/java/jdogo-context/jdogo-context-core/src/test/java/com/jdogo/context/core/ContextWireTest.java::valuesKeepTheirTypes] [test: sdk/python/tests/test_context.py::test_types_survive]

7.3.2. `@hash` is the lowercase hex SHA-256 of the concatenation of `<key>=<value>;` for every entry, exactly as written, with entries sorted by the UTF-8 bytes of the written key. [test: sdk/java/jdogo-context/jdogo-context-core/src/test/java/com/jdogo/context/core/ContextWireTest.java::sharedVectors] [test: sdk/python/tests/test_context.py::test_byte_for_byte_with_java]

7.3.3. A snapshot ends with a line `@end`. Readers MUST reject a snapshot without it, and one whose entries do not match `@hash`. [test: sdk/java/jdogo-context/jdogo-context-core/src/test/java/com/jdogo/context/core/ContextWireTest.java::alteredOrTruncatedSnapshotsAreRejected] [test: sdk/python/tests/test_context.py::test_altered_or_cut_short]

### 7.4 Deltas

```
!JDOGO/2 @mode DELTA @context <id> @tenant <id> @base <n> @version <n+1>
+<path>=<value>     the key did not exist
~<path>=<value>     the value changed
-<path>             the key was removed
@end
```

7.4.1. Values are standalone values and paths follow 7.2. A delta ends with `@end`, and readers MUST reject one without it. [test: sdk/java/jdogo-context/jdogo-context-core/src/test/java/com/jdogo/context/core/ContextWireTest.java::alteredOrTruncatedSnapshotsAreRejected] [test: sdk/python/tests/test_context.py::test_byte_for_byte_with_java]

7.4.2. Applying a delta to a snapshot of another version, tenant or context MUST fail. [test: sdk/python/tests/test_context.py::test_wrong_base_and_ids]

### 7.5 Envelopes

```
!JDOGO/2 @mode ENVELOPE @context <id> @tenant <id> @version <n>
@digest SHA-256:<hex>
@signature HMAC-SHA256:<issuer>:<base64>
---
<snapshot or delta>
```

7.5.1. `@digest` is the hex digest of the payload's UTF-8 bytes. Writers use SHA-256; readers MUST accept only SHA-256 and SHA-512. [test: sdk/java/jdogo-context/jdogo-context-core/src/test/java/com/jdogo/context/core/ContextWireTest.java::signaturesCannotBeStrippedOrMoved] [test: sdk/python/tests/test_context.py::test_stripped_or_moved_signature_fails]

7.5.2. The signature is HMAC-SHA256 over the payload's UTF-8 bytes, Base64 with padding. The issuer is a label and is not covered by the signature: the key identifies the sender. [test: sdk/java/jdogo-context/jdogo-context-core/src/test/java/com/jdogo/context/core/ContextWireTest.java::sharedVectors] [test: sdk/python/tests/test_context.py::test_byte_for_byte_with_java]

7.5.3. Verifying with a key MUST fail when the envelope is unsigned, signed with another key or algorithm, or when its header names a different context, tenant or version than its payload. [test: sdk/java/jdogo-context/jdogo-context-core/src/test/java/com/jdogo/context/core/ContextWireTest.java::signaturesCannotBeStrippedOrMoved] [test: sdk/python/tests/test_context.py::test_stripped_or_moved_signature_fails]

## 8. MCP results

8.1. For a client on MCP `2025-06-18` or newer, a tool with JSON output MUST declare an `outputSchema` of `type: "object"` and return `structuredContent` as an object; a non-object result goes under `value`. JDogo text is for the model-facing `content` only. Older clients get text content without `structuredContent`. [test: sdk/java/jdogo-integrations/jdogo-mcp/src/test/java/com/jdogo/mcp/server/JDogoMcpServerTest.java::testStructuredContentInToolCalls] [test: sdk/java/jdogo-integrations/jdogo-mcp/src/test/java/com/jdogo/mcp/server/JDogoMcpServerTest.java::testToolsListOutputSchemaNegotiation]

## 9. Not supported

9.1. Binary data is not a JDogo type; applications MUST encode it as a string (the Java object binder writes `byte[]` as URL-safe Base64 without padding). [test: sdk/java/jdogo-formats/jdogo-compact/src/test/java/com/jdogo/format/compact/CrossLanguageBindingTest.java::bytesAreWrittenAsBase64Strings]

## 10. Reading

The default readers (Python `loads`, TypeScript `parse`, the Java mapper, the HTTP middleware and the Spring converter) follow these rules.

10.1. A leading byte-order mark (U+FEFF) MUST be ignored. [vector: fixtures/read_vectors.json#bom_before_json] [vector: fixtures/read_vectors.json#bom_before_table]

10.2. Empty or whitespace-only text reads as null. [vector: fixtures/read_vectors.json#whitespace_only_is_null]

10.3. Text written by 1.x MUST still read: when text is not a valid document and carries a 1.x marker (a `@` header with `|`-separated rows, a `{key=value}` object, or the headers `@`, `@empty[]`, `@nulls[n]`), the 1.x reader is used. [vector: fixtures/read_vectors.json#v1_table_still_loads] [vector: fixtures/read_vectors.json#v1_empty_list_still_loads] [vector: fixtures/read_vectors.json#v1_object_literal_still_loads]

10.4. Any other text that is not a valid document MUST raise the reader's normal parse error. Readers MUST NOT fall back to a looser reading that invents values, such as nulls for missing cells. [vector: fixtures/read_vectors.json#cut_off_row_is_an_error] [vector: fixtures/read_vectors.json#extra_cell_is_an_error] [vector: fixtures/read_vectors.json#trailing_comma_is_an_error] [vector: fixtures/read_vectors.json#empty_list_element_is_an_error] [vector: fixtures/read_vectors.json#empty_object_value_is_an_error]

---

## Checking compliance

```bash
python3 scripts/check_spec_refs.py              # this repository: fixtures and citations
python3 spec/scripts/check_spec_refs.py --root . # the jdogo hub (with sdk/java and sdk/python): the cited tests as well
```

The fixtures run in each implementation's test suite: `mvn test` in jdogo (Java), `python -m unittest discover -s tests` in jdogo-python, and `npm test` in jdogo-js.
