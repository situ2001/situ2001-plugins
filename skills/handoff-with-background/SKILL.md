---
name: handoff-with-background
description: Create or update a task handoff for the next session, preserving background and progress that affect continuation.
---

# Handoff With Background

Write one Markdown handoff for a fresh agent, tailored to the next session's focus while retaining background and rationale that still affect decisions.

## Reconcile the context

Read the current conversation and previous handoff (when available). Keep enduring background and constraints that inform future decisions even if absent from recent turns; drop completed logs, stale investigations, and irrelevant open questions without archiving them solely for history.

Verify that linked artifacts contain the referenced background before citing them by path/URL and section; inline essential context that lives only in chat or temporary handoffs, and state what could not be checked. Keep agreed requirements, historical proposals, observed code, and assumptions distinct, recording conflicts (code establishes implementation state; user decisions establish intent).

## Write the handoff

Separate enduring background from current operational snapshots:

- **Purpose and sources:** goal, task context, and primary inputs with their roles.
- **Decisions and open questions:** accepted scope, constraints, rationale, relevant rejected alternatives, and unresolved/deferred items with what would settle them.
- **Current progress:** completed/active work, blockers, evidence, and workspace/branch state (marked as a snapshot to recheck).
- **Next steps:** concrete continuation points for the requested focus.
- **Suggested skills:** relevant available skills, paths when known, and why to invoke them (or note none apply).

## Save and verify

Honor the user's target path or update request; otherwise save a uniquely named Markdown file in `$TMPDIR` (fallback `/tmp`, or `%TEMP%` on Windows). Redact sensitive data while keeping paths needed to locate the work. Compare against the previous handoff to confirm a fresh agent can resume cleanly, verify the saved file, and return a clickable absolute path with a brief description.
