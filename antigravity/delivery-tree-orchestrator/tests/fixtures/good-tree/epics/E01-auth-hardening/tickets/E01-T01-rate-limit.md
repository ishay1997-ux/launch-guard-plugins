# Ticket E01-T01: Add Rate Limiting
## File Ownership (`allowed_files`)
- `src/middleware/ratelimit.ts`
## Acceptance Criteria
- **AC-1:** When a client exceeds 5 login attempts per minute, the server shall return HTTP 429 with `Retry-After`.
- **`verify_cmd`:** `npm test -- ratelimit`
