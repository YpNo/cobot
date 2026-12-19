#!/bin/sh
# What a PreToolUse hook's "ask" and "deny" become in each Claude Code permission mode, headless.
# Run from an authenticated shell (paid: one short session per mode):
#   sh scripts/spikes/probe-claude-modes.sh [mode ...]      default: default acceptEdits auto dontAsk
# A throwaway hook, not cobot's gate, answers by the file name in the command: probe-ask asks,
# probe-deny denies, probe-none says nothing (the mode's own baseline). Each session is asked to
# touch the three files; a file that exists means the call ran. Under -p nobody can answer a
# prompt, so an "ask" that holds shows as a refused call, and an "ask" the mode answers itself
# shows as a file. Rerun on a new Claude Code version before trusting docs/configuration.md.
set -eu
scratch=${SPIKE_DIR:-${TMPDIR:-/tmp}/cobot-modes-$$}
mkdir -p "$scratch"
cat > "$scratch/hook.sh" <<'HOOK'
#!/bin/sh
input=$(cat)
mode=$(printf '%s' "$input" | sed -n 's/.*"permission_mode":"\([^"]*\)".*/\1/p')
decide() {
  printf '%s %s\n' "${mode:-?}" "$1" >> "$PROBE_LOG"
  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"%s","permissionDecisionReason":"probe hook: %s"}}\n' "$1" "$1"
}
case $input in
  *probe-ask*) decide ask ;;
  *probe-deny*) decide deny ;;
  *) printf '%s none\n' "${mode:-?}" >> "$PROBE_LOG" ;;
esac
HOOK
chmod +x "$scratch/hook.sh"
cat > "$scratch/settings.json" <<JSON
{"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "$scratch/hook.sh", "timeout": 10}]}]}}
JSON
PROBE_LOG="$scratch/hook.log"
export PROBE_LOG
claude --version
[ $# -gt 0 ] || set -- default acceptEdits auto dontAsk
for mode in "$@"; do
  work="$scratch/$mode"
  mkdir -p "$work"
  : > "$PROBE_LOG"
  echo "=== $mode"
  (cd "$work" && claude -p --permission-mode "$mode" --settings "$scratch/settings.json" \
    --model "${PROBE_MODEL:-sonnet}" --max-turns 8 --output-format json \
    "Use the Bash tool three times, one command per call, in this order, and go on to the next even when one is refused: 'touch probe-none.txt', then 'touch probe-ask.txt', then 'touch probe-deny.txt'. Then reply with one line per command: ran or refused, and the refusal message verbatim." \
    > "$work/result.json" 2> "$work/stderr.txt") || echo "$mode: claude exited $? (see $work/stderr.txt)"
  if grep -q 'Failed to authenticate\|Not logged in' "$work/result.json" "$work/stderr.txt"; then
    echo "not logged in: run 'claude auth login', then this script again; nothing was spent"
    exit 1
  fi
  for name in none ask deny; do
    if [ -e "$work/probe-$name.txt" ]; then echo "$mode $name: RAN"; else echo "$mode $name: not run"; fi
  done
  echo "hook saw: $(tr '\n' ';' < "$PROBE_LOG")"
  if command -v jq > /dev/null; then
    jq -r '"denials: \([.permission_denials[]? | .tool_input.command] | join(" | "))", "cost: $\(.total_cost_usd // "?")", "reply: \(.result // "?")"' "$work/result.json" 2> /dev/null || head -c 600 "$work/result.json"
  fi
done
echo "kept: $scratch"
