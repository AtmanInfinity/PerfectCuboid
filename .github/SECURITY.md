# Security Policy

## Scope

This repository is a static research compendium containing Lean 4 proofs, Python and C
computational scripts (`src/`), vendored PARI/GP scripts (`src/vendor/simon/`), repository
verification tooling (`tools/`), schemas, and datasets. It does not deploy any hosted backend
service, runtime agent server, or user authentication system.

Security-relevant issues in scope include:

- Memory safety or undefined behavior in C code (`src/lcert/lcert.c`).
- Arbitrary code execution, unsafe deserialization, or path traversal in repository scripts
  (`src/`, `tools/`).
- Supply-chain, checksum, or licensing integrity defects in vendored code, generated metadata,
  or CI workflows (`.github/workflows/`).
- Prompt-injection payloads or unauthorized external-file imports in reports or reviews
  (see [`docs/conventions/agent-citizenship.md`](../docs/conventions/agent-citizenship.md)).

## Reporting a Vulnerability

Please report suspected security vulnerabilities privately using GitHub Security Advisories:

- Open a private vulnerability report via the repository's **Security → Advisories** tab on
  GitHub (`https://github.com/AtmanInfinity/PerfectCuboid/security/advisories/new`).

For mathematical, computational, or data errors (non-security issues), please open a standard
public GitHub issue instead.

## Response Expectations

- Reports are acknowledged on a best-effort basis via the GitHub Security Advisory thread.
- Verified fixes are landed with regression tests and documented in [`CHANGELOG.md`](../CHANGELOG.md).
- Do not include credentials, private keys, or personal data in public issues or pull requests.
