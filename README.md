# situ2001-plugins

Personal hooks and skills for Claude Code, Codex, and Antigravity CLI, packaged
as the `situ2001` plugin.

The Claude Code marketplace is named `situ2001-plugins`; Codex uses the personal
marketplace name from `~/.agents/plugins/marketplace.json`. Both use the
`situ2001:` skill namespace.

## Install and refresh

From a Git checkout with `python3` and your target agent CLIs (`codex`, `claude`,
`agy`) on `PATH`:

```bash
# First-time setup (registers local marketplaces, installs plugin + locked third-party skills)
python3 scripts/sync-plugin.py --setup --agent all --third-party

# Routine refresh for all detected CLIs on PATH
python3 scripts/sync-plugin.py

# Target specific clients, custom config dirs (CLAUDE_CONFIG_DIR / CODEX_HOME), or validate only
python3 scripts/sync-plugin.py --agent codex --agent antigravity-cli
python3 scripts/sync-plugin.py --agent claude-code=~/.tclaude --agent codex=~/.tcodex
python3 scripts/sync-plugin.py --validate-only
```

Passing `--agent <client>=<dir>` targets that config directory only (supported for
`claude-code` and `codex`); missing directories are skipped with a notice. Combine
`--agent all` with extra `--agent <client>=<dir>` flags to sync defaults plus custom
directories in one run.

Client-specific notes:

- **Codex:** review and trust hooks with `/hooks`, then start a new Codex task to load updates.
- **Claude Code:** restart Claude Code after updating a persistent installation. For temporary live-directory testing without installing, run `claude --plugin-dir .`.
- **Antigravity CLI:** start a new `agy` conversation after refreshing. Invoke bundled skills with `/<skill-name>`. Antigravity runs the ripgrep and deletion guards before shell commands; skills requiring Codex or Claude Code still need those clients.

For contributor release and commit order, see [AGENTS.md](AGENTS.md#update-and-refresh-the-plugin).

## Third-party skills

With `python3` and `npx` on your `PATH`, install the versions pinned in
[`skills-lock.json`](skills-lock.json):

```bash
python3 scripts/install-third-party-skills.py
python3 scripts/install-third-party-skills.py --agent all
python3 scripts/install-third-party-skills.py --agent claude-code=~/.tclaude
```

The default target is Codex. Use repeatable `--agent` flags (`codex`,
`claude-code`, `antigravity-cli`, `all`, or `<client>=<config_dir>` for
`codex`/`claude-code`) to select targets. Missing custom config directories are
skipped with a notice. Installation replaces existing copies of the locked skills
and leaves other skills installed. It runs only when you call the script.

To update selections to their current upstream versions, run
`python3 scripts/install-third-party-skills.py --refresh-lock` and review the
lockfile diff (including any added or removed skills reported by the script).
Refreshing the lock does not change your global skills.

## Coding guidance reminders

`SessionStart` injects a short decision-point prompt from
`hooks/docs/apply-guidance.md`, followed by `hooks/docs/software-design.md`,
`hooks/docs/how-to-design-ui.md`, `hooks/docs/avoid-speculative-defensiveness.md`,
`hooks/docs/mutual-trust-and-honest-collaboration.md`,
`hooks/docs/english-terminology.md`, and `hooks/docs/clear-writing.md`
in that order at startup. Codex and Claude Code also inject on resume and
after compaction.

- **Codex and Claude Code:** `UserPromptSubmit` checks for 75,000 tokens of
  input-context growth since the last injection. Codex skips both this check
  and injection on resume when the active model name contains both `6.3`
  and `astra` (case-insensitive).
- **Antigravity CLI:** `PreInvocation` checks for 100,000 tokens of
  input-context growth since the last injection.

Both checks use the latest recorded model request's input tokens, including
cached input, rather than cumulative session usage. A jump of several
intervals produces one reminder.

The injection includes a position marker that the client saves in its own
transcript. The hook only reads that transcript and prints context; it creates no
state or temporary files. When no usage exists yet, the first recorded request
establishes the baseline. Compaction resets the baseline; so does `/clear`
in Codex and Claude Code.

The transcript formats are client internals; changes to them may require
updating the parser.
