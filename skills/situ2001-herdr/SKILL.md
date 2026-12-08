---
name: situ2001-herdr
description: Dispatch Claude Code or Codex through Herdr with personal startup settings when the user requests a Herdr agent task. Claude uses auto mode; Codex uses yolo mode with an optional explicit or inherited profile.
---

# Situ2001 Herdr

Choose the agent and personal startup settings below, then follow the installed `$herdr` skill to execute the task.

## Resolve the launch choice

Resolve from the request and established conversation context before creating a pane:

- **Agent:** `claude` or `codex` (ask if unspecified; launch both with their respective settings if both are requested).
- **Codex profile (optional):** use an explicit profile first; otherwise inherit `--profile`/`-p` from established context or the current Codex process ancestry, preserving the name as one shell argument. If none is found, launch without `--profile` without asking. An explicit request to omit a profile overrides inheritance.

Continuing an existing named agent reuses that agent; startup settings apply only to new launches.

## Launch and dispatch

Load `$herdr` before issuing Herdr commands (it owns environment checks, CLI discovery, pane layout, lifecycle, prompting, and output retrieval; report if unavailable). Follow its sibling-pane workflow in the current tab and working directory with `--no-focus`, read the returned pane ID, pick a unique live agent name, and pass native startup flags after `--` (shell-quote actual values; do not ask for extra confirmation for these flags):

```bash
# Claude Code (auto mode):
herdr agent start <agent-name> --kind claude --pane <returned-pane-id> -- --permission-mode auto
# Codex (yolo mode; add --profile <profile_name> when resolved):
herdr agent start <agent-name> --kind codex --pane <returned-pane-id> -- --yolo [--profile <profile_name>]
```

Once Herdr reports the agent ready, send the scoped task and constraints via `herdr agent prompt`, wait and read the response per `$herdr`, and return the conclusion with the agent name and any unresolved blocker. Completion requires reading the response, not merely submitting the prompt.
