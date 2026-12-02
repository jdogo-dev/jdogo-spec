# JDogo 2.2 addendum: time columns

**Status:** draft, normative addendum to [SPEC_2.0.md](SPEC_2.0.md) and [SPEC_2.1.md](SPEC_2.1.md). **Version:** 2.2.0.
**Reference implementations:** Java (`jdogo-core`), Python (`sdk/python/jdogo`), TypeScript (`sdk/typescript/src`).

2.2 adds one header form: a column of UTC timestamps written as differences in seconds or milliseconds. It is a minor version: every 2.1 document is a valid 2.2 document and reads as the same value. The key words MUST, MUST NOT, SHOULD and MAY are used as in RFC 2119, and rules cite their evidence as in 2.1.

```
@k,ts+t                         [{"k":1,"ts":"2026-11-01T08:05:51Z"},
1,1793520351                     {"k":2,"ts":"2026-11-01T08:09:50Z"}]
2,239
```

**Compatibility.** Readers that only know 2.1 reject a `+t` header with their normal parse error; they never read it as a different value. That is why writers only use the form when asked (rule 1.8): turn it on once every reader of the documents is on 2.2.

---

## 1. Time columns

1.1. The header forms `+t` and `+t3` mark a column whose values are timestamp strings. Each cell holds a whole number: the first cell of the column is the timestamp's value, and every later cell is the difference from the value before it in the same column. With `+t` the value is the number of seconds since 1970-01-01T00:00:00Z; with `+t3` it is the number of milliseconds. [vector: fixtures/time_vectors.json#seconds_column] [vector: fixtures/time_vectors.json#milliseconds_column] [vector: fixtures/time_vectors.json#keyed_map_column] [vector: fixtures/time_vectors.json#list_of_objects_column]

1.2. A `+t` value is written as `YYYY-MM-DDTHH:MM:SSZ` and a `+t3` value as `YYYY-MM-DDTHH:MM:SS.sssZ`: ASCII digits, exactly these widths, an uppercase `T` and `Z`, in the proleptic Gregorian calendar in UTC, for the years 0001 to 9999. There are no leap seconds (seconds run 00 to 59), and only real dates exist (29 February only in leap years). [vector: fixtures/time_vectors.json#range_ends] [vector: fixtures/time_vectors.json#leap_day]

1.3. Decoding MUST give back the exact string: the value converts to exactly one canonical string under rule 1.2, and that string converts back to the same value. Writers and readers MUST compute it with exact integer arithmetic. [vector: fixtures/time_vectors.json#seconds_column] [vector: fixtures/time_vectors.json#milliseconds_column] [vector: fixtures/time_vectors.json#range_ends] [vector: fixtures/time_vectors.json#list_of_objects_column]

1.4. A writer MUST use a time column only when every row holds the field, and every value is a string in the canonical form of rule 1.2 with the same precision (all whole seconds, or all with three fraction digits). Otherwise the column falls back to the 2.1 forms, so a null, a number, an offset such as `+00:00`, a leap second, a date that does not exist or a mix of precisions keeps the column as text. A column with one value in every row stays a constant. [vector: fixtures/time_vectors.json#not_a_real_date_stays_text] [vector: fixtures/time_vectors.json#leap_second_stays_text] [vector: fixtures/time_vectors.json#offset_stays_text] [vector: fixtures/time_vectors.json#mixed_precision_stays_text] [vector: fixtures/time_vectors.json#null_in_column_stays_text] [vector: fixtures/time_vectors.json#same_time_everywhere_is_a_constant]

1.5. An empty cell in a time column MUST read as an absent field, as in every other column, and leaves the running value unchanged. Spaces and tabs around a cell MUST be ignored. [vector: fixtures/time_vectors.json#absent_cell] [vector: fixtures/time_vectors.json#spaces_around_cells] [vector: fixtures/time_vectors.json#seconds_column]

1.6. Readers MUST reject, with their normal parse error, a time cell that is not an optional `-` followed by ASCII digits (including `~`, `^` and decimals), a difference or running value outside a signed 64-bit integer, and a value outside the years 0001 to 9999. [vector: fixtures/time_vectors.json#after_year_9999] [vector: fixtures/time_vectors.json#before_year_0001] [vector: fixtures/time_vectors.json#millis_after_year_9999] [vector: fixtures/time_vectors.json#null_cell] [vector: fixtures/time_vectors.json#ditto_cell] [vector: fixtures/time_vectors.json#fraction_cell] [vector: fixtures/time_vectors.json#text_cell] [vector: fixtures/time_vectors.json#beyond_64_bits]

1.7. `+t` and `+t3` stand alone. Readers MUST reject them after a prefix or suffix, followed by another modifier (`^`, `$`, `+`), or with any other unit (`+t4`, `+tx`). [vector: fixtures/time_vectors.json#after_a_prefix] [vector: fixtures/time_vectors.json#with_another_modifier] [vector: fixtures/time_vectors.json#unknown_unit] [vector: fixtures/time_vectors.json#unknown_letter]

1.8. Writers MUST NOT write time columns unless the caller asks for them (Python `time_deltas=True`, TypeScript `{ timeDeltas: true }`, Java `new DocCodec.EncodeOptions(true)`). Without that option their output is the same as 2.1. [test: sdk/python/tests/test_time_deltas.py::test_default_output_is_unchanged] [test: sdk/java/jdogo-core/src/test/java/com/jdogo/core/doc/TimeDeltaTest.java::defaultOutputIsUnchanged]

## 2. Grammar

`grammar/jdogo-document.ebnf` adds `"+t" "3"?` to `Form`.
