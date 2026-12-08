# Herdr runtime

Read and follow the official `herdr` skill (from the catalog, `~/.agents/skills/herdr/SKILL.md`, or `herdr --skill` if not installed; [setup-situ2001-plugins](../../setup-situ2001-plugins/SKILL.md) installs/refreshes it when requested). The official skill owns CLI discovery and command semantics; this reference tracks delivery-specific commands and gotchas.

## Create and launch

Inspect layout, create a sibling shell pane in the same working directory without stealing focus, record `.result.pane.pane_id` as owned, and launch with automatic approval review:

```bash
herdr pane layout --current
herdr pane split --current --direction <right-or-down> --cwd "$PWD" --no-focus
# Codex executor:
herdr agent start <unique-name> --kind codex --pane <new-pane-id> -- --no-daemon --approve-for-me -m gpt-6.1-sol -c 'model_reasoning_effort="high"'
# Claude Code executor:
herdr agent start <unique-name> --kind claude --pane <new-pane-id> -- --permission-mode auto
```

Honor explicit model/effort overrides. `--no-daemon` keeps tool commands in the new pane's environment; `--approve-for-me` enables automatic approval review in workspace-write sandbox. Report the actual model used and any launch failure; handle actions blocked by automatic review through the authorized approval route.

## Shared Codex daemon context

If `pane_not_found` occurs, a shared Codex daemon may retain a stale `HERDR_*` pane ID. Match the live Codex TUI PID via `herdr pane process-info` and target that live pane explicitly; if the TUI cannot be identified, report the missing context.

## Coordinate and wait

Submit briefs or direct peer messages with shell-quoted data (Herdr has no built-in parent mailbox; peers can use the same command):

```bash
herdr agent prompt <target> '<self-contained brief or peer message>'
```

When a Codex director has no independent work left and needs to yield its current turn until one target settles, use the [interrupt/wait controller](codex-herdr-wait.md). Otherwise wait indefinitely (independent waits may run concurrently; add `--timeout <ms>` only for a concrete requirement):

```bash
herdr agent wait <target>
```

Keep two returns distinct:

- **Tool yields a running handle:** resume that same execution via the tool's continuation API—do not start a second wait or a sleep-and-read loop.
- **Herdr wait returns:** on `idle`/`done`, collect output; on `blocked`, inspect and resolve the interaction. An ordinary timeout is not evidence of a stall—continue waiting unless a concrete failure or dependency calls for inspection. Do not inspect unfinished terminal output solely on a communication timer.

Collect settled output (use the official skill's fallback if history is incomplete; readiness alone is not acceptance):

```bash
herdr agent get <target>
herdr agent read <target> --source recent-unwrapped --lines <needed-lines>
```

## Exit and clean up

After accepting results (unless the user asked to keep executors alive), gracefully exit each idle executor, confirm return to shell, and close only panes owned by this delivery:

```bash
herdr agent send-keys <target> ctrl+d
herdr pane process-info --pane <owned-pane-id>
herdr pane close <owned-pane-id>
herdr pane list --workspace <workspace-id>
```

For non-Codex CLIs, use their documented exit action; inspect visible UI if an executor stays active. Leave unrelated panes, tabs, workspaces, and sessions intact.
