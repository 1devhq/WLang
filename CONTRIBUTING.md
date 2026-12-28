# Contributing to WLang

WLang is an early-stage research project. Contributions should distinguish implemented behavior, experimental results, and proposed ideas.

## Proposals

Describe the problem, proposed design, alternatives, security implications, and how success will be measured. Specify language and runtime assumptions.

## Experiments

Include setup instructions, versions, commands, expected results, and actual results. For performance claims, compare equivalent workloads and report the hardware and configuration.

## Security

Treat source modules as untrusted. Avoid unrestricted native execution in a web host. Document capability boundaries, memory ownership, quotas and known limitations.

## Getting started

Open a GitHub issue for a design discussion, or submit a focused pull request with documentation and reproducible tests where applicable. Please be constructive and respectful.

The website is static HTML in `docs/index.html`. The first reference runtime lives in `wlang/`; run `python3 -m unittest discover -s tests -v` before submitting changes.

## Licensing

New contributions to original WLang material are submitted under [1License 1.0](LICENSE). Contribute only material you have permission to provide under these terms; identify third-party material and preserve its original notices and licensing. Existing GPLv2 grants for previously distributed versions are not revoked.
