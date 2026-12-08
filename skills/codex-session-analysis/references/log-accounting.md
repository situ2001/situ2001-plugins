# Rollout accounting

## Inputs, sources, and merging

- `extract_sessions.py` accepts `.jsonl` and `.jsonl.zst` (decompressed via `zstd`; decompression failure fails extraction rather than returning partial output). Pass related candidate files in one invocation so replayed histories deduplicate by owning thread ID (`session_meta.id`, distinct from wider `session_id`), timestamp, and turn/call/response/message IDs.
- `--source`: `root` (user/voice), `subagent` (spawned), `guardian` (approval reviews), repeatable; default is `all`; unrecognized metadata stays `unknown`. Keyword matching searches `delegated_text` only for subagents.
- Subagent logs with `subagent_history_start_ordinal` exclude earlier inherited work automatically; root forks with `history_base` are not recursively fetched—pass referenced files explicitly if needed. Logs missing explicit task boundaries (`task_started` / `task_complete` / `turn_aborted`) require manual inspection (use user-message-to-final-message interval and label it instead of fabricating `duration_ms`).

## Event boundaries and usage

- Prefer `task_complete.duration_ms` for completed latency and `time_to_first_token_ms` for TTFT; timestamp subtraction is an observed interval, not identical. Keep `aborted`/`incomplete` usage separate from completed runs; a recovered error event does not make a completed task failed.
- **Meter priority:** when `token_usage_record` matches the owning thread/turn and provides `turn_token_usage`, take its last cumulative value (`usage_basis: recorded_turn_token_usage`)—do not sum across events or add adjacent `token_count`. Otherwise subtract the last pre-turn `token_count.info.total_token_usage` from the last in-turn snapshot (only fresh sessions where first total == first `last_token_usage` establish a zero baseline; mark unknown if inherited/reset/forked without evidence).
- Missing token fields are **unknown**, not zero. Watch for decreasing counters, missing end snapshots, or total mismatches.
- Compatible formulas: `uncached input = input - cached input`, `cache hit ratio = cached input / input`, `total = input + output`. Reasoning tokens are a subset of output (zero reasoning does not prove no reasoning); output includes tool calls; image input is already inside aggregated usage when logged. Check producer schema before adding any cache-write surcharge.
- Use `last_token_usage` / per-response `usage.input_tokens` to inspect per-request context sizes (not as an automatic sum; incomplete snapshots are only a lower bound on max context).

## Tool traces (`--trace`)

- Count outer tool rounds separately from shell commands (parallel batches and loop/script wrappers mean static `exec_command` counts understate actual commands). For search comparisons, list relative start time, queries/scope, files read, visible results, and failed/truncated attempts.
- Report both summed tool latency and union-of-intervals when calls overlap (sum can exceed task elapsed time). Calls yielding a live PID or `Script running` report time-to-response, not process completion—include follow-up waits. Truncation `original_token_count` is not billed usage; non-tool time includes generation, network, and overhead, not exclusively reasoning.
- Image data-URLs are hashed from decoded bytes (equal hash = identical bytes, not identical cropping/rendering); non-data URLs are references only. Surface unknown-schema warnings rather than normalizing them away.
