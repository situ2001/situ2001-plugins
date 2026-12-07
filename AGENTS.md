# Repository guidance

Read [README.md](README.md) for the plugin overview and installation entry points.

## Update and refresh the plugin

Use `python3 scripts/refresh-codex-plugin.py --setup-marketplace` to connect this
checkout to the Codex personal marketplace and install the plugin. For routine
local updates, run `python3 scripts/refresh-codex-plugin.py`. Pass each changed
skill directory as an argument to validate it. When committing and pushing, use
the steps below so the reinstall uses the committed version.

After changing plugin skills, hooks, scripts, or metadata:

1. Keep descriptions and release versions consistent in `.codex-plugin/plugin.json`, `.claude-plugin/plugin.json`, and `.antigravity-plugin/plugin.json`. Keep plugin descriptions at the collection level; skill-specific behavior belongs in its `SKILL.md`.
2. Refresh the Codex manifest version with `python3 scripts/refresh-plugin-version.py`. Use `<version>+<YYMMDDHHmmss>`, with a UTC timestamp, for example `1.1.0+260919053349`. Preserve the release version before `+` and replace the entire old suffix. Do not add `codex.`. The Claude Code manifest keeps the release version without a timestamp; change that version only for an intended release.
3. Validate before committing or reinstalling:

   ```bash
   claude plugin validate .claude-plugin/plugin.json
   claude plugin validate .claude-plugin/marketplace.json
   python3 -m json.tool .codex-plugin/plugin.json > /dev/null
   python3 ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py skills/<changed-skill>
   git diff --check
   ```

   Run the skill validator for each changed skill. Use a Python environment with PyYAML available. Run relevant checks for executable changes. For changes to the Antigravity manifest, shared skills, or hooks, run `agy plugin validate "$PWD"`. Warnings that Antigravity ignores root `AGENTS.md` and `hooks/hooks.json` are expected.
4. When committing and pushing is requested, include the updated manifest with the related changes. Integrate remote changes without overwriting others' work.
5. Read the configured personal marketplace name, then reinstall using the returned name:

   ```bash
   python3 -c 'import json, pathlib; print(json.loads((pathlib.Path.home() / ".agents/plugins/marketplace.json").read_text())["name"])'
   codex plugin add situ2001@<marketplace-name>
   ```

   Use the name returned by the command as the source of truth for the Codex personal marketplace. The personal marketplace is discovered implicitly; do not register it again. For another marketplace, follow [situ2001-plugin-setup](skills/situ2001-plugin-setup/SKILL.md).
6. Tell the user to start a new Codex task to load the refreshed plugin. Reinstall last: the current task may retain hook paths into the old cache after it is removed.

This repository's timestamp format takes precedence over the bundled plugin-creator helper's `+codex.<timestamp>` convention. Use the repository script above when updating this plugin.
