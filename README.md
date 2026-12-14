<div align="center">

# `launch-guard-plugins`

**Modular 5-plugin multi-agent launch & security suite for Claude Code, Google Antigravity, and Gemini CLI.**

[![Verify All Plugins](https://github.com/ishay1997-ux/launch-guard-plugins/actions/workflows/verify-plugins.yml/badge.svg)](https://github.com/ishay1997-ux/launch-guard-plugins/actions/workflows/verify-plugins.yml)
[![Plugins](https://img.shields.io/badge/plugins-5-2563eb)](#plugin-catalog)
[![Self-Tests](https://img.shields.io/badge/self--tests-82%2F82%20passing-10b981)](#local-verification)
[![Dependencies](https://img.shields.io/badge/python-3%20stdlib%20only-334155)](#architecture--security)
[![License: MIT](https://img.shields.io/badge/license-MIT-eab308)](LICENSE)

**English** · [עברית (README.he.md)](README.he.md)

</div>

---

`launch-guard-plugins` turns pre-launch readiness into a deterministic, multi-agent engineering pipeline—covering **privacy & legal compliance**, **accessibility / RTL / SEO / UX**, **AppSec / bot defense / database migrations**, and **persona-owned delivery execution** with strict secret isolation and cold-start Red-Team verification.

```mermaid
flowchart LR
    A["1. legal-compliance<br/>(LEG-XX)"] --> D["4. delivery-tree-orchestrator<br/>(:launch-all / Master PRD -> DAG)"]
    B["2. public-launch-readiness<br/>(REQ-PUB-XX + a11y widget)"] --> D
    C["3. engineering-release-qa<br/>(REL-QA-XX)"] --> D
    D --> E["Read-Only Reviewers (1-3)<br/>& Incremental Retro Gate"]
    F["5. plugin-builder<br/>(Scaffold, Verify & Package)"] -.-> A
    F -.-> B
    F -.-> C
```

---

## Quick Start

### Option A — Point Your AI Agent at This Repo
Paste the repository URL into **Claude Code**, **Google Antigravity**, or **Gemini CLI** and ask it to install the suite. Agents automatically follow [`CLAUDE.md`](CLAUDE.md) and run the zero-dependency [`install.py`](install.py) script.

### Option B — Claude Code (Direct from GitHub Marketplace)
Install all 5 plugins—or only the specific ones you need—without cloning manually:

```bash
# 1. Register the marketplace (once)
claude plugin marketplace add ishay1997-ux/launch-guard-plugins

# 2. Install all plugins or pick only what you need
claude plugin install legal-compliance@launch-guard-plugins
claude plugin install public-launch-readiness@launch-guard-plugins
claude plugin install engineering-release-qa@launch-guard-plugins
claude plugin install delivery-tree-orchestrator@launch-guard-plugins
claude plugin install plugin-builder@launch-guard-plugins

# Or inside Claude Code chat:
# /plugin install public-launch-readiness --marketplace ishay1997-ux/launch-guard-plugins
```

<details>
<summary>Install locally from a cloned repo (Claude Code, Google Antigravity, Gemini CLI)</summary>

#### 1. Claude Code (via `install.py`)
```bash
git clone https://github.com/ishay1997-ux/launch-guard-plugins.git
cd launch-guard-plugins

# Install all 5 plugins:
python3 install.py --runtime claude --plugins all --json

# Or selective install:
python3 install.py --runtime claude --plugins legal-compliance,public-launch-readiness --json

# Ephemeral single-session load (no global install):
claude --plugin-dir ./claude/public-launch-readiness
```

#### 2. Google Antigravity (Global or Per-Project)
> **Important:** Do not manually copy `antigravity/*` folders over each other—use `install.py` so `GEMINI.md`, `hooks.json`, and `templates/` merge cleanly without collisions.

```bash
# Global install into ~/.gemini/config/plugins/ (recommended — includes /launch-all):
python3 install.py --runtime antigravity-global --plugins all --json

# Or install into a single target project (.agents/ + GEMINI.md + merged hooks.json):
python3 install.py --runtime antigravity --target /path/to/your-project --plugins all --json
```

#### 3. Gemini CLI
```bash
python3 install.py --runtime gemini-cli --plugins all --json

# Or link each extension manually:
gemini extensions link ./antigravity/legal-compliance
gemini extensions link ./antigravity/public-launch-readiness
gemini extensions link ./antigravity/engineering-release-qa
gemini extensions link ./antigravity/delivery-tree-orchestrator
gemini extensions link ./antigravity/plugin-builder
```

</details>

---

## Plugin Catalog

| # | Plugin | Version | Scope & Artifacts | Claude Code | Antigravity / Gemini CLI |
| :-: | :--- | :---: | :--- | :--- | :--- |
| **1** | **[`legal-compliance`](claude/legal-compliance/)** | `v11.1.0` | Israeli Privacy Amendment 13, Security Regs, Anti-Spam §30A, GDPR/CCPA/AI Act, Hebrew drafts, lawyer `.docx` export (`LEG-XX`) | `/legal-compliance:full` (`audit`, `scan`, `draft`, `verify`, `drift-check`) | `/legal-compliance` |
| **2** | **[`public-launch-readiness`](claude/public-launch-readiness/)** | `v2.1.0` | WCAG 2.2 + IS 5568, **bundled React accessibility widget** (`assets/accessibility-widget/`), RTL/BiDi & mobile, Open Graph/SEO, persona-locked UX (`REQ-PUB-XX`) | `/public-launch-readiness:full` (`audit`, `scan`, `verify`, `apply`, `attach-widget`) | `/public-launch-readiness` |
| **3** | **[`engineering-release-qa`](claude/engineering-release-qa/)** | `v1.1.0` | Architecture & AI-code quality, test coverage, OWASP/ASVS, RLS/IDOR, bot defense & rate limiting, `Expand-Contract` migrations, `.env.example`, Smoke & Rollback (`REL-QA-XX`) | `/engineering-release-qa:full` (`audit`, `scan`, `verify`, `apply`) | `/engineering-release-qa` |
| **4** | **[`delivery-tree-orchestrator`](claude/delivery-tree-orchestrator/)** | `v1.2.0` | **Master `:launch-all` orchestrator** + deterministic intake from all 3 audit plugins → `Master PRD` → `Epic Spec` → Atomic Tickets & DAG, 1–3 Read-Only reviewers & incremental retro gates | `/delivery-tree-orchestrator:launch-all` / `:full` (`ingest`, `plan`, `build`, `review`, `retro`) | `/delivery-tree-orchestrator` (`launch-all`) |
| **5** | **[`plugin-builder`](claude/plugin-builder/)** | `v4.1.0` | Multi-agent plugin design, Research Hard Gate, dual-runtime scaffolding, bundle hygiene verification & clean NotebookLM knowledge packs | `/plugin-builder:full` (`build`, `audit`, `scaffold`, `package`) | `/plugin-builder` |

---

## Recommended Workflow

1. **One-command end-to-end launch guard (recommended):**
   Run `/delivery-tree-orchestrator:launch-all` in Claude Code (or `/launch-all` in Antigravity) to execute `legal-compliance` → `public-launch-readiness` → `engineering-release-qa` → `delivery-tree-orchestrator` sequentially, pausing only for user interviews and approval gates.
2. **Or run individual phases:**
   * `/legal-compliance:full` → `compliance/privacy-manifest.json`, `gap-analysis.md` (`LEG-XX`), Hebrew drafts & `lawyer-review-pack.docx`
   * `/public-launch-readiness:full` → `.launch-readiness/public-launch-prd.md` (`REQ-PUB-XX`)
   * `/engineering-release-qa:full` → `.release-qa/release-readiness-report.md` (`REL-QA-XX`)
   * `/delivery-tree-orchestrator:full` → deterministically ingests all `LEG-*`, `REQ-PUB-*`, and `REL-QA-*` findings into an executable ticket tree (`:plan` → `:build` → `:review` → `:retro`)
3. **Bundled React Accessibility Widget:**
   `public-launch-readiness` ships with `AccessibilityWidget` v1.0.0 (`slot_status: "ready"` in `WIDGET-SPEC.yaml`). See [`INTEGRATION.md`](claude/public-launch-readiness/assets/accessibility-widget/INTEGRATION.md) for peer dependencies, CSS import order, and customization.

---

## Architecture & Security

* **Multi-Layer Secret Isolation:** `PreToolUse` / `BeforeTool` shell hooks (`hooks/block-secrets.sh`), always-on rules (`.agents/rules/`), and Gemini CLI policies (`policies/*.toml`) block reading `.env*` (except `.env.example`, `.env.sample`, `.env.template`), `secrets/**`, private keys, and DB dumps.
* **Cold-Start Read-Only Red-Team:** Research and review agents run with zero write/edit/shell permissions (`disallowedTools` in Claude Code, `commandExecutionPolicy: off` in Antigravity). Builders never review their own tickets.
* **Dual-Artifact Determinism:** Every scanner emits paired `Markdown` + `JSON` outputs validated and merged by zero-dependency **Python 3 stdlib** scripts (zero `pip install` supply-chain surface).
* **Explicit Approval Gates:** Audit and planning phases never modify application source code until you explicitly approve the generated report, PRD, or ticket.

---

## Repository Structure

```text
launch-guard-plugins/
├── .claude-plugin/
│   └── marketplace.json            # Official Claude Code marketplace index (v1.1.0)
├── .github/workflows/
│   └── verify-plugins.yml          # CI running 82 self-tests + bundle hygiene on every push/PR
├── claude/                         # 5 plugins packaged for Claude Code
│   ├── legal-compliance/
│   ├── public-launch-readiness/    # Includes bundled React AccessibilityWidget
│   ├── engineering-release-qa/
│   ├── delivery-tree-orchestrator/
│   └── plugin-builder/
├── antigravity/                    # 5 plugins packaged for Google Antigravity & Gemini CLI
│   ├── legal-compliance/
│   ├── public-launch-readiness/
│   ├── engineering-release-qa/
│   ├── delivery-tree-orchestrator/
│   └── plugin-builder/
├── install.py                      # Zero-dependency cross-runtime installer (Python 3 stdlib)
├── CLAUDE.md                       # AI-agent installation & usage instructions
├── SECURITY.md                     # Defense-in-depth policy & vulnerability reporting
├── LICENSE                         # MIT License
├── README.md                       # English documentation (this file)
└── README.he.md                    # Hebrew documentation (תיעוד בעברית)
```

---

## Local Verification

Every plugin bundle ships with its own deterministic self-test suite (82 checks total across `claude/` and `antigravity/`) and passes `claude plugin validate` + `verify-plugin-bundle.py` with 0 hygiene issues:

```bash
# Run self-tests inside any plugin directory (e.g. claude/delivery-tree-orchestrator):
python3 claude/delivery-tree-orchestrator/tests/run-self-tests.py --root claude/delivery-tree-orchestrator --json

# Run bundle hygiene verifier on any plugin directory:
python3 claude/plugin-builder/scripts/verify-plugin-bundle.py --target claude/public-launch-readiness --json

# Validate marketplace & Claude Code plugin manifests:
claude plugin validate .
claude plugin validate ./claude/public-launch-readiness
```

*(On Windows, run self-tests from Git Bash or ensure Git Bash's `bash` precedes the WSL stub on `PATH` so hook scripts execute cleanly.)*

---

## Security & Contributing

* **Security Policy:** See [`SECURITY.md`](SECURITY.md) for built-in guardrails and private vulnerability reporting.
* **Contributing:** Fork the repo, create a feature branch, ensure all 82 self-tests and `verify-plugin-bundle.py` pass with 0 issues/warnings, and open a Pull Request against `main`.

## License

Released under the [MIT License](LICENSE).
