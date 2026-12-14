#!/usr/bin/env python3
"""Deterministic linter for legal-compliance gap-analysis.md and Hebrew drafts (stdlib only)."""

import argparse
import json
import os
import re

FORBIDDEN_PHRASES = (
    "TODO",
    "TBD",
    "FILL_ME",
    "[שם החברה]",
    "[השלם]",
    "100% compliant",
    "עמידה מלאה בחוק",
    "תחליף לייעוץ משפטי",
)


def lint_compliance(gap_path: str, drafts_dir: str = "") -> dict:
    errors = []
    warnings = []

    if not os.path.isfile(gap_path):
        return {"verdict": "FAIL", "gap_count": 0, "errors": [{"code": "MISSING_GAP_ANALYSIS", "message": f"Not found: {gap_path}"}], "warnings": []}

    gap_txt = open(gap_path, encoding="utf-8").read()
    leg_ids = sorted(set(re.findall(r"\bLEG-\d+\b", gap_txt)))
    if not leg_ids:
        errors.append({"code": "NO_LEG_IDS", "message": "Expected numbered LEG-XX gap IDs in gap-analysis.md"})

    for bad in FORBIDDEN_PHRASES:
        if bad.lower() in gap_txt.lower():
            errors.append({"code": "FORBIDDEN_PHRASE_IN_GAP", "message": f"Found forbidden/unfinished phrase in gap-analysis: {bad}"})

    drafts_checked = 0
    if drafts_dir and os.path.isdir(drafts_dir):
        for fn in sorted(os.listdir(drafts_dir)):
            if not fn.endswith(".md"):
                continue
            drafts_checked += 1
            dtxt = open(os.path.join(drafts_dir, fn), encoding="utf-8").read()
            for bad in FORBIDDEN_PHRASES:
                if bad.lower() in dtxt.lower():
                    errors.append({"code": "FORBIDDEN_PHRASE_IN_DRAFT", "file": fn, "message": f"Unfilled or forbidden phrase '{bad}' in {fn}"})
            if "עורך דין" not in dtxt and "ייעוץ משפטי" not in dtxt and "legal counsel" not in dtxt.lower():
                errors.append({"code": "MISSING_LAWYER_DISCLAIMER", "file": fn, "message": f"{fn} missing mandatory licensed-attorney review notice"})

    return {
        "verdict": "PASS" if not errors else "FAIL",
        "gap_count": len(leg_ids),
        "gap_ids": leg_ids,
        "drafts_checked": drafts_checked,
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint legal-compliance gap-analysis.md and Hebrew drafts.")
    ap.add_argument("--gap-analysis", required=True)
    ap.add_argument("--drafts-dir", default="")
    ap.add_argument("--output", default="")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    res = lint_compliance(args.gap_analysis, args.drafts_dir)
    if args.output:
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        with open(args.output, "w", encoding="utf-8", newline="\n") as f:
            json.dump(res, f, indent=2, ensure_ascii=False)
            f.write("\n")
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"Compliance Lint: {res['verdict']} (gaps={res['gap_count']}, drafts={res['drafts_checked']}, errors={len(res['errors'])})")
    return 0 if res["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
