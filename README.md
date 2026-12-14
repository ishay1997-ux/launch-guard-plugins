# `launch-guard-plugins`

מערך מודולרי של **5 פלאגינים מרובי-סוכנים** לבדיקה, הקשחה והכנת מערכות תוכנה לשחרור לציבור — עבור **Claude Code** (`claude/`) ועבור **Google Antigravity & Gemini CLI** (`antigravity/`).

> **למה 5 פלאגינים מופרדים ולא פרומפט אחד ענק?**
> כל תחום דורש מומחיות, הרשאות ושערי בקרה שונים: בידוד מלא של סודות (`.env` לעולם לא נקרא), הפרדת תוצרים ל-**Dual-Artifact** (`Markdown` עשיר + `JSON` דטרמיניסטי), והפרדת **"מי שבונה לא בודק"** עם סוכני ביקורת ו-Red-Team שרצים ב-**Cold-Start (סשן נקי לחלוטין)** בלי הטיה.

---

## התקנה מהירה (גם לאדם וגם לסוכן AI שמקבל קישור לריפו)

אם שלחו לך קישור למאגר הזה וביקשו ממך להתקין אותו (או אם אתה סוכן AI ב-Claude Code / Antigravity / Gemini CLI), בצע לפי הסביבה שלך:

### 1. התקנה ב-Claude Code
מתוך תיקיית הריפו לאחר `git clone`, הרץ את סקריפט ההתקנה (או את פקודות ה-CLI ישירות):
```bash
# התקנת כל 5 הפלאגינים דרך ה-Marketplace המקומי שבמאגר
python3 install.py --runtime claude --plugins all --json

# או ישירות דרך Claude Code CLI (מתוך שורש הריפו):
claude plugin marketplace add .
claude plugin install legal-compliance@launch-guard-plugins
claude plugin install public-launch-readiness@launch-guard-plugins
claude plugin install engineering-release-qa@launch-guard-plugins
claude plugin install delivery-tree-orchestrator@launch-guard-plugins
claude plugin install plugin-builder@launch-guard-plugins

# טעינה חד-פעמית בלי התקנה גלובלית:
claude --plugin-dir ./claude/public-launch-readiness
```

### 2. התקנה ב-Google Antigravity (לפרויקט יעד בלי דריסת קבצים)
> **חשוב:** אל תעתיק ידנית את כל 5 תיקיות `antigravity/*` אחת על השנייה, כדי ש-`GEMINI.md`, `hooks.json` ו-`templates/` לא ידרסו זה את זה. השתמש בסקריפט המיזוג המובנה:
```bash
python3 install.py --runtime antigravity --target /path/to/your-project --plugins all --json
```
הסקריפט ממזג אוטומטית את `.agents/skills/`, `.agents/rules/`, `agents/`, `policies/`, `scripts/`, `hooks.json` ו-`GEMINI.md` לתוך פרויקט היעד בלי דריסות.

### 3. התקנה ב-Gemini CLI
```bash
python3 install.py --runtime gemini-cli --plugins all --json
# או ידנית לכל הרחבה:
gemini extensions link ./antigravity/legal-compliance
gemini extensions link ./antigravity/public-launch-readiness
gemini extensions link ./antigravity/engineering-release-qa
gemini extensions link ./antigravity/delivery-tree-orchestrator
gemini extensions link ./antigravity/plugin-builder
```

---

## מה מכיל הריפו? (5 פלאגינים + CI + אבטחה)

| # | פלאגין | גרסה | מה הוא בודק / מייצר | פקודה ב-Claude Code | פקודה ב-Antigravity / Gemini CLI |
| :-: | :--- | :---: | :--- | :--- | :--- |
| **1** | **`legal-compliance`** | `v11.0` | תיקון 13 לחוק הגנת הפרטיות, תקנות אבטחת מידע, חוק הספאם (30א), עוגיות/טרקרים, GDPR/CCPA/AI Act, טיוטות בעברית, ייצוא `.docx` לעו"ד ומזהי `LEG-XX` | `/legal-compliance:run` | `/legal-compliance` |
| **2** | **`public-launch-readiness`** | `v2.0` | נגישות (`WCAG 2.2` + ת"י 5568) + **תא קליטה מובנה לרכיב הנגישות הגנרי שלך** (`assets/accessibility-widget/`), עברית ב-`RTL`/`BiDi` ומובייל, `Open Graph`/וואטסאפ/SEO ו-UX נעול-פרסונה (`REQ-PUB-XX`) | `/public-launch-readiness:run` | `/public-launch-readiness` |
| **3** | **`engineering-release-qa`** | `v1.0` | ארכיטקטורה וכשלי AI coding, כיסוי בדיקות, אבטחת `OWASP`/`ASVS`/`RLS`, **הגנה מבוטים ו-Rate Limiting**, ביצועים, מיגרציות `Expand-Contract`, `.env.example`, `Smoke Test` ו-`Rollback` (`REL-QA-XX`) | `/engineering-release-qa:run` | `/engineering-release-qa` |
| **4** | **`delivery-tree-orchestrator`** | `v1.1` | שאיבה דטרמיניסטית (`ingest-upstream-outputs.py`) מכל 3 פלאגיני הביקורת ← `Master PRD` ← `Epic Spec` ← כרטיסים אטומיים ו-DAG עם בעלות קבצים בלעדית (BMad v7), 1–3 בודקים `Read-Only` ורטרוספקטיבה אינקרמנטלית | `/delivery-tree-orchestrator:run` | `/delivery-tree-orchestrator` |
| **5** | **`plugin-builder`** | `v4.0` | בנייה, שדרוג ואימות של פלאגינים חדשים עם Research Hard Gate, סקריפטי פיגום ואריזת Knowledge Pack נקי ל-NotebookLM | `/plugin-builder:run` | `/plugin-builder` |

### מבנה התיקיות במאגר
* `claude/` — 5 הפלאגינים ארוזים לפי מפרט Claude Code (`.claude-plugin/plugin.json`, `skills/run/SKILL.md`, `agents/`, `hooks/`, `scripts/`, `templates/`, `tests/`).
* `antigravity/` — 5 הפלאגינים ארוזים לפי מפרט Google Antigravity ו-Gemini CLI (`gemini-extension.json`, `.agents/skills/`, `.agents/rules/`, `policies/*.toml`, `hooks.json`, `agents/`, `scripts/`, `tests/`).
* `.claude-plugin/marketplace.json` — אינדקס Marketplace רשמי להתקנה ישירה ב-Claude Code.
* `install.py` — מתקין אוטומטי ללא תלויות חיצוניות (`Python 3 stdlib`).
* `.github/workflows/verify-plugins.yml` — צינור GitHub Actions שמריץ 82 בדיקות אוטומטיות בכל Push/PR.
* `SECURITY.md` & `LICENSE` — מדיניות אבטחה ורישיון MIT.

---

## סדר עבודה מומלץ בפרויקט + חיבור רכיב הנגישות

1. **אופציונלי — חיבור רכיב הנגישות הגנרי שלך (`public-launch-readiness`):**
   שים את קובצי רכיב הנגישות שלך בתיקייה `claude/public-launch-readiness/assets/accessibility-widget/` (או ב-`antigravity/...`) ועדכן את `WIDGET-SPEC.yaml` ל-`slot_status: "ready"` (ראה `assets/accessibility-widget/INTEGRATION.md`).
2. **הרצת 3 סריקות הביקורת על הפרויקט:**
   * `/legal-compliance:run full` ← מפיק `compliance/privacy-manifest.json`, `gap-analysis.md` (`LEG-XX`), טיוטות בעברית ו-`lawyer-review-pack.docx`.
   * `/public-launch-readiness:run full` ← מפיק `.launch-readiness/public-launch-prd.md` (`REQ-PUB-XX`).
   * `/engineering-release-qa:run full` ← מפיק `.release-qa/release-readiness-report.md` (`REL-QA-XX`).
3. **פירוק לעץ כרטיסים וביצוע מבוקר:**
   * `/delivery-tree-orchestrator:run full` ← שואב דטרמיניסטית את כל `LEG-*`, `REQ-PUB-*` ו-`REL-QA-*`, בונה `Master PRD` → `Epic Spec` → כרטיסים אטומיים, ומריץ בונה + 1–3 בודקים `Read-Only` בסשן נקי + רטרוספקטיבה בסוף כל אפיק.

---

## אבטחה ואימות אוטומטי
* **חסימת סודות רב-שכבתית:** כל פלאגין חוסם ברמת Hook + Rule + Policy קריאה של `.env*` (למעט `.env.example`/`.sample`/`.template`), `secrets/`, מפתחות פרטיים ודאמפים.
* **Cold-Start Red-Team:** סוכני ה-Red-Team והביקורת רצים ב-Read-Only מוחלט ובסשן חדש לחלוטין ללא היסטוריית שיחה קודמת, וקוראים ישירות את קובצי ההקשר, הריאיון, הלינט והדוחות מתוך הדיסק.
* **82 בדיקות אוטומטיות (Python stdlib בלבד):** רצות ב-CI וניתנות להרצה מקומית בכל פלאגין דרך `python3 tests/run-self-tests.py --root . --json`.
