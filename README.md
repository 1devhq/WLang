<div align="center">

# W L A N G

### The web should speak more than one language.

**A research project for a multilingual web runtime.**

[Website](https://1devhq.github.io/WLang/) · [Architecture](#architecture) · [Languages](#language-catalog) · [Roadmap](#roadmap)

![Status](https://img.shields.io/badge/status-experimental-ecff70?style=flat-square&labelColor=14181d)
![Languages](https://img.shields.io/badge/catalog_targets-86-ecff70?style=flat-square&labelColor=14181d)
![Runtime](https://img.shields.io/badge/runtime-research-ecff70?style=flat-square&labelColor=14181d)

</div>

---

## One web. Many languages.

WLang explores making source languages first-class participants in web execution. Instead of requiring every source language to be translated into WebAssembly before deployment, WLang aims to support language-specific execution engines with a shared, capability-aware web interface and interoperability model. WebAssembly remains a supported format in its own right.

> **Project status:** v0.1 experimental CLI reference runtime. WC and WPY have executable, restricted expression subsets. No production sandbox, native compiler, browser integration, or performance guarantees are claimed.

## Try the first prototype

Requires Python 3.10+; no third-party packages.

```sh
git clone https://github.com/1devhq/WLang.git
cd WLang
python3 -m wlang check examples/mixed/wlang.json
python3 -m wlang run examples/mixed/wlang.json
python3 -m unittest discover -s tests -v
```

The mixed example calls WC from WPY, then WPY from WC. Its result is `43`.
The two frontends parse source into a shared, bounded interpreter without WASM or unrestricted guest execution. See [ABI 0.1](spec/ABI-0.1.md) for the implemented grammar, semantics, limits and threat model.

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

WC and WPY have experimental reference subsets. The remaining 83 language/instruction targets are planned; WFS is a separate proposed filesystem format. Naming is provisional.

| Language | Source | Language | Source |
| --- | --- | --- | --- |
| WC | C | WCPP | C++ |
| WRS | Rust | WPY | Python |
| WLUA | Lua | WGO | Go |
| WZIG | Zig | WASM | WebAssembly |
| WRUBY | Standard Ruby | WJAVA | Java |
| WC# | C# | WSWIFT | Swift |
| WKOTLIN | Kotlin | WD | D |
| WHASK | Haskell | WSCALA | Scala |
| WR | R | WFORTRAN | Fortran |
| WMATLAB | MATLAB | WGDSCRIPT | GDScript |
| WlinkS | Links Script | WBASH | Bash |
| WPSHELL | PowerShell | WCUDA | CUDA C/C++ |
| WGLSL | GLSL | WVHDL | VHDL |
| WCOBOL | COBOL | WFORTH | Forth |
| WHLSL | HLSL | WMSL | Metal Shading Language |
| WOPENCL-C | OpenCL C | WAWK | AWK |
| WSLANG | Slang (shader language) | WDART | Dart |
| WJULIA | Julia | WOCAML | OCaml |
| WELIXIR | Elixir | WERLANG | Erlang |
| WF# | F# | WNIM | Nim |
| WODIN | Odin | WV | V |
| WADA | Ada | WPASCAL | Pascal |
| WZSH | Zsh | WFISH | Fish |
| WPERL | Perl | WTCL | Tcl |
| WPHP | PHP | WSQL | SQL |
| WPROLOG | Prolog | WLISP | Common Lisp |
| WSCHEME | Scheme | WVERILOG | Verilog |
| WSV | SystemVerilog | WWGSL | WGSL |
| WISPC | ISPC | WBF | Brainfuck |
| WBIN | Binary instructions | WWS | Whitespace |
| WPI | Piet | WNASM | x86 Assembly |
| WARMASM | ARM Assembly | WRVASM | RISC-V Assembly |
| WOBJ-C | Objective-C | WOBJC++ | Objective-C++ |
| WCRYSTAL | Crystal | WBASIC | BASIC |
| WZ80 | Z80 Assembly | WAPL | APL |
| WJ | J | WQ | q |
| WGROOVY | Groovy | WCLJ | Clojure |
| WOC | Oberon | WSOL | Solidity |
| WRED | Red | WCHAR | ChaiScript |
| WSMALLTALK | Smalltalk | WLOGO | Logo |
| WROCKSTAR | Rockstar | WMALBOLGE | Malbolge |
| WBEFUNGE | Befunge | WCHEF | Chef |
| WLOLCODE | LOLCODE |  |  |

### Specialized execution domains

- **Shell and automation:** WBASH, WPSHELL, WAWK, WZSH and WFISH. Shell adapters must expose capability-controlled virtual environments rather than unrestricted access to the host shell.
- **GPU compute:** WCUDA and WOPENCL-C. Explore portable GPU backends, with clearly documented device, compiler and feature limitations.
- **Shaders:** WGLSL, WHLSL, WMSL, WSLANG and WWGSL. Research graphics and compute shader translation to compatible web GPU interfaces; native graphics APIs are not automatically available in browsers.
- **Hardware description:** WVHDL, WVERILOG and WSV. Explore bounded HDL simulation, distinct from CPU application execution or physical hardware synthesis.
- **Business and stack languages:** WCOBOL and WFORTH.
- **Databases:** WSQL. Explore local, capability-controlled SQL execution and typed data interoperability.
- **Parallel computing:** WISPC. Explore bounded data-parallel execution.
- **Binary instructions and assembly:** WBIN, WNASM, WARMASM, WRVASM and WZ80. Requires an explicitly defined ISA and isolated execution model; never unrestricted native host execution.
- **Esoteric languages:** WBF, WWS and WPI. Explore bounded interpreters, including Whitespace source and Piet image programs.
- **Existing web languages:** JavaScript and TypeScript interoperability is a goal, but WJS and WTS are not separate WLang catalog entries.

These are catalog additions, not implemented adapters or compatibility promises.

## WFS — Web Filesystem

WFS is a proposed literal filesystem image format and virtual filesystem subsystem, not a programming language. It would let a web application carry a mountable hierarchy of files and directories, shared across authorized WLang modules.

- Proposed `.wfs` portable image format.
- Read-only base mounts; optional quota-limited copy-on-write overlays.
- File/directory operations through the capability-controlled shared host ABI.
- Browser persistence through approved storage backends where available, never unrestricted host disk access.
- No automatic execution of files inside images.

See [WFS 0.1 proposal](spec/WFS-0.1-PROPOSAL.md). WFS is not implemented.

## Roadmap

- [x] Publish initial execution, threat model and ABI specifications.
- [x] Implement restricted WC and WPY reference interpreters with capability checks.
- [ ] Add stronger process isolation and a WRS adapter.
- [x] Demonstrate typed calls between WC and WPY.
- [ ] Add controlled web APIs and resource limits.
- [ ] Benchmark against comparable WASM and JavaScript implementations.
- [ ] Expand language coverage and investigate browser embedding.
- [ ] Specify, implement and validate the WFS virtual filesystem.

## Contributing

Research, feasibility discussions, threat modeling and reproducible experiments are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

---

<div align="center">

**WLang** · An experimental project by [1dev](https://github.com/1devhq)

</div>
