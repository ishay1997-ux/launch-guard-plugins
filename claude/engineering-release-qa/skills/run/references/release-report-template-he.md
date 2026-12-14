# תבנית דוח מוכנות הנדסית לשחרור (`release-readiness-report.md`)

השתמש בתבנית הזו להפקת `.release-qa/release-readiness-report.md`.
**כלל קשיח:** כל ממצא חייב לכלול מזהה (`REL-QA-XX`), חומרה (`BLOCKER` / `HIGH` / `MEDIUM`), מיקום (`file:line`), הפרדה ברורה בין **עובדה מאומתת בקוד** לבין **אימות סביבה נדרש**, ותנאי סגירה מדיד. אסור להשאיר `TODO`/`TBD` או לטעון "מאובטח ב-100%" / "חסינות מוחלטת".

## 1. תקציר מנהלים והכרעת שחרור (`Release Gate`)
* **שם המערכת / `SCOPE_ROOT`:**
* **הכרעת שחרור נוכחית:** (`Go` / `Conditional Go` / `No-Go` / `Incomplete`)
* **סיכום ספירת ממצאים:** `BLOCKER: X` | `HIGH: Y` | `MEDIUM: Z`
* **סטטוס אבטחה והגנה מבוטים (`AppSec & Bot Defense`):** *(תמצית כיסוי OWASP/ASVS, כותרות אבטחה, Rate Limiting, Turnstile/CAPTCHA והרשאות)*
* **הפניות צולבות לפלאגינים אחרים:**
  * `/legal-compliance:run drift-check` *(אם שונו PII, ספקים, לוגים או מדיניות שמירה)*
  * `/public-launch-readiness:run scan` *(אם שונו מסכים ציבוריים, טפסים או נתיבי שיתוף)*

## 2. ממצאים הנדסיים מדורגי חומרה (`REL-QA-XX`)
לכל ממצא ציין:
* **מזהה וחומרה:** `REL-QA-XX` | `BLOCKER` / `HIGH` / `MEDIUM`
* **תחום:** `ארכיטקטורה ואיכות קוד` | `אבטחה (AppSec)` | `הגנה מבוטים ו-Rate Limiting` | `בדיקות אוטומטיות` | `ביצועים ותצפיתיות` | `נתונים ומיגרציות` | `תפעול שחרור`
* **עובדה מאומתת בקוד (`file:line`):**
* **השפעה בפרודקשן:**
* **תנאי סגירה (`Closure Criteria`) ושיטת אימות:**

## 3. מטריצת אבטחה והגנה מבוטים (Security & Anti-Abuse Checklist)
* **OWASP / ASVS / הרשאות (`IDOR` / `RLS`):**
* **כותרות אבטחה, Cookies, CORS ו-CSRF:**
* **הגנה מבוטים (`Turnstile`/`hCaptcha`/`reCAPTCHA`, Honeypot, אימות צד שרת):**
* **Rate Limiting והגנה מהצפה/עלויות (`Auth`, `Forms`, `AI/LLM`, `SMS/Email`, `429 Retry-After`):**
* **חסינות Enumeration, Credential Stuffing, Webhooks HMAC ו-SSRF:**
* **אימות סביבה/WAF (Cloudflare / Vercel / AWS WAF) שנדרש מחוץ לקוד:**

## 4. תוכנית בדיקות מדורגת (`Unit` / `Integration` / `E2E`)
* מיפוי תרחישים קריטיים → קובצי בדיקה קיימים → פערי כיסוי לפי `P0` / `P1` / `P2` + פקודות בדיקה קריאות-בלבד שהורצו (או ממתינות לאישור).

## 5. בטיחות נתונים, מיגרציות וגיבוי (`Expand-Contract` & `Backup/Restore`)
* סטטוס קובצי מיגרציה, פעולות מסוכנות שזוהו, תאימות לאחור בזמן Rollback ונוהל גיבוי לפני הפצה.

## 6. צ'ק-ליסט השקה (`Pre-Launch`), בדיקת עשן (`Post-Deploy Smoke Test`) ונוהל `Rollback`
1. **פערים במשתני סביבה מול `.env.example`:** *(ללא חשיפת ערכים)*
2. **Post-Deploy Smoke Test (5 דקות ראשונות אחרי עלייה לאוויר):** Auth, זרימה מרכזית, כתיבה וקריאה, טיפול שגיאה, Rate Limit `429`, לוגים והתראות.
3. **נוהל `Rollback` מהיר:** תנאי עצירה (Abort triggers), צעדי חזרה לגרסה קודמת, התייחסות ל-Feature Flags ותאימות סכמת DB.
