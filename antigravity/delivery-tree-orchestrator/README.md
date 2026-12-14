# `delivery-tree-orchestrator` (Google Antigravity & Gemini CLI v1.1.0)

חבילת הרחבה ל-**Google Antigravity** ול-**Gemini CLI** לשאיבה דטרמיניסטית של פלטי שלושת פלאגיני הביקורת (`compliance/`, `.launch-readiness/`, `.release-qa/`) ובניית **עץ כרטיסים הנדסי** (`Master PRD` → `Epic Spec` → `Atomic Tickets & DAG` → `1–3 Read-Only Reviewers` → `BMAD Step-Based Retrospective Gate`) עם 5 סקריפטים דטרמיניסטיים, 9/9 בדיקות אוטומטיות והגנה רב-שכבתית (Hooks JSON-only + `.agents/rules/` + `policies/*.toml`).

## הפעלה ואימות
```bash
python3 tests/run-self-tests.py --root . --json
```
לאחר מכן הפעל `/delivery-tree-orchestrator launch-all` (להרצת כל 4 הפלאגינים ברצף), `/delivery-tree-orchestrator full` (עץ הביצוע המלא), או `help` / `ingest`.
