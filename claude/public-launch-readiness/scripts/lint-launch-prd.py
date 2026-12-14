#!/usr/bin/env python3
"""Deterministic linter for public-launch-prd.md v2.0 (Python 3 stdlib only)."""

import argparse
import json
import os
import re


def lint_prd(prd_path: str, manifest_path: str = "") -> dict:
    errors = []
    warnings = []

    if not os.path.isfile(prd_path):
        return {"verdict": "FAIL", "requirement_count": 0, "errors": [{"code": "MISSING_PRD", "message": f"PRD not found: {prd_path}"}], "warnings": []}

    with open(prd_path, "r", encoding="utf-8") as f:
        txt = f.read()

    req_ids = sorted(set(re.findall(r"REQ-PUB-\d+", txt)))
    if not req_ids:
        errors.append({"code": "NO_REQUIREMENTS", "message": "Expected at least one REQ-PUB-XX requirement in PRD"})

    for forbidden in ("TODO", "TBD", "FILL_ME", "100% נגיש", "עמידה מלאה בתקן", "100% compliant"):
        if forbidden.lower() in txt.lower():
            errors.append({"code": "FORBIDDEN_OR_UNFINISHED_PHRASE", "message": f"Found forbidden/unfinished phrase: {forbidden}"})

    if "acceptance criteria" not in txt.lower() and "תנאי קבלה" not in txt:
        errors.append({"code": "MISSING_ACCEPTANCE_CRITERIA", "message": "PRD must define explicit Acceptance Criteria / תנאי קבלה"})

    if "persona" not in txt.lower() and "פרסונ" not in txt:
        warnings.append({"code": "MISSING_PERSONA", "message": "PRD should declare a locked non-developer User Persona"})

    if "2.4.11" not in txt and "בדיקה ידנית" not in txt and "dogfood" not in txt.lower():
        warnings.append({"code": "MISSING_MANUAL_CHECKLIST", "message": "PRD should include the mandatory manual WCAG 2.2 + Dogfood checklist"})

    if manifest_path and os.path.isfile(manifest_path):
        with open(manifest_path, "r", encoding="utf-8") as f:
            m = json.load(f)
        if not m.get("narrative_reports"):
            warnings.append({"code": "NO_NARRATIVE_REPORTS", "message": "No narrative MD reports indexed in launch-manifest.json"})

    return {
        "verdict": "PASS" if not errors else "FAIL",
        "requirement_count": len(req_ids),
        "requirements": req_ids,
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint public-launch-prd.md deterministically.")
    ap.add_argument("--prd", required=True)
    ap.add_argument("--manifest", default="")
    ap.add_argument("--output", default="")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    res = lint_prd(args.prd, args.manifest)
    if args.output:
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        with open(args.output, "w", encoding="utf-8", newline="\n") as f:
            json.dump(res, f, indent=2, ensure_ascii=False)
            f.write("\n")
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"PRD Lint: {res['verdict']} (requirements={res['requirement_count']}, errors={len(res['errors'])}, warnings={len(res['warnings'])})")
    return 0 if res["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
