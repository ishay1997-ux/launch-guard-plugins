<div align="center">

# `launch-guard-plugins`

**מערך מודולרי של 5 פלאגינים מרובי-סוכנים לבדיקה, הקשחה והכנת מערכות תוכנה לשחרור לציבור — עבור Claude Code, Google Antigravity ו-Gemini CLI.**

[![Verify All Plugins](https://github.com/ishay1997-ux/launch-guard-plugins/actions/workflows/verify-plugins.yml/badge.svg)](https://github.com/ishay1997-ux/launch-guard-plugins/actions/workflows/verify-plugins.yml)
[![Plugins](https://img.shields.io/badge/plugins-5-2563eb)](#מה-מכיל-הריפו)
[![Self-Tests](https://img.shields.io/badge/self--tests-82%2F82%20passing-10b981)](#אבטחה-ואימות-אוטומטי)
[![Dependencies](https://img.shields.io/badge/python-3%20stdlib%20only-334155)](#אבטחה-ואימות-אוטומטי)
[![License: MIT](https://img.shields.io/badge/license-MIT-eab308)](LICENSE)

[English (README.md)](README.md) · **עברית**

</div>

---

> **למה 5 פלאגינים מופרדים ולא פרומפט אחד ענק?**  
> כל תחום דורש מומחיות, הרשאות ושערי בקרה שונים: בידוד מלא של סודות (`.env` לעולם לא נקרא), הפרדת תוצרים ל-**Dual-Artifact** (`Markdown` עשיר + `JSON` דטרמיניסטי), והפרדת **"מי שבונה לא בודק"** עם סוכני ביקורת ו-Red-Team שרצים ב-**Cold-Start (סשן נקי לחלוטין)** בלי הטיה.

```mermaid
flowchart LR
    A["1. legal-compliance<br/>(LEG-XX)"] --> D["4. delivery-tree-orchestrator<br/>(:launch-all / Master PRD -> DAG)"]
    B["2. public-launch-readiness<br/>(REQ-PUB-XX + רכיב נגישות)"] --> D
    C["3. engineering-release-qa<br/>(REL-QA-XX)"] --> D
    D --> E["בודקים ב-Read-Only (1-3)<br/>ושער רטרוספקטיבה"]
    F["5. plugin-builder<br/>(פיגום, אימות ואריזה)"] -.-> A
    F -.-> B
    F -.-> C
```

---

## התקנה מהירה (גם לאדם וגם לסוכן AI שמקבל קישור לריפו)

אם שלחו לך קישור למאגר הזה וביקשו ממך להתקין אותו (או אם אתה סוכן AI ב-Claude Code / Antigravity / Gemini CLI), בצע לפי הסביבה שלך (סוכני AI פועלים לפי [`CLAUDE.md`](CLAUDE.md) וסקריפט [`install.py`](install.py)):

### 1. התקנה ב-Claude Code (כל הפלאגינים או בחירה של פלאגין/ים ספציפיים)
**אפשרות א׳ — ישירות מ-GitHub (בלי `git clone` בכלל):**
```bash
# 1. הוספת ה-Marketplace (חד-פעמי):
claude plugin marketplace add ishay1997-ux/launch-guard-plugins

# 2. התקנת כל 5 הפלאגינים או רק חלק (למשל 2 מתוכם):
claude plugin install legal-compliance@launch-guard-plugins
claude plugin install public-launch-readiness@launch-guard-plugins
claude plugin install engineering-release-qa@launch-guard-plugins
claude plugin install delivery-tree-orchestrator@launch-guard-plugins
claude plugin install plugin-builder@launch-guard-plugins

# או מתוך צ'אט Claude Code בפקודה אחת לכל פלאגין:
# /plugin install public-launch-readiness --marketplace ishay1997-ux/launch-guard-plugins
```

**אפשרות ב׳ — מתוך הריפו המקומי עם `install.py`:**
```bash
# התקנת כל 5 הפלאגינים:
python3 install.py --runtime claude --plugins all --json

# או התקנה סלקטיבית של פלאגינים בודדים (למשל רק 2):
python3 install.py --runtime claude --plugins legal-compliance,public-launch-readiness --json

# טעינה חד-פעמית בלי התקנה גלובלית:
claude --plugin-dir ./claude/public-launch-readiness
```

### 2. התקנה ב-Google Antigravity (גלובלית לכל המחשב או לפרויקט ספציפי)
> **חשוב:** אל תעתיק ידנית את תיקיות `antigravity/*` אחת על השנייה, כדי ש-`GEMINI.md`, `hooks.json` ו-`templates/` לא ידרסו זה את זה.

**א. התקנה גלובלית ב-Antigravity (מומלץ — זמין בכל הפרויקטים תחת `~/.gemini/config/plugins/`):**
```bash
python3 install.py --runtime antigravity-global --plugins all --json
```
הסקריפט אורז את 5 הפלאגינים בפורמט המקורי של Antigravity (`plugin.json`, `skills/`, `agents/`, `rules/AGENTS.md`, `hooks.json`, `scripts/`, `assets/`) כולל פקודת `/launch-all`.

**ב. התקנה לתוך פרויקט יעד ספציפי (`.agents/` + `GEMINI.md`):**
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

## מה מכיל הריפו?

| # | פלאגין | גרסה | מה הוא בודק / מייצר | פקודה ב-Claude Code | פקודה ב-Antigravity / Gemini CLI |
| :-: | :--- | :---: | :--- | :--- | :--- |
| **1** | **[`legal-compliance`](claude/legal-compliance/)** | `v11.1.0` | תיקון 13 לחוק הגנת הפרטיות, תקנות אבטחת מידע, חוק הספאם (30א), עוגיות/טרקרים, GDPR/CCPA/AI Act, טיוטות בעברית, ייצוא `.docx` לעו"ד ומזהי `LEG-XX` | `/legal-compliance:full` (`audit`, `scan`, `draft`, `verify`, `drift-check`) | `/legal-compliance` |
| **2** | **[`public-launch-readiness`](claude/public-launch-readiness/)** | `v2.1.0` | נגישות (`WCAG 2.2` + ת"י 5568) + **רכיב הנגישות הגנרי ל-React מובנה** (`assets/accessibility-widget/`), עברית ב-`RTL`/`BiDi` ומובייל, `Open Graph`/וואטסאפ/SEO ו-UX נעול-פרסונה (`REQ-PUB-XX`) | `/public-launch-readiness:full` (`audit`, `scan`, `verify`, `apply`, `attach-widget`) | `/public-launch-readiness` |
| **3** | **[`engineering-release-qa`](claude/engineering-release-qa/)** | `v1.1.0` | ארכיטקטורה וכשלי AI coding, כיסוי בדיקות, אבטחת `OWASP`/`ASVS`/`RLS`, **הגנה מבוטים ו-Rate Limiting**, ביצועים, מיגרציות `Expand-Contract`, `.env.example`, `Smoke Test` ו-`Rollback` (`REL-QA-XX`) | `/engineering-release-qa:full` (`audit`, `scan`, `verify`, `apply`) | `/engineering-release-qa` |
| **4** | **[`delivery-tree-orchestrator`](claude/delivery-tree-orchestrator/)** | `v1.2.0` | **פקודת-על `launch-all` (מריצה הכול)** + שאיבה דטרמיניסטית מכל 3 פלאגיני הביקורת ← `Master PRD` ← `Epic Spec` ← כרטיסים אטומיים ו-DAG (BMad v7), 1–3 בודקים `Read-Only` ורטרוספקטיבה | `/delivery-tree-orchestrator:launch-all` / `:full` (`ingest`, `plan`, `build`, `review`, `retro`) | `/delivery-tree-orchestrator` (`launch-all`) |
| **5** | **[`plugin-builder`](claude/plugin-builder/)** | `v4.1.0` | בנייה, שדרוג ואימות של פלאגינים חדשים עם Research Hard Gate, סקריפטי פיגום ואריזת Knowledge Pack נקי ל-NotebookLM | `/plugin-builder:full` (`build`, `audit`, `scaffold`, `package`) | `/plugin-builder` |

### מבנה התיקיות במאגר
* `claude/` — 5 הפלאגינים ארוזים לפי מפרט Claude Code (`.claude-plugin/plugin.json`, `skills/<action>/SKILL.md`, `references/`, `agents/`, `hooks/`, `scripts/`, `templates/`, `tests/`).
* `antigravity/` — 5 הפלאגינים ארוזים לפי מפרט Google Antigravity ו-Gemini CLI (`gemini-extension.json`, `.agents/skills/`, `.agents/rules/`, `policies/*.toml`, `hooks.json`, `agents/`, `scripts/`, `tests/`).
* `.claude-plugin/marketplace.json` — אינדקס Marketplace רשמי להתקנה ישירה ב-Claude Code (`v1.1.0`).
* `install.py` — מתקין אוטומטי ללא תלויות חיצוניות (`Python 3 stdlib`).
* `.github/workflows/verify-plugins.yml` — צינור GitHub Actions שמריץ 82 בדיקות אוטומטיות בכל Push/PR.
* `SECURITY.md` & `LICENSE` — מדיניות אבטחה ורישיון MIT.

---

## סדר עבודה מומלץ בפרויקט + חיבור רכיב הנגישות

1. **רכיב הנגישות הגנרי בפלאגין (`public-launch-readiness`):**  
   הרכיב הגנרי ל-React (`AccessibilityWidget` v1.0.0) כבר משולב בתיקיות `claude/public-launch-readiness/assets/accessibility-widget/` ו-`antigravity/public-launch-readiness/assets/accessibility-widget/` עם `slot_status: "ready"` ב-`WIDGET-SPEC.yaml`. להחלפה או לפרטי תלויות ומגבלות, ראה [`INTEGRATION.md`](claude/public-launch-readiness/assets/accessibility-widget/INTEGRATION.md).
2. **הרצה מלאה בפקודת-על אחת (מומלץ — עושה הכול לפי הסדר):**
   * ב-Claude Code: `/delivery-tree-orchestrator:launch-all` (או ב-Antigravity: `/launch-all` / `/delivery-tree-orchestrator launch-all`) — מריץ ברצף `legal-compliance` ← `public-launch-readiness` ← `engineering-release-qa` ← `delivery-tree-orchestrator`, ועוצר רק לראיונות ולאישורים.
3. **או הרצת כל שלב בנפרד:**
   * `/legal-compliance:full` ← מפיק `compliance/privacy-manifest.json`, `gap-analysis.md` (`LEG-XX`), טיוטות בעברית ו-`lawyer-review-pack.docx`.
   * `/public-launch-readiness:full` ← מפיק `.launch-readiness/public-launch-prd.md` (`REQ-PUB-XX`).
   * `/engineering-release-qa:full` ← מפיק `.release-qa/release-readiness-report.md` (`REL-QA-XX`).
   * `/delivery-tree-orchestrator:full` ← שואב דטרמיניסטית את כל `LEG-*`, `REQ-PUB-*` ו-`REL-QA-*`, ואחריו `:plan` → `:build` → `:review` → `:retro`.

---

## אבטחה ואימות אוטומטי
* **חסימת סודות רב-שכבתית:** כל פלאגין חוסם ברמת Hook + Rule + Policy קריאה של `.env*` (למעט `.env.example`/`.sample`/`.template`), `secrets/`, מפתחות פרטיים ודאמפים.
* **Cold-Start Red-Team:** סוכני ה-Red-Team והביקורת רצים ב-Read-Only מוחלט ובסשן חדש לחלוטין ללא היסטוריית שיחה קודמת, וקוראים ישירות את קובצי ההקשר, הריאיון, הלינט והדוחות מתוך הדיסק.
* **82 בדיקות אוטומטיות (Python stdlib בלבד):** רצות ב-CI וניתנות להרצה מקומית בכל פלאגין בנפרד:

```bash
python3 claude/delivery-tree-orchestrator/tests/run-self-tests.py --root claude/delivery-tree-orchestrator --json
python3 claude/plugin-builder/scripts/verify-plugin-bundle.py --target claude/public-launch-readiness --json
claude plugin validate .
```

למדיניות אבטחה מלאה ראה [`SECURITY.md`](SECURITY.md) · רישיון [`MIT`](LICENSE).
