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

## External filesystem and memory backing research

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

