#!/usr/bin/env python3
"""Deterministic static privacy, tracker, consent, AI & security-regulation scanner (stdlib only)."""

import argparse
import datetime
import json
import os
import re

SKIP_DIRS = {
    ".git", "node_modules", "dist", "build", ".next", ".nuxt", ".venv", "venv",
    "__pycache__", "compliance", ".launch-readiness", ".release-qa", ".delivery-tree", ".plugin-builder",
}
SCAN_EXTS = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".py", ".html", ".htm", ".sql", ".json"}

PII_FIELD_RE = re.compile(
    r"\b(teudat_zehut|id_number|tz_number|national_id|passport|phone_number|mobile|email|birth_date|date_of_birth|dob|address|city|ip_address|credit_card|card_number|bank_account|health|medical|biometric)\b",
    re.I,
)
TRACKER_SDK_RE = re.compile(
    r"\b(gtag|google-analytics|googletagmanager|fbq|facebook\.net/en_US/fbevents|posthog|mixpanel|amplitude|hotjar|clarity\.ms|segment|intercom|crisp)\b",
    re.I,
)
AI_PROVIDER_RE = re.compile(
    r"\b(openai|@anthropic-ai/sdk|anthropic|@google/genai|@google/generative-ai|vertexai|cohere|mistral|replicate|huggingface|elevenlabs)\b",
    re.I,
)
PAYMENT_PROVIDER_RE = re.compile(
    r"\b(stripe|paypal|tranzila|cardcom|payplus|meshulam|grow|paddle|lemonsqueezy)\b",
    re.I,
)
CONSENT_SIGNAL_RE = re.compile(r"(cookie[_-]?consent|consent[_-]?banner|acceptTerms|privacyPolicy|מדיניות פרטיות|תנאי שימוש|אני מאשר)", re.I)
DELETE_ACCOUNT_RE = re.compile(r"(delete[-_]?account|remove[-_]?account|erase[-_]?user|מחיקת חשבון|מחק חשבון)", re.I)
MARKETING_OPTIN_RE = re.compile(r"(newsletter|marketing[_-]?consent|opt[_-]?in|unsubscribe|דיוור|פרסומת|הסרה מרשימת)", re.I)


def scan_compliance(scope_root: str) -> dict:
    pii_hits = []
    trackers = set()
    ai_providers = set()
    payment_providers = set()
    consent_mentions = 0
    delete_mentions = 0
    marketing_mentions = 0
    files_scanned = 0

    for root, dirs, files in os.walk(scope_root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for fn in sorted(files):
            low = fn.lower()
            if (low == ".env" or low.startswith(".env.")) and low not in (".env.example", ".env.sample", ".env.template"):
                continue
            if low.endswith((".pem", ".key", ".p12", ".pfx", ".dump")):
                continue

            ext = os.path.splitext(low)[1]
            if ext not in SCAN_EXTS:
                continue

            fp = os.path.join(root, fn)
            rel = os.path.relpath(fp, scope_root).replace("\\", "/")
            try:
                txt = open(fp, "r", encoding="utf-8", errors="ignore").read()
            except Exception:
                continue

            files_scanned += 1

            for m in PII_FIELD_RE.finditer(txt):
                ln = txt[:m.start()].count("\n") + 1
                pii_hits.append({"field": m.group(1).lower(), "location": f"{rel}:{ln}"})

            for m in TRACKER_SDK_RE.finditer(txt):
                trackers.add(m.group(1).lower())

            for m in AI_PROVIDER_RE.finditer(txt):
                ai_providers.add(m.group(1).lower())

            for m in PAYMENT_PROVIDER_RE.finditer(txt):
                payment_providers.add(m.group(1).lower())

            if CONSENT_SIGNAL_RE.search(txt):
                consent_mentions += 1
            if DELETE_ACCOUNT_RE.search(txt):
                delete_mentions += 1
            if MARKETING_OPTIN_RE.search(txt):
                marketing_mentions += 1

    unique_pii = []
    seen = set()
    for h in pii_hits:
        k = (h["field"], h["location"])
        if k not in seen:
            seen.add(k)
            unique_pii.append(h)

    return {
        "schema_version": "11.0",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat(),
        "scope_root": scope_root,
        "files_scanned": files_scanned,
        "pii_signals": unique_pii[:100],
        "third_party_processors": {
            "trackers_and_analytics": sorted(trackers),
            "ai_providers": sorted(ai_providers),
            "payment_processors": sorted(payment_providers),
        },
        "legal_mechanism_signals": {
            "consent_mentions": consent_mentions,
            "account_deletion_mentions": delete_mentions,
            "marketing_optin_mentions": marketing_mentions,
        },
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Static legal/privacy/tracker/AI scanner (never reads .env).")
    ap.add_argument("--scope", default=".")
    ap.add_argument("--output", default="")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    res = scan_compliance(os.path.abspath(args.scope))
    if args.output:
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        with open(args.output, "w", encoding="utf-8", newline="\n") as f:
            json.dump(res, f, indent=2, ensure_ascii=False)
            f.write("\n")
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(
            f"Scanned {res['files_scanned']} files | pii_hits={len(res['pii_signals'])} "
            f"| trackers={len(res['third_party_processors']['trackers_and_analytics'])} "
            f"| ai={len(res['third_party_processors']['ai_providers'])}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
