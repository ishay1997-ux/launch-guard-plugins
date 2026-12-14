#!/usr/bin/env python3
"""Deterministic linter for release-readiness-report.md v1.0 (Python 3 stdlib only)."""

import argparse
import json
import os
import re


def lint_report(report_path: str, manifest_path: str = "") -> dict:
    errors = []
    warnings = []

    if not os.path.isfile(report_path):
        return {"verdict": "FAIL", "finding_count": 0, "errors": [{"code": "MISSING_REPORT", "message": f"Report not found: {report_path}"}], "warnings": []}

    with open(report_path, "r", encoding="utf-8") as f:
        txt = f.read()

    finding_ids = sorted(set(re.findall(r"REL-QA-\d+", txt)))
    if not finding_ids:
        errors.append({"code": "NO_FINDINGS", "message": "Expected at least one numbered REL-QA-XX finding in release report"})

    for forbidden in ("TODO", "TBD", "FILL_ME", "100% secure", "מאובטח ב-100%", "חסינות מוחלטת", "zero vulnerabilities guaranteed"):
        if forbidden.lower() in txt.lower():
            errors.append({"code": "FORBIDDEN_OR_UNFINISHED_PHRASE", "message": f"Found forbidden/unfinished phrase: {forbidden}"})

    if not re.search(r"\b(Go|Conditional Go|No-Go|Incomplete)\b", txt):
        errors.append({"code": "MISSING_RELEASE_VERDICT", "message": "Report must declare an explicit verdict (Go / Conditional Go / No-Go / Incomplete)"})

    if "rollback" not in txt.lower():
        errors.append({"code": "MISSING_ROLLBACK_PLAN", "message": "Report must include a Rollback plan section"})

    if "smoke" not in txt.lower() and "בדיקת עשן" not in txt:
        errors.append({"code": "MISSING_SMOKE_TEST", "message": "Report must include a Post-Deploy Smoke Test checklist"})

    if not any(k in txt.lower() for k in ("rate limit", "turnstile", "captcha", "בוטים", "bot")):
        warnings.append({"code": "MISSING_BOT_DEFENSE_SECTION", "message": "Report should explicitly assess Bot Protection & Rate Limiting"})

    if manifest_path and os.path.isfile(manifest_path):
        with open(manifest_path, "r", encoding="utf-8") as f:
            m = json.load(f)
        if not m.get("narrative_reports"):
            warnings.append({"code": "NO_NARRATIVE_REPORTS", "message": "No narrative MD reports indexed in release-manifest.json"})

    return {
        "verdict": "PASS" if not errors else "FAIL",
        "finding_count": len(finding_ids),
        "findings": finding_ids,
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint release-readiness-report.md deterministically.")
    ap.add_argument("--report", required=True)
    ap.add_argument("--manifest", default="")
    ap.add_argument("--output", default="")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    res = lint_report(args.report, args.manifest)
    if args.output:
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        with open(args.output, "w", encoding="utf-8", newline="\n") as f:
            json.dump(res, f, indent=2, ensure_ascii=False)
            f.write("\n")
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"Release Report Lint: {res['verdict']} (findings={res['finding_count']}, errors={len(res['errors'])}, warnings={len(res['warnings'])})")
    return 0 if res["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
