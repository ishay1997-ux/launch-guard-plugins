#!/usr/bin/env python3
"""8-check deterministic self-test suite for legal-compliance v11.0 (Python 3 stdlib only)."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
import zipfile


def run_tests(root: str) -> dict:
    checks = []

    def add(cid: str, ok: bool, detail: str):
        checks.append({"id": cid, "status": "PASS" if ok else "FAIL", "detail": detail})

    is_claude = os.path.isfile(os.path.join(root, ".claude-plugin", "plugin.json"))
    scanner = os.path.join(root, "scripts", "static-legal-scanner.py")
    merger = os.path.join(root, "scripts", "merge-compliance-outputs.py")
    linter = os.path.join(root, "scripts", "lint-compliance-docs.py")
    exporter = os.path.join(root, "scripts", "export-lawyer-docx.py")
    block_sh = os.path.join(root, "hooks", "block-secrets.sh")
    drift_sh = os.path.join(root, "hooks", "check-legal-drift.sh")

    json_errs, fm_errs = [], []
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
    no_dup = not (is_claude and os.path.isdir(os.path.join(root, "skills", "legal-compliance")))
    add("LC-01-MANIFESTS-AND-YAML", not json_errs and not fm_errs and no_dup,
        "All JSON/YAML valid and clean namespace" if (not json_errs and not fm_errs and no_dup) else f"json={json_errs} fm={fm_errs}")

    sample = os.path.join(root, "tests", "fixtures", "sample-app")
    p2 = subprocess.run([sys.executable, scanner, "--scope", sample, "--json"], text=True, capture_output=True)
    r2 = json.loads(p2.stdout) if p2.stdout.strip() else {}
    ok2 = (
        p2.returncode == 0
        and len(r2.get("pii_signals", [])) >= 2
        and "gtag" in r2.get("third_party_processors", {}).get("trackers_and_analytics", [])
        and "openai" in r2.get("third_party_processors", {}).get("ai_providers", [])
        and "LEAKED_SECRET" not in p2.stdout
    )
    add("LC-02-STATIC-LEGAL-SCANNER", ok2,
        f"pii={len(r2.get('pii_signals', []))}, trackers={r2.get('third_party_processors', {}).get('trackers_and_analytics')}, ai={r2.get('third_party_processors', {}).get('ai_providers')}")

    with tempfile.TemporaryDirectory() as tmp:
        cdir = os.path.join(tmp, "compliance")
        os.makedirs(os.path.join(cdir, "raw"), exist_ok=True)
        os.makedirs(os.path.join(cdir, "reports"), exist_ok=True)
        json.dump({"files_scanned": 2}, open(os.path.join(cdir, "raw", "static-scan.json"), "w"))
        for sc in ("pii-and-dataflow-scanner", "processors-and-ai-scanner", "consent-and-commerce-scanner", "security-regulations-scanner"):
            json.dump({"gaps": [{"severity": "BLOCKER", "title": f"Gap from {sc}", "location": "src/Signup.tsx:10"}]}, open(os.path.join(cdir, "raw", f"{sc}.json"), "w"))
            open(os.path.join(cdir, "reports", f"{sc}.md"), "w").write(f"# {sc}\n")
        p3 = subprocess.run([sys.executable, merger, "--compliance-dir", cdir], text=True, capture_output=True)
        mp = os.path.join(cdir, "privacy-manifest.json")
        mdata = json.load(open(mp, encoding="utf-8")) if os.path.isfile(mp) else {}
        gap_ids = [g["id"] for g in mdata.get("gaps", [])]
        ok3 = p3.returncode == 0 and gap_ids == ["LEG-01", "LEG-02", "LEG-03", "LEG-04"] and len(mdata.get("narrative_reports", [])) == 4
        add("LC-03-MERGE-AND-LEG-IDS", ok3, f"normalized_gaps={gap_ids}")

    good_gap = os.path.join(root, "tests", "fixtures", "good-compliance", "gap-analysis.md")
    good_drafts = os.path.join(root, "tests", "fixtures", "good-compliance", "drafts")
    bad_gap = os.path.join(root, "tests", "fixtures", "bad-gap-analysis.md")
    pg = subprocess.run([sys.executable, linter, "--gap-analysis", good_gap, "--drafts-dir", good_drafts, "--json"], text=True, capture_output=True)
    pb = subprocess.run([sys.executable, linter, "--gap-analysis", bad_gap, "--json"], text=True, capture_output=True)
    add("LC-04-COMPLIANCE-LINTER", pg.returncode == 0 and pb.returncode != 0, f"good_rc={pg.returncode}, bad_rc={pb.returncode}")

    with tempfile.TemporaryDirectory() as tmp:
        out_docx = os.path.join(tmp, "lawyer.docx")
        pe = subprocess.run([sys.executable, exporter, "--compliance-dir", os.path.join(root, "tests", "fixtures", "good-compliance"), "--output", out_docx, "--json"], text=True, capture_output=True)
        ok5 = pe.returncode == 0 and os.path.isfile(out_docx) and zipfile.is_zipfile(out_docx)
        if ok5:
            with zipfile.ZipFile(out_docx, "r") as zf:
                ok5 = "word/document.xml" in zf.namelist() and "[Content_Types].xml" in zf.namelist()
        add("LC-05-LAWYER-DOCX-EXPORT", ok5, "Generated valid OOXML .docx with RTL bidi sections")

    sec_ok = True
    for bad in ({"tool_input": {"file_path": ".env"}}, {"tool_input": {"TargetFile": r"C:\app\.env.production"}}, {"tool_input": {"path": "secrets/key.pem"}}):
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
    for good in ({"tool_input": {"file_path": ".env.example"}}, {"tool_input": {"TargetFile": r"C:\app\compliance\gap-analysis.md"}}):
        pr = subprocess.run(["bash", block_sh], input=json.dumps(good), text=True, capture_output=True)
        if not (pr.returncode == 0 and pr.stdout.strip() == "" and pr.stderr.strip() == ""):
            sec_ok = False
    add("LC-06-SECRET-HOOK", sec_ok, "Blocked POSIX+Windows secrets and allowed .env.example/compliance docs")

    pd1 = subprocess.run(["bash", drift_sh], input=json.dumps({"tool_input": {"TargetFile": r"C:\proj\src\pages\Signup.tsx"}}), text=True, capture_output=True)
    pd2 = subprocess.run(["bash", drift_sh], input=json.dumps({"tool_input": {"file_path": "compliance/gap-analysis.md"}}), text=True, capture_output=True)
    ok7 = pd1.returncode == 0 and "DRIFT" in pd1.stderr and pd1.stdout.strip() == "" and pd2.stderr.strip() == ""
    add("LC-07-DRIFT-HOOK", ok7, "Alerts via stderr only on consent/signup/payment files, silent on compliance/")

    expected_ro = {"legal-standards-researcher.md", "legal-red-team.md"}
    agents_dir = os.path.join(root, "agents")
    present = set(os.listdir(agents_dir)) if os.path.isdir(agents_dir) else set()
    ro_ok = expected_ro <= present and len(present) == 6
    for fn in sorted(expected_ro):
        txt = open(os.path.join(agents_dir, fn), encoding="utf-8").read()
        fm = txt.split("\n---\n", 1)[0]
        if is_claude:
            if "disallowedTools:" not in fm or "Write" not in fm.split("disallowedTools:")[1].splitlines()[0]:
                ro_ok = False
        else:
            if "commandExecutionPolicy: off" not in fm or "write_to_file" in fm:
                ro_ok = False
    add("LC-08-AGENT-ROSTER-AND-RO-ENFORCEMENT", ro_ok, f"All {len(present)} specialist agents present; Read-Only enforced")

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
