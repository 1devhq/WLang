<div align="center">

# W L A N G

### The web should speak more than one language.

**A research project for a multilingual web runtime.**

[Website](https://1devhq.github.io/WLang/) · [Showcase](https://1devhq.github.io/WLang/showcase/) · [Architecture](#architecture) · [Languages](#language-catalog) · [Roadmap](#roadmap)

![Status](https://img.shields.io/badge/status-experimental-ecff70?style=flat-square&labelColor=14181d)
![Languages](https://img.shields.io/badge/catalog_targets-112-ecff70?style=flat-square&labelColor=14181d)
![Runtime](https://img.shields.io/badge/runtime-research-ecff70?style=flat-square&labelColor=14181d)
[![License: 1License 1.0](https://img.shields.io/badge/license-1License%201.0-ecff70?style=flat-square&labelColor=14181d)](LICENSE)

</div>

---

## One web. Many languages.

WLang explores making source languages first-class participants in web execution. Instead of requiring every source language to be translated into WebAssembly before deployment, WLang aims to support language-specific execution engines with a shared, capability-aware web interface and interoperability model. WebAssembly remains a supported format in its own right.

> **Project status:** v0.2 experimental CLI runtime. WC, WCPP, WRS, WPY and WLUA now have real installed-toolchain backends for trusted local source. WC and WPY also retain the restricted reference subsets. Native mode is not an untrusted-code sandbox; browser integration and web APIs are not implemented.

## Try native execution (v0.2)

Install GCC/G++, rustc, Python 3 and Lua (5.3+; 5.4 recommended), then run:

```sh
python3 -m wlang native-status
python3 -m wlang native-run WC examples/native-five/add.wc --stdin 7 --trusted-local
python3 -m wlang native-flow examples/native-five/wlang.json --input 5 --trusted-local
```

The five-language WC → WCPP → WRS → WPY → WLUA pipeline returns `150`, using actual compiler/interpreter processes without WASM. See [Native runtime 0.2](spec/NATIVE-0.2.md) for the stdio i64 protocol, capabilities and limitations.

**Only execute source you trust.** The explicit native flag does not sandbox programs. Full web integration is future work.

## Hello World website with WPY

```sh
python3 -m wlang serve examples/web-hello/hello.wpy --trusted-local
```

Open http://127.0.0.1:8000/. The loopback-only development server executes the trusted WPY source to generate HTML on each request. Python runs on the host, not natively inside the browser; the server is not suitable for public deployment.

[WPY local web server example source](examples/web-hello/hello.wpy)

Explore all five [Hello World showcase pages](https://1devhq.github.io/WLang/showcase/). Each includes the rendered native program result, its original source and a run command. A shared HTML/CSS template renders the native stdout as a website at build time. Regenerate the static showcase from the repository root with `python3 tools/generate_showcase.py`.

## Wrob browser

[Wrob](https://github.com/1devhq/Wrob) is the standalone research browser project, planned to use [Brow](https://github.com/1devhq/Brow), the native LLM-first GUI framework. The [initial Qt-based prototype](wrob/) remains available for reference; it includes tabs, navigation, and a restricted in-process WLang Lab. Full language support and automatic web-module execution are not implemented.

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

Five targets have executable trusted-local toolchain adapters: WC, WCPP, WRS, WPY and WLUA. WC and WPY also have restricted reference subsets. The remaining 80 language/instruction targets are planned; 20 filesystem targets and two virtual-memory backing targets are separate storage proposals. Naming is provisional.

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

### Storage format catalog

WLang proposes 20 filesystem targets and two virtual-memory backing targets. Filesystem adapters would interpret user-supplied virtual disk images inside a capability-controlled mount namespace; host filesystem access is not implied.

| Target | Filesystem or storage model | Role |
| --- | --- | --- |
| WFS | Web Filesystem | Native proposed image |
| WEXT4 | ext4 | Filesystem image adapter |
| WBTRFS | Btrfs | Filesystem image adapter |
| WXFS | XFS | Filesystem image adapter |
| WF2FS | F2FS | Filesystem image adapter |
| WBCACHEFS | bcachefs | Filesystem image adapter |
| WZFS | ZFS | Filesystem image adapter |
| WUFS | UFS | Filesystem image adapter |
| WHAMMER2 | HAMMER2 | Filesystem image adapter |
| WNTFS | NTFS | Filesystem image adapter |
| WREFS | ReFS | Filesystem image adapter |
| WAPFS | APFS | Filesystem image adapter |
| WHFS | HFS | Filesystem image adapter |
| WHFS+ | HFS+ | Filesystem image adapter |
| WHFSX | HFSX (case mode from volume metadata) | Filesystem image adapter |
| WHFSX+ | HFS Plus feature set with case-sensitive filenames (HFSX) | Case-sensitive compatibility profile |
| WEXFAT | exFAT | Filesystem image adapter |
| WFAT32 | FAT32 | Filesystem image adapter |
| WISO9660 | ISO 9660 | Filesystem image adapter |
| WSQUASHFS | SquashFS | Filesystem image adapter |
| WSWAP | Linux-style virtual swap | Virtual memory backing |
| WPAGINGFILE | Windows-style virtual paging file | Virtual memory backing |

**WHFSX** supports the HFSX disk format and detects the case mode from volume metadata. See [Apple TN1150](https://developer.apple.com/library/archive/technotes/tn/tn1150.html).

**WHFSX+** targets the HFS Plus feature set with mandatory case-sensitive filename comparison. It is a WLang compatibility profile of HFSX, not a new Apple on-disk format. Actual feature parity must be validated during implementation.

**WSWAP and WPAGINGFILE** are proposed backing stores for guest virtual memory, not filesystems. They must never mount, read or alter the actual host OS swap partition or paging file. All external filesystem formats are planned; writable support, feature coverage and image validation will require separate specifications.

## WHAMMER — Map editing subsystem

WHAMMER is a proposed independently implemented, Source-compatible level editing subsystem, not a programming language. It targets original and user-authorized maps, with VMF import/export, brush geometry, entity connections, an original editor UI, WFS storage, and an independent WebGPU viewport.

The goal is interoperability using public documentation and original test fixtures, without copying Valve SDK code, proprietary UI, game assets or maps. No Source engine or proprietary toolchain is bundled. See [WHAMMER proposal](spec/WHAMMER-0.1-PROPOSAL.md).

## WGODOT — Godot engine integration

WGODOT is a proposed optional engine integration, distinct from WGDSCRIPT, the standalone language adapter. Its goals include scenes and nodes, rendering, physics, resource loading through WFS, and controlled WLang interoperability. Godot's MIT license permits upstream reuse with required notices; any third-party dependency obligations must also be observed. A small host-side bridge has been committed; it can pass an ABI integer into a Godot node using an externally installed Godot 4 executable. Local protocol tests pass, but an actual engine run has not been verified locally. No engine is bundled, and the actual WGODOT port is deferred until the WLang language runtime and build tooling are ready.

See [WGODOT proposal](spec/WGODOT-0.1-PROPOSAL.md).

## Planned build tooling

| Target | Purpose |
| --- | --- |
| WMakefile | Makefile-style dependency graphs and build recipes for WLang projects |
| WCMAKE | CMake-compatible project configuration and generation research |
| WGCC | GCC-based compiler toolchain research for supported language targets |

These are future tooling targets, not implemented compilers or additional programming languages. Build recipes and compilers must run with host-granted capabilities; arbitrary guest shell execution is not implied.

## Roadmap

- [x] Publish initial execution, threat model and ABI specifications.
- [x] Implement restricted WC and WPY reference interpreters with capability checks.
- [x] Implement trusted-local WC, WCPP, WRS, WPY and WLUA toolchain adapters with a five-language i64 process pipeline.
- [ ] Add stronger process isolation and a sandboxed WRS adapter.
- [x] Demonstrate typed calls between WC and WPY.
- [ ] Add controlled web APIs and resource limits.
- [ ] Benchmark against comparable WASM and JavaScript implementations.
- [ ] Expand language coverage and investigate browser embedding.
- [ ] Specify, implement and validate the WFS virtual filesystem.
- [ ] Implement independent VMF import/export and WHAMMER map-editing primitives.
- [ ] Complete language targets and validate their semantics, interoperability, and isolation.
- [ ] Develop WMakefile, WCMAKE and WGCC once the language foundation is ready.
- [ ] Port WGODOT using WLang's mature language and build facilities; the current host bridge is only a preliminary experiment.

## Contributing

Research, feasibility discussions, threat modeling and reproducible experiments are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

---

<div align="center">

**WLang** · An experimental project by [1dev](https://github.com/1devhq)

</div>

## License

WLang's original material from this licensing update onward is provided under [1License 1.0](LICENSE), a custom source-available license permitting commercial use and independently licensed applications, requiring reciprocal licensing and source access for redistributed covered modifications, and prohibiting direct monetary sale of WLang itself and its forks.

Previously granted rights are not revoked: versions already received under GPLv2 remain available under that license. The [last pre-transition license](https://github.com/1devhq/WLang/blob/4e21f8c6e13ecb7eddc9848b2d46fecd44a522ff/LICENSE) is preserved in Git history. Third-party material, dependencies and notices retain their own licenses. 1License is not OSI-approved; legal review is recommended before distributing combined works.
