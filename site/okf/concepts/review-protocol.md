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
  at: '2026-12-28'
verified:
- by: process:tools/check_reports.py
  at: '2026-12-28'
  x-pc-outcome: pass
sources:
- id: reviews-md
  title: External review convention
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/docs/conventions/reviews.md
  x-pc-path: docs/conventions/reviews.md
  x-pc-sha256: f86bb0bfb7d916a909052b3540081a77ff465983be9da774fc0056a9201b8dc2
- id: req-schema
  title: Review request schema
  resource: https://raw.githubusercontent.com/AtmanInfinity/PerfectCuboid/main/schemas/review-request.schema.json
  x-pc-path: schemas/review-request.schema.json
  x-pc-sha256: 3f86ed7d8be6a5f99bf1f443d551c6fdc528f5a4f8b6a74e7ec832c238efd809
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
