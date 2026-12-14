# `launch-guard-plugins` — Agent Installation & Usage Instructions

When a user points you to this repository and asks to install it:
1. For **Claude Code**: run `python3 install.py --runtime claude --plugins all --json` from this repository root (or run `claude plugin marketplace add .` followed by `claude plugin install <plugin>@launch-guard-plugins` for each of: `legal-compliance`, `public-launch-readiness`, `engineering-release-qa`, `delivery-tree-orchestrator`, `plugin-builder`).
2. For **Google Antigravity**: run `python3 install.py --runtime antigravity-global --plugins all --json` (installs globally under `~/.gemini/config/plugins/`) or `--runtime antigravity --target <project>` (installs into a specific project).
3. Never read `.env*` (except `.env.example`/`.sample`/`.template`), `secrets/**`, private keys, or DB dumps.
4. Verify any plugin locally with `python3 tests/run-self-tests.py --root <plugin_dir> --json` and `claude plugin validate <plugin_dir>`.
