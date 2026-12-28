# WGODOT 0.1 — Godot engine integration proposal

Status: full engine port deferred. No Godot source or binary is included. A small optional host-side bridge has been committed; it passes one checked integer to a Godot node via an external executable. Local protocol tests pass; real-engine CI is configured but not yet validated here.

WGODOT targets an integration of the Godot engine's scene, node, rendering,
physics, input and resource systems into the WLang environment. WGDSCRIPT is
a separate language adapter; it may eventually be used independently of
the engine, while WGODOT exposes engine functionality to WLang modules.

## Development order

Finish the WLang language runtime and its planned build tooling before attempting the full WGODOT port. Prefer implementing integration in WLang's own supported languages once they are sufficiently complete. The preliminary Python host bridge is only an experiment, not the intended final architecture.

## Planned integration

- Start with a version-pinned upstream Godot engine integration and a simple
  original scene.
- Define capability-controlled lifecycle and scene/node handles for WLang
  modules, explicit memory ownership, and typed cross-language calls.
- Investigate Godot resource loading through WFS, renderer integration,
  input events, and physics stepping.
- Keep the engine adapter optional and distinct from the WGDSCRIPT runtime.
- Evaluate a supported browser embedding backend and separately investigate
  alternatives that do not depend on WebAssembly. Do not claim that a
  WASM-free browser port exists.

## Licensing and safety

Godot is MIT-licensed. Any future reuse or distribution of upstream engine
code must preserve applicable copyright and license notices and account
for third-party dependencies. Do not redistribute unrelated games, game
assets, or trademarks as if they were part of WLang.

Public reference: https://godotengine.org/license/

Do not grant imported projects unrestricted host file, process, or network
access. Define explicit capability boundaries and review the engine integration
before running untrusted projects.
