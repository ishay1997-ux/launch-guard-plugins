# יומן שיפור תהליך מוכנות לשיתוף לציבור (`.launch-readiness/lessons-learned.md`)

| תאריך / פרויקט | מה עבד טוב | מה נתפס רק בשטח / חיכוך | שיפור לפלאגין בגרסה הבאה |
| :--- | :--- | :--- | :--- |
| v1 -> v2 (2026-12) | Dual-Artifact + PRD ממוספר `REQ-PUB-XX` | סריקה ידנית של תגיות `og:image` / CSS פיזי צרכה טוקנים; חסרו בדיקות UX התנהגותיות ו-Widget Slot | הוספת `static-launch-scanner.py`, `assets/accessibility-widget/` + `check-widget-slot.py`, ו-`ux-flows-and-states-scanner` נעול-פרסונה |
