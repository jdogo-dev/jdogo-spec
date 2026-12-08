<p align="center">
  <a href="https://jdogo.dev">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://jdogo.dev/assets/readme/hero-dark.svg">
      <source media="(prefers-color-scheme: light)" srcset="https://jdogo.dev/assets/readme/hero-light.svg">
      <img alt="JDogo: 67 tokens vs TOON 83 and JSON 121 for the same five records" src="https://jdogo.dev/assets/readme/hero.svg" width="100%">
    </picture>
  </a>
</p>

<p align="center">
  <a href="SPEC_2.3.md"><img src="https://raw.githubusercontent.com/jdogo-dev/jdogo/main/docs/images/readme/badges/spec.svg" alt="Spec 2.3.2"></a>
  <a href="SPEC_2.4.md"><img src="https://raw.githubusercontent.com/jdogo-dev/jdogo/main/docs/images/readme/badges/spec-24.svg" alt="MCP Spec 2.4"></a>
  <a href="fixtures/"><img src="https://raw.githubusercontent.com/jdogo-dev/jdogo/main/docs/images/readme/badges/fixtures.svg" alt="305 Conformance Fixtures"></a>
  <a href="LICENSE"><img src="https://raw.githubusercontent.com/jdogo-dev/jdogo/main/docs/images/readme/badges/license.svg" alt="Apache-2.0"></a>
  <a href="https://youtu.be/r4_eN3yPzdk"><img src="https://raw.githubusercontent.com/jdogo-dev/jdogo/main/docs/images/readme/badges/youtube.svg" alt="Watch Official Film"></a>
</p>

<p align="center">
  <strong>JDogo Format Specification & Conformance Suite</strong><br>
  The normative rules, grammars, and shared fixtures guaranteeing byte-identical encoding and exact decoding across 11 languages.
</p>

<p align="center">
  <a href="https://jdogo.dev/playground"><strong>Playground</strong></a> ·
  <a href="https://jdogo.dev/docs/format">Format Guide</a> ·
  <a href="https://jdogo.dev/benchmarks">Benchmarks</a> ·
  <a href="https://jdogo.dev/docs/sdks">All 11 Languages</a>
</p>


<p align="center">
  <a href="https://youtu.be/r4_eN3yPzdk">
    <img src="https://raw.githubusercontent.com/jdogo-dev/jdogo/main/docs/images/readme/launch-film-thumb.jpg" alt="Watch JDogo 3.0 Official Launch Film on YouTube (−53.6% tokens, smaller than Avro, zero code changes)" width="85%">
  </a><br>
  <sub><a href="https://youtu.be/r4_eN3yPzdk">▶ Watch the official JDogo 3.0 launch film on YouTube (1:47)</a></sub>
</p>

---

## Specification Documents

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://jdogo.dev/assets/readme/how-it-works-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://jdogo.dev/assets/readme/how-it-works-light.svg">
    <img alt="How JDogo works: JSON to column-compressed JDogo for LLMs and services" src="https://jdogo.dev/assets/readme/how-it-works.svg" width="100%">
  </picture>
</p>

| Document | Scope |
|---|---|
| [`SPEC_2.0.md`](SPEC_2.0.md) | Core document format: single header, value rows, column forms (steps, prefixes, suffixes, constants, dictionaries, nested objects), quoting & escapes. |
| [`SPEC_2.1.md`](SPEC_2.1.md) | Typed marker (`!JDOGO/2`), standalone values, whitespace, exact numbers, UTF-8, media types (`application/jdogo`), context wire format, and reader rules. |
| [`SPEC_2.2.md`](SPEC_2.2.md) | Time-delta columns (`+t` seconds, `+t3` milliseconds) for exact UTC timestamps. |
| [`SPEC_2.3.md`](SPEC_2.3.md) | **Current (2.3.2):** byte-identical compact output across all SDKs, model prompt layout, compute conditions, and **Section 8 expansion limits** (50M default). |
| [`SPEC_2.4.md`](SPEC_2.4.md) | Draft: MCP proxy rewriting rules (`@jdogo/mcp-proxy` & `jdogo-cli mcp proxy`, 74 recorded sessions). |
| [`grammar/`](grammar) | EBNF document grammar and GBNF grammar for constrained generation (`llama.cpp`). |
| [`fixtures/`](fixtures) | Shared JSON conformance vectors (`206` encode, `63` reader edge cases, `36` expansion-limit, `198` compute). |
| [`VERSIONING.md`](VERSIONING.md) | Spec and fixture versioning policy. |

---

## Official Implementations (All Spec 2.3.2)

Every SDK below passes the shared conformance suite byte-for-byte and is cross-fuzzed against every other SDK on every build in [jdogo-dev/jdogo](https://github.com/jdogo-dev/jdogo).

| Language | Repository | Package |
|---|---|---|
| **Java** (reference) | [jdogo-dev/jdogo-java](https://github.com/jdogo-dev/jdogo-java) | [`dev.jdogo:jdogo-core`](https://central.sonatype.com/artifact/dev.jdogo/jdogo-core) |
| **Kotlin** | [jdogo-dev/jdogo-java](https://github.com/jdogo-dev/jdogo-java/tree/main/jdogo-kotlin) | [`dev.jdogo:jdogo-kotlin`](https://central.sonatype.com/artifact/dev.jdogo/jdogo-kotlin) |
| **Python** | [jdogo-dev/jdogo-python](https://github.com/jdogo-dev/jdogo-python) | [`jdogo` on PyPI](https://pypi.org/project/jdogo/) |
| **TypeScript / JS** | [jdogo-dev/jdogo-js](https://github.com/jdogo-dev/jdogo-js) | [`jdogo` on npm](https://www.npmjs.com/package/jdogo) |
| **Go** | [jdogo-dev/jdogo-go](https://github.com/jdogo-dev/jdogo-go) | [`github.com/jdogo-dev/jdogo-go/v3`](https://pkg.go.dev/github.com/jdogo-dev/jdogo-go/v3) |
| **Rust** | [jdogo-dev/jdogo-rust](https://github.com/jdogo-dev/jdogo-rust) | [`jdogo` on crates.io](https://crates.io/crates/jdogo) |
| **C# / .NET** | [jdogo-dev/jdogo-csharp](https://github.com/jdogo-dev/jdogo-csharp) | [`JDogo` on NuGet](https://www.nuget.org/packages/JDogo) |
| **Dart / Flutter** | [jdogo-dev/jdogo-dart](https://github.com/jdogo-dev/jdogo-dart) | [`jdogo` on pub.dev](https://pub.dev/packages/jdogo) |
| **Swift** | [jdogo-dev/jdogo-swift](https://github.com/jdogo-dev/jdogo-swift) | [Swift Package Index](https://swiftpackageindex.com/jdogo-dev/jdogo-swift) |
| **PHP** | [jdogo-dev/jdogo-php](https://github.com/jdogo-dev/jdogo-php) | [`jdogo/jdogo` on Packagist](https://packagist.org/packages/jdogo/jdogo) |
| **Ruby** | [jdogo-dev/jdogo-ruby](https://github.com/jdogo-dev/jdogo-ruby) | [`jdogo` on RubyGems](https://rubygems.org/gems/jdogo) |

---

## Validating the Specification

```bash
python3 scripts/check_spec_refs.py
python3 scripts/check_spec_refs.py --spec SPEC_2.3.md
```

Building a new language port? Start with `SPEC_2.0.md` → `SPEC_2.3.md` and pass every vector in `fixtures/`. Format changes start here as a PR updating rules + fixtures; see [`CONTRIBUTING.md`](CONTRIBUTING.md).

## License

[Apache-2.0](LICENSE)
