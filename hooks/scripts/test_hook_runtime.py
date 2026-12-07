"""Check documented hook envelopes without starting the clients."""

from contextlib import redirect_stdout
import io
import json
import unittest

from hook_runtime import HookRuntime, Host


class HookRuntimeTests(unittest.TestCase):
    def response(self, hook, reason=None):
        output = io.StringIO()
        with redirect_stdout(output):
            hook.report_guard(reason)
        return json.loads(output.getvalue())

    def test_agy_payload_takes_precedence_over_inherited_plugin_variables(self):
        hook = HookRuntime({
            "hookEventName": "PreToolUse", "cwd": "",
            "toolCall": {"name": "run_command", "args": {"CommandLine": "rg -rn sample"}},
        }, {"PLUGIN_ROOT": "/outer-plugin", "CLAUDE_PLUGIN_ROOT": "/outer-plugin"})
        self.assertIs(hook.host, Host.AGY)
        self.assertEqual(hook.command, "rg -rn sample")
        self.assertEqual(hook.cwd, "")  # No workspace; do not substitute the plugin cwd.
        self.assertEqual(self.response(hook), {"decision": "allow"})
        self.assertEqual(self.response(hook, "blocked"), {"decision": "deny", "reason": "blocked"})

    def test_codex_and_claude_use_the_same_permission_response(self):
        environ = {"PLUGIN_ROOT": "/plugin", "CLAUDE_PLUGIN_ROOT": "/plugin",
                   "CLAUDE_CODE_SESSION_ID": "claude-session"}
        for session_id, host in (("codex-session", Host.CODEX), ("claude-session", Host.CLAUDE_CODE)):
            with self.subTest(host=host):
                hook = HookRuntime({
                    "hook_event_name": "PreToolUse", "session_id": session_id,
                    "tool_name": "Bash", "tool_input": {"command": "rg -rn sample"},
                    "cwd": "/workspace",
                }, environ)
                self.assertIs(hook.host, host)
                self.assertEqual(hook.command, "rg -rn sample")
                self.assertEqual(self.response(hook), {})
                self.assertEqual(self.response(hook, "blocked"), {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": "blocked",
                    },
                })
