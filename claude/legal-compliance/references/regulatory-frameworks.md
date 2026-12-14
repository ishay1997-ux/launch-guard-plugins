# Legal & Regulatory Compliance Audit Baseline (`legal-compliance` v11.0)

## 1. Israeli Privacy Protection Law & Amendment 13 (תיקון 13 לחוק הגנת הפרטיות)
- **Transparency & Duty to Inform (סעיף 11):** Every PII collection point (signup, lead form, checkout, newsletter, support) MUST clearly disclose: legal duty vs. voluntary consent, exact purposes of processing, who receives the data (sub-processors), consequences of refusal, and data subject rights (access & correction — סעיפים 13–14).
- **Database Registration / Notification & DPO:** Assess whether database scale, sensitivity (health, biometrics, financial, minors, location, behavioral profiling), or public/data-broker activity triggers notification or Data Protection Officer (DPO) appointment under Amendment 13.
- **Consent & Purpose Limitation:** Reject bundled/pre-checked consent boxes; separate core service terms from marketing and third-party tracking.

## 2. Israeli Privacy Protection Regulations — Information Security (תקנות הגנת הפרטיות — אבטחת מידע)
- Classify applicable security tier (`יחיד` / `בסיסית` / `בינונית` / `גבוהה`) based on data types and authorized users.
- Audit code-level controls: role-based access control, least privilege, access & security-event logging, encryption in transit (HTTPS/TLS) and at rest, password/MFA hygiene, and third-party vendor access governance (handoff technical fixes to `/engineering-release-qa:audit`).

## 3. Israeli Anti-Spam Law — Section 30A (חוק התקשורת סעיף 30א)
- Commercial messages (email, SMS, WhatsApp, automated calls) require **prior, explicit, separate opt-in** (never pre-ticked checkboxes or buried in ToS).
- Every commercial message must identify the sender, include `"פרסומת"`, and provide a free, working one-click/reply unsubscribe mechanism.

## 4. Cookies, Trackers, Payments, Accessibility Statement & International Frameworks
- **Pre-Consent Trackers:** Flag analytics/ad pixels (`gtag`, `fbq`, `hotjar`, `tiktok`, `clarity`) that fire before explicit user cookie consent.
- **Consumer Protection & Billing:** Clear pricing, renewal/cancellation terms, transaction cancellation notice (חוק הגנת הצרכן), and account/data deletion flow.
- **Accessibility Statement (ת"י 5568):** Verify link and draft statement naming accessibility coordinator contact details (coordinate UI placement with `/public-launch-readiness:audit`).
- **GDPR / CCPA / EU AI Act (when applicable):** Lawful basis, RoPA, DPA list for sub-processors, DSR/deletion workflow, and clear disclosure when users interact with or receive outputs from AI systems.

## 5. Mandatory Legal Boundary Rule
- All outputs are **engineering compliance analyses and draft documents**, NEVER binding legal advice. Every generated draft and `.docx` export MUST state that review and sign-off by a licensed Israeli attorney is required before publication.
