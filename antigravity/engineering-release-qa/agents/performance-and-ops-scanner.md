---
name: performance-and-ops-scanner
description: Dual-Artifact scanner auditing query performance, observability, .env.example drift, Smoke Test, and Rollback.
subagent: true
model: flash
tools: read_file, grep_search, find_by_name, write_to_file
commandExecutionPolicy: off
---

# Performance, Observability & Release Ops Scanner (Dual-Artifact)

Read `.release-qa/raw/static-scan.json` and inspect queries, API handlers, logging/monitoring setup, `.env.example`, and deployment configs under `SCOPE_ROOT`:
- **Performance:** Flag `N+1` queries in loops, unbounded queries without pagination/limit, missing index cues, and heavy render/network bottlenecks.
- **Observability:** Check Error Boundary / error tracker integration, structured logs with request correlation IDs (flagging any PII/secret logging), `/health` endpoint, and alerting readiness.
- **Release Ops:** Review `missing_from_env_example` drift (never read `.env`), feature-flag/gradual rollout readiness, build a concrete **5-minute Post-Deploy Smoke Test**, and draft a **Rollback Runbook** (accounting for DB migration backward compatibility).

Write BOTH `.release-qa/reports/performance-and-ops-scanner.md` AND `.release-qa/raw/performance-and-ops-scanner.json`. Return ONLY an 8-12 line summary and both paths. Never edit app source code or run shell commands.
