# Engineering QA, Industry Security, Bot Protection & Release Standards (v1.0)

## 1. Industry Application Security Standards (OWASP Top 10 Web, OWASP API Top 10, OWASP ASVS L2)
- **Access Control & Tenant Isolation (`BOLA` / `IDOR` / `BFLA` / `RLS`):**
  - Every state-changing or private-data endpoint MUST verify authentication AND resource ownership (`user_id` / `org_id` / role) server-side — never trust client-supplied IDs or hidden UI flags.
  - For Postgres / Supabase: verify `ENABLE ROW LEVEL SECURITY` on every public table and explicit `SELECT`/`INSERT`/`UPDATE`/`DELETE` policies; verify `service_role` keys are NEVER imported or bundled in client-side code.
- **Injection, Input Validation & Output Safety:**
  - Enforce strict server-side schema validation (e.g., Zod / Pydantic / Valibot) on all request bodies, query params, headers, and webhooks.
  - Parameterized queries/ORM bindings only; flag raw string interpolation in SQL, `dangerouslySetInnerHTML`, `innerHTML`, `eval()`, `new Function()`, and `shell=True` / unsanitized `child_process`.
  - File uploads: validate MIME + magic bytes + size limits + randomized storage keys; never serve user uploads inline from the app origin.
- **Transport, Security Headers, Cookies & CORS:**
  - Verify security headers (`Content-Security-Policy`, `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`, `X-Frame-Options` / `frame-ancestors`, `Referrer-Policy`, `Permissions-Policy`).
  - Session/Auth cookies MUST set `HttpOnly`, `Secure`, and `SameSite=Lax` (or `Strict`); enforce CSRF protection for cookie-authenticated mutations.
  - CORS: never combine wildcard `*` with `Access-Control-Allow-Credentials: true`.
- **SSRF, Webhooks & Supply Chain:**
  - Outbound user-supplied URL fetches must block private/link-local IP ranges (`127.0.0.0/8`, `169.254.169.254`, `10.0.0.0/8`, RFC1918) to prevent SSRF.
  - Incoming webhooks (Stripe, GitHub, Make, etc.) MUST verify cryptographic HMAC signatures with constant-time comparison (`timingSafeEqual`) + timestamp replay window.
  - Supply chain: committed lockfile (`package-lock.json` / `pnpm-lock.yaml` / `poetry.lock` / `uv.lock`), pinned critical dependencies, and vulnerability audit (`npm audit` / `pip-audit`).

## 2. Bot Protection, Rate Limiting & Anti-Abuse (Industry Baseline)
- **Multi-Layer Rate Limiting & Throttling:**
  - Enforce rate limits per **IP**, per **account/user ID**, and per **sensitive endpoint** — especially `/login`, `/signup`, `/forgot-password`, `/otp`, `/contact`, `/search`, file upload, and expensive **AI/LLM or SMS/email-triggering endpoints** (cost-exhaustion defense).
  - Return standard `429 Too Many Requests` with `Retry-After` header; ensure rate-limit store works across serverless/multi-instance deployments (e.g., Redis/Upstash/WAF, not only ephemeral in-memory maps).
- **Human Verification & Anti-Automation:**
  - Protect public forms, registration, password reset, and high-value anonymous endpoints with invisible/managed challenges (**Cloudflare Turnstile**, **hCaptcha**, or **reCAPTCHA**) verified **server-side** (never client-only).
  - Add low-friction **honeypot** fields + minimum form-fill timing checks on public lead/contact forms.
- **Credential Stuffing, Enumeration & Scraping Defense:**
  - Generic error responses on login and password-reset flows ("Invalid email or password" / "If an account exists...") to prevent **account enumeration**.
  - Progressive backoff / temporary lockout / MFA or step-up challenge after repeated failed logins.
  - Pagination caps (`max limit`), anti-scraping WAF/edge rules (Cloudflare / Vercel Firewall / AWS WAF), and separation of public vs. authenticated API endpoints.
- **No Absolute Security Claims:** Static inspection NEVER certifies "100% secure" or "penetration-test passed"; clearly distinguish code-verified facts (`file:line`) from runtime/WAF/infra controls that require live verification.

## 3. Code Quality & AI/Vibe-Coding Failure Patterns
- Flag silent error swallowing (`catch (e) {}` or returning HTTP 200 on failure), duplicated domain logic across modules, non-idempotent payment/order writes, missing `null`/`undefined`/empty-array guards, and async race conditions.

## 4. Automated Test Coverage Strategy
- Map the top critical user & system flows (Auth, Cross-Tenant Authorization, Money/Mutations, Edge/Failure Paths, Rate-Limit/Abuse paths) to existing `Unit`, `Integration`, and `E2E` tests.
- Flag flaky test patterns (`sleep`/hardcoded timers, shared mutable DB state, order-dependent tests) and missing negative/authorization test cases.

## 5. Performance, Observability, Data Migrations & Release Ops
- **Performance:** Flag `N+1` queries inside loops, unbounded `SELECT *` without pagination/limits, missing indexes on frequent filter/join keys, and heavy un-memoized client renders.
- **Observability:** Verify Error Boundary / error tracking (e.g., Sentry), structured logs with correlation/request IDs (strictly free of PII/passwords/tokens), `/health` endpoint, and production alerting.
- **DB Migrations (`Expand-Contract`):** Flag destructive or table-locking SQL (`DROP TABLE`, `DROP COLUMN`, `TRUNCATE`, `ADD COLUMN ... NOT NULL` without `DEFAULT`, breaking column type changes) that break zero-downtime deploy or rollback. Require a documented **Backup & Restore Drill**.
- **Environment & Rollback:** Cross-check all code env references against `.env.example` ONLY (never read `.env`). Define a concrete **5-minute Post-Deploy Smoke Test** and **Rollback Runbook** (code + schema compatibility + feature flags).
