"""Read hook events and emit responses using the invoking client's protocol."""

from enum import Enum
import json
import os
import sys


class Host(Enum):
    CLAUDE_CODE = "claude-code"
    CODEX = "codex"
    AGY = "agy"


def _detect_host(payload, environ):
    if "hookEventName" in payload:
        return Host.AGY
    # A matching session ID identifies Claude even with an inherited PLUGIN_ROOT.
    claude_session = environ.get("CLAUDE_CODE_SESSION_ID")
    if claude_session and claude_session == payload.get("session_id"):
        return Host.CLAUDE_CODE
    # Codex sets both plugin root variables; Claude only sets its own.
    if environ.get("PLUGIN_ROOT"):
        return Host.CODEX
    if environ.get("CLAUDE_PLUGIN_ROOT"):
        return Host.CLAUDE_CODE
    raise ValueError("Cannot identify hook host: expected an agy event or a plugin hook environment")


class HookRuntime:
    @classmethod
    def read(cls):
        return cls(json.load(sys.stdin), os.environ)

    def __init__(self, payload, environ):
        self._payload = payload
        self.host = _detect_host(payload, environ)
        event_key = "hookEventName" if self.host is Host.AGY else "hook_event_name"
        self.event = payload[event_key]

    @property
    def cwd(self):
        if self.host is Host.AGY:
            return self._payload["cwd"]
        return self._payload.get("cwd") or os.getcwd()

    @property
    def command(self):
        if self.host is Host.AGY:
            return self._payload["toolCall"]["args"]["CommandLine"]
        tool_input = self._payload["tool_input"]
        return tool_input.get("command") or tool_input.get("cmd") or ""

    @property
    def transcript_path(self):
        key = "transcriptPath" if self.host is Host.AGY else "transcript_path"
        return self._payload.get(key)

    @property
    def model(self):
        return self._payload.get("model", "")

    @property
    def session_start_source(self):
        return self._payload["source"]

    def report_guard(self, reason=None):
        if self.host is Host.AGY:
            response = {"decision": "deny", "reason": reason} if reason else {"decision": "allow"}
        elif reason:
            response = {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": reason,
                },
            }
        else:
            response = {}
        print(json.dumps(response, ensure_ascii=False))

    def inject_context(self, text=None):
        if self.host is Host.AGY:
            response = {}
            if text is not None:
                response["injectSteps"] = [{"systemMessage": {"systemMessage": text}}]
            print(json.dumps(response, ensure_ascii=False))
        elif text is not None:
            print(text, end="")
