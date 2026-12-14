#!/usr/bin/env python3
"""Deterministic static engineering, security, bot-defense, env-drift & migration scanner (stdlib only).

NEVER reads .env, .env.local, .env.production, or secret files — reads ONLY .env.example/.sample/.template.
"""

import argparse
import datetime
import json
import os
import re

SKIP_DIRS = {
    ".git", "node_modules", "dist", "build", ".next", ".nuxt", ".venv", "venv",
    "__pycache__", ".release-qa", ".launch-readiness", ".plugin-builder", "compliance", "coverage",
}
CODE_EXTS = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".py", ".go", ".rb", ".java", ".cs", ".php"}
SQL_EXTS = {".sql"}
CONFIG_FILES = {"package.json", "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "pyproject.toml", "requirements.txt", "poetry.lock", "uv.lock", "next.config.js", "next.config.mjs", "next.config.ts", "vercel.json", "Dockerfile"}

ENV_REF_RE = re.compile(r"""(?:process\.env\.|import\.meta\.env\.)([A-Z][A-Z0-9_]{2,})|os\.(?:environ\.get|getenv)\(\s*["']([A-Z][A-Z0-9_]{2,})["']""")
ENV_EXAMPLE_LINE_RE = re.compile(r"^\s*([A-Z][A-Z0-9_]{2,})\s*=")

EMPTY_CATCH_RE = re.compile(r"catch\s*(?:\([^)]*\))?\s*\{\s*\}|except(?:\s+[^:]+)?:\s*\n\s*pass\b")
DANGEROUS_SINK_RE = re.compile(r"\b(dangerouslySetInnerHTML|innerHTML\s*=|eval\s*\(|new\s+Function\s*\(|shell\s*=\s*True)\b")
SERVICE_ROLE_RE = re.compile(r"\b(SUPABASE_SERVICE_ROLE_KEY|service_role)\b", re.I)
SENSITIVE_LOG_RE = re.compile(r"""(?:console\.log|print|logger\.(?:info|debug))\([^)]*(?:password|passwd|secret|authorization|api[_-]?key|access[_-]?token)""", re.I)
CORS_WILDCARD_CRED_RE = re.compile(r"""(?:origin\s*:\s*["']\*["']|Access-Control-Allow-Origin["']?\s*[:,]\s*["']\*["'])""", re.I)

RATE_LIMIT_RE = re.compile(r"\b(express-rate-limit|@upstash/ratelimit|rate-limiter-flexible|Ratelimit|rateLimit|slowapi|ThrottlerModule|django-ratelimit|rack-attack|limit_req)\b", re.I)
BOT_DEFENSE_RE = re.compile(r"\b(turnstile|cf-turnstile|hcaptcha|recaptcha|g-recaptcha|arkose|honeypot|botid)\b", re.I)
SEC_HEADERS_RE = re.compile(r"\b(helmet|Content-Security-Policy|Strict-Transport-Security|X-Content-Type-Options|X-Frame-Options|Referrer-Policy|Permissions-Policy)\b", re.I)
WEBHOOK_SIG_RE = re.compile(r"\b(constructEvent|timingSafeEqual|verifySignature|createHmac|hmac\.compare_digest)\b", re.I)

DESTRUCTIVE_SQL_RE = re.compile(r"\b(DROP\s+TABLE|DROP\s+COLUMN|TRUNCATE\s+TABLE|TRUNCATE\s+)\b", re.I)
NOT_NULL_ADD_RE = re.compile(r"\bALTER\s+TABLE\b[^\n;]*\bADD\s+(?:COLUMN\s+)?[^\n;]*\bNOT\s+NULL\b", re.I)
CREATE_TABLE_RE = re.compile(r"\bCREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?([a-zA-Z0-9_.\"`]+)", re.I)
RLS_ENABLE_RE = re.compile(r"\bENABLE\s+ROW\s+LEVEL\s+SECURITY\b", re.I)

TEST_FILE_RE = re.compile(r"(?:^|/)(?:__tests__/|tests?/|e2e/|cypress/|playwright/)|(?:\.(?:test|spec)\.[jt]sx?$)|(?:^|/)test_[^/]+\.py$|(?:_test\.go$)", re.I)


def parse_env_templates(scope_root: str) -> tuple:
    found_templates = []
    declared_vars = set()
    for candidate in (".env.example", ".env.sample", ".env.template"):
        fp = os.path.join(scope_root, candidate)
        if os.path.isfile(fp):
            found_templates.append(candidate)
            with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    if line.strip().startswith("#"):
                        continue
                    m = ENV_EXAMPLE_LINE_RE.match(line)
                    if m:
                        declared_vars.add(m.group(1))
    return found_templates, declared_vars


def scan_release(scope_root: str) -> dict:
    env_templates, declared_env = parse_env_templates(scope_root)
    referenced_env = {}

    res = {
        "schema_version": "1.0",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat(),
        "scope_root": scope_root,
        "files_scanned": 0,
        "env_audit": {
            "templates_found": env_templates,
            "declared_in_template_count": len(declared_env),
            "missing_from_env_example": [],
        },
        "quality_signals": {
            "empty_catch_blocks": [],
            "sensitive_logging": [],
            "todo_fixme_count": 0,
        },
        "security_and_bot_signals": {
            "dangerous_sinks": [],
            "service_role_mentions": [],
            "cors_wildcard_mentions": [],
            "rate_limiting_detected": False,
            "bot_protection_detected": False,
            "security_headers_detected": False,
            "webhook_signature_verification_detected": False,
            "lockfiles_found": [],
        },
        "migration_signals": {
            "sql_files_scanned": 0,
            "destructive_statements": [],
            "not_null_without_default": [],
            "tables_created_without_rls_in_file": [],
        },
        "test_inventory": {
            "test_file_count": 0,
            "sample_test_files": [],
        },
    }

    for root, dirs, files in os.walk(scope_root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for fn in sorted(files):
            # Strict secret exclusion: never touch .env (except templates) or key/dump files
            low = fn.lower()
            if (low == ".env" or low.startswith(".env.")) and low not in (".env.example", ".env.sample", ".env.template"):
                continue
            if low.endswith((".pem", ".key", ".p12", ".pfx", ".dump")):
                continue

            fp = os.path.join(root, fn)
            rel = os.path.relpath(fp, scope_root).replace("\\", "/")

            if low in ("package-lock.json", "pnpm-lock.yaml", "yarn.lock", "poetry.lock", "uv.lock"):
                res["security_and_bot_signals"]["lockfiles_found"].append(rel)

            if TEST_FILE_RE.search(rel):
                res["test_inventory"]["test_file_count"] += 1
                if len(res["test_inventory"]["sample_test_files"]) < 25:
                    res["test_inventory"]["sample_test_files"].append(rel)

            ext = os.path.splitext(low)[1]
            if ext not in CODE_EXTS and ext not in SQL_EXTS and fn not in CONFIG_FILES:
                continue

            try:
                with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                    txt = f.read()
            except Exception:
                continue

            res["files_scanned"] += 1

            # Security & bot defense positive detection across code + config
            if RATE_LIMIT_RE.search(txt):
                res["security_and_bot_signals"]["rate_limiting_detected"] = True
            if BOT_DEFENSE_RE.search(txt):
                res["security_and_bot_signals"]["bot_protection_detected"] = True
            if SEC_HEADERS_RE.search(txt):
                res["security_and_bot_signals"]["security_headers_detected"] = True
            if WEBHOOK_SIG_RE.search(txt):
                res["security_and_bot_signals"]["webhook_signature_verification_detected"] = True

            if ext in CODE_EXTS:
                res["quality_signals"]["todo_fixme_count"] += len(re.findall(r"\b(TODO|FIXME|HACK)\b", txt))

                for m in ENV_REF_RE.finditer(txt):
                    var = m.group(1) or m.group(2)
                    if var and var not in ("NODE_ENV", "MODE", "DEV", "PROD", "SSR", "BASE_URL", "PATH", "HOME", "PWD"):
                        referenced_env.setdefault(var, rel)

                for m in EMPTY_CATCH_RE.finditer(txt):
                    ln = txt[:m.start()].count("\n") + 1
                    res["quality_signals"]["empty_catch_blocks"].append(f"{rel}:{ln}")

                for m in SENSITIVE_LOG_RE.finditer(txt):
                    ln = txt[:m.start()].count("\n") + 1
                    res["quality_signals"]["sensitive_logging"].append(f"{rel}:{ln}")

                for m in DANGEROUS_SINK_RE.finditer(txt):
                    ln = txt[:m.start()].count("\n") + 1
                    res["security_and_bot_signals"]["dangerous_sinks"].append(f"{rel}:{ln}:{m.group(1)}")

                for m in SERVICE_ROLE_RE.finditer(txt):
                    ln = txt[:m.start()].count("\n") + 1
                    res["security_and_bot_signals"]["service_role_mentions"].append(f"{rel}:{ln}")

                for m in CORS_WILDCARD_CRED_RE.finditer(txt):
                    ln = txt[:m.start()].count("\n") + 1
                    res["security_and_bot_signals"]["cors_wildcard_mentions"].append(f"{rel}:{ln}")

            if ext in SQL_EXTS:
                res["migration_signals"]["sql_files_scanned"] += 1
                for m in DESTRUCTIVE_SQL_RE.finditer(txt):
                    ln = txt[:m.start()].count("\n") + 1
                    res["migration_signals"]["destructive_statements"].append(f"{rel}:{ln}:{m.group(1).strip()}")
                for m in NOT_NULL_ADD_RE.finditer(txt):
                    stmt = m.group(0)
                    if "DEFAULT" not in stmt.upper():
                        ln = txt[:m.start()].count("\n") + 1
                        res["migration_signals"]["not_null_without_default"].append(f"{rel}:{ln}")
                created_tables = CREATE_TABLE_RE.findall(txt)
                if created_tables and not RLS_ENABLE_RE.search(txt):
                    res["migration_signals"]["tables_created_without_rls_in_file"].append(f"{rel}: {', '.join(created_tables[:5])}")

    missing_env = []
    for var, first_rel in sorted(referenced_env.items()):
        if var not in declared_env:
            missing_env.append({"var": var, "first_seen": first_rel})
    res["env_audit"]["missing_from_env_example"] = missing_env

    return res


def main() -> int:
    ap = argparse.ArgumentParser(description="Static engineering, security, bot-defense & migration scanner.")
    ap.add_argument("--scope", default=".", help="Project root to scan")
    ap.add_argument("--output", default="", help="Optional JSON output file")
    ap.add_argument("--json", action="store_true", help="Print JSON to stdout")
    args = ap.parse_args()

    res = scan_release(os.path.abspath(args.scope))
    if args.output:
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        with open(args.output, "w", encoding="utf-8", newline="\n") as f:
            json.dump(res, f, indent=2, ensure_ascii=False)
            f.write("\n")
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(
            f"Scanned {res['files_scanned']} files | env_missing={len(res['env_audit']['missing_from_env_example'])} "
            f"| sinks={len(res['security_and_bot_signals']['dangerous_sinks'])} "
            f"| rate_limit={res['security_and_bot_signals']['rate_limiting_detected']} "
            f"| bot_defense={res['security_and_bot_signals']['bot_protection_detected']} "
            f"| tests={res['test_inventory']['test_file_count']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
