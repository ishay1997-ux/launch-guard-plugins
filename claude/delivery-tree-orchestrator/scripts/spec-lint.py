#!/usr/bin/env python3
"""Deterministic EARS & specification clarity linter for Master PRD, Epic Specs & Tickets (stdlib only)."""

import argparse
import json
import os
import re

FORBIDDEN_UNFINISHED = ("TODO", "TBD", "FILL_ME", "WIP", "???")
VAGUE_QUALIFIERS = [
    r"\buser[- ]friendly\b",
    r"\beasy to use\b",
    r"\bfast enough\b",
    r"\bappropriate(?:ly)?\b",
    r"\bseveral\b",
    r"\betc\.?\b",
    r"\bas needed\b",
    r"בערך",
    r"כמה שיותר מהר",
    r"וכו['\"]?",
]


def lint_file(path: str, doc_type: str) -> dict:
    errors = []
    warnings = []

    if not os.path.isfile(path):
        return {"verdict": "FAIL", "path": path, "errors": [{"code": "MISSING_FILE", "message": f"Not found: {path}"}], "warnings": []}

    with open(path, "r", encoding="utf-8") as f:
        txt = f.read()

    for idx, line in enumerate(txt.splitlines(), start=1):
        for bad in FORBIDDEN_UNFINISHED:
            if bad in line:
                errors.append({"code": "UNFINISHED_PLACEHOLDER", "line": idx, "message": f"Found placeholder '{bad}'"})
        for pat in VAGUE_QUALIFIERS:
            m = re.search(pat, line, re.I)
            if m:
                warnings.append({"code": "VAGUE_QUALIFIER", "line": idx, "message": f"Vague qualifier '{m.group(0)}' — replace with measurable EARS criterion"})

    if doc_type == "prd":
        if not re.search(r"\bE\d{2}\b", txt):
            errors.append({"code": "NO_EPICS", "message": "Master PRD must define vertical Epics (E01, E02, ...)"})
        if not re.search(r"\b(LEG|REQ-PUB|REL-QA|CAP|E\d{2}-REQ)-[\w-]+", txt):
            warnings.append({"code": "NO_VERBATIM_IDS", "message": "Master PRD should reference verbatim source IDs (LEG-*, REQ-PUB-*, REL-QA-*, CAP-*)"})

    elif doc_type == "spec":
        if "contract" not in txt.lower() and "חוז" not in txt:
            warnings.append({"code": "MISSING_CONTRACTS", "message": "Epic Spec should explicitly define Shared Contracts"})
        if "reference" not in txt.lower() and "רפרנס" not in txt:
            warnings.append({"code": "MISSING_REFERENCES", "message": "Epic Spec should include a Curated Reference Map"})

    elif doc_type == "ticket":
        ac_matches = re.findall(r"\bAC-\d+\b", txt)
        if not ac_matches:
            errors.append({"code": "MISSING_AC", "message": "Ticket must define numbered binary Acceptance Criteria (AC-1, AC-2, ...)"})
        if "allowed_files" not in txt and "גבולות נגיעה" not in txt and "File Ownership" not in txt:
            errors.append({"code": "MISSING_FILE_OWNERSHIP", "message": "Ticket must declare File Ownership / allowed_files boundaries"})
        if "verify_cmd" not in txt and "פקודת אימות" not in txt:
            warnings.append({"code": "MISSING_VERIFY_CMD", "message": "Ticket should specify a local verify_cmd"})

    return {
        "verdict": "PASS" if not errors else "FAIL",
        "path": path,
        "doc_type": doc_type,
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint PRD, Epic Spec, or Ticket for EARS clarity and completeness.")
    ap.add_argument("--file", required=True)
    ap.add_argument("--type", choices=["prd", "spec", "ticket"], required=True)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    res = lint_file(args.file, args.type)
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"Spec Lint ({res['doc_type']}): {res['verdict']} (errors={len(res['errors'])}, warnings={len(res['warnings'])})")
    return 0 if res["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
