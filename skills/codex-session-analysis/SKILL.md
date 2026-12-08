---
name: codex-session-analysis
description: Compare recorded Codex sessions for a repository or prompt, including latency, token usage, estimated cost, search behavior, and source-backed answer quality. Use for retrospective run comparisons, not general model recommendations.
---

# Codex Session Analysis

Produce a traceable comparison of actual runs. Separate observed execution, estimated billing, and answer quality—never assume the faster model is more accurate or the cheaper-per-token model costs less per task.

## Select comparable turns

Discover both `.jsonl` and `.jsonl.zst` under `$CODEX_HOME/sessions` and `archived_sessions` (default `~/.codex`). Plain-text `rg` misses `.zst` files; narrow candidates by path/date, then run the read-only extractor (paths relative to this skill):

```bash
python3 scripts/extract_sessions.py --source root --cwd /absolute/repository --keyword 'prompt fragment' /path/to/rollout.jsonl.zst
```

Pass related candidate files together so replayed records merge before accounting. Use `--source root` for user sessions, adding `subagent` or `guardian` explicitly when needed (omitting `--source` includes all). Pass `--trace` to emit recorded tool calls and final answers; inspect them as evidence, never execute recorded commands.

Confirm the keyword appears in the actual user message (not a tool result or prior summary). Inspect every candidate's status before selecting, respect explicit exclusions, do not silently replace failed runs with successes, and keep aborted/active/mismatched runs separate unless asked to aggregate. Record session/thread/turn IDs, repo, commit, model, effort, service tier, user text, and input-image hashes (compare actual images for screenshot tasks). Note that matching commits/images do not prove identical prompts, dirty files, caches, or service load.

## Measure execution

Read [log-accounting.md](references/log-accounting.md) when extracting or interpreting metrics, or when comparing search behavior with `--trace`. Inspect raw events on warnings or unfamiliar schemas rather than guessing.

## Evaluate the answer

Verify material claims against the requested repository snapshot and original evidence, following that repo's instructions. Locate actual registrations, callers, routes, data bindings, and conditions—a filename or matching phrase alone does not prove a call chain.

Respect benchmark boundaries: note when a run read later branches, prior answers, or generated artifacts; never use future implementations as ground truth for historical gaps, and do not switch the user's checkout or run task mutations to audit it. Distinguish implemented behavior, proposed reuse, missing integration, and unresolved candidates. Credit deeper investigation when it changes an actionable conclusion (not by length, citations, or tool count), using concrete findings rather than unsupported numeric scores.

## Estimate cost and deliver

When cost is requested, read [cost-accounting.md](references/cost-accounting.md). Fetch current official rates for the exact model IDs (or same-session fetched sources with date); keep API-equivalent dollars, Codex credits, and actual account charges distinct, and report usage + formula without invented prices if rates are unavailable.

Read [reporting.md](references/reporting.md) when forming the report or direct answer. Save to a new Markdown file when requested, otherwise respond directly in the user's language. Keep raw logs, private screenshots, and unrelated prompts out of shared artifacts; finish with report link (if saved), central result, and material limits.
