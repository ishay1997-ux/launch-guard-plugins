# רכיב הנגישות הגנרי בפלאגין (`assets/accessibility-widget/`)

התיקייה הזו היא **תא הקליטה (Widget Slot)** המובנה של הפלאגין `public-launch-readiness`.
נכון לעכשיו מוטמע כאן רכיב הנגישות הגנרי ל-React (`AccessibilityWidget` v1.0.0) וסטטוס התא ב-`WIDGET-SPEC.yaml` הוא `"ready"`.

## מה כולל הרכיב ואיך מחברים אותו לאפליקציית יעד (React)
- **תלויות נדרשות בפרויקט היעד (`peer_dependencies`):** `react`, `react-dom` (נבדק על `19.2.8`), `framer-motion` ו-`lucide-react`. אין צורך ב-Tailwind בפרויקט היעד (`accessibility.widget.css` מכיל utilities מבודדים עם קידומת `acc:`).
- **סדר ייבוא CSS מחייב:** `accessibility.widget.css` -> `accessibility.base.css` -> `accessibility.css` (סדר שונה ישבור את ה-cascade).
- **חיבור ב-`root_layout` / `App` (לאחר אישור מפורש של המשתמש בשלב `apply`):**
  1. העתק את קובצי הרכיב מתוך `assets/accessibility-widget/` (ללא `WIDGET-SPEC.yaml`, `INTEGRATION.md` ו-`README.md`) לתוך `src/components/accessibility/` בפרויקט היעד.
  2. הוסף `<SkipToContent language="he" targetId="main-content" />` ודאג ל-`<main id="main-content" tabIndex={-1}>` יחיד.
  3. הרכב מופע **יחיד** של `<AccessibilityWidget siteName="..." statementUrl="/accessibility" storageKey="<product>_a11y_v1" defaultLanguage="he" defaultDockSide="left" />`.
  4. ב-Next.js שמור על גבולות `'use client'` ואמת בנייה + בדיקות בפרויקט היעד.

## מגבלות ידועות שחובה לציין למשתמש ולסוכן
1. **React בלבד:** לא מתאים להדבקה ישירה באתרי HTML/JS רגילים, Vue, Svelte או WordPress ללא עטיפת React.
2. **גודל גופן (`150%`):** מגדיל את `html font-size` (`rem`) בלבד; טקסט ב-`px` קבוע באתר היעד לא יגדל.
3. **עצירת אנימציות:** עוצרת אנימציות ומעברי CSS בלבד — לא עוצרת אנימציות JS, `<video>` או `<canvas>`.
4. **עיצוב קבוע:** התפריט מעוצב בלבן/טורקיז ואינו עוקב אחרי Dark Mode מערכתי. אלמנטים מותאמים באתר שדורשים החרגה ממצבי צבע/ניגודיות צריכים את המחלקה `.a11y-ignore`.
5. **הקראה קולית ומובייל:** מבוססת על Web Speech API של הדפדפן (ללא TTS מרוחק); שמע בעברית ואיכות קולות במכשירי iOS/Android פיזיים דורשים אימות באתר היעד.
6. **מקלדת וירטואלית וקריאה:** המקלדת הווירטואלית אינה תומכת ב-`type="number"` וב-`contenteditable` (וב-`email` מוסיפה/מוחקת רק מהסוף). מצב הקריאה מחלץ טקסט פשוט בלבד (ללא טבלאות/טפסים).
7. **`SkipToContent`:** ה-`language` שלו אינו מסתנכרן אוטומטית עם שינוי שפה בתפריט הווידג'ט.
8. **אימות תקינות:** הרכיב הוא כלי התאמה אישית ואינו מהווה אישור עמידה ב-WCAG 2.2 או ת"י 5568.

## איך הפלאגין משתמש ברכיב והחלפה ברכיב אחר
1. בשלבי `preflight` ו-`scan`, הסקריפט `scripts/check-widget-slot.py` מזהה את הקבצים שבתיקייה (או נתיב חיצוני ב-`.launch-readiness/launch-context.yaml`).
2. הסוכן `accessibility-and-widget-scanner` בודק התאמה לפריימוורק, תלויות, קישור להצהרת נגישות, `z-index`/`RTL` והסתרת פוקוס (`WCAG 2.2 2.4.11`).
3. בשלב `apply` (**רק לאחר אישור מפורש שלך**), הפלאגין מטמיע ומחבר את הרכיב לפי `WIDGET-SPEC.yaml` ומריץ מחדש `scan` + `verify`.
4. להחלפה ברכיב אחר בעתיד: החלף את הקבצים בתיקייה זו, עדכן את `WIDGET-SPEC.yaml`, והרץ `python3 scripts/check-widget-slot.py --plugin-root . --json`.
