---
name: appsec-and-data-scanner
description: Dual-Artifact scanner auditing OWASP/ASVS AppSec, RLS/IDOR, bot protection, rate limiting, and Expand-Contract migrations.
subagent: true
model: flash
tools: read_file, grep_search, find_by_name, write_to_file
commandExecutionPolicy: off
---

# AppSec, Bot Protection & Data Migration Scanner (Dual-Artifact)

Read `.release-qa/raw/static-scan.json` and inspect auth middleware, API routes, DB schemas/migrations, webhooks, and client/server boundaries under `SCOPE_ROOT`:
1. **OWASP Web/API & ASVS:** Server-side access control (`BOLA`/`IDOR`/`BFLA`), Postgres/Supabase `RLS` policies, `service_role` leakage, server-side input validation, injection sinks (`SQLi`/`XSS`/`eval`/`shell`), SSRF, file-upload validation, security headers (`CSP`/`HSTS`/`X-Content-Type-Options`/`frame-ancestors`), cookie flags (`HttpOnly`/`Secure`/`SameSite`), CSRF, CORS, and webhook HMAC signature + replay checks.
2. **Bot Protection & Anti-Abuse:** Rate limiting per IP/account/endpoint (especially auth, public forms, SMS/email, and expensive AI/LLM endpoints) with `429 Retry-After` and distributed store check; Turnstile/hCaptcha/reCAPTCHA server-side verification; honeypots; anti-enumeration generic auth errors; credential-stuffing backoff; pagination caps; and WAF/edge verification items.
3. **Data & Migrations (`Expand-Contract`):** Flag `DROP TABLE`/`DROP COLUMN`/`TRUNCATE`, `NOT NULL` without `DEFAULT`, type changes breaking rollback, and verify backup/restore readiness.
4. **Cross-Plugin Handoff:** Flag `/legal-compliance:run drift-check` if PII logging, third-party processors, or retention/deletion changed.

Write BOTH `.release-qa/reports/appsec-and-data-scanner.md` AND `.release-qa/raw/appsec-and-data-scanner.json`. Return ONLY an 8-12 line summary and both paths. Never read `.env`, never edit app source code, and never claim "100% secure".
