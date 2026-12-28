# WLang native runtime 0.2

Five production-language toolchains are available in an experimental
trusted-local host. This is intentionally separate from the restricted ABI
0.1 interpreter. Native mode is not a sandbox or a browser port; never run an
untrusted webpage, module, manifest, or project with it. The host operator must
explicitly pass --trusted-local.

| Target | Backend | Baseline |
| --- | --- | --- |
| WC | GCC, Clang or cc | C17 |
| WCPP | G++, Clang++ or c++ | C++20 |
| WRS | rustc | Rust 2021 edition |
| WPY | host CPython | Installed Python version |
| WLUA | Lua | Installed Lua version |

The actual language compiler/interpreter accepts source, so language semantics
are not limited to a custom expression parser. Native compilation targets the
machine running the host; the Python and Lua engines interpret normally.
No WebAssembly intermediary is required. This is not a claim of complete
standard conformance testing, package manager integration or web API support.
C/C++ and Rust presently compile a single entry translation unit/crate; local
headers/modules may be used. Arbitrary link flags, dependency downloads, Cargo
projects, WMakefile and WCMAKE are not integrated.

## Commands

Check available engines:
```sh
python3 -m wlang native-status
```

Run a trusted program directly:
```sh
python3 -m wlang native-run WC examples/native-five/add.wc --stdin 7 --trusted-local
```

Run a trusted heterogeneous pipeline:
```sh
python3 -m wlang native-flow examples/native-five/wlang.json --input 5 --trusted-local
```

Expected result: 150. Every stage uses the actual installed toolchain.

## Process-level i64 pipeline ABI

The manifest has an abi string of wlang/native-flow/0.1 and an ordered stages
array. Each stage contains its name, language, and relative source path. The
host validates the complete manifest before execution. A stage reads exactly
one signed decimal i64 supplied on stdin and must emit one canonical signed
decimal i64 on stdout, optionally followed by one newline. Additional stdout,
out-of-range values, non-zero exit, excessive output and timeouts fail the flow.

This is process interoperability, not an in-process FFI or shared-memory ABI.
The initial reference ABI 0.1 typed-call mechanism remains available via
wlang run; the two execution modes are intentionally separate.

## Safety and limitations

No host permission sandbox is established by native mode. Programs can access
whatever the host account permits. Time and captured-output limits and temporary
build directories are for reliability, not security. Untrusted execution,
browser integration, resource/account isolation, native shared ABI and host web
interfaces are future work. Dependencies and user-supplied source are not
downloaded by the adapter. WLang invokes installed tools without shell expansion.
