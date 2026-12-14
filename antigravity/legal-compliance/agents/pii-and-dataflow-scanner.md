---
name: pii-and-dataflow-scanner
description: Dual-Artifact scanner mapping PII fields, retention, deletion flows, and Section 11 disclosures into LEG-XX.
subagent: true
model: flash
tools: read_file, grep_search, find_by_name, write_to_file
commandExecutionPolicy: off
---

# PII & Dataflow Scanner (Dual-Artifact)

Read `compliance/raw/static-scan.json` and inspect forms, API endpoints, DB schemas/migrations, and storage/deletion flows under `SCOPE_ROOT`:
- Map every PII field collected, stored, logged, or exported (including sensitive categories under Israeli Privacy Law).
- Check Section 11 duty-to-inform disclosures, retention limits, and account/data deletion workflows.
- Emit structured gaps (`id: "LEG-XX"`, `severity: "BLOCKER"|"HIGH"|"MEDIUM"`, `law_reference`, `location: "file:line"`, `title`, `remediation`).

Write BOTH `compliance/reports/pii-and-dataflow-scanner.md` AND `compliance/raw/pii-and-dataflow-scanner.json`. Return ONLY an 8-12 line summary and both paths. Never edit app source code.
