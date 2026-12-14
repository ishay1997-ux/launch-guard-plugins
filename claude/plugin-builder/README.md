# `plugin-builder` (Claude Code Plugin v4.0.0)

פלאגין ייעודי ל-**Claude Code** לבנייה, שדרוג, ביקורת ואימות של פלאגינים מרובי-סוכנים (עבור Claude Code, Google Antigravity, Gemini CLI וחבילות ידע ל-NotebookLM), שנבנה במלואו לפי שלבי העבודה של עצמו (`v4.0`).

## מה חדש ב-v4.0
* **פקודות סלאש לפי פעולה:** `/plugin-builder:full` (הרצה מלאה), `:build`, `:audit`, `:scaffold`, `:package` (בלי שמות כפולים או `:run` גנרי).
* **Research Hard Gate:** אימות קיום `.plugin-builder/research-brief.md` + `research-findings.json` (כולל URL ותאריך) לפני `design`/`build` (עם אפשרות עקיפה מפורשת `--skip-research`).
* **אבטחת Hooks תקנית ל-Claude Code:** חסימת `.env*` (למעט `.env.example`/`.sample`/`.template`), `secrets/**`, מפתחות ודאמפים באמצעות `exit 2` + `stderr`, לצד `disallowedTools` קשיח בסוכני Read-Only.
* **סקריפטים דטרמיניסטיים (Python stdlib בלבד):** `verify-plugin-bundle.py`, `scaffold-plugin.py`, `package-knowledge-pack.py` ו-`merge-builder-artifacts.py`.
* **זיכרון פרויקט (`memory: project`) + `tests/run-self-tests.py` (8/8 בדיקות אוטומטיות).**

## הפעלה ואימות ב-Claude Code
```bash
# 1. הרצת 8 הבדיקות העצמיות
python3 tests/run-self-tests.py --root . --json

# 2. אימות וטעינה מקומית ב-Claude Code CLI
claude plugin validate .
claude --plugin-dir .
```
בתוך Claude Code הפעל `/plugin-builder:full` להרצה מלאה (או `:build`, `:audit`, `:scaffold`, `:package`).

## התקנה ישירה מ-GitHub
```text
/plugin install plugin-builder --marketplace ishay1997-ux/launch-guard-plugins
```
