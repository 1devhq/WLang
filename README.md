<div align="center">

# W L A N G

### The web should speak more than one language.

**A research project for a multilingual web runtime.**

[Website](https://1devhq.github.io/WLang/) · [Architecture](#architecture) · [Languages](#language-catalog) · [Roadmap](#roadmap)

![Status](https://img.shields.io/badge/status-experimental-ecff70?style=flat-square&labelColor=14181d)
![Languages](https://img.shields.io/badge/planned_languages-21-ecff70?style=flat-square&labelColor=14181d)
![Runtime](https://img.shields.io/badge/runtime-research-ecff70?style=flat-square&labelColor=14181d)

</div>

---

## One web. Many languages.

WLang explores making source languages first-class participants in web execution. Instead of requiring every source language to be translated into WebAssembly before deployment, WLang aims to support language-specific execution engines with a shared, capability-aware web interface and interoperability model. WebAssembly remains a supported format in its own right.

> **Project status:** concept and architecture research. No working runtime, production browser integration, performance guarantees, or working language adapters are claimed yet.

## Architecture

```mermaid
flowchart TD
    A[Web source modules] --> B[Module loader and policy]
    B --> C[Language-specific engines]
    B --> D[WebAssembly engine]
    C --> E[Shared web ABI]
    D --> E
    E --> F[Capability-controlled host APIs]
    F --> G[DOM / Graphics / Storage / Network]
```

- **Execution:** language-appropriate compilation, JIT or interpretation.
- **Interoperability:** explicit types, ownership and cross-language calls.
- **Isolation:** capability-based host interfaces, memory isolation and resource budgets.
- **Integration:** prototype embedding first; browser integration is a longer-term research goal.

## Language catalog

All entries are planned. Naming is provisional.

| Language | Source | Language | Source |
| --- | --- | --- | --- |
| WC | C | WJAVA | Java |
| WCPP | C++ | WC# | C# |
| WRS | Rust | WSWIFT | Swift |
| WPY | Python | WKOTLIN | Kotlin |
| WLUA | Lua | WD | D |
| WGO | Go | WHASK | Haskell |
| WZIG | Zig | WSCALA | Scala |
| WASM | WebAssembly | WR | R |
| WRUBY | Standard Ruby | WFORTRAN | Fortran |
| WGDSCRIPT | GDScript | WMATLAB | MATLAB |
| WlinkS | Links Script | | |

## Roadmap

- [ ] Publish initial execution, threat model and ABI specifications.
- [ ] Implement a sandboxed host and minimal WC / WRS / WPY adapters.
- [ ] Demonstrate typed calls between languages.
- [ ] Add controlled web APIs and resource limits.
- [ ] Benchmark against comparable WASM and JavaScript implementations.
- [ ] Expand language coverage and investigate browser embedding.

## Contributing

Research, feasibility discussions, threat modeling and reproducible experiments are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

---

<div align="center">

**WLang** · An experimental project by [1dev](https://github.com/1devhq)

</div>
