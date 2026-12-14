# `legal-compliance` (Claude Code Plugin v11.0.0)

פלאגין לציות משפטי ופרטיות (תיקון 13, תקנות אבטחת מידע, סעיף 30א, GDPR, CCPA ו-AI Act) עם סריקת Dual-Artifact, מזהי `LEG-XX` לחיבור ישיר ל-`delivery-tree-orchestrator`, טיוטות בעברית וייצוא `.docx` לעו"ד.

## אימות והפעלה
```bash
python3 tests/run-self-tests.py --root . --json
claude plugin validate .
claude --plugin-dir .
```
לאחר הטעינה הפעל `/legal-compliance:full` להרצה מלאה (או פקודה ממוקדת: `:audit`, `:scan`, `:draft`, `:verify`, `:drift-check`).

## התקנה ישירה מ-GitHub
```text
/plugin install legal-compliance --marketplace ishay1997-ux/launch-guard-plugins
```
