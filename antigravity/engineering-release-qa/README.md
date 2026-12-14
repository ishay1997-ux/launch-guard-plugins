# `engineering-release-qa` (Google Antigravity & Gemini CLI v1.0.0)

חבילת הרחבה ל-**Google Antigravity** ול-**Gemini CLI** למוכנות הנדסית לפני שחרור לפרודקשן: איכות קוד, בדיקות אוטומטיות, אבטחה (`OWASP`/`ASVS`/`RLS`), **הגנה מבוטים ו-Rate Limiting**, ביצועים/תצפיתיות, מיגרציות `Expand-Contract`, `Smoke Test` ונוהל `Rollback` — עם הגנה רב-שכבתית (Hooks JSON-only + `.agents/rules/` + `policies/*.toml`).

## הפעלה ואימות
```bash
python3 tests/run-self-tests.py --root . --json
```
לאחר מכן הפעל `/engineering-release-qa full` (או `help`). לפירוט מלא של השלבים, הקלטים והפלטים ראה `.agents/skills/engineering-release-qa/references/workflow-io-map.md`.
