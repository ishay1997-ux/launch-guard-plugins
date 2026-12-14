# `delivery-tree-orchestrator` (Claude Code Plugin v1.1.0)

פלאגין גשר וביצוע ייעודי ל-**Claude Code** בהשראת **BMad Method v7** (`bmad-code-org/BMAD-METHOD`): שואב דטרמיניסטית את **כל הפלטים** של שלושת פלאגיני הביקורת (`legal-compliance`, `public-launch-readiness`, `engineering-release-qa`) לתוך **עץ כרטיסים הנדסי** (`Master PRD` → `Epic Spec` → `Atomic Tickets & DAG`) עם **בעלות קובץ בלעדית לכל פרסונה**, הפרדת **"מי שבונה לא בודק" (1–3 סוכני בדיקה Read-Only)**, ו-**שער רטרוספקטיבה אינקרמנטלי בסוף כל אפיק** לפני פתיחת האפיק הבא.

## מה חדש ב-v1.1.0 (סגירת 3 פערי החיבור לפלאגינים)
* **שאיבה דטרמיניסטית (`scripts/ingest-upstream-outputs.py`):** סורק ישירות את `compliance/`, `.launch-readiness/` ו-`.release-qa/` (כולל `public-launch-prd.md`, `release-readiness-report.md`, קובצי הלינטר, ה-manifests ודוחות ה-Red-Team), מנרמל ממצאים משפטיים לא ממוספרים ל-`LEG-GAP-XX`, ובונה מראש `.delivery-tree/upstream-intake.json` + `.delivery-tree/traceability.json` לפני ש-`pm-prd-owner` מתחיל.
* **מניעת השמטה שקטה (`verify-ticket-tree.py` v1.1):** מצליב `upstream-intake.json` → `traceability.json` → כרטיסים, ונכשל מיד אם ממצא `BLOCKER`/`P0`/`HIGH` נשמט בדרך.
* **9/9 בדיקות אוטומטיות (`DT-01`..`DT-09`):** כולל טסט קצה-לקצה (`DT-09`) עם פלטים אמיתיים משלושת הפלאגינים.

## אימות והפעלה ב-Claude Code
```bash
python3 tests/run-self-tests.py --root . --json
claude plugin validate .
claude --plugin-dir .
```
לאחר הטעינה הפעל `/delivery-tree-orchestrator:launch-all` להרצת כל 4 הפלאגינים בפקודה אחת, `/delivery-tree-orchestrator:full` לעץ הביצוע המלא, או פקודה ממוקדת (`:ingest`, `:plan`, `:build`, `:review`, `:retro`).

## התקנה ישירה מ-GitHub
```text
/plugin install delivery-tree-orchestrator --marketplace ishay1997-ux/launch-guard-plugins
```
