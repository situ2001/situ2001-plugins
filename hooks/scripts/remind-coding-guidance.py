#!/usr/bin/env python3
"""Reinject coding guidance as the input context grows, without state files."""

import json
from pathlib import Path
import re

from hook_runtime import HookRuntime, Host


DOCS = Path(__file__).resolve().parents[1] / "docs"
GUIDANCE = (
    DOCS / "apply-guidance.md",
    DOCS / "software-design.md",
    DOCS / "how-to-design-ui.md",
    DOCS / "avoid-speculative-defensiveness.md",
    DOCS / "mutual-trust-and-honest-collaboration.md",
    DOCS / "english-terminology.md",
    DOCS / "clear-writing.md",
)
MARKER = re.compile(r"\A<!-- situ2001:coding-guidance input_tokens=(\d+|unknown) -->")


def input_tokens(record):
    """Read request context size, never cumulative session token consumption."""
    kind = record.get("type")
    if kind == "PLANNER_RESPONSE" and record.get("status") == "DONE":
        # agy reports uncached input and cache reads separately.
        return record["input_tokens"] + record["cache_read_tokens"]
    payload = record.get("payload", {})
    if kind == "token_usage_record":
        return payload["usage"]["input_tokens"]
    if kind == "event_msg" and payload.get("type") == "token_count":
        info = payload.get("info")
        return info["last_token_usage"]["input_tokens"] if info else None
    if kind == "assistant" and not record.get("isSidechain", False):
        usage = record["message"].get("usage")
        if usage:
            # Claude reports cached input separately; Codex includes it in input_tokens.
            return sum(usage.get(key, 0) for key in (
                "input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"
            ))
    return None


def hook_contexts(record):
    """Inspect injected messages, excluding user quotes and tool output."""
    if record.get("type") == "SYSTEM_MESSAGE" and record.get("source") == "SYSTEM":
        return [record["content"]]
    if record.get("type") == "response_item":
        payload = record["payload"]
        if payload.get("type") == "message" and payload.get("role") == "developer":
            return [part["text"] for part in payload["content"]
                    if part.get("type") == "input_text"]
    if record.get("type") == "attachment":
        attachment = record["attachment"]
        if attachment.get("hookEvent") in ("SessionStart", "UserPromptSubmit"):
            if attachment["type"] == "hook_success":
                return [attachment["stdout"]]
            if attachment["type"] == "hook_additional_context":
                return attachment["content"]
    return []


def context_position(records):
    current = baseline = None
    for record in records:
        if (record.get("type") in ("compacted", "CHECKPOINT") or
                (record.get("type") == "system" and
                 record.get("subtype") == "compact_boundary")):
            current = baseline = None

        tokens = input_tokens(record)
        if tokens is not None:
            current = tokens
            if baseline is None:
                # At startup/compaction, the first request establishes context size.
                baseline = tokens

        for context in hook_contexts(record):
            match = MARKER.match(context)
            if match:
                value = match.group(1)
                baseline = None if value == "unknown" else int(value)
                if baseline is None:
                    current = None
    return current, baseline


def transcript_records(path):
    if not path:
        return
    try:
        transcript = Path(path).open(encoding="utf-8")
    except FileNotFoundError:
        # A new session may not have materialized its transcript yet.
        return
    with transcript:
        for line in transcript:
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                # The client appends concurrently; leave an unfinished tail for next turn.
                if not line.endswith("\n"):
                    return
                raise


def guidance_text():
    return "\n".join(path.read_text(encoding="utf-8") for path in GUIDANCE)


def main():
    hook = HookRuntime.read()
    event = hook.event
    reminder_event, interval = (
        ("PreInvocation", 100_000) if hook.host is Host.AGY else ("UserPromptSubmit", 75_000)
    )
    assert event in ("SessionStart", reminder_event), event
    is_reminder = event == reminder_event
    if hook.host is Host.CODEX and "6.3" in hook.model and "astra" in hook.model.lower():
        if is_reminder or hook.session_start_source == "resume":
            return

    if is_reminder:
        current, baseline = context_position(transcript_records(hook.transcript_path))
        if current is None or baseline is None or current - baseline < interval:
            hook.inject_context()
            return
    elif hook.host is Host.AGY or hook.session_start_source in ("compact", "clear"):
        current = None
    else:
        current, _ = context_position(transcript_records(hook.transcript_path))

    position = "unknown" if current is None else str(current)
    marker = f"<!-- situ2001:coding-guidance input_tokens={position} -->\n"
    reminder = (
        "Reminder: the following coding instructions remain in effect.\n\n"
        if is_reminder else ""
    )
    hook.inject_context(marker + reminder + guidance_text())


if __name__ == "__main__":
    main()
