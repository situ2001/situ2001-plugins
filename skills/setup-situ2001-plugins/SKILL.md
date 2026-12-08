---
name: setup-situ2001-plugins
description: Install or refresh the situ2001 plugin and locked third-party skills for Codex, Claude Code, and Antigravity CLI.
disable-model-invocation: true
---

# Setup situ2001 Plugins

Run one or both workflows according to the user's request, preserving the requested agent scope (`codex`, `claude-code`, `antigravity-cli`, or `all`). Report plugin and third-party skill results separately when both run.

## Install or refresh the situ2001 plugin

From this repository root, use the unified sync script (defaults to all detected CLIs on `PATH`; pass `--agent` to scope, `--setup` for first-time marketplace registration, and `--third-party` to sync locked third-party skills in the same run):

```bash
python3 scripts/sync-plugin.py --setup --agent all --third-party   # First-time setup
python3 scripts/sync-plugin.py                                      # Routine refresh
python3 scripts/sync-plugin.py --agent claude-code=~/.tclaude       # Custom config dir
python3 scripts/sync-plugin.py --validate-only                      # Validate without installing
```

`--agent <client>=<dir>` targets a specific `CLAUDE_CONFIG_DIR` or `CODEX_HOME` (repeatable, and combinable with `--agent all` or default targets; missing directories are skipped with a notice). The script validates manifests, hooks, and skills, rotates the Codex timestamp (`scripts/refresh-plugin-version.py`), installs/refreshes each selected target, and verifies enabled status.

Client-specific notes not handled by the script:

- **Claude Code live directory:** for uncommitted local debugging without persistent install, run `claude plugin validate .claude-plugin/plugin.json` and start `claude --plugin-dir "$PWD"`.
- **Non-default Codex marketplace:** register with `codex plugin marketplace add <marketplace-root>` and confirm via `codex plugin marketplace list` (never run `marketplace add` on the implicit `~/.agents/plugins/marketplace.json`).
- **Codex local base instructions (optional first-time setup):** write `Follow "Apply This Guidance" and the guidance it introduces, injected by the situ2001 plugin hooks, throughout the task.` to `$CODEX_HOME/base-instructions.md` (`~/.codex/...` when unset), point top-level `model_instructions_file` in `config.toml` at its absolute path, keep `SessionStart`/`UserPromptSubmit` hooks trusted in `/hooks`, and check `codex features list`. Preserve these settings on routine refreshes.

After refreshing, remind the user to start a new Codex task / Antigravity conversation or restart Claude Code to load updated skills and hooks.

## Refresh third-party skills

Managed selections and pinned commits live in `scripts/install-third-party-skills.py` and `skills-lock.json` (`mattpocock/skills` all, `herdrdev/herdr` `herdr`, `anthropics/skills` `frontend-design`):

```bash
python3 scripts/install-third-party-skills.py --agent all                 # Install locked versions
python3 scripts/install-third-party-skills.py --agent claude-code=~/.tclaude  # Custom config dir
python3 scripts/install-third-party-skills.py --refresh-lock              # Resolve latest upstream into skills-lock.json
```

Review the `skills-lock.json` diff before installing after `--refresh-lock`. If `--refresh-lock` reports upstream-deleted managed skills that remain installed globally, remove them explicitly without running an unscoped global update:

```bash
npx skills remove <deleted-skill-name> --global --agent <agent> --yes
```

If a deleted managed skill remains visible in the shared store (`~/.agents/skills`), remove it across shared links with `npx skills remove <deleted-skill-name> --global --yes` and report any affected agent links.
