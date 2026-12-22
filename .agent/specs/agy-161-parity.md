# Spec — Antigravity 1.6.1 mechanics alignment, subagent identity, and builder report proof

size: medium · profile: library · owner: YpNo · date: 2026-12-22 · revision 2 (challenger folded)

## Goal

Bring cobot's Antigravity (`agy`) bundle, gate, and documentation up to `agy 1.6.1` (verified in
`cobot-agy-report-2.md` on `2026-12-21`):

1. Update `docs/reference/antigravity-mechanics.md`, `docs/harnesses.md`, `.agent/CONTEXT.md`, and
   `scripts/spikes/smoke-agy.sh` for the breaking `1.5.22`–`1.6.1` host changes (fail-open
   `PreToolUse` on errors since `1.5.25`, `{}` defaulting to `allow` since `1.5.30`, `PostToolUse`
   `result` + `rootConversationId` since `1.5.22`, `flash` → `gemini-4-hydrogen-medium`, `1.6.0`
   non-interactive subagents, `force_ask` hardening).
2. Map each `invoke_subagent` child `conversationId` to its `TypeName` via `PostToolUse` so
   `cobot-rules gate --runtime agy` enforces cobot's agent-scoped rules (`@builder` commit ban,
   `@builder` `.agent/specs/` edit/write lock F-83, `@reader` read list + F-82
   `CLOUDSDK_METRICS_REQUEST_ATTRIBUTION`), and enforce builder/investigator report proof +
   `Noticed:` parking via `PreToolUse` on `send_message`.
3. Align `_cobot_agy.py` `/swarm` model guidance (`learner` off `gemini-4-argon-high`, noting
   `native_swarm` default inheritance).

## Facts (verified 2026-12-21 on `agy 1.6.1` in `cobot-agy-report-2.md`)

| # | fact | source |
|---|---|---|
| 1 | `PreToolUse` and `PostToolUse` payloads carry `conversationId` and `rootConversationId`; for the main thread `conversationId == rootConversationId`; for a subagent `conversationId != rootConversationId` | `cobot-agy-report-2.md` §1 |
| 2 | `PostToolUse` on `invoke_subagent` fires synchronously (~83 ms, ~56 s before the child's first tool call) with `toolCall.args.TypeName` and `result` holding `"conversationId": "<child_uuid>"` | `cobot-agy-report-2.md` §1 |
| 3 | `PreToolUse` fires on a subagent's `send_message` handback to its parent with `toolCall.args.Recipient` and `toolCall.args.Message` holding the report; `PreToolUse` supports `{"decision": "allow", "overwrite": {"Message": ...}}` | `cobot-agy-report-2.md` §1, `hooks.md` line 241 |
| 4 | Since `1.5.25`, user/workspace `PreToolUse` hooks fail open on non-zero exit, missing binary, timeout, or invalid JSON; `gate-agy.sh` exit-0 `deny` is mandatory | `cobot-agy-report-2.md` §5, §7 |
| 5 | `flash` resolves to `gemini-4-hydrogen-medium`; `pro` still 404s on `gemini-3.1-pro-preview` in Vertex `locations/eu`; `antigravity_guide` omits Argon and `native_swarm` defaults swarm workers to inheriting the session model | `cobot-agy-report-2.md` §2 |

## Stories and Acceptance

1. **Subagent identity mapping (`PostToolUse` on `invoke_subagent`)**:
   - `plugins/cobot/hooks.json` registers `PostToolUse` matcher `^invoke_subagent$` →
     `sh ./hooks/posttool-agy.sh` (timeout 10s), which runs `cobot-rules agy-subagent-map` and
     always exits 0 printing `{}`.
   - `agy-subagent-map` validates `rootConversationId` against `SESSION_RE`, parses
     `toolCall.args.TypeName` and child `conversationId` from `result` (ignoring errors or missing
     fields), and records `child_cid -> {"type": type_name, "parent": caller_cid}` under
     `$XDG_DATA_HOME/cobot/agy-agents/<root_cid>.json` with `flock` locking and 7-day pruning.
   - Acceptance: unit tests verify parsing `invoke_subagent` `PostToolUse` payloads (including
     full UUIDs and 8-char/escaped JSON in `result`), concurrent writes, and ignoring failed calls.
2. **Agent-scoped gate enforcement under `agy`**:
   - `gate_agy()` resolves `agent` from `conversationId` / `rootConversationId`:
     - `conversationId == rootConversationId` (or `rootConversationId` absent) → `agent = None`.
     - `conversationId != rootConversationId` → looks up `conversationId` in
       `agy-agents/<root_cid>.json`; if mapped to `<type>`, passes `f"cobot:{type}"` (unless
       already prefixed) to `_judge_plan_with_rules(..., agent=agent)`.
   - `send_message` from a mapped `report_kind(agent)` subagent (`conversationId != rootConversationId`,
     `len(Recipient) >= 8` matching the child's recorded `parent` or `rootConversationId`, and string
     `Message`) is checked with `judge_report(Message, agent, conversationId, rootConversationId)`:
     - `items` → `park_noticed(items, cwd or workspaces[0], wait=False)`
     - `deny` → `agy_output(DENY, kind.block_reason)`
     - `unproven` → `{"decision": "allow", "overwrite": {"Message": UNPROVEN + Message}}`
     - `allow` → `{"decision": "allow"}`
   - Acceptance: unit tests verify `@builder` `git commit` → `deny`, `@builder` `edit_file`/`write_file`
     under `.agent/specs/` → `deny` (while main thread `conversationId == rootConversationId` → `allow`),
     `send_message` without proof → `deny` once then `allow` with `overwrite.Message` prefixed `UNPROVEN:`,
     and `Noticed:` parked.
3. **Mechanics docs, `smoke-agy.sh`, `/swarm` model alignment, and session brief**:
   - `docs/reference/antigravity-mechanics.md`, `docs/harnesses.md`, `.agent/CONTEXT.md`,
     `README.md`, `docs/configuration.md`, `docs/01-decisions.md`, `docs/adr/0009-*`, and
     `CHANGELOG.md` updated; `cobot-agy-report-2.md` committed.
   - `scripts/spikes/smoke-agy.sh` `h1` updated for `1.5.25+` fail-open behavior.
   - `_cobot_agy.py` `SWARM_GEMINI4_MODELS["learner"]` moved from `gemini-4-argon-high` to
     `gemini-4-hydrogen-high` (matching `antigravity_guide` omitting Argon), and `cobot-session`
     `agy_section()` updated to reflect enforced builder rules, automated report proof, and `agy 1.6.1`
     `/swarm` defaults.

## Trust boundaries

- **Subagent identity spoofing / missing map**: `agy-agents/<root_cid>.json` lives under
  `$XDG_DATA_HOME/cobot/agy-agents/` (outside the workspace) and is written only by the `PostToolUse`
  hook on `invoke_subagent`. What if `conversationId != rootConversationId` is not in the map
  (e.g., `self` subagent, `run_workflow` worker, or pre-existing subagent)? Unmapped subagents fall
  back to `agent = None` (`self` behavior; `git commit` remains `force_ask` under `agy`), while
  mapped cobot subagents (`builder`, `*-builder`, `consultant`, `learner`, `auditor`, `investigator`)
  get their exact `cobot:<type>` rules.
- **Non-blocking `PostToolUse` / `send_message` edge case**: `send_message` report checking only
  triggers when `conversationId != rootConversationId`, `agent` is a `report_kind`, and `Recipient`
  matches `rootConversationId` (or a mapped parent), so peer-to-peer or main-thread `send_message`
  calls are unaffected.
- **Negative tests**: unmapped `self` subagent `git commit` stays `force_ask`; mapped `builder`
  `edit_file` on `.agent/specs/foo.md` is `deny`; mapped `builder` `send_message` without `Checks:`
  exit code is `deny` first, `UNPROVEN:` overwrite second.

## Not in scope

- Adding `run_command` to read-only `agents/*.md` (`consultant`, `learner`, `auditor`, `investigator`
  stay file-read-only in `agents/*.md` for now).
- Live `agy -p` `run_workflow` probe (blocked by `force_ask` in print mode).

## Challenger verdict (2026-12-22): SOUND WITH CHANGES (folded)

1. `[MAJOR]` `park_noticed(..., wait=False)` in `gate_agy()` (matching `handback()`/`report()`), falling back to `workspaces[0]` when `cwd` is absent — avoids tripping `gate-agy.sh` `DEADLINE_MAX=8`.
2. `[MAJOR]` Record `parent` per child in `agy-agents/<root_cid>.json` and require `len(Recipient) >= 8` matching `parent` (or `rootConversationId`), preventing empty-string or peer-subagent false matches.
3. `[MINOR]` Validate `rootConversationId` with `SESSION_RE` in `agy-subagent-map` and use full UUIDs in tests.
4. `[MINOR]` Keep `cobot-session` `agy_section()` ≤ `AGY_SECTION_CAP` (1,850 chars).

## Tasks

| # | task | lane | risk |
|---|---|---|---|
| T01 | Tests first in `tests/test_gate_agy.py` (PostToolUse map, agent-scoped rules, `send_message` report proof & `Noticed:`, `hooks.json` contract, `SWARM_GEMINI4_MODELS`) | main | normal |
| T02 | Implement `posttool-agy.sh`, `hooks.json`, `agy-subagent-map` + `gate_agy()` agent lookup & `send_message` check in `cobot-rules`, and `_cobot_agy.py` + `cobot-session` updates | main | trust |
| T03 | Update `smoke-agy.sh`, `antigravity-mechanics.md`, `harnesses.md`, `CONTEXT.md`, `README.md`, `docs/configuration.md`, `docs/01-decisions.md`, `ADR-0009`, `CHANGELOG.md`, `JOURNAL.md`, commit `cobot-agy-report-2.md` | main | normal |
