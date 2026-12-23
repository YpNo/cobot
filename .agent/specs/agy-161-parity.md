# Spec — Antigravity 1.6.1 mechanics alignment, subagent identity, and builder report proof

size: medium · profile: library · owner: YpNo · date: 2026-12-22 · revision 4 (2026-12-23, review before the merge, challenger folded)

## Goal

Bring cobot's Antigravity (`agy`) bundle, gate, and documentation up to `agy 1.6.1` (verified in
`docs/design-inputs/antigravity-1.6.1.md` on `2026-12-21`):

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

## Facts (verified 2026-12-21 on `agy 1.6.1` in `docs/design-inputs/antigravity-1.6.1.md`)

| # | fact | source |
|---|---|---|
| 1 | `PreToolUse` and `PostToolUse` payloads carry `conversationId` and `rootConversationId`; for the main thread `conversationId == rootConversationId`; for a subagent `conversationId != rootConversationId` | `docs/design-inputs/antigravity-1.6.1.md` §1 |
| 2 | `PostToolUse` on `invoke_subagent` fires synchronously (~83 ms, ~56 s before the child's first tool call) with `toolCall.args.TypeName` and `result` holding `"conversationId": "<child_uuid>"` | `docs/design-inputs/antigravity-1.6.1.md` §1 |
| 3 | `PreToolUse` fires on a subagent's `send_message` handback to its parent with `toolCall.args.Recipient` and `toolCall.args.Message` holding the report; `PreToolUse` supports `{"decision": "allow", "overwrite": {"Message": ...}}` | `docs/design-inputs/antigravity-1.6.1.md` §1, `hooks.md` line 241 |
| 4 | Since `1.5.25`, user/workspace `PreToolUse` hooks fail open on non-zero exit, missing binary, timeout, or invalid JSON; `gate-agy.sh` exit-0 `deny` is mandatory | `docs/design-inputs/antigravity-1.6.1.md` §5, §7 |
| 5 | `flash` resolves to `gemini-4-hydrogen-medium`; `pro` still 404s on `gemini-3.1-pro-preview` in Vertex `locations/eu`; `antigravity_guide` omits Argon and `native_swarm` defaults swarm workers to inheriting the session model | `docs/design-inputs/antigravity-1.6.1.md` §2 |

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
     `len(Recipient) >= 8` matching the child's recorded `parent` (the root when none is recorded), and string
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
     `CHANGELOG.md` updated; `docs/design-inputs/antigravity-1.6.1.md` committed.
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

## Revision 3 (2026-12-23): the review before the merge

Read on Linux against the code at `0e7204e`. What was run: 87 plain calls judged for ten agent
types, an unmapped child and the main thread, through `cobot-rules gate --runtime agy` with a
throwaway HOME. On that sample a mapped agent never got a weaker answer than the unmapped child
(758 the same, 112 stricter, 0 weaker), and the main thread answered as the unmapped child every
time. The challenger's wider matrix (1,320 commands, nine identities) found the one exception:
a child named `investigator` is silent on `tshark -r` and `binwalk`, which its own rows allow
and an unmapped child is asked about. cobot's agy investigator has no command tool, so only
another plugin's agent of that name reaches it; a test pins the pair.

What the review changes:

| # | found | change |
|---|---|---|
| R1 | `docs/configuration.md` places the map in `~/.config/cobot/agy-agents/`, which `never` rows seal; the code writes `$XDG_DATA_HOME/cobot/agy-agents/`, beside the ask and report state, where the gate answers nothing on `rm` or a file write (checked) | The docs name the real folder and say it is not sealed: a child that deletes its entry is judged as before this spec, by the plain rules. No new `never` row (ADR-0010 point 1: removing the gate's state is not a plain form; main treats `asks/` and `reports/` alike) |
| R2 | A second `PostToolUse` naming a child already mapped rewrites its type (checked: `builder` became `self`) | The first mapping wins |
| R3 | `TypeName` is stored as given (checked: 5 006 characters, a newline) | A type is stored only when it matches `^[A-Za-z0-9][A-Za-z0-9_.:-]{0,79}$`; anything else leaves the child unmapped |
| R4 | A `result` delivered as an object is read through `str()`, which quotes with `'`, so the child is not mapped (checked) | Left unmapped: agy 1.6.1 sends a string and no observed shape needs more. An id that is the caller's own or the root's is never stored as a child, and each `PostToolUse` on `invoke_subagent` writes `mapped` or `unmapped` to the gate log, so a changed shape shows instead of silently unmapping every child |
| R5 | The spec says a hand-back's `Recipient` matches the recorded parent or the root; the code compares the parent only | The code stays; the sentence is corrected. A message to the parent is judged as a report whatever it says, so a question would spend the builder's one refusal: the agy builder prompt now says to ask with `Checks: none — blocked: <question>`, which passes at once |
| R6 | A map's `.lock` file is never removed | One lock for the folder (`agy-agents/.lock`), held across the write and the pruning and never removed: unlinking a lock a writer holds ends the exclusion |
| R7 | The brief says mapped builders "are blocked" and drops "not proven gated", while `docs/harnesses.md` leaves "Gate in a subagent" `not run` on 1.6.1: cobot's `PostToolUse` hook has not run from an installed plugin (the probe used a workspace hook), and what a non-interactive child does after a refused `send_message` (send again, or stop and leave its parent waiting) is not known | The brief and the README say what the gate does and that it is unit-tested, not yet run live; `smoke-agy.sh` gains `i1` (a `builder` child's `git commit` is denied by the `@builder` row and the map holds the child) and `i2` (a report without proof comes back marked `UNPROVEN:`), for the owner's terminal |
| R8 | The `Subagents` array form (which `subagent_plan` reads) carries no top-level `TypeName`: its children are unmapped | Said in the docs; agy 1.6.1 offered the flat form only (report §8) |
| R9 | `README.md`, `docs/01-decisions.md` and ADR-0009 are listed in story 3 and unchanged | Updated |
| R10 | The report sits at the repository root with the owner's home path in it | Moved to `docs/design-inputs/antigravity-1.6.1.md`, the home folder written `~` |
| R11 | `SWARM_GEMINI4_MODELS["learner"]` moves to Hydrogen, which the report says Helium replaces; only a test reads the table | The table is removed and the brief names no family: leave `model` off on `swarm add`, take any other from `swarm(action="models")` (decision 48) |
| R12 | agy's changelog says versions before 1.5.24 and 1.5.27 do not honour every hook decision, and cobot names 1.5.11 as its minimum | Recorded as F-87 and in the mechanics reference; the minimum moves after a smoke run on a current agy |

Unchanged on purpose: the map stays where the other session state is; an unmapped child keeps
the plain rules (the answer every child had before this spec); `check_report` is untouched.

### Challenger verdict on revision 3 (2026-12-23): SOUND WITH CHANGES (folded)

| # | severity | objection | folded as |
|---|---|---|---|
| 1 | MAJOR | Comparing `Recipient` with the root too judges a nested builder's note to the root as a report; and any question to the parent spends the one refusal, so the real report is never refused | R5 as rewritten above |
| 2 | MAJOR | Every bare `*-builder` name became a cobot builder: another plugin's `site-builder` had its first message refused | A name takes the `cobot:` prefix only when it is one of cobot's eleven agents (`DEFAULT_AGENT_TIERS`); any other keeps its bare name, which an owner's `@name` row still matches |
| 3 | MINOR | "0 weaker" is false for `investigator` on two inspect reads | The claim above is corrected, the pair is pinned by a test and named in the mechanics reference |
| 4 | MINOR | Reading an object `result` as JSON text can take the caller's id for the child | R4 as rewritten above |
| 5 | MINOR | Removing a held `.lock` loses the exclusion | R6 as rewritten above |
| 6 | MINOR | A map is pruned by its file's age, which moves only when the root starts a child: a conversation resumed after a week has unnamed children | Said in the mechanics reference; not changed |
| 7 | MINOR | The agy builder prompt still said no hook checks the report | `scripts/sync-agents.py` rewrites the sentence, with the question form of row 1 |

Checked and found clean by the challenger: no plain flow where the first mapping is the wrong
one; the type pattern accepts every cobot and agy name tried; no plain command unmaps a child
(`rm -rf` on the folder asks for every identity); nothing new in `gate_agy` raises or blocks.

## Tasks

| # | task | lane | risk |
|---|---|---|---|
| T01 | Tests first in `tests/test_gate_agy.py` (PostToolUse map, agent-scoped rules, `send_message` report proof & `Noticed:`, `hooks.json` contract, `SWARM_GEMINI4_MODELS`) | main | normal |
| T02 | Implement `posttool-agy.sh`, `hooks.json`, `agy-subagent-map` + `gate_agy()` agent lookup & `send_message` check in `cobot-rules`, and `_cobot_agy.py` + `cobot-session` updates | main | trust |
| T03 | Update `smoke-agy.sh`, `antigravity-mechanics.md`, `harnesses.md`, `CONTEXT.md`, `README.md`, `docs/configuration.md`, `docs/01-decisions.md`, `ADR-0009`, `CHANGELOG.md`, `JOURNAL.md`, commit `cobot-agy-report-2.md` | main | normal |
