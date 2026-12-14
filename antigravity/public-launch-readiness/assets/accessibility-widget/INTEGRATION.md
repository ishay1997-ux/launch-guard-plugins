# חיבור רכיב הנגישות הגנרי שלך לפלאגין (`assets/accessibility-widget/`)

התיקייה הזו היא **תא הקליטה (Widget Slot)** המובנה של הפלאגין `public-launch-readiness`.
כרגע התא ריק ומוכן לקלוט את רכיב הנגישות הגנרי שלך בפעם אחת — ומאותו רגע הפלאגין יכיר אותו בכל פרויקט שתסרוק.

## איך לצרף את הרכיב שלך בפרומפט אחד לקלוד
כשאתה נמצא בתיקיית הפלאגין (או בפרויקט שבו קיים הרכיב שלך), פשוט כתוב לקלוד:
> **"צרף את קובצי רכיב הנגישות הגנרי שלי מהנתיב `<PATH_TO_YOUR_WIDGET>` לתוך `assets/accessibility-widget/` בפלאגין `public-launch-readiness`, עדכן את `assets/accessibility-widget/WIDGET-SPEC.yaml` ל-`slot_status: ready` עם שמות הקבצים וה-props הנדרשים, והרץ `python3 scripts/check-widget-slot.py --plugin-root . --json` לוודא שהוא מזוהה תקין."**

## איך הפלאגין משתמש ברכיב אחרי הצירוף
1. בשלב `preflight` ו-`scan`, הסקריפט `scripts/check-widget-slot.py` מזהה אוטומטית אם הרכיב קיים בתוך `assets/accessibility-widget/` (או בנתיב חיצוני שהוגדר ב-`.launch-readiness/launch-context.yaml`).
2. הסוכן `accessibility-and-widget-scanner` בודק האם הרכיב כבר מחובר בפרויקט, איפה נכון לעגן אותו (`root_layout` / `App`), האם יש התנגשויות `z-index` / `RTL` / הסתרת פוקוס מקלדת (`WCAG 2.2 2.4.11`), וכותב תוכנית הטמעה ברורה בתוך `public-launch-prd.md`.
3. בשלב `apply` (**רק לאחר אישור מפורש שלך**), הפלאגין מעתיק ומחבר את הרכיב לפרויקט, מקשר אותו להצהרת הנגישות ומריץ מחדש `scan` + `verify`.
