# WHAMMER 0.1 — Source-compatible map-editing subsystem

Status: proposal. No editor, renderer, or file-format compatibility is implemented.

WHAMMER is an independent map editing subsystem for WLang. The goal is to
load, create, edit and export original or user-authorized maps in a documented
Source 1-compatible VMF workflow without bundling the proprietary Source engine.

## Independent implementation

Use public format documentation, original test maps, and observable
interoperability behavior as references. Do not incorporate, translate or
reproduce Valve SDK code, game assets, map layouts or proprietary UI design.
Maintain a record of reference sources and use original test fixtures.
The Source SDK 2013 has its own license; compatibility is not a claim of
license exemption, endorsement or complete conformance.

## Proposed components

- Bounded VMF text parser and serializer, preserving unknown fields where safe.
- Original brush geometry representation, face editing, transforms and grids.
- Entity definitions, property editing and a bounded event/connection model.
- Independent viewport using WebGPU or an appropriate alternative.
- Original editor interface, original or user-authorized materials and assets.
- WFS project storage and capability-controlled WLang integration.
- Optional export validation with user-installed compatible tools; no bundled proprietary compiler.

Start with a VMF round-trip fixture and original brush geometry, then add
entity editing, interactive rendering and integration. A Source 1-compatible
map compiler, Source 2 support and full runtime simulation are separate
research tasks, not part of the first prototype.

## Validation

Treat imported map files as untrusted data. Bound input size, nesting,
geometry complexity, event counts and referenced assets. Do not automatically
execute scripts, commands, external tools, or untrusted entity properties.
Test original maps through parse, edit, serialize, and compatible import.

## References

- VMF overview: https://developer.valvesoftware.com/wiki/Valve_Map_Format
- SDK license (for understanding its scope, not incorporating SDK code):
  https://github.com/ValveSoftware/source-sdk-2013/blob/master/LICENSE
