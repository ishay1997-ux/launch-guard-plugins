#!/usr/bin/env python3
"""8-check deterministic self-test suite for public-launch-readiness v2.0 (Python 3 stdlib only)."""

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
    scanner = os.path.join(root, "scripts", "static-launch-scanner.py")
    widget_chk = os.path.join(root, "scripts", "check-widget-slot.py")
    merger = os.path.join(root, "scripts", "merge-launch-outputs.py")
    linter = os.path.join(root, "scripts", "lint-launch-prd.py")
    block_sh = os.path.join(root, "hooks", "block-secrets.sh")
    drift_sh = os.path.join(root, "hooks", "check-launch-drift.sh")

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
    no_dup_ns = not (is_claude and os.path.isdir(os.path.join(root, "skills", "public-launch-readiness")))
    add("PL-01-MANIFESTS-AND-YAML", not json_errs and not fm_errs and no_dup_ns,
        "All JSON/YAML valid and clean namespace" if (not json_errs and not fm_errs and no_dup_ns) else f"json={json_errs} fm={fm_errs} dup={not no_dup_ns}")

    sample_app = os.path.join(root, "tests", "fixtures", "sample-app")
    p2 = subprocess.run([sys.executable, scanner, "--scope", sample_app, "--json"], text=True, capture_output=True)
    r2 = json.loads(p2.stdout) if p2.stdout.strip() else {}
    ok2 = (
        p2.returncode == 0
        and len(r2.get("open_graph_and_meta", {}).get("og_image_issues", [])) >= 2
        and len(r2.get("accessibility_signals", {}).get("images_missing_alt", [])) >= 1
        and len(r2.get("accessibility_signals", {}).get("paste_blocking_detected", [])) >= 1
        and len(r2.get("rtl_css_physical_properties", [])) >= 2
        and r2.get("html_rtl_lang", {}).get("has_dir_rtl") is False
    )
    add("PL-02-STATIC-SCANNER-SIGNALS", ok2,
        f"og_issues={len(r2.get('open_graph_and_meta', {}).get('og_image_issues', []))}, missing_alt={len(r2.get('accessibility_signals', {}).get('images_missing_alt', []))}, paste={len(r2.get('accessibility_signals', {}).get('paste_blocking_detected', []))}, phys_css={len(r2.get('rtl_css_physical_properties', []))}")

    p3_root = subprocess.run([sys.executable, widget_chk, "--plugin-root", root, "--json"], text=True, capture_output=True)
    r3_root = json.loads(p3_root.stdout) if p3_root.stdout.strip() else {}
    with tempfile.TemporaryDirectory() as tmp_empty:
        slot_empty = os.path.join(tmp_empty, "assets", "accessibility-widget")
        os.makedirs(slot_empty, exist_ok=True)
        with open(os.path.join(slot_empty, "WIDGET-SPEC.yaml"), "w", encoding="utf-8") as f:
            f.write('slot_status: "empty"\nwidget_name: ""\n')
        p3_empty = subprocess.run([sys.executable, widget_chk, "--plugin-root", tmp_empty, "--json"], text=True, capture_output=True)
        r3_e = json.loads(p3_empty.stdout) if p3_empty.stdout.strip() else {}
    with tempfile.TemporaryDirectory() as tmp:
        slot = os.path.join(tmp, "assets", "accessibility-widget")
        os.makedirs(slot, exist_ok=True)
        with open(os.path.join(slot, "WIDGET-SPEC.yaml"), "w", encoding="utf-8") as f:
            f.write('slot_status: "ready"\nwidget_name: "MyA11yWidget"\n')
        with open(os.path.join(slot, "AccessibilityWidget.tsx"), "w", encoding="utf-8") as f:
            f.write("export function AccessibilityWidget() { return null; }\n")
        p3_ready = subprocess.run([sys.executable, widget_chk, "--plugin-root", tmp, "--json"], text=True, capture_output=True)
        r3_r = json.loads(p3_ready.stdout) if p3_ready.stdout.strip() else {}
    add("PL-03-WIDGET-SLOT-DETECTION",
        r3_root.get("status") == "READY" and r3_root.get("spec_slot_status") == "ready" and r3_e.get("status") == "EMPTY_SLOT" and r3_r.get("status") == "READY",
        f"plugin={r3_root.get('status')}, empty={r3_e.get('status')}, populated={r3_r.get('status')}")

    with tempfile.TemporaryDirectory() as tmp:
        ld = os.path.join(tmp, ".launch-readiness")
        os.makedirs(os.path.join(ld, "raw"), exist_ok=True)
        os.makedirs(os.path.join(ld, "reports"), exist_ok=True)
        with open(os.path.join(ld, "raw", "static-scan.json"), "w", encoding="utf-8") as f:
            json.dump({"files_scanned": 3}, f)
        with open(os.path.join(ld, "widget-slot-status.json"), "w", encoding="utf-8") as f:
            json.dump({"status": "EMPTY_SLOT"}, f)
        for aud in ("share-seo-and-stores-scanner", "rtl-bidi-and-mobile-scanner", "accessibility-and-widget-scanner", "ux-flows-and-states-scanner"):
            with open(os.path.join(ld, "raw", f"{aud}.json"), "w", encoding="utf-8") as f:
                json.dump({"scanner": aud, "issues": []}, f)
            with open(os.path.join(ld, "reports", f"{aud}.md"), "w", encoding="utf-8") as f:
                f.write(f"# {aud}\n")
        p4 = subprocess.run([sys.executable, merger, "--launch-dir", ld], text=True, capture_output=True)
        mf = os.path.join(ld, "launch-manifest.json")
        mdata = json.load(open(mf, encoding="utf-8")) if os.path.isfile(mf) else {}
        ok4 = p4.returncode == 0 and len(mdata.get("merge_metadata", {}).get("scanners_loaded", [])) == 4 and len(mdata.get("narrative_reports", [])) == 4
        add("PL-04-DUAL-ARTIFACT-MERGE", ok4, p4.stdout.strip() or p4.stderr.strip())

        pg = subprocess.run([sys.executable, linter, "--prd", os.path.join(root, "tests", "fixtures", "good-launch-prd.md"), "--manifest", mf, "--json"], text=True, capture_output=True)
        pb = subprocess.run([sys.executable, linter, "--prd", os.path.join(root, "tests", "fixtures", "bad-launch-prd.md"), "--json"], text=True, capture_output=True)
        rg = json.loads(pg.stdout) if pg.stdout.strip() else {}
        rb = json.loads(pb.stdout) if pb.stdout.strip() else {}
        ok5 = pg.returncode == 0 and rg.get("verdict") == "PASS" and not rg.get("warnings") and pb.returncode != 0 and rb.get("verdict") == "FAIL"
        add("PL-05-PRD-LINTER", ok5, f"good={rg.get('verdict')} (reqs={rg.get('requirement_count')}), bad={rb.get('verdict')}")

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
    for good in ({"tool_input": {"file_path": ".env.example"}}, {"tool_input": {"TargetFile": r"C:\app\index.html"}}):
        pr = subprocess.run(["bash", block_sh], input=json.dumps(good), text=True, capture_output=True)
        if not (pr.returncode == 0 and pr.stdout.strip() == "" and pr.stderr.strip() == ""):
            sec_ok = False
    add("PL-06-SECRET-HOOK", sec_ok, "Blocked POSIX+Windows secrets and allowed .env.example/app files")

    pd1 = subprocess.run(["bash", drift_sh], input=json.dumps({"tool_input": {"TargetFile": r"C:\proj\src\components\Header.tsx"}}), text=True, capture_output=True)
    pd2 = subprocess.run(["bash", drift_sh], input=json.dumps({"tool_input": {"file_path": ".launch-readiness/public-launch-prd.md"}}), text=True, capture_output=True)
    ok7 = pd1.returncode == 0 and "DRIFT" in pd1.stderr and pd1.stdout.strip() == "" and pd2.stderr.strip() == ""
    add("PL-07-DRIFT-HOOK", ok7, "Alerts on UI/RTL/share paths via stderr only, ignores workspace artifacts")

    ok8 = (
        os.path.isfile(os.path.join(root, "assets", "accessibility-widget", "WIDGET-SPEC.yaml"))
        and os.path.isfile(os.path.join(root, "assets", "accessibility-widget", "INTEGRATION.md"))
    )
    add("PL-08-WIDGET-CONTRACT-FILES", ok8, "WIDGET-SPEC.yaml and INTEGRATION.md present")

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
