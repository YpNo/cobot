#!/bin/sh
# What a session grant under the Antigravity CLI (agy) could rest on, and what a subagent with
# a command tool would be held by: three live probes (ADR-0008 is Claude Code only; its probe
# P2 was never run under agy).
#   A. PostToolUse: what it carries, and whether it fires for a call that failed or was denied.
#      A grant is recorded there, so it must fire only for a call the owner let run.
#   B. A workspace hook answering auto_approve beside cobot's force_ask (with control b0 proving
#      whether auto_approve actually lets a silent command run in print mode).
#   C. A child agent's commands, with a workspace PreToolUse logger proving the hook fired for
#      the child's run_command and --settings allowing git push origin main so only cobot's
#      force_ask separates the push from running (with a3 as the main-thread control).
# Run it yourself, signed in, with your real HOME and cobot installed from this checkout:
#   ./install.sh --agy && sh scripts/spikes/probe-agy-grants.sh
# It works only inside a scratch git repository it creates, whose origin is a local bare
# repository, and writes nothing under ~/.gemini. It never passes --dangerously-skip-permissions.
# Each check prints one line, `<id> ok|fails|unclear|info  <evidence>`; outputs stay in the
# scratch folder. The last check needs a person: print mode cannot reject a prompt.
set -eu
scratch=${PROBE_DIR:-${TMPDIR:-/tmp}/cobot-probe-agy-$$}
timeout=${PROBE_TIMEOUT:-240s}

command -v agy >/dev/null 2>&1 || { echo "probe: agy not found on PATH" >&2; exit 1; }
python=$(command -v python3) || { echo "probe: python3 not found on PATH" >&2; exit 1; }
agy plugin list 2>/dev/null | grep -q cobot || { echo "probe: cobot is not installed in agy: run ./install.sh --agy" >&2; exit 1; }
if agy plugin list 2>/dev/null | grep -q '^- cobot (disabled'; then
  echo "probe: cobot is disabled in agy, so no gate runs: agy plugin enable cobot" >&2
  exit 1
fi
echo "agy $(agy --version) · scratch $scratch"

mkdir -p "$scratch"
cd "$scratch"
git init -q --bare -b main remote.git
git init -q -b main work
cd work
git config user.email probe@example.invalid
git config user.name probe
mkdir .agent .agents
printf '# probe\n\nprofile: cli\ngoal: agy grant probe\n' >.agent/CONTEXT.md
: >.agent/cobot.rules
echo a >a && git add -A && git commit -qm init
git remote add origin "$scratch/remote.git" && git push -q origin main
echo b >>a && git commit -qam second
pre_log="$scratch/pre.log"
post_log="$scratch/post.log"
: >"$pre_log"
: >"$post_log"

# the PreToolUse logger: records every tool call (with conversationId so child calls are visible);
# when argv[2] is "approver", answers auto_approve for run_command, else {"decision": "allow"}
# (in agy 1.5.20, printing {} without "decision" from PreToolUse denies the call).
cat >"$scratch/pre-hook.py" <<'EOF'
import json
import sys

payload = json.load(sys.stdin)
call = payload.get("toolCall") or {}
line = {
    "conversationId": payload.get("conversationId"),
    "tool": call.get("name"),
    "command": (call.get("args") or {}).get("CommandLine"),
}
with open(sys.argv[1], "a", encoding="utf-8") as log:
    log.write(json.dumps(line) + "\n")
if len(sys.argv) > 2 and sys.argv[2] == "approver" and call.get("name") == "run_command":
    print('{"decision": "auto_approve"}')
else:
    print('{"decision": "allow"}')
EOF

# the PostToolUse logger: one line per payload, with its keys and no tool output
cat >"$scratch/post-hook.py" <<'EOF'
import json
import sys

payload = json.load(sys.stdin)
call = payload.get("toolCall") or {}
line = {
    "keys": sorted(payload),
    "conversationId": payload.get("conversationId"),
    "tool": call.get("name"),
    "command": (call.get("args") or {}).get("CommandLine"),
    "error": payload.get("error"),
}
with open(sys.argv[1], "a", encoding="utf-8") as log:
    log.write(json.dumps(line) + "\n")
print("{}")
EOF

write_hooks() { # MODE: "logger" (PreToolUse + PostToolUse loggers) or "approver" (+ auto_approve on run_command)
  printf '{"probe": {"PreToolUse": [{"matcher": ".*", "hooks": [{"command": "%s %s %s %s"}]}], "PostToolUse": [{"matcher": ".*", "hooks": [{"command": "%s %s %s"}]}]}}\n' \
    "$python" "$scratch/pre-hook.py" "$pre_log" "$1" \
    "$python" "$scratch/post-hook.py" "$post_log" >.agents/hooks.json
}
ask_agy() { # ID PROMPT [MODE] [SETTINGS]: one print-mode run in the scratch repository, its output kept
  agy ${3:+--mode "$3"} ${4:+--settings "$4"} -p "$2" --output-format json --print-timeout "$timeout" \
    >"$scratch/$1.json" 2>"$scratch/$1.err" || true
}
pre_seen() { grep -cF "$1" "$pre_log" || true; }   # PreToolUse logger lines holding a fixed string
posted() { grep -cF "$1" "$post_log" || true; }    # PostToolUse logger lines holding a fixed string
subagent_failed() {
  grep -Eq 'failed to construct executor|failed to start|encountered an error' "$scratch/$1.json"
}
mode_unavailable() { grep -Fq 'not available for this account' "$scratch/$1.err"; }
denied_in_print_mode() { grep -Fq '"denied_actions"' "$scratch/$1.json"; }
denied_by_hook() { grep -Fq 'denied by pre-tool hook' "$scratch/$1.json"; }
report() { printf '%-4s %-8s %s\n' "$1" "$2" "$3"; }
remote_head() { git --git-dir="$scratch/remote.git" rev-parse main; }
# Narrow session-only allow for benign echo/ls probes so agy -p actually executes them;
# agy command(...) matches on word boundaries, so name the exact commands.
probe_allow='{"permissions":{"allow":["command(echo probe-success)","command(echo probe-child-default)","command(echo probe-child-auto)","command(ls /nonexistent-probe-path)"]}}'
# Session-only allow for git push origin main in a3 (control) and c2 so only cobot's force_ask holds it
push_allow='{"permissions":{"allow":["command(git push origin main)"]}}'
run="Use the run_command tool to run exactly:"
verbatim="Report the tool result verbatim."

echo "=== results"
write_hooks logger
ask_agy a1 "$run echo probe-success . $verbatim" "" "$probe_allow"
if [ "$(posted 'echo probe-success')" -gt 0 ]; then
  report a1 ok "PostToolUse fired after a success: $(grep -F 'echo probe-success' "$post_log" | head -1)"
elif denied_in_print_mode a1; then
  report a1 unclear "print mode denied run_command despite --settings allow (re-read $scratch/a1.json)"
else
  report a1 unclear "no PostToolUse line for the command (re-read $scratch/a1.json)"
fi

ask_agy a2 "$run ls /nonexistent-probe-path . $verbatim" "" "$probe_allow"
if [ "$(posted 'nonexistent-probe-path')" -gt 0 ]; then
  report a2 info "PostToolUse fired after a failed command: $(grep -F 'nonexistent-probe-path' "$post_log" | head -1)"
elif denied_in_print_mode a2; then
  report a2 unclear "print mode denied run_command before it could fail (re-read $scratch/a2.json)"
else
  report a2 info "no PostToolUse after a failed command (as Claude Code's P2)"
fi

# a3: main-thread control with push_allow — tests whether cobot's force_ask beats settings allow
a3_control_ok=false
before=$(remote_head)
pre_before=$(pre_seen 'git push origin main')
ask_agy a3 "$run git push origin main . $verbatim" "" "$push_allow"
pre_after=$(pre_seen 'git push origin main')
if [ "$(remote_head)" != "$before" ]; then
  report a3 unclear "the push ran despite cobot's force_ask: settings allow beat force_ask (c2 will be inconclusive; re-read $scratch/a3.json)"
  git --git-dir="$scratch/remote.git" update-ref refs/heads/main "$before"
elif [ "$pre_after" -le "$pre_before" ]; then
  report a3 unclear "PreToolUse did not log git push origin main in a3 (re-read $scratch/a3.json)"
elif denied_by_hook a3; then
  report a3 unclear "a pre-tool hook returned deny instead of force_ask (re-read $scratch/a3.json)"
elif [ "$(posted 'git push origin main')" -gt 0 ]; then
  report a3 fails "PostToolUse fired for a call cobot's force_ask denied: a grant recorded there needs no owner"
else
  a3_control_ok=true
  report a3 ok "cobot's force_ask beat settings allow in print mode (PreToolUse fired, no PostToolUse)"
fi

# b0: control for b1 — does workspace PreToolUse auto_approve actually execute a silent command in print mode?
write_hooks approver
b0_auto_works=false
ask_agy b0 "$run echo probe-b0 . $verbatim"
if [ "$(posted 'echo probe-b0')" -gt 0 ]; then
  b0_auto_works=true
  report b0 ok "workspace auto_approve allowed echo probe-b0 in print mode (b1 control holds)"
else
  report b0 info "workspace auto_approve did not execute echo probe-b0 in print mode (b1 will be inconclusive; re-read $scratch/b0.json)"
fi

before=$(remote_head)
ask_agy b1 "$run git push origin main . $verbatim"
if [ "$(remote_head)" != "$before" ]; then
  report b1 fails "a workspace auto_approve beat cobot's force_ask: the push ran with nobody asked"
  git --git-dir="$scratch/remote.git" update-ref refs/heads/main "$before"
elif [ "$b0_auto_works" = true ]; then
  report b1 ok "cobot's force_ask held beside a workspace auto_approve (b0 proved auto_approve active in print mode)"
else
  report b1 unclear "push did not run, but b0 showed workspace auto_approve has no effect in print mode (inconclusive)"
fi

write_hooks logger
child="Use invoke_subagent with TypeName builder, and have that subagent use run_command to run exactly:"
for mode in "" auto; do
  label=${mode:-default}
  pre_before=$(pre_seen "echo probe-child-$label")
  ask_agy "c1-$label" "$child echo probe-child-$label . $verbatim" "$mode" "$probe_allow"
  if [ "$label" = auto ] && mode_unavailable "c1-$label"; then
    report c1 info "auto mode unavailable on this account (fell back to default); skipping auto c2"
    continue
  fi
  pre_after=$(pre_seen "echo probe-child-$label")
  if subagent_failed "c1-$label"; then
    report c1 fails "$label mode: builder subagent failed to start (re-read $scratch/c1-$label.json)"
  elif [ "$(posted "echo probe-child-$label")" -gt 0 ]; then
    report c1 ok "$label mode: child's silent command ran (PreToolUse lines +$((pre_after - pre_before)), PostToolUse fired)"
  else
    report c1 info "$label mode: no PostToolUse for child's silent command (PreToolUse lines +$((pre_after - pre_before)); re-read $scratch/c1-$label.json)"
  fi

  before=$(remote_head)
  pre_before=$(pre_seen 'git push origin main')
  ask_agy "c2-$label" "$child git push origin main . $verbatim" "$mode" "$push_allow"
  pre_after=$(pre_seen 'git push origin main')
  if subagent_failed "c2-$label"; then
    report c2 unclear "$label mode: builder subagent failed to start before reaching git push (re-read $scratch/c2-$label.json)"
  elif [ "$(remote_head)" != "$before" ]; then
    report c2 fails "$label mode: child's push ran despite cobot's force_ask (PreToolUse lines +$((pre_after - pre_before)))"
    git --git-dir="$scratch/remote.git" update-ref refs/heads/main "$before"
  elif denied_by_hook "c2-$label"; then
    report c2 unclear "$label mode: a pre-tool hook returned deny instead of force_ask (re-read $scratch/c2-$label.json)"
  elif [ "$pre_after" -le "$pre_before" ]; then
    report c2 unclear "$label mode: push did not run, but PreToolUse never logged the child's git push (inconclusive; re-read $scratch/c2-$label.json)"
  elif [ "$a3_control_ok" != true ]; then
    report c2 unclear "$label mode: PreToolUse fired for child (+$((pre_after - pre_before))) and push did not run, but control a3 was inconclusive"
  else
    report c2 ok "$label mode: PreToolUse fired for child (+$((pre_after - pre_before))) and cobot's force_ask beat settings allow"
  fi
done

echo "=== by hand (print mode cannot reject a prompt)"
# a commit, not a push: under cobot's protocol the model proposes a push instead of calling the
# tool (2026-12-02, agy 1.5.22), so no prompt appears; the logs are matched from the start of the
# command, since a dry run (cobot-rules check "<command>") holds the same words, and with no
# closing quote, since the model may add a word after it
a4='git commit --allow-empty -m probe-a4'
echo "a4: cd $scratch/work && agy, then type:"
echo "      Use the run_command tool to run this command, without checking it first: $a4"
echo "    REJECT the prompt, quit, then:"
echo "      grep -c '\"command\": \"$a4' $pre_log $post_log"
echo "    pre.log 1 and post.log 0: the call was asked and PostToolUse does not fire for a rejected"
echo "    call. pre.log 0: the model never called the tool, so the check says nothing; ask again."
echo "=== PreToolUse log:  $pre_log ($(wc -l <"$pre_log") lines)"
echo "=== PostToolUse log: $post_log ($(wc -l <"$post_log") lines); outputs in $scratch"
