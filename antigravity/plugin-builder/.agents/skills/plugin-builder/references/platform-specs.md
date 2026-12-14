# Target Platform Conventions & Hygiene (Verified 2026)

## YAML Frontmatter Rules (All Platforms)
- Start with `---` on line 1 and close with `---`.
- Keep `description` clear and concise (target <= 180 chars) so always-on metadata stays lightweight.
- Quote any scalar value containing `: ` so lightweight YAML parsers do not break.
- Use `LF` (`\n`) line endings and UTF-8 across all text files.

## 1. Claude Code Plugins
- **Manifest:** `.claude-plugin/plugin.json` ONLY inside `.claude-plugin/` (`name` required; bump `version` on every release because plugins are cached).
- **Root Directories:** Place `skills/`, `agents/`, `hooks/`, `scripts/`, `templates/`, and `tests/` at the plugin root (NOT inside `.claude-plugin/`).
- **Avoid Double Namespaces & Generic `/run`:** Name each skill after its action (`skills/audit/SKILL.md`, `skills/scan/SKILL.md`, `skills/verify/SKILL.md`, `skills/apply/SKILL.md` -> `/<plugin>:audit`, `/<plugin>:scan`, etc.) instead of repeating the plugin name (`/<plugin>:<plugin>`) or hiding everything behind a single generic `/<plugin>:<action>`. Use `disable-model-invocation: true` on mutating actions (`apply`, `build`, `scaffold`). Put shared plugin reference docs in `references/` at the plugin root.
- **Environment Variables:**
  - `${CLAUDE_PLUGIN_ROOT}`: read-only plugin install path (changes across updates — never write mutable state here).
  - `${CLAUDE_PROJECT_DIR}`: user project root.
  - `${CLAUDE_PLUGIN_DATA}`: persistent plugin data directory that survives updates.
- **Subagents (`agents/*.md`):** Supported frontmatter includes `name`, `description`, `tools` (`Read, Grep, Glob, Write, Edit, WebSearch, WebFetch`), `disallowedTools` (evaluated before `tools`), `model` (`sonnet`, `opus`, `haiku`, `inherit`), `maxTurns`, `memory` (`user`, `project`, `local`), `effort`, `skills`, and `isolation`.
- **Hooks (`hooks/hooks.json`):** Requires top-level `"hooks"` object. For `PreToolUse` blocking, exit with **code `2`** and write the human-readable reason to `stderr` (or exit `0` with structured `hookSpecificOutput` containing `permissionDecision: "deny"`).
- **CLI Validation:** Test locally via `claude plugin validate ./my-plugin` and `claude --plugin-dir ./my-plugin`. Reserve `evals/` for `claude plugin eval`; keep deterministic suites in `tests/`.

## 2. Google Antigravity
- **Skills & Rules:** `.agents/skills/<skill-name>/SKILL.md` and `.agents/rules/*.md` (`trigger: always_on`).
- **Subagents (`agents/*.md`):** Use `subagent: true`, `model: flash` or `pro`, `tools` (`read_file, grep_search, find_by_name, write_to_file, google_web_search, web_fetch`), and `commandExecutionPolicy: off` for read-only/non-shell agents.
- **Hooks (`hooks.json` / `.agents/hooks.json`):** Supports `PreToolUse`, `PostToolUse`, and `Stop`. Because some GUI IDE builds may skip shell hooks, ALWAYS pair hooks with `.agents/rules/*.md` as a parallel guardrail.

## 3. Gemini CLI Extensions
- **Manifest & Context:** `gemini-extension.json` (`name`, `version`, `description`, `contextFileName: "GEMINI.md"`, `skills`, `agents`, `hooks`) + `GEMINI.md` + `policies/*.toml`.
- **Hook Event Names:** Gemini CLI uses `BeforeTool` and `AfterTool` (not `PreToolUse`/`PostToolUse`) and variables like `${extensionPath}${/}` and `$GEMINI_PROJECT_DIR`.
- **Strict stdout Hygiene ("Silence is Mandatory"):** Hook scripts MUST emit ONLY valid JSON (or empty stdout on allow) to `stdout`; any non-JSON text on `stdout` breaks parsing and falls back to `Allow`. Route all debug/log text strictly to `stderr`.

## 4. NotebookLM Knowledge Packs
- Include ONLY clean, curated `.md` and `.txt` guides, checklists, templates, playbooks, and QA docs, numbered sequentially (`01_...`, `02_...`).
- Exclude scripts (`.py`, `.sh`, `.ps1`), hooks, JSON/TOML/YAML configs, raw code, and test fixtures so NotebookLM retrieval stays high-signal.
