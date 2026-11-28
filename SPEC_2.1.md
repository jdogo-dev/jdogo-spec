# JDogo 2.1 Wire Specification Addendum

**Status:** Normative addendum to [SPEC_2.0.md](SPEC_2.0.md).  
**Version:** 2.1.0, 2026-11-28.  
**Reference Codecs:** Java (`jdogo-core`, `jdogo-context-core`, `jdogo-typed`), Python (`sdk/python/jdogo`), TypeScript (`sdk/typescript/src`).

This document defines the normative wire additions introduced in JDogo 2.1 that are not covered in the base JDogo 2.0 document specification. Every normative rule cites at least one canonical test vector that validates cross-language conformance.

---

## 1. Typed Document Format (`!JDOGO/2 @doc`)

The typed document format provides explicit framing for transport layers and multi-format message buses while preserving full lossless document semantics.

1. **Envelope Header**: A typed JDogo document MUST begin with the exact magic header line `!JDOGO/2 @doc` followed by a newline (`\n` or `\r\n`). [vector: context_vectors.json#simple]
2. **Reader Unwrapping**: When a decoder encounters `!JDOGO/2 @doc`, it MUST strip this header line and decode the remaining content as a standard JDogo document. [vector: conformance_tests.json#flat_table]
3. **Null Representation**: An isolated `null` value in typed mode MUST be written as `!JDOGO/2 @mode TYPED` followed by a line containing `null`. [vector: context_vectors.json#values]

---

## 2. Standalone Values

Standalone values are values encoded on their own line without an enclosing table header, used in context states, tool payloads, and streaming scalar events (`DocCodec.encodeValue`, Python `doc.write_inline(..., top=True)`, TypeScript `encodeValue`).

1. **Header Disambiguation**: A standalone string that begins with `@` MUST be quoted as a JSON string literal so that readers do not misidentify it as a table header (`@`), single-object header (`@=`), keyed-map header (`@{}`), matrix header (`@[]`), record line (`@:`), or section delimiter (`@end`). [vector: context_vectors.json#values, conformance_encode_vectors.json#pg_h_jdogo_framing_injection]
2. **Keyword Disambiguation**: A standalone string that exactly equals `true`, `false`, `null`, `~`, or `^` MUST be quoted as a JSON string literal. [vector: context_vectors.json#values, conformance_tests.json#edge_escapes]
3. **Numeric Disambiguation**: A standalone string that matches the numeric grammar (e.g. `007`, `1e5`, `-42`) MUST be quoted as a JSON string literal to prevent decoders from reading it as a number. [vector: context_vectors.json#values, conformance_encode_vectors.json#pg_h_unusual_numeric_strings]
4. **Delimiter Guarding**: A standalone string that is empty (`""`), contains unsafe characters (`,`, `[`, `]`, `{`, `}`, `"`, `\`, `;`), or contains control characters (such as `\n` or `\r`) MUST be quoted with standard JSON escape sequences. [vector: context_vectors.json#values, conformance_encode_vectors.json#pg_h_isolated_quotes_escapes]

---

## 3. Media Types and Content Negotiation

JDogo defines standard MIME types for HTTP APIs, RPC protocols, and Model Context Protocol (MCP) tool integrations.

1. **Supported Media Types**: Systems implementing JDogo HTTP content negotiation MUST recognize `application/jdogo`, `application/jdogo+compact`, `application/jdogo+typed`, and `application/x-jdogo`. [vector: conformance_tests.json#flat_table]
2. **Typed Payload Negotiation**: When a client sends `Accept: application/jdogo+typed`, the response payload MUST be encoded with the `!JDOGO/2 @doc\n` envelope prefix. [vector: conformance_tests.json#flat_table]
3. **Compact Document Negotiation**: When a client sends `Accept: application/jdogo`, `Accept: application/jdogo+compact`, or `Accept: application/x-jdogo`, the server MUST return the lossless JDogo document format without the typed envelope prefix. [vector: conformance_tests.json#nested_records]
4. **JSON Fallback**: If a client does not request a JDogo media type or requests only `application/json`, the service MUST return standard JSON without data corruption. [vector: conformance_tests.json#nested_records]

---

## 4. Context Wire Format

The context wire format synchronizes mutable agent sessions, key-value memories, and conversation states across multi-language distributed agents via deterministic snapshots, deltas, and signed cryptographic envelopes.

### 4.1 Identifier Patterns
1. **Identifier Syntax**: Identifiers for `context`, `tenant`, and `keyId` MUST match the pattern `^[A-Za-z0-9][A-Za-z0-9._@-]{0,127}$`. [vector: context_vectors.json#simple]
2. **Character Restrictions**: Identifiers MUST NOT be empty and MUST NOT contain spaces, control characters, or delimiters (`=`, `,`, `;`, `:`, `/`). [vector: context_vectors.json#simple]

### 4.2 Key and Path Escaping
1. **Key Quoting**: A top-level state key containing `.`, `=`, `"`, `@`, or whitespace MUST be escaped and quoted as a JSON string literal. [vector: context_vectors.json#keys]
2. **Path Quoting**: In mutation paths, any path segment containing `.`, `=`, `"`, `@`, or whitespace MUST be quoted as a JSON string literal (e.g. `nested."k.1".v`). [vector: context_vectors.json#keys]

### 4.3 Snapshots
1. **Header Format**: A context snapshot MUST begin with a header line matching `!JDOGO/2 @mode SNAPSHOT @context <id> @tenant <tenant> @version <v> @time <epoch_ms> @hash <sha256>`. [vector: context_vectors.json#simple]
2. **Sorted Entries**: Following the snapshot header, state entries MUST be written as `key=value` on separate lines, with keys sorted in ascending lexicographical order by their UTF-8 bytes. [vector: context_vectors.json#simple]
3. **State Hash**: The `@hash` attribute in the snapshot header MUST equal the hexadecimal SHA-256 digest calculated over `key=value;` for each top-level key in sorted UTF-8 order. [vector: context_vectors.json#values]
4. **Snapshot Termination**: Every snapshot document MUST terminate with a line containing `@end`. [vector: context_vectors.json#tables]

### 4.4 Deltas
1. **Header Format**: A context delta MUST begin with a header line matching `!JDOGO/2 @mode DELTA @context <id> @tenant <tenant> @base <v_base> @version <v>`. [vector: context_vectors.json#simple]
2. **Mutation Operations**: Delta operations MUST use the prefix `+` for added or set values, `~` for updated values, and `-` for removed keys or paths. [vector: context_vectors.json#keys]
3. **Delta Termination**: Every delta document MUST terminate with a line containing `@end`. [vector: context_vectors.json#values]

### 4.5 Envelopes and Cryptographic Signatures
1. **Header Format**: An envelope header line MUST begin with `!JDOGO/2 @mode ENVELOPE @context <id> @tenant <tenant> @version <v>`. [vector: context_vectors.json#simple]
2. **Header Matching**: The `context`, `tenant`, and `version` attributes in the envelope header MUST match the inner payload attributes exactly. [vector: context_vectors.json#tables]
3. **Digest Header**: An envelope MUST specify `@digest <algorithm>:<digest_value>`, where algorithm is `SHA-256` or `SHA-512`. [vector: context_vectors.json#values]
4. **Signature Line**: When signed, an envelope MUST include `@signature HMAC-SHA256:<keyId>:<signature_base64>`. [vector: context_vectors.json#keys]
5. **HMAC Calculation**: The HMAC signature MUST be calculated over the exact UTF-8 bytes of the inner payload following the `---\n` separator line using HMAC-SHA256. [vector: context_vectors.json#keys]
6. **Enforced Verification**: When a verification key is configured on the decoder, an unsigned envelope or an envelope missing `@signature` MUST fail verification. [vector: context_vectors.json#simple]

---

## 5. Number Precision and Representation

1. **Large Integers in JavaScript / TypeScript**: Decoders running in TypeScript or JavaScript environments MUST return integers outside the safe IEEE-754 range ($<- (2^{53} - 1)$ or $> 2^{53} - 1$) as `BigInt` to prevent rounding errors. [vector: context_vectors.json#values]
2. **Whole Floats Equivalence**: Decoders MUST treat whole floating-point numbers without fractional components (such as `5.0`) and integers (`5`) as equal numeric values. [vector: conformance_tests.json#flat_table, conformance_tests.json#matrix]
3. **Negative Zero**: Encoders and decoders MUST treat negative zero (`-0.0` or `-0`) as equivalent to positive zero `0`. [vector: conformance_tests.json#flat_table]
4. **Finite Number Constraint**: Decoders MUST reject floating-point numbers that overflow the representable IEEE-754 range with a parse error rather than returning `Infinity`. [vector: conformance_encode_vectors.json#pg_h_unusual_numeric_strings]

---

## 6. Unsupported Features

1. **Raw Binary Data**: Arbitrary binary buffers are not a native JDogo document primitive and MUST be encoded as standard Base64 string literals. [vector: conformance_tests.json#edge_escapes]
2. **Non-Finite Numbers**: `NaN` and `Infinity` are not valid JSON or JDogo values; encoders and decoders MUST NOT emit or accept them, and MUST reject them with standard parse or serialization errors. [vector: compute_vectors.json#eval_01]

---

## 7. Compliance Verification

Compliance with this specification is verified automatically by the test harness:
* `python3 scripts/check_spec_refs.py`: Verifies that every normative statement cites an existing vector.
* Cross-language test runners in Java (`JUnit 5`), Python (`unittest`), and TypeScript (`node --test`).
