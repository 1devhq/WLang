# Wrob

**Wrob 0.1.0 — Historical Qt-based prototype.**

The standalone [Wrob repository](https://github.com/1devhq/Wrob) is the planned home of the Brow-based successor.

Wrob is an independent desktop browser written in C++17. It embeds Chromium
through Qt WebEngine instead of relying on a system browser, JavaScript-based
application shell, or a fork of Google Chrome. The browser has its own native UI.

## Build and run

Requires CMake 3.21+, a C++17 compiler, and Qt 6.8+ with Widgets and WebEngineWidgets.
On Arch-based systems such as CachyOS:

```sh
sudo pacman -S --needed base-devel cmake ninja qt6-base qt6-webengine
git clone https://github.com/1devhq/WLang.git
cd WLang
cmake -S wrob -B wrob/build -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build wrob/build
ctest --test-dir wrob/build --output-on-failure
./wrob/build/wrob
```

Optional local installation (no root needed if the prefix is writable):

```sh
cmake --install wrob/build --prefix "$HOME/.local"
```

Run `./wrob/build/wrob --smoke-test` on an ordinary desktop environment to
verify that Chromium renders a local HTML document. Do not disable Chromium's
sandbox to make this test pass.

## Browser features

- Chromium HTML/CSS/JavaScript/WASM rendering and network stack.
- Native tab bar, search/address bar, back/forward/reload, local start page.
- User-initiated new windows open in tabs, downloads require a save location.
- Private, session-only browser profile; no persistent browser history or cookies.
- Web permission requests are denied in this prototype, and certificate errors
  are rejected. Chromium's normal sandbox is not disabled.
- Keyboard shortcuts: Ctrl+L, Ctrl+T, Ctrl+W, Ctrl+R, Ctrl++/-, Ctrl+0.

## WLang Lab

Click **WLang Lab** to run an editable sample in the browser application's own
C++ process. No JavaScript or WebAssembly is involved in this evaluator; the
regular Chromium renderer still supports the usual web standards.

| Target | Prototype syntax |
|---|---|
| WC | `main(void)`, `puts("text")`, or `printf("%d\n", expression)` |
| WCPP | `main()`, `std::cout << expression << '\n'` or `std::endl` |
| WRS | `fn main()`, `println!("text")` or `println!("{}", expression)` |
| WPY | `print(expression)` |
| WLUA | `print(expression)` |

Expressions support string literals or bounded integers with addition,
subtraction, multiplication, unary signs and parentheses as appropriate for
each output function. A source limit, expression depth limit, checked integer
bounds and strict grammar prevent arbitrary host calls. Unsupported syntax
fails rather than falling through to a native compiler, shell, JavaScript
or WASM.

This is an intentionally narrow interpreter, not complete C, C++, Rust,
Python or Lua. It does **not** run arbitrary code from web pages; websites
cannot call this evaluator. The native WLang Lab currently executes in the
browser application (not inside Chromium's renderer). Its text output is
rendered in the lab. The existing WLang CLI's trusted compiler backends
remain separate.

## Future architecture

1. Expand and formalize the language engines and shared WLang ABI.
2. Define a capability-controlled web interface and isolate untrusted programs
   in dedicated, resource-bounded sandboxes.
3. Add explicit WLang document/module loading and secure origin policies.
4. Evaluate renderer-process integration via a maintained Chromium embedding
   interface or a downstream engine patch. Qt WebEngine is currently unmodified.

Wrob is an experimental browser, not a hardened daily driver. Keep Chromium
and Qt packages current and do not trust it with sensitive browsing yet.

Source licensing: [1License 1.0 and third-party notices](LICENSE-NOTICE.md).
