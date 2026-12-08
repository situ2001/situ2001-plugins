# Repository guidance

Read [README.md](README.md) for the plugin overview and installation entry points.

## Update and refresh the plugin

Use `python3 scripts/sync-plugin.py --setup` on first-time setup to register
local marketplaces and install the plugin across detected CLIs (`codex`,
`claude`, `agy`). For routine local updates, run `python3 scripts/sync-plugin.py`
(or pass `--agent <client>` to scope). When committing and pushing, follow the
steps below so reinstalls use the committed version.

After changing plugin skills, hooks, scripts, or metadata:

1. Keep descriptions and release versions consistent in `.codex-plugin/plugin.json`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, and `.antigravity-plugin/plugin.json`. Keep plugin descriptions at the collection level; skill-specific behavior belongs in its `SKILL.md`.
2. Refresh the Codex manifest version with `python3 scripts/refresh-plugin-version.py` (or let `scripts/sync-plugin.py` run it during Codex sync). Use `<version>+<YYMMDDHHmmss>` in UTC, for example `1.1.0+260919053349`. Preserve the release version before `+` and replace the entire old suffix; do not add `codex.`. The Claude Code and Antigravity manifests keep the release version without a timestamp; change them only for an intended release.
3. Validate before committing or reinstalling:

   ```bash
   python3 scripts/sync-plugin.py --validate-only
   ```

   This validates all manifests, hooks, skill frontmatter, `git diff --check`, and each detected client's validator (`claude plugin validate`, `agy plugin validate`). Warnings that Antigravity ignores root `AGENTS.md` and `hooks/hooks.json` are expected. Run relevant tests for executable changes.
4. When committing and pushing is requested, include the updated manifest with the related changes. Integrate remote changes without overwriting others' work.
5. Reinstall last with `python3 scripts/sync-plugin.py` (or per-client `--agent`). For non-default Codex marketplaces or local base-instructions setup, follow [setup-situ2001-plugins](skills/setup-situ2001-plugins/SKILL.md).
6. Tell the user to start a new Codex task / Antigravity conversation or restart Claude Code to load the refreshed plugin. Reinstall last: the current task may retain hook paths into the old cache after it is removed.

This repository's timestamp format takes precedence over the bundled plugin-creator helper's `+codex.<timestamp>` convention. Use the repository scripts above when updating this plugin.
