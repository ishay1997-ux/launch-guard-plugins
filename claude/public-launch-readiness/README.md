# `public-launch-readiness` (Claude Code Plugin v2.0.0)

פלאגין ייעודי ל-**Claude Code** למוכנות לשיתוף לציבור: נגישות (`WCAG 2.2` + ת"י 5568) ותא קליטה מובנה לרכיב הנגישות הגנרי שלך (`assets/accessibility-widget/`), עברית ב-`RTL`/`BiDi` ומובייל, שיתוף (`Open Graph`/וואטסאפ 2026) ו-SEO/חנויות, וביקורת UX נעולת-פרסונה — עם הפקת **`.launch-readiness/public-launch-prd.md`**.

## שלבי עבודה, קלטים ופלטים (בקצרה)
| שלב | קלטים | פלטים (`.launch-readiness/`) |
| :--- | :--- | :--- |
| **0. `preflight`** | קוד הפרויקט + תא `assets/accessibility-widget/` | `state.json`, `launch-context.yaml`, `widget-slot-status.json` |
| **1A–1C. `research` + `interview`** | הגדרות `preflight` + שאלות מחקר וראיון (3–5 שאלות) | `research/standards-brief.md`, `standards-findings.json`, `interview-log.json` |
| **2. `scan`** | קוד מקור + `static-launch-scanner.py` + 4 סוכני Dual-Artifact | `raw/static-scan.json`, `reports/*.md`, `raw/*.json`, `launch-manifest.json` |
| **3. `prd-draft`** | `launch-manifest.json` + `reports/*.md` + `prd-template-he.md` | `public-launch-prd.md` (`REQ-PUB-XX`, `Acceptance Criteria`, בדיקה ידנית) |
| **4. `verify`** | `public-launch-prd.md` + `launch-manifest.json` | `prd-lint.json`, `launch-red-team-report.md` (`Pass`/`Conditional Pass`/`Fail`/`Incomplete`) |
| **5. `apply` (באישור בלבד)** | `public-launch-prd.md` מאושר + רכיב נגישות | הטמעת רכיב/תיקוני `P0/P1` + לופ `scan -> verify` |

## רכיב הנגישות הגנרי (`assets/accessibility-widget/`)
הפלאגין כולל כבר את רכיב הנגישות הגנרי ל-React (`AccessibilityWidget` v1.0.0, `slot_status: "ready"`). לפרטי אינטגרציה, `peer_dependencies`, סדר ייבוא CSS ומגבלות — קרא את `assets/accessibility-widget/INTEGRATION.md` ו-`WIDGET-SPEC.yaml`.

## אימות והפעלה ב-Claude Code
```bash
python3 tests/run-self-tests.py --root . --json
claude plugin validate .
claude --plugin-dir .
```
לאחר הטעינה הפעל `/public-launch-readiness:full` להרצה מלאה (או פקודה ממוקדת: `:audit`, `:scan`, `:verify`, `:apply`, `:attach-widget`).

## התקנה ישירה מ-GitHub
```text
/plugin install public-launch-readiness --marketplace ishay1997-ux/launch-guard-plugins
```
