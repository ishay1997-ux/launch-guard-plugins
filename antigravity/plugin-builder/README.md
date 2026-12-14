# `plugin-builder` (Google Antigravity & Gemini CLI v4.0.0)

חבילת הרחבה ייעודית ל-**Google Antigravity** ול-**Gemini CLI** לבנייה, שדרוג, ביקורת ואימות של פלאגינים מרובי-סוכנים וחבילות ידע ל-NotebookLM, שנבנתה במלואו לפי שלבי העבודה של עצמה (`v4.0`).

## מה חדש ב-v4.0
* **הגנה רב-שכבתית (Hooks + Rules + TOML Policy):** לצד `hooks.json` (Antigravity `PreToolUse`/`PostToolUse` עם stdout JSON נקי בלבד) ו-`hooks/gemini-cli-hooks.json` (`BeforeTool`/`AfterTool`), נוספו `.agents/rules/plugin-builder-guardrails.md` (כי בבנייות GUI של Antigravity הוקים עלולים לא לרוץ) ו-`policies/plugin-builder-secrets.toml` ל-Gemini CLI.
* **Research Hard Gate:** אימות קיום `.plugin-builder/research-brief.md` + `research-findings.json` עם URL ותאריך לפני `design`/`build`.
* **סקריפטים דטרמיניסטיים מלאים (Python stdlib בלבד):** `verify-plugin-bundle.py`, `scaffold-plugin.py`, `package-knowledge-pack.py` ו-`merge-builder-artifacts.py`.
* **חבילת בדיקות עצמיות (`tests/run-self-tests.py`, 8/8 בדיקות אוטומטיות).**

## הפעלה ואימות
```bash
python3 tests/run-self-tests.py --root . --json
```
בתוך Antigravity או Gemini CLI הפעל `/plugin-builder full` או `/plugin-builder help`.
