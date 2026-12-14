# Launch Readiness Standards & GitHub-Inspired Audit Rules (v2.0)

## 1. Accessibility — WCAG 2.2 (A/AA) & IS 5568
- Automated tools catch <35% of barriers; always pair static checks with code-level & manual verification of the **6 new WCAG 2.2 A/AA criteria**:
  1. `2.4.11 Focus Not Obscured (Minimum)`: Sticky headers, cookie banners, chat bubbles, or an accessibility widget MUST NOT cover keyboard-focused elements.
  2. `2.5.7 Dragging Movements`: Every drag action has a single-pointer click/tap alternative.
  3. `2.5.8 Target Size (Minimum)`: Interactive targets >= 24x24 CSS px (or adequate spacing).
  4. `3.2.6 Consistent Help`: Help/contact/accessibility links stay in a consistent relative order across pages.
  5. `3.3.7 Redundant Entry`: Do not force users to re-type already entered information in the same flow.
  6. `3.3.8 Accessible Authentication`: Never block password paste (`onPaste`), password managers, or cognitive-free login flows.
- Core fundamentals (distilled from `mgifford/accessibility-skills`): semantic landmarks (`<main>`, `<nav>`), skip-to-content link, logical heading hierarchy (`h1`->`h2`), meaningful `alt` (or `alt=""` for decorative), form `<label>` + error `aria-describedby`, `aria-live` for dynamic feedback, `prefers-reduced-motion`, light/dark contrast >= 4.5:1 (3:1 large text/UI).
- **Widget Boundary Rule:** An accessibility widget is a helpful user-preference overlay, NEVER legal or technical proof of WCAG 2.2 / IS 5568 compliance.

## 2. Hebrew RTL, BiDi & Mobile Layout (W3C / Modern CSS)
- Set `dir="rtl"` and `lang="he"` on `<html>` (never rely only on CSS `direction: rtl`).
- Isolate embedded Latin/brand/user strings inside Hebrew text with `<bdi>` (or `unicode-bidi: isolate`).
- Wrap phone numbers, URLs, emails, and code tokens with `dir="ltr"`; use `dir="auto"` on user-authored free-text inputs.
- Prefer CSS logical properties (`margin-inline-start`, `padding-inline-end`, `inset-inline-start`, `text-align: start`) and `:dir(rtl)` over physical `left`/`right`.
- Mirror directional arrows/chevrons in RTL (`scaleX(-1)`), but NEVER mirror clocks, checkmarks, media play buttons, or brand logos.
- Verify zero horizontal overflow (`overflow-x`) and readable tap targets at 360px-390px mobile viewports.

## 3. Open Graph, WhatsApp Previews, SEO & App Stores (2026)
- `og:image` MUST be an **absolute public HTTPS URL** in **JPG or PNG** (never relative paths, auth-gated routes, or **SVG**, which WhatsApp ignores).
- Recommended `og:image`: `1200x630` (`1.91:1`), min width `300px`, max ratio `4:1`, file size **< 600KB** (ideal 100-300KB).
- Place `og:title`, `og:description`, and a single `og:image` inside `<head>` within the **first 300KB of HTML**.
- SEO hygiene for public pages: unique `<title>` and `<meta name="description">`, `<link rel="canonical">`, `robots.txt` (verify public pages are not accidentally disallowed), `sitemap.xml`, and favicon/manifest.
- App Store / Google Play (when applicable): verify store metadata, screenshots, privacy policy URL consistency, and account-deletion link alignment with `/legal-compliance`.

## 4. Persona-Locked UX & Behavioral Scenarios (Inspired by `ux-audit` & `claude-design-auditor-skill`)
- Lock a concrete non-developer **User Persona** at the top of the UX report ("If you catch yourself thinking 'a developer would know...' — stop").
- Check all 6 behavioral risk scenarios in code/flows:
  1. **First Contact:** Clear value prop and primary CTA without prior context.
  2. **Interrupted Workflow:** Refresh/back mid-form preserves state or warns before data loss.
  3. **Wrong Turn Recovery:** Clear back/cancel path and human-readable 404/error screens.
  4. **Destructive Confidence:** Delete/send/publish/pay actions have clear confirmation, specific copy, and undo where possible.
  5. **Round-Trip Integrity (`A -> B -> A`):** Creating/editing on B updates A cleanly on return without stale empty states.
  6. **UI Psychology & States:** Check `Empty` / `Loading` / `Error` / `Success (Peak-End)` states, multi-step `Goal Gradient` progress bars (`aria-valuenow`), and `Overchoice Paradox` (avoid 4+ equal-weight sibling CTAs with no primary).

## 5. Actionable Recommendation Format & Verdict States
- Every `REQ-PUB-XX` requirement follows the 4-part precision format: **Observation** (`file:line`), **Impact/Dependency**, **Acceptance Criteria ("how we know it works/failed")**, and **Verification Method** (`static` / `live-browser` / `manual`).
- Audit Verdicts: `Pass` (0 `P0`, 0 `P1` blockers, live or manual plan complete) | `Conditional Pass` (0 `P0`, minor `P1`/`P2` documented) | `Fail` (>=1 `P0` blocker or linter failure) | `Incomplete` (missing scanner artifacts or unverified static-only assumption presented as live pass).
