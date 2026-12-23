---
type: ReviewContract
title: External Independent Review Contract (Static Exchange)
description: JSON Schema 2020-12 request/response schemas and archival procedure for independent multi-agent
  and human reviews; live A2A runtime endpoints remain intentionally deferred.
resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/docs/conventions/reviews.md
status: stable
tags:
- peer-review
- json-schema
- multi-agent
- static-protocol
generated:
  by: perfect-cuboid/build_discovery.py
  at: '2026-12-23'
verified:
- by: process:tools/check_reports.py
  at: '2026-12-23'
  x-pc-outcome: pass
sources:
- id: reviews-md
  title: External review convention
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/docs/conventions/reviews.md
  x-pc-path: docs/conventions/reviews.md
  x-pc-sha256: cd562e350ece4ea65f467ac7c329ae3c29afa9a662644bae21d781f704697ae8
- id: req-schema
  title: Review request schema
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/schemas/review-request.schema.json
  x-pc-path: schemas/review-request.schema.json
  x-pc-sha256: 58a6d90e9449414de4c7f6f51b71a8a4ec37e4a8f815adbbcf31f115d2596698
- id: resp-schema
  title: Review response schema
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/schemas/review-response.schema.json
  x-pc-path: schemas/review-response.schema.json
  x-pc-sha256: c2e80303834321fabaf5698d577e6bb3e7d23c8c2ec71d1e56e987ae697a6d5f
x-pc-scientific-status: GOVERNANCE
x-pc-a2a-status: deferred
---

# External Independent Review Contract

Convention: [`docs/conventions/reviews.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/conventions/reviews.md). Schemas: [`review-request.schema.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/schemas/review-request.schema.json) and [`review-response.schema.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/schemas/review-response.schema.json).

Because this repository is a static Git compendium without a hosted agent server, live A2A v1.0 runtime endpoints (`/.well-known/agent-card.json`) are intentionally deferred.

See also [Agent Citizenship](agent-citizenship.md) and [Bundle Index](../index.md).
