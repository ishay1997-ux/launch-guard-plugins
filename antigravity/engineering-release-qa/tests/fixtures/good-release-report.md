# דוח מוכנות הנדסית לשחרור (`release-readiness-report.md`)

## 1. תקציר והכרעה
* **הכרעת שחרור:** `Conditional Go` (0 חוסמי `BLOCKER`, 2 פריטי `HIGH` מתועדים).

## 2. ממצאים (`REL-QA-XX`)
* **REL-QA-01** (`HIGH`, `הגנה מבוטים ו-Rate Limiting`, `src/api/auth.ts:22`): הוספת Rate Limiting (`429 Retry-After`) ו-Cloudflare Turnstile ב-`/api/signup`. **תנאי סגירה:** בדיקת עומס קצרה מחזירה `429` אחרי 5 ניסיונות.
* **REL-QA-02** (`MEDIUM`, `תפעול שחרור`, `.env.example`): הוספת `STRIPE_WEBHOOK_SECRET` ל-`.env.example`.

## 3. Post-Deploy Smoke Test (בדיקת עשן 5 דקות)
1. הרשמה וכניסה, קריאת `/health`, בדיקת כתיבה ל-DB ואימות לוגים נקיים.

## 4. נוהל Rollback
1. חזרה לפריסה הקודמת ב-Vercel/Docker, בדיקת תאימות סכמת DB (`Expand-Contract`) והשבתת Feature Flag במידת הצורך.
