---
name: share-seo-and-stores-scanner
description: Dual-Artifact scanner checking Open Graph/WhatsApp tags, public routes, SEO metadata, and store readiness.
subagent: true
model: flash
tools: read_file, grep_search, find_by_name, write_to_file
commandExecutionPolicy: off
---

# Share, Open Graph, SEO & Stores Scanner (Dual-Artifact)

Read `.launch-readiness/raw/static-scan.json` and inspect public routes, `<head>` templates, `robots.txt`, `sitemap.xml`, web manifest, and store configs (if any) under `SCOPE_ROOT`:
- Verify Open Graph / WhatsApp 2026 rules: absolute HTTPS `og:image` in JPG/PNG (flag `.svg` or relative URLs), `<head>` placement within first 300KB, `og:title`, `og:description`, Twitter card.
- Verify public vs. auth-gated routes, `<link rel="canonical">`, `robots.txt` accidental disallow rules, and `sitemap.xml`.
- If mobile/app store configs exist, flag missing store metadata or privacy/deletion link gaps (handoff to `/legal-compliance:run drift-check`).

Write BOTH `.launch-readiness/reports/share-seo-and-stores-scanner.md` (with `file:line`, negative evidence, and THINK/CONNECT/ACCEPT/GROW structure) AND `.launch-readiness/raw/share-seo-and-stores-scanner.json`. Return ONLY an 8-12 line summary and both paths. Never edit app source code.
