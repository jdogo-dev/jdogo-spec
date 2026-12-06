<a href="https://jdogo.dev"><img src="https://jdogo.dev/assets/readme/hero.svg" alt="The same five records cost 121 tokens as JSON, 83 as TOON and 67 as JDogo" width="100%"></a>

# JDogo specification

**Half the tokens. Every value back.** · Current version: **2.3.2** · Website: **[jdogo.dev](https://jdogo.dev)**

The format specification for **JDogo**, a compact, lossless text format for structured data that costs about half the tokens of JSON when sent to a language model. This repository holds the rules and the shared test fixtures every implementation runs.

| Document | What it covers |
|---|---|
| [`SPEC_2.0.md`](SPEC_2.0.md) | The document format: one header, rows of values, column forms (steps, prefixes, suffixes, constants, dictionaries, nested objects), quoting and escapes. |
| [`SPEC_2.1.md`](SPEC_2.1.md) | The 2.1 rules: typed marker, standalone values, whitespace, numbers, text encoding, media types, the context wire format, MCP results and reading. Every rule cites the fixture or test that checks it. |
| [`SPEC_2.2.md`](SPEC_2.2.md) | The 2.2 rules: time columns (`+t`, `+t3`), UTC timestamps stored as differences, which writers use only when asked. |
| [`grammar/`](grammar) | EBNF grammar of the document format and a GBNF grammar for constrained generation with llama.cpp. |
| [`fixtures/`](fixtures) | Shared test fixtures, run by every implementation. See [`fixtures/README.md`](fixtures/README.md). |
| [`VERSIONING.md`](VERSIONING.md) | How the spec and the fixtures are versioned. |

## Implementations

| Language | Repository | Package |
|---|---|---|
| Java (reference) | [jdogo-dev/jdogo-java](https://github.com/jdogo-dev/jdogo-java) | [`dev.jdogo:jdogo-core` on Maven Central](https://central.sonatype.com/artifact/dev.jdogo/jdogo-core) |
| Python | [jdogo-dev/jdogo-python](https://github.com/jdogo-dev/jdogo-python) | [`jdogo` on PyPI](https://pypi.org/project/jdogo/) |
| TypeScript / JavaScript | [jdogo-dev/jdogo-js](https://github.com/jdogo-dev/jdogo-js) | [`jdogo` on npm](https://www.npmjs.com/package/jdogo) |

The three implementations write identical bytes for the same value. The fixtures here check that in each repository, and the [jdogo](https://github.com/jdogo-dev/jdogo) hub runs cross-language fuzzers that encode random values in each implementation and decode them in all three.

## Checking the spec

```bash
python3 scripts/check_spec_refs.py
python3 scripts/check_spec_refs.py --spec SPEC_2.2.md
```

It checks that every fixture file is valid JSON, that every rule cites at least one fixture or test, that each cited fixture case exists and is tagged with the rule it is cited for, and that no requirement (MUST, SHOULD, MAY) appears outside a numbered rule. In the jdogo repository, `--root .` also checks the cited tests.

## Changing the format

Want to implement JDogo in another language? Start with `SPEC_2.0.md`, `SPEC_2.1.md` and `SPEC_2.2.md`, then make your implementation pass every case in `fixtures/`: that is what the three official implementations do.

A change to the format starts here, as a pull request that changes the rule and adds or updates the fixtures that test it. The implementations then follow, each in its own pull request that pins the new spec version. See [`CONTRIBUTING.md`](CONTRIBUTING.md).

Website and playground: **[jdogo.dev](https://jdogo.dev)**.

## License

[Apache-2.0](LICENSE)
