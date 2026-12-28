# WLang ABI 0.1 — reference semantics

This specification describes the implemented research prototype, not an existing
browser ABI. WC and WPY are two deliberately small source subsets. Both are
parsed into a shared expression representation and evaluated directly by the
Python reference host; neither is compiled to WebAssembly, nor to native code.

## Modules and entry

The host supplies a JSON manifest with `abi: "wlang/0.1"`, a map of named
`modules`, and `entry: ["module", "function"]`. Each module declares
`language` (WC or WPY), a relative `source` file, `exports`, `imports` (other
module names), and `capabilities` (currently only `console`). The manifest is
host policy, not guest-supplied authority. Every identifier is ASCII
letters/digits/underscore, cannot begin with a digit, and cannot be reserved.

All cross-module calls are statically linked against their declared imports,
exported names and arity. Only exported functions can be invoked from outside a
module. Local calls can reach private functions. Imports are directional and
cycles are legal and limited at execution.

## Values and expressions

Every argument, variable, intermediate arithmetic result and return value is a
checked signed 64-bit integer. Boolean, float, pointer, string values and
implicit conversion are unsupported. Literal strings in `wcall` are names,
not guest values. Calls evaluate arguments left-to-right. Overflow and division
by zero trap. WC division truncates toward zero, with corresponding remainder;
WPY floor division and remainder preserve Python's rounding rule. Both
languages support addition, subtraction, multiplication, unary minus, grouping
and local calls.

WC syntax:
```c
int64_t add(int64_t a, int64_t b) {
    return a + b;
}
```
A function takes zero or more int64_t parameters and has exactly one return
expression. Decimal integer literals only (including signed minimum); no
preprocessor, pointers, declarations, loops, or statements beyond return.
This isn't ISO C conformance.

WPY syntax:
```python
def add(a: int, b: int) -> int:
    return a + b
```
Functions use ordinary int parameter and return annotations and one return
expression. No imports, attributes, defaults, decorators, dynamic evaluation,
general objects, or arbitrary Python statements. The int annotation means i64,
not Python's unbounded integer.

## Host and cross-language calls

`wcall("module", "function", arg1, arg2)` invokes an exported function via the
shared ABI. `emit(value)` writes one integer to a host-controlled console
sink, returns that integer, and requires the calling module's console
capability. Access is denied at link time and checked again during execution.

## Reference runtime limits

- Source per module: 16 KiB; manifest: 64 KiB.
- Modules: 32; functions per module: 64; parameters: 16.
- Expression depth: 32; expression nodes per function: 512.
- Default execution fuel: 10,000 evaluation/call steps per invocation.
- Default call depth: 32; runtime can choose a stricter maximum.
- WC token limit: 4096.

The host reads only declared regular source files inside the project directory.
No guest file, network, DOM, GPU, process or native-code capabilities exist.

## Threat model and limitations

The host, manifest and Python process are trusted. Source is treated as
untrusted input, validated against an allowlist, with no eval/exec, FFI, native
guest execution, or dynamic imports. This is not a production security sandbox:
there is no OS process isolation, parser/resource-exhaustion hardening audit,
concurrency isolation or browser embedding. Never expose it as an Internet
execution service without additional isolation, review and testing.
