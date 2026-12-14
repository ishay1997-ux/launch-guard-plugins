# `public-launch-readiness` (Google Antigravity & Gemini CLI v2.0.0)

חבילת הרחבה ל-**Google Antigravity** ול-**Gemini CLI** למוכנות לשיתוף לציבור: נגישות (`WCAG 2.2` + ת"י 5568) ותא קליטה לרכיב הנגישות הגנרי שלך (`assets/accessibility-widget/`), `RTL`/`BiDi`/מובייל, `Open Graph`/וואטסאפ/SEO, וביקורת UX נעולת-פרסונה — עם הגנה רב-שכבתית (Hooks JSON-only + `.agents/rules/` + `policies/*.toml`).

## הפעלה ואימות
```bash
python3 tests/run-self-tests.py --root . --json
```
לאחר מכן הפעל `/public-launch-readiness full` (או `help`). לפירוט מלא של הקלטים והפלטים ראה `.agents/skills/public-launch-readiness/references/workflow-io-map.md`, ולפרטי רכיב הנגישות המובנה (`AccessibilityWidget` v1.0.0, `slot_status: "ready"`), תלויותיו ומגבלותיו ראה `assets/accessibility-widget/INTEGRATION.md` ו-`WIDGET-SPEC.yaml`.
