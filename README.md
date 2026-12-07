# situ2001-plugins

Personal hooks and skills for Claude Code, Codex, and Antigravity CLI, packaged
as the `situ2001` plugin.

The Claude Code marketplace is named `situ2001-plugins`; Codex uses the personal
marketplace name from `~/.agents/plugins/marketplace.json`. Both use the
`situ2001:` skill namespace.

## Claude Code

```bash
claude --plugin-dir .
```

Or inside a session: `/plugin` → install from folder.

## Codex

Run this command from a Git checkout with `python3`, `git`, `codex`, and `claude`
on your `PATH` to configure the personal marketplace and install the plugin.

```bash
python3 scripts/refresh-codex-plugin.py --setup-marketplace
```

Review and trust the hooks with `/hooks`. For routine updates, see the
[plugin refresh commands](AGENTS.md#update-and-refresh-the-plugin).

## Antigravity CLI

With `agy` and `python3` on your `PATH`, install from the checkout:

```bash
agy plugin install "$PWD"
agy plugin list
```

Start a new `agy` conversation. Invoke bundled skills with `/<skill-name>`.
Skills that require Codex or Claude Code still need those clients.

Antigravity runs the ripgrep and deletion guards before shell commands.

## Third-party skills

With `python3` and `npx` on your `PATH`, install the versions pinned in
[`skills-lock.json`](skills-lock.json):

```bash
python3 scripts/install-third-party-skills.py
python3 scripts/install-third-party-skills.py --agent codex --agent claude-code --agent antigravity-cli
```

The default target is Codex. Use repeatable `--agent` flags to select clients.
Installation replaces existing copies of the locked skills and leaves other
skills installed. It runs only when you call the script.

To update the selections to their current upstream versions, run
`python3 scripts/install-third-party-skills.py --refresh-lock` and review the
lockfile diff. Refreshing the lock does not change your global skills.

## Coding guidance reminders

`SessionStart` injects a short decision-point prompt from
`hooks/docs/apply-guidance.md`, followed by `hooks/docs/software-design.md`,
`hooks/docs/how-to-design-ui.md`,
`hooks/docs/avoid-speculative-defensiveness.md`,
`hooks/docs/mutual-trust-and-honest-collaboration.md`,
`hooks/docs/english-terminology.md`, and `hooks/docs/clear-writing.md`
in that order at startup. Codex and Claude Code also inject on resume and
after compaction.

- **Codex and Claude Code:** `UserPromptSubmit` checks for 75,000 tokens of
  input-context growth since the last injection.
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
