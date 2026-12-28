# WFS 0.1 — Web Filesystem proposal

Status: design proposal, no implementation or stable binary format yet.

WFS is a portable filesystem image and mount abstraction for WLang, not a language. A `.wfs` image is intended to hold a directory tree, file contents and portable metadata. It is not intended to grant access to the device's real disk.

## Design goals

- A versioned image header, bounded directory metadata, file content extents and integrity verification.
- Deterministic UTF-8 relative paths and explicit regular-file/directory record types.
- Mount under an isolated virtual namespace, for example `/app/assets`.
- Share the same mount between modules only when host-granted capabilities authorize it.
- Default read-only images; optional copy-on-write overlay for authorized writes, with storage and operation quotas.
- Backends for memory and browser-managed persistent storage where available. Persistence is separate from image format and subject to browser origin/storage policies.

## Proposed host APIs

The eventual ABI may expose open, read, write, close, list, stat and mkdir operations through opaque handles. Capability and path checks must occur at the filesystem boundary. Image loading is a separate host operation.

## Validation and security

Treat images as untrusted data. Reject malformed records, out-of-range extents, oversized images, overlapping or inconsistent metadata, path traversal, duplicate normalized paths, missing parents and invalid names. The first format should exclude symbolic links, hard links, device nodes and executable metadata. Bound every allocation, operation and storage footprint. Mounting an image never executes its contents, alters host files or confers host shell access.

## Milestones

1. Define the actual wire format and test vectors.
2. Implement a read-only image builder and validator.
3. Add capability-checked mounting and file reads to the reference runtime.
4. Design transactional writable overlays and persistent backends.
5. Fuzz and review parser and virtual path handling prior to browser deployment.
