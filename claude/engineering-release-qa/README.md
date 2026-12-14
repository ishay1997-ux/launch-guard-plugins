# `engineering-release-qa` (Claude Code Plugin v1.0.0)

פלאגין ייעודי ל-**Claude Code** למוכנות הנדסית לפני שחרור לפרודקשן: ארכיטקטורה ואיכות קוד (כולל כשלי AI/Vibe-Coding), כיסוי בדיקות (`Unit`/`Integration`/`E2E`), תקני אבטחה (`OWASP Web/API Top 10`, `ASVS`, `RLS`/`IDOR`, כותרות אבטחה, Cookies/CORS/CSRF, SSRF, Webhooks HMAC), **הגנה מבוטים ו-Rate Limiting** (`Turnstile`/`hCaptcha`/`reCAPTCHA`, Honeypot, חסימת Enumeration והצפת עלויות AI), ביצועים/תצפיתיות, מיגרציות (`Expand-Contract`), השוואת `.env.example`, `Smoke Test` ונוהל `Rollback`.

## שלבי עבודה, קלטים ופלטים (בקצרה)
| שלב | קלטים | פלטים (`.release-qa/`) |
| :--- | :--- | :--- |
| **0. `preflight`** | קוד הפרויקט + `.env.example` (לעולם לא `.env`) | `state.json`, `release-context.yaml`, `preflight.json` |
| **1A–1C. `research` + `interview`** | הגדרות `preflight` + שאלות מחקר וראיון (3–5 שאלות) | `research/standards-brief.md`, `standards-findings.json`, `interview-log.json` |
| **2. `scan`** | קוד מקור + מיגרציות + `static-release-scanner.py` + 4 סוכני Dual-Artifact | `raw/static-scan.json`, `reports/*.md`, `raw/*.json`, `release-manifest.json` |
| **3. `report-draft`** | `release-manifest.json` + `reports/*.md` + `release-report-template-he.md` | `release-readiness-report.md` (`REL-QA-XX`, מטריצת אבטחה ובוטים, `Smoke`, `Rollback`) |
| **4. `verify`** | `release-readiness-report.md` + `release-manifest.json` + בדיקות קריא-בלבד מאושרות | `report-lint.json`, `release-red-team-report.md` (`Go`/`Conditional Go`/`No-Go`/`Incomplete`) |
| **5. `apply` (באישור בלבד)** | דוח מאושר | סגירת `BLOCKER`/`HIGH` + לופ `scan -> verify` עד 0 חוסמים |

## אימות והפעלה ב-Claude Code
```bash
python3 tests/run-self-tests.py --root . --json
claude plugin validate .
claude --plugin-dir .
```
לאחר הטעינה הפעל `/engineering-release-qa:full` להרצה מלאה (או פקודה ממוקדת: `:audit`, `:scan`, `:verify`, `:apply`).

## התקנה ישירה מ-GitHub
```text
/plugin install engineering-release-qa --marketplace ishay1997-ux/launch-guard-plugins
```
