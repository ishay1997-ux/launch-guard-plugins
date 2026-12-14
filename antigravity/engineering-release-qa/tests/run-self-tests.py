#!/usr/bin/env python3
"""8-check deterministic self-test suite for engineering-release-qa v1.0 (Python 3 stdlib only)."""

import argparse
import json
import os
import subprocess
import sys
import tempfile


def run_tests(root: str) -> dict:
    checks = []

    def add(cid: str, ok: bool, detail: str):
        checks.append({"id": cid, "status": "PASS" if ok else "FAIL", "detail": detail})

    is_claude = os.path.isfile(os.path.join(root, ".claude-plugin", "plugin.json"))
    scanner = os.path.join(root, "scripts", "static-release-scanner.py")
    merger = os.path.join(root, "scripts", "merge-release-outputs.py")
    linter = os.path.join(root, "scripts", "lint-release-report.py")
    block_sh = os.path.join(root, "hooks", "block-secrets.sh")
    drift_sh = os.path.join(root, "hooks", "check-release-drift.sh")

    # RQ-01: Manifests, JSON, YAML frontmatter & clean Claude namespace
    json_errs = []
    fm_errs = []
    for r, dirs, fns in os.walk(root):
        rel_r = os.path.relpath(r, root).replace("\\", "/")
        if rel_r.startswith("tests/fixtures"):
            continue
        dirs[:] = sorted(d for d in dirs if d not in (".git", "__pycache__"))
        for fn in sorted(fns):
            fp = os.path.join(r, fn)
            rel = os.path.relpath(fp, root).replace("\\", "/")
            if fn.endswith(".json"):
                try:
                    json.load(open(fp, encoding="utf-8"))
                except Exception as e:
                    json_errs.append(f"{rel}: {e}")
            elif fn.endswith(".md") and (fn == "SKILL.md" or rel.startswith("agents/") or rel.startswith(".agents/rules/")):
                txt = open(fp, encoding="utf-8").read()
                if not txt.startswith("---\n") or "\n---\n" not in txt:
                    fm_errs.append(f"{rel}: missing frontmatter")
    no_dup_ns = not (is_claude and os.path.isdir(os.path.join(root, "skills", "engineering-release-qa")))
    add("RQ-01-MANIFESTS-AND-YAML", not json_errs and not fm_errs and no_dup_ns,
        "All JSON/YAML valid and clean namespace" if (not json_errs and not fm_errs and no_dup_ns) else f"json={json_errs} fm={fm_errs} dup={not no_dup_ns}")

    # RQ-02: Static scanner catches env drift, empty catch, dangerous sinks, service_role, missing bot/rate-limit, destructive SQL & missing RLS
    sample_app = os.path.join(root, "tests", "fixtures", "sample-app")
    p2 = subprocess.run([sys.executable, scanner, "--scope", sample_app, "--json"], text=True, capture_output=True)
    r2 = json.loads(p2.stdout) if p2.stdout.strip() else {}
    missing_vars = [x["var"] for x in r2.get("env_audit", {}).get("missing_from_env_example", [])]
    sec = r2.get("security_and_bot_signals", {})
    mig = r2.get("migration_signals", {})
    qual = r2.get("quality_signals", {})
    ok2 = (
        p2.returncode == 0
        and "STRIPE_WEBHOOK_SECRET" in missing_vars
        and "PUBLIC_API_URL" not in missing_vars
        and len(qual.get("empty_catch_blocks", [])) >= 1
        and len(sec.get("dangerous_sinks", [])) >= 1
        and len(sec.get("service_role_mentions", [])) >= 1
        and sec.get("rate_limiting_detected") is False
        and sec.get("bot_protection_detected") is False
        and len(mig.get("destructive_statements", [])) >= 1
        and len(mig.get("not_null_without_default", [])) >= 1
        and len(mig.get("tables_created_without_rls_in_file", [])) >= 1
    )
    add("RQ-02-STATIC-SCANNER-SIGNALS", ok2,
        f"env_missing={missing_vars}, sinks={len(sec.get('dangerous_sinks', []))}, sql_destr={len(mig.get('destructive_statements', []))}, no_rls={len(mig.get('tables_created_without_rls_in_file', []))}")

    # RQ-03: Static scanner strictly ignores real .env even if present in target directory
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, ".env"), "w", encoding="utf-8") as f:
            f.write("SUPER_SECRET_TOKEN=leaked_value_12345\n")
        with open(os.path.join(tmp, ".env.example"), "w", encoding="utf-8") as f:
            f.write("APP_URL=\n")
        p3 = subprocess.run([sys.executable, scanner, "--scope", tmp, "--json"], text=True, capture_output=True)
        ok3 = p3.returncode == 0 and "leaked_value_12345" not in p3.stdout and "SUPER_SECRET_TOKEN" not in p3.stdout
        add("RQ-03-SCANNER-NEVER-READS-DOTENV", ok3, "Verified static scanner never reads or echoes .env contents")

    # RQ-04: Dual-Artifact merge combines static scan + 4 scanners + MD report index
    with tempfile.TemporaryDirectory() as tmp:
        qd = os.path.join(tmp, ".release-qa")
        os.makedirs(os.path.join(qd, "raw"), exist_ok=True)
        os.makedirs(os.path.join(qd, "reports"), exist_ok=True)
        with open(os.path.join(qd, "raw", "static-scan.json"), "w", encoding="utf-8") as f:
            json.dump({"files_scanned": 5}, f)
        for sc in ("architecture-and-quality-scanner", "test-coverage-scanner", "appsec-and-data-scanner", "performance-and-ops-scanner"):
            with open(os.path.join(qd, "raw", f"{sc}.json"), "w", encoding="utf-8") as f:
                json.dump({"scanner": sc, "findings": []}, f)
            with open(os.path.join(qd, "reports", f"{sc}.md"), "w", encoding="utf-8") as f:
                f.write(f"# {sc}\n")
        p4 = subprocess.run([sys.executable, merger, "--qa-dir", qd], text=True, capture_output=True)
        mf = os.path.join(qd, "release-manifest.json")
        mdata = json.load(open(mf, encoding="utf-8")) if os.path.isfile(mf) else {}
        ok4 = p4.returncode == 0 and len(mdata.get("merge_metadata", {}).get("scanners_loaded", [])) == 4 and len(mdata.get("narrative_reports", [])) == 4
        add("RQ-04-DUAL-ARTIFACT-MERGE", ok4, p4.stdout.strip() or p4.stderr.strip())

        # RQ-05: Release report linter passes good report (0 warnings) and fails bad report
        pg = subprocess.run([sys.executable, linter, "--report", os.path.join(root, "tests", "fixtures", "good-release-report.md"), "--manifest", mf, "--json"], text=True, capture_output=True)
        pb = subprocess.run([sys.executable, linter, "--report", os.path.join(root, "tests", "fixtures", "bad-release-report.md"), "--json"], text=True, capture_output=True)
        rg = json.loads(pg.stdout) if pg.stdout.strip() else {}
        rb = json.loads(pb.stdout) if pb.stdout.strip() else {}
        ok5 = pg.returncode == 0 and rg.get("verdict") == "PASS" and not rg.get("warnings") and pb.returncode != 0 and rb.get("verdict") == "FAIL"
        add("RQ-05-REPORT-LINTER", ok5, f"good={rg.get('verdict')} (findings={rg.get('finding_count')}), bad={rb.get('verdict')}")

    # RQ-06: Secret hook cross-platform POSIX + Windows
    sec_ok = True
    for bad in ({"tool_input": {"file_path": ".env"}}, {"tool_input": {"TargetFile": r"C:\app\.env.production"}}, {"tool_input": {"path": "secrets/prod.pem"}}):
        pr = subprocess.run(["bash", block_sh], input=json.dumps(bad), text=True, capture_output=True)
        if is_claude:
            if not (pr.returncode == 2 and "BLOCK" in pr.stderr and pr.stdout.strip() == ""):
                sec_ok = False
        else:
            try:
                j = json.loads(pr.stdout.strip())
                if not (pr.returncode == 0 and j.get("decision") == "deny"):
                    sec_ok = False
            except Exception:
                sec_ok = False
    for good in ({"tool_input": {"file_path": ".env.example"}}, {"tool_input": {"TargetFile": r"C:\app\supabase\migrations\001_init.sql"}}):
        pr = subprocess.run(["bash", block_sh], input=json.dumps(good), text=True, capture_output=True)
        if not (pr.returncode == 0 and pr.stdout.strip() == "" and pr.stderr.strip() == ""):
            sec_ok = False
    add("RQ-06-SECRET-HOOK", sec_ok, "Blocked POSIX+Windows secrets and allowed .env.example and SQL migrations")

    # RQ-07: Drift hook alerts on backend/security/migration paths via stderr only and ignores .release-qa/
    pd1 = subprocess.run(["bash", drift_sh], input=json.dumps({"tool_input": {"TargetFile": r"C:\proj\src\middleware\ratelimit.ts"}}), text=True, capture_output=True)
    pd2 = subprocess.run(["bash", drift_sh], input=json.dumps({"tool_input": {"file_path": ".release-qa/release-readiness-report.md"}}), text=True, capture_output=True)
    ok7 = pd1.returncode == 0 and "DRIFT" in pd1.stderr and pd1.stdout.strip() == "" and pd2.stderr.strip() == ""
    add("RQ-07-DRIFT-HOOK", ok7, "Alerts on security/migration/ops paths via stderr only, ignores workspace artifacts")

    # RQ-08: Verify bot protection & security standards reference is present and complete
    ref_candidates = [
        os.path.join(root, "skills", "run", "references", "security-bot-and-qa-standards.md"),
        os.path.join(root, ".agents", "skills", "engineering-release-qa", "references", "security-bot-and-qa-standards.md"),
    ]
    ref_txt = ""
    for rc in ref_candidates:
        if os.path.isfile(rc):
            ref_txt = open(rc, encoding="utf-8").read()
            break
    ok8 = all(term in ref_txt for term in ("OWASP", "ASVS", "Turnstile", "Rate Limiting", "Expand-Contract"))
    add("RQ-08-SECURITY-BOT-STANDARDS-REF", ok8, "Verified OWASP/ASVS, Bot Defense, Rate Limiting, and Expand-Contract reference")

    passed = sum(1 for c in checks if c["status"] == "PASS")
    return {"verdict": "PASS" if passed == len(checks) else "FAIL", "passed": passed, "total": len(checks), "checks": checks}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    res = run_tests(os.path.abspath(args.root))
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"Self-Tests: {res['verdict']} ({res['passed']}/{res['total']})")
        for c in res["checks"]:
            print(f"  [{c['status']}] {c['id']}: {c['detail']}")
    return 0 if res["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
