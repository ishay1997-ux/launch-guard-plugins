# Security Policy & Built-In Secret Protection (`launch-guard-plugins`)

## Built-In Defense-in-Depth Guardrails
Every plugin in this repository ships with layered security controls so users can run them safely on real codebases:
1. **Secret-Blocking Hooks & Policies:** `PreToolUse` / `BeforeTool` hooks (`hooks/block-secrets.sh`), always-on rules (`.agents/rules/*.md`), and Gemini CLI policies (`policies/*.toml`) block reading `.env`, `.env.local`, `.env.production`, `secrets/**`, `*.pem`, `*.key`, `*credentials*`, `*service_role*`, and DB dumps — while allowing `.env.example`, `.env.sample`, and `.env.template`.
2. **Read-Only External & Reviewer Subagents:** All web-research agents (`*-researcher.md`) and independent review/Red-Team agents (`*-red-team.md`, `*-reviewer.md`) run with zero file-write, edit, or shell execution permissions (`disallowedTools` in Claude Code; `commandExecutionPolicy: off` in Antigravity).
3. **Zero Third-Party Python Dependencies:** All deterministic scanners, linters, mergers, and gate scripts use Python 3's standard library (`stdlib`) only — zero `pip install` supply-chain surface.
4. **Explicit Approval Gates:** Audit and planning phases never modify application source code until the user explicitly approves the generated PRD/Report/Ticket.

## Reporting a Vulnerability
If you find a security issue or hook bypass in any plugin, please open a private security advisory on GitHub or report it directly to the repository maintainer before public disclosure.
