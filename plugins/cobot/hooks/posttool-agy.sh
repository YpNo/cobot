#!/bin/sh
# PostToolUse shim for Antigravity (agy) invoke_subagent: maps child conversationId to TypeName.
# Always exits 0 and prints {} so an unmapped child never breaks the caller.
unset CLAUDE_PLUGIN_ROOT
root=$(cd "$(dirname "$0")/.." && pwd) || {
  printf '{}\n'
  exit 0
}
command -v python3 >/dev/null 2>&1 || {
  printf '{}\n'
  exit 0
}
python3 -I "$root/bin/cobot-rules" agy-subagent-map >/dev/null 2>&1 || true
printf '{}\n'
