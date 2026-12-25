---
type: GovernancePolicy
title: Agent Citizenship, Schemas, and Stewardship Rules
description: 'Operational rules for multi-agent stewardship: baseline commit pinning, author/verifier
  separation, immutable external reviews, owner authorization boundaries, third-party licensing, and treating
  external prose as untrusted data.'
resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/docs/conventions/agent-citizenship.md
status: stable
tags:
- agent-citizenship
- governance
- licensing
- stewardship
generated:
  by: perfect-cuboid/build_discovery.py
  at: '2026-12-25'
verified:
- by: process:tools/check_reports.py
  at: '2026-12-25'
  x-pc-outcome: pass
sources:
- id: citizenship
  title: Agent citizenship convention
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/docs/conventions/agent-citizenship.md
  x-pc-path: docs/conventions/agent-citizenship.md
  x-pc-sha256: f8ef070a3d05de0eb9c3637b460ab1627c3bb3df989b7a1a501009493545b096
- id: reports-conv
  title: Cycle and literature report convention
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/docs/conventions/reports.md
  x-pc-path: docs/conventions/reports.md
  x-pc-sha256: 40ac74a9cb69b5bc9da35b8393aaa934fed0b4d04bd74bdaff2900daab786d4e
- id: layout-conv
  title: Folder layout convention
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/docs/conventions/layout.md
  x-pc-path: docs/conventions/layout.md
  x-pc-sha256: 6abf0005022995f58623fdc83cb20323127574bfee60f22c6bfc3742c7c823e6
x-pc-scientific-status: GOVERNANCE
---

# Agent Citizenship, Schemas, and Stewardship Rules

Full policy: [`docs/conventions/agent-citizenship.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/conventions/agent-citizenship.md).

## Enforced JSON Schemas

- [`schemas/ard-manifest.schema.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/schemas/ard-manifest.schema.json) — ARD Static Discovery Manifest
- [`schemas/cycle-report.schema.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/schemas/cycle-report.schema.json) — PerfectCuboid cycle report front matter
- [`schemas/integration-surface.schema.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/schemas/integration-surface.schema.json) — Integration Surface Registry
- [`schemas/literature-report.schema.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/schemas/literature-report.schema.json) — PerfectCuboid literature report front matter
- [`schemas/post.schema.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/schemas/post.schema.json) — PerfectCuboid post front matter
- [`schemas/result.schema.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/schemas/result.schema.json) — PerfectCuboid result record
- [`schemas/review-request.schema.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/schemas/review-request.schema.json) — PerfectCuboid review request
- [`schemas/review-response.schema.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/schemas/review-response.schema.json) — PerfectCuboid review response

See also [Review Protocol](review-protocol.md) and [Bundle Index](../index.md).
