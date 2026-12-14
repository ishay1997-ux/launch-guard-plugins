# NotebookLM Knowledge Pack Curation Rules

When packaging a plugin's domain knowledge for NotebookLM via `scripts/package-knowledge-pack.py`:
1. **Include:** `README.md`, methodology guides, checklists, prompt/interview playbooks, templates (`.md`/`.txt`), and QA scenario docs.
2. **Exclude:** `.py`, `.sh`, `.ps1`, `.json`, `.toml`, `.yaml`/`.yml` machine configs, `hooks/`, `tests/fixtures/`, and raw boilerplate code.
3. **Cleanliness:** Optionally strip YAML frontmatter (`--- ... ---`) from Markdown files so NotebookLM indexes pure domain concepts rather than agent metadata.
4. **Ordering:** Prefix output filenames numerically (`01_`, `02_`, ...) in logical reading order so synthesis queries reference sources cleanly.
