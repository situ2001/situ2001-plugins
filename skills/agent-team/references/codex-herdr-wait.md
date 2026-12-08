# Codex interrupt, Herdr wait, and continuation

Use when a **Codex director has no independent work left** and its next decision depends on one already-delegated Herdr executor. A separate sibling shell pane interrupts the director's registered turn, waits for the executor, and delivers continuation input to a **new turn on the same thread** (relinquishing the current turn's call stack). For multiple executors whose blockers must each wake the director, keep ordinary concurrent waits instead of chaining single-target waits.

## Prepare the handoff

1. Finish all independent director work. Save confirmed scope, remaining decisions, executor address, expected result locations, acceptance criteria, cleanup ownership, and blocked/failure fallback context to a continuation file (`prepare` freezes a copy).
2. Identify the live director pane explicitly. `CODEX_THREAD_ID` supplies the thread ID (`--thread-id` overrides). A shared daemon can expose a stale `HERDR_PANE_ID`, so do not rely on it; if Herdr lacks `agent_session` metadata for the director, match the live Codex TUI PID via `herdr pane process-info` before passing `--director`. Executor registration requires `agent_session` so a replaced occupant cannot satisfy the commitment.
3. Register a fresh job directory while the director's turn is active (run `--help` first if needed so uv resolves the PEP 723 `websockets` dependency before yielding):

```bash
wait_script=/absolute/plugin/skills/agent-team/scripts/codex-herdr-wait.py
wait_job=/absolute/task-evidence/dependency-1

uv run --script "$wait_script" prepare \
  --job "$wait_job" \
  --director <observed-director-pane-id> \
  --target <observed-executor-name-or-pane-id> \
  --resume-file /absolute/task-evidence/continuation.md
```

Inspect `plan.json` for exact `threadId`/`turnId`, live identities, socket, and frozen continuation. Default socket is `$CODEX_HOME/app-server-control/app-server-control.sock` (`~/.codex/...` when unset); `--socket` selects another existing daemon socket. Connection/access errors fail fast—the tool never starts a daemon or reloads threads.

## Launch the independent controller

Create an owned sibling **shell** pane (targeting the verified director pane explicitly if caller context is stale) and launch `run` via `herdr pane run` as the director's final action (a background job inside the director's tool process does not survive turn interruption):

```bash
herdr pane layout --pane "$director_pane"
herdr pane split --pane "$director_pane" --direction <right-or-down> --cwd "$PWD" --no-focus
controller_command=$(python3 - "$wait_script" "$wait_job" <<'PY'
import shlex, sys
print(shlex.join(["uv", "run", "--script", sys.argv[1], "run", "--job", sys.argv[2]]))
PY
)
herdr pane run "$controller_pane" "$controller_command"
```

## Return, cancellation, and failure semantics

| Outcome | Controller behavior | Director action |
| --- | --- | --- |
| Executor `idle` / `done` | Starts continuation with `wakeReason: ready` | Read response via `agent get` / `agent read --source recent-unwrapped` and validate commitment |
| Executor `blocked` | Starts continuation with `wakeReason: blocked` | Inspect `agent get` and visible UI; handle requested interaction |
| Wait/get error, replaced or unsettled target | Saves error; starts continuation with `wakeReason: wait_failed` if turn still eligible | Inspect evidence and live state before acting |
| Later director/user turn | Saves `phase: superseded`; no continuation | Inspect retained results manually |
| Cancellation marker | Saves `phase: cancelled`; no continuation | Inspect retained results when wanted |
| RPC/access or unconfirmed interrupt failure | Saves `phase: failed` (`failedPhase`/error) and exits | Diagnose error; disconnected daemon cannot wake |
| Repeated/concurrent `run` | Exits without RPC | Inspect original run's evidence |

Artifacts: `plan.json` (frozen registration), `result.json` (latest phase, IDs, wake reason, command evidence), `events.jsonl` (phase sequence). Exit codes: `0` success/registration/cancel, `1` failure, `3` already claimed, `4` cancelled/superseded.

- **At-most-once claim:** `run.claim` is permanent. On `failedPhase: start_requested`, the server may have accepted the continuation before the response dropped—inspect the thread and `events.jsonl` rather than deleting `run.claim` and retrying.
- **Cancel explicitly:** `uv run --script "$wait_script" cancel --job "$wait_job"` suppresses pending continuation without sending agent input (cannot retract an already-accepted turn; stop only the owned controller pane to abort an active wait immediately).
- **Protocol limit:** the Codex App Server (`turn/start`) has no atomic expected-previous-turn check; rechecking before `turn/start` catches prior user turns, but simultaneous user input during `turn/start` remains a known non-atomic race. Accept deliverables before cleaning up executors and the owned controller pane.
