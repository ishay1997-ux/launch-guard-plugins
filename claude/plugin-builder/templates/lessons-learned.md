# יומן שיפור תהליך יצירת הפלאגינים (`.plugin-builder/lessons-learned.md`)

היומן הזה נועד לשפר **את תהליך הבנייה עצמו** מפלאגין לפלאגין — לא רק את הפלאגין הנוכחי.

| גרסה / תאריך | מה עבד טוב | מה יצר חיכוך / כשל | תיקון תהליך שהוטמע ב-`v4.0` |
| :--- | :--- | :--- | :--- |
| v1–v3 (2026-12) | פיצול פלאגינים לפי ייעוד ודפוס Dual-Artifact (`MD` + `JSON`) | כפילות שמות `/plugin-builder:plugin-builder` ב-Claude Code | שינוי שם הסקיל ל-`skills/audit/SKILL.md` (`/<plugin>:<action>`) ובדיקה אוטומטית ב-`verify-plugin-bundle.py` |
| v3 (2026-12) | הפרדת סוכני מחקר ל-Read-Only | ב-Claude הושמט `disallowedTools` ולא היו `hooks/` או `tests/` | אכיפת `disallowedTools` ב-`verify-plugin-bundle.py` והוספת `hooks/` + 8 בדיקות עצמיות |
| v3 (2026-12) | חסימת `.env` ב-Hook | ב-Claude Code החזרת `{"decision":"deny"}` עם `exit 0` לא חוסמת בצורה אמינה; ב-Antigravity GUI הוקים עלולים לא לרוץ | מעבר ל-`exit 2` + `stderr` ב-Claude Code, JSON-only ב-Antigravity/Gemini + שכבת `.agents/rules/` + `policies/*.toml` |
| v3 (2026-12) | הגדרת שלב מחקר אינטרנט ב-SKILL | דולג בפועל במעבר מהיר לבנייה | הוספת **Research Hard Gate** (`--check-workspace`) שמוודא קיום `research-brief.md` + `research-findings.json` עם URL ותאריך |
| v3 (2026-12) | תיקיית עבודה מרכזית | נתיב שארית `compliance/plugin-builder/` זלג מהפלאגין המשפטי | הפרדה מוחלטת לתיקייה ייעודית `.plugin-builder/` ובדיקת שאריות אוטומטית |
| v4 QA (2026-12) | בדיקה אוטומטית `PB-06` ל-NotebookLM | קידומת `.agents/skills/<name>/` יצרה שמות קבצים מסורבלים והתנגשה בבדיקת `agents__` | ניקוי קידומות תיקיות ריצה ב-`package-knowledge-pack.py` לשמות קבצים קצרים וקריאים |
