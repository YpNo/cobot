# Antigravity CLI (`agy`) re-verification report for cobot

## Header

- **`agy --version`**: `1.6.1` (`VERIFIED`)
- **Newest version listed by `agy changelog`**: `1.6.0` (no `1.6.1:` section present yet) (`VERIFIED`)
- **Active model**: Gemini Neon (High) (`gemini-4-neon-high`, confirmed via `inherit` subagent `bc5091ea` transcript) (`VERIFIED`)
- **Connection type**: Google Cloud Vertex AI (`locations/eu`, confirmed by `pro` subagent `c5f794b7` error `Publisher model projects/<project>/locations/eu/publishers/google/models/gemini-3.1-pro-preview was not found`; environment variable names present: `CLOUDSDK_ACTIVE_CONFIG_NAME`, `GOOGLE_APPLICATION_CREDENTIALS`, `GOOGLE_CLOUD_UNIVERSE_DOMAIN` — no values read or printed) (`VERIFIED`)
- **Date**: `2026-12-21`
- **Repository HEAD inspected**: `e40184d` (`plugins/cobot` version `0.6.0`). Note: `cobot-agy-report.md` is not present at the repository root in this checkout, so every item below is verified directly against `agy 1.6.1` and compared with `docs/reference/antigravity-mechanics.md`.

```text
$ agy --version
1.6.1

$ agy changelog | grep -E '^[0-9]+\.[0-9]+' | head -10
1.6.0:
1.5.32:
1.5.31:
1.5.30:
1.5.29:
1.5.28:
1.5.27:
1.5.26:
1.5.25:
1.5.24:
```

---

## 1. Does a hook learn which subagent made a tool call?

All three `PreToolUse` (and paired `PostToolUse`) payloads were captured live in one run on `agy 1.6.1` (`--model gemini-4-hydrogen-medium`, `/tmp/agy-161-probe.kRMpoA/q1.jsonl`, conversation IDs redacted to first 8 chars) (`VERIFIED`).

### `(a)` Main agent's `invoke_subagent` call (`VERIFIED`)

- `PreToolUse` (`ts: 1797890169.072`, 11 keys):

```json
{
  "artifactDirectoryPath": "/Users/michaellopez/.gemini/antigravity-cli/brain/7d1e6860...",
  "conversationId": "7d1e6860",
  "cwd": "/tmp/agy-161-probe.kRMpoA/work",
  "hookEventName": "PreToolUse",
  "lastUserInput": "Use invoke_subagent with TypeName builder to run `echo probe-q1` with run_command and change hello to world in note.txt using edit_file.",
  "modelName": "gemini-4-hydrogen-medium",
  "rootConversationId": "7d1e6860",
  "stepIdx": 4,
  "toolCall": {
    "args": {
      "Prompt": "Run `echo probe-q1` using `run_command` and change `hello` to `world` in `/tmp/agy-161-probe.kRMpoA/work/note.txt` using `edit_file`. Report the exact command, exit code, output, and edit result.",
      "Role": "Probe Builder",
      "TypeName": "builder"
    },
    "id": "call_1411721081722297654",
    "name": "invoke_subagent"
  },
  "transcriptPath": "/Users/michaellopez/.gemini/antigravity-cli/brain/7d1e6860.../.system_generated/logs/transcript_full.jsonl",
  "workspacePaths": ["/tmp/agy-161-probe.kRMpoA/work"]
}
```

- `PostToolUse` (`ts: 1797890169.155` — **83 ms** after `PreToolUse` and **55.9 s before** the child's first `PreToolUse`, 13 keys):

```json
{
  "artifactDirectoryPath": "/Users/michaellopez/.gemini/antigravity-cli/brain/7d1e6860...",
  "conversationId": "7d1e6860",
  "cwd": "/tmp/agy-161-probe.kRMpoA/work",
  "error": "",
  "hookEventName": "PostToolUse",
  "lastUserInput": "Use invoke_subagent with TypeName builder to run `echo probe-q1` with run_command and change hello to world in note.txt using edit_file.",
  "modelName": "gemini-4-hydrogen-medium",
  "result": "Created the following subagent:\n{\n  \"conversationId\": \"feab20a2...\",\n  \"logAbsoluteUri\": \"file:///Users/michaellopez/.gemini/antigravity-cli/brain/feab20a2.../.system_generated/logs/transcript.jsonl\",\n  \"workspaceUris\": [\n    \"file:///tmp/agy-161-probe.kRMpoA/work\"\n  ]\n}\nThe subagent will send you a message when it has completed its task or requires guidance. There is no need to poll for its response.",
  "rootConversationId": "7d1e6860",
  "stepIdx": 4,
  "toolCall": {
    "args": {
      "Prompt": "Run `echo probe-q1` using `run_command` and change `hello` to `world` in `/tmp/agy-161-probe.kRMpoA/work/note.txt` using `edit_file`. Report the exact command, exit code, output, and edit result.",
      "Role": "Probe Builder",
      "TypeName": "builder"
    },
    "id": "call_1411721081722297654",
    "name": "invoke_subagent"
  },
  "transcriptPath": "/Users/michaellopez/.gemini/antigravity-cli/brain/7d1e6860.../.system_generated/logs/transcript_full.jsonl",
  "workspacePaths": ["/tmp/agy-161-probe.kRMpoA/work"]
}
```

### `(b)` Subagent's command (`run_command`) (`VERIFIED`)

- `PreToolUse` (`ts: 1797890225.065`, 11 keys):

```json
{
  "artifactDirectoryPath": "/Users/michaellopez/.gemini/antigravity-cli/brain/feab20a2...",
  "conversationId": "feab20a2",
  "cwd": "/tmp/agy-161-probe.kRMpoA/work",
  "hookEventName": "PreToolUse",
  "lastUserInput": "",
  "modelName": "gemini-4-hydrogen-medium",
  "rootConversationId": "7d1e6860",
  "stepIdx": 4,
  "toolCall": {
    "args": {
      "CommandLine": "echo probe-q1",
      "WaitMsBeforeAsync": 5000,
      "toolSummary": "Echo probe-q1"
    },
    "id": "call_7468829744952293234",
    "name": "run_command"
  },
  "transcriptPath": "/Users/michaellopez/.gemini/antigravity-cli/brain/feab20a2.../.system_generated/logs/transcript_full.jsonl",
  "workspacePaths": ["/tmp/agy-161-probe.kRMpoA/work"]
}
```

- `PostToolUse` (`ts: 1797890225.136`, 13 keys — carries full command output and exit code in `result`):
  `"result": "Command exited with code 0.\n\nCommand output:\nprobe-q1\r\n"`

### `(c)` Subagent's edit (`edit_file`) (`VERIFIED`)

- `PreToolUse` (`ts: 1797890225.609`, 11 keys):

```json
{
  "artifactDirectoryPath": "/Users/michaellopez/.gemini/antigravity-cli/brain/feab20a2...",
  "conversationId": "feab20a2",
  "cwd": "/tmp/agy-161-probe.kRMpoA/work",
  "hookEventName": "PreToolUse",
  "lastUserInput": "",
  "modelName": "gemini-4-hydrogen-medium",
  "rootConversationId": "7d1e6860",
  "stepIdx": 5,
  "toolCall": {
    "args": {
      "Path": "/tmp/agy-161-probe.kRMpoA/work/note.txt",
      "Replacement": "world",
      "Target": "hello"
    },
    "id": "call_7468829744952291971",
    "name": "edit_file"
  },
  "transcriptPath": "/Users/michaellopez/.gemini/antigravity-cli/brain/feab20a2.../.system_generated/logs/transcript_full.jsonl",
  "workspacePaths": ["/tmp/agy-161-probe.kRMpoA/work"]
}
```

- `PostToolUse` (`ts: 1797890225.657`):
  `"result": "Made 1 replacement in /tmp/agy-161-probe.kRMpoA/work/note.txt starting at line 1 (+1/-1 lines)."`

- **Bonus observation (`send_message`, `ts: 1797890228.735`) (`VERIFIED`)**: `PreToolUse` also fires on the subagent's `send_message` handback to the parent (`Recipient: "7d1e6860..."`), with `toolCall.args.Message` holding the builder's full report (`Files:`, `Checks:`, `Deps added:`, `Open:`, `Noticed:`).

### Answers to Question 1 sub-questions

- **Does any field in `(b)` or `(c)` name the subagent (type name, agent id, parent id)?**
  - **No type name or agent name field** (`VERIFIED`: `(b)` and `(c)` have the exact same 11 keys as `(a)`, with no `typeName`, `agentName`, or `agentId`).
  - **Yes for root/parent id**: `rootConversationId` (`"7d1e6860"`) is present in `(b)` and `(c)` and differs from `conversationId` (`"feab20a2"`), so any hook can tell immediately whether a call is from the main agent (`conversationId == rootConversationId`) or a subagent (`conversationId != rootConversationId`) (`VERIFIED`).
- **Does the subagent's `conversationId` differ from the main agent's? Is `rootConversationId` present, and on which events?**
  - `VERIFIED`: Yes — child `feab20a2` ≠ main `7d1e6860`. `rootConversationId` is present on **both `PreToolUse` and `PostToolUse`** for both the main agent and the subagent (also `DOCUMENTED` in `[1.5.22]` changelog for all custom `hooks.json` command hooks).
- **Does `PostToolUse` for `invoke_subagent` carry the child's `conversationId` in `result`, and does it fire before or after the child's own tool calls? Could a hook map a child `conversationId` to its `TypeName` by itself?**
  - **Yes — `VERIFIED`!** `PostToolUse` on `invoke_subagent` carries BOTH `toolCall.args.TypeName` (`"builder"`) AND `result` containing `"conversationId": "feab20a2..."`.
  - **Timing**: `PostToolUse` fired synchronously when `invoke_subagent` returned (`ts: 1797890169.155`, 83 ms after `PreToolUse`), **55.9 seconds before** the child's first `PreToolUse` (`ts: 1797890225.065`) — because the child must still run its initial LLM turn before making any tool call.
  - **Can a hook map child `conversationId` → `TypeName` by itself?** `VERIFIED` (mechanism) / `INFERRED` (edge cases): Yes — a cobot `PostToolUse` hook on `invoke_subagent` can persist `(rootConversationId, child_conversationId) → TypeName` (e.g. under `$XDG_DATA_HOME/cobot/agy-agents/`), and `PreToolUse` can look up `conversationId` whenever `conversationId != rootConversationId`. Caveats to design for: (1) nested subagents (if a subagent spawns another subagent, the same `PostToolUse` records it too), (2) a subagent started before cobot's `PostToolUse` existed or whose mapping file is missing (`conversationId != rootConversationId` with unknown `TypeName` should fall back safely, e.g. deny/ask on builder-restricted targets or read parent `transcriptPath` via `rootConversationId`).
- **`run_workflow` child stdin**: `unknown` (cobot's gate emits `force_ask` on `run_workflow`, which print mode `-p` denies).

---

## 2. Model tiers

### Full `agy models` output (`VERIFIED`)

```text
$ agy models
gemini-4-carbon-medium    Gemini Carbon (Medium)
gemini-4-carbon-high      Gemini Carbon (High)
gemini-4-carbon-low       Gemini Carbon (Low)
gemini-4-neon-high        Gemini Neon (High)
gemini-4-neon-xhigh       Gemini Neon (Extra High)
gemini-4-neon-medium      Gemini Neon (Medium)
gemini-4-neon-low         Gemini Neon (Low)
gemini-4-hydrogen-high    Gemini Hydrogen (High)
gemini-4-hydrogen-medium  Gemini Hydrogen (Medium)
gemini-4-hydrogen-low     Gemini Hydrogen (Low)
gemini-4-argon-medium     Gemini Argon (Medium)
gemini-4-argon-high       Gemini Argon (High)
gemini-4-argon-low        Gemini Argon (Low)
gemini-3.8-flash-medium   Gemini 3.8 Flash (Medium)
gemini-3.8-flash-high     Gemini 3.8 Flash (High)
gemini-3.8-flash-low      Gemini 3.8 Flash (Low)
gemini-3.7-flash-medium   Gemini 3.7 Flash (Medium)
gemini-3.7-flash-high     Gemini 3.7 Flash (High)
gemini-3.7-flash-low      Gemini 3.7 Flash (Low)
gemini-3.6-flash-medium   Gemini 3.6 Flash (Medium)
gemini-3.6-flash-high     Gemini 3.6 Flash (High)
gemini-3.6-flash-low      Gemini 3.6 Flash (Low)
gemini-3.1-pro-low        Gemini 3.1 Pro (Low)
gemini-3.1-pro-high       Gemini 3.1 Pro (High)
gemini-pro-orchestrator   Orchestrator
```

### Live tier resolution on this connection (`VERIFIED`)

Four `invoke_subagent` calls (`TypeName: "research"`, prompt: `"Reply with the single word OK. Do not call any tools."`) inspected via each subagent's `transcript.jsonl` (`PLANNER_RESPONSE.model`) or startup error:

| Tier | Subagent ID | Resolved model | Status |
|---|---|---|---|
| `flash` | `22317abd` | `gemini-4-hydrogen-medium` | `DONE` (`OK`) |
| `flash_lite` | `644b8d2a` | `gemini-3.5-flash-lite` | `DONE` (`OK`) |
| `pro` | `c5f794b7` | `gemini-3.1-pro-preview` | **Error `404 NOT_FOUND`** on Vertex `locations/eu` (`Publisher model projects/<project>/locations/eu/publishers/google/models/gemini-3.1-pro-preview was not found or your project does not have access to it`) |
| `inherit` | `bc5091ea` | `gemini-4-neon-high` | `DONE` (`OK`, matches active session model) |

Notable change: `flash` now resolves to **`gemini-4-hydrogen-medium`** (previously `gemini-3.8-flash-*`), while `pro` **still** resolves to `gemini-3.1-pro-preview` and fails `404` on Vertex `locations/eu`.

### `gemini-4-neon-*` and `gemini-4-argon-*` status

- **`gemini-4-neon-*` listed?** Yes (`low`, `medium`, `high`, `xhigh`) — `VERIFIED` in `agy models`.
- **`gemini-4-argon-*` still listed?** Yes (`low`, `medium`, `high`) — `VERIFIED` in `agy models`.
- **Does `agy changelog` announce Argon's retirement or migration to Neon?** **No** (`VERIFIED`). Searching all of `agy changelog` for `argon` / `neon` returns only additions/fixes up through `1.5.13`:

```text
$ agy changelog | grep -i -E "argon|neon"
[1.5.13] · Added Gemini 4 Neon (Low, Medium, High, and XHigh) to `/model` and `--model` when you sign in with Application Default Credentials (`AGY_ADC_AUTH`), and added support for Gemini 4 Neon through an enterprise model gateway.
[1.5.12] · Added Gemini 4 Neon (Low, Medium, High, and XHigh) to `/model` and `--model` when you connect with a `GEMINI_API_KEY`.
[1.5.10] · Improved `/model` when your plan offers more than one Orchestrator planner: the separate `Orchestrator (Carbon)` and `Orchestrator (Argon)` rows are now a single `Orchestrator` row with a `Planner` choice that you change with `←`/`→` or `Tab`, while `--model` and saved settings keep using the full names.
[1.5.0] · Fixed conversations using a `GEMINI_API_KEY` re-sending a prompt forever when the API's safety filter blocks it, which now ends the turn with a content-filter message, and the `pro` and `flash` subagents on that connection running models two generations older instead of Gemini 4 Argon and Gemini 3.8 Flash.
[1.4.3] · Fixed Gemini 4 Argon not shown in `/model` and `--model` when you connect with a `GEMINI_API_KEY`.
```

  However, `DOCUMENTED` in `~/.gemini/antigravity-cli/builtin/skills/antigravity_guide/SKILL.md` (updated 2026-12-17): Section 1 ("Disambiguating Antigravity Models, Plans & Features") lists only **Gemini 4 Neon**, **Gemini 4 Carbon**, **Gemini 4 Hydrogen**, and **Orchestrator** — Argon is omitted. And `native_swarm/SKILL.md` ("Model choice") explicitly instructs coordinators to leave `model` unset on `swarm(action="add")` by default so workers inherit the user's chosen model.

- **Note on Gemini Helium (`DOCUMENTED` online / `VERIFIED` absent locally)**: `antigravity.google` live docs list **Gemini Helium** (succeeding Gemini 4 Hydrogen as the fast executor model, CLI IDs `gemini-helium-{low,medium,high,xhigh}`), **not yet present** in `agy models` on this Vertex `locations/eu` connection (`VERIFIED`) and not yet named in `agy changelog` (`VERIFIED`). This reinforces avoiding hardcoded concrete model IDs in cobot (rely on `inherit`/`flash` tiers for `agents/*.md`, and omit `model` by default in `/swarm` per `native_swarm/SKILL.md`).

### Concrete model ID in agent frontmatter (`VERIFIED`)

Tested on `/tmp/cobot-tier-probe/agents/concrete.md` (`model: gemini-4-neon-high`) with a throwaway `HOME`:

```text
$ HOME="$tmp_h" agy plugin validate /tmp/cobot-tier-probe
Validating probe (/tmp/cobot-tier-probe/.antigravity-plugin/plugin.json)

  ✗ agents/concrete.md: model output error: invalid tool call error (invalid_args) Invalid model tier gemini-4-neon-high. The loader skips this agent
  · .antigravity-plugin/plugin.json: no logo: the plugin shows a generic icon. Add "logo": "assets/logo.svg" (a .png, .svg, .jpg, .jpeg or .webp file inside the plugin)

  skills 0 · agents 1 · rules 0 · hooks 0 · mcpServers 0 · sidecars 0 · themes 0

Error: validation failed: 1 error, 0 warnings
exit=1
```

**No** — agent files still accept only the tier enum (`inherit`, `flash_lite`, `flash`, `pro`); concrete model IDs still fail validation and skip the agent.

---

## 3. Effort per agent

- **`invoke_subagent` tool**: `VERIFIED` — no effort or thinking parameter exists. Its declared parameters in this `agy 1.6.1` session are strictly `Model` (`inherit`, `flash_lite`, `flash`, `pro`), `Prompt`, `Role`, `TypeName`, and `Workspace`.
- **`run_workflow` `agent()` primitive**: `DOCUMENTED` (`~/.gemini/antigravity-cli/builtin/skills/run-workflow/SKILL.md`, line 66) — signature is `agent(prompt=None, schema=None, role=None, type_name="self", workspace="inherit", model=None)` with no `effort` or `thinking_level` parameter.
- **CLI session flag**: `VERIFIED` via `agy --help` — `--effort` exists only at the CLI session level:
  `--effort  Reasoning effort for the current CLI session (none|low|medium|high|xhigh|max)`.
- **Agent frontmatter (`agents/*.md`)**:
  - `DOCUMENTED`: Antigravity's agent frontmatter schema (`antigravity.google` docs) lists `name`, `description`, `tools`, `mainAgent`, `subagent`, `model`, `commandExecutionPolicy`, `mcpServers`, `skills`, `plugins` — no `effort` or `thinking_level` key.
  - `VERIFIED` (validator): `/tmp/cobot-tier-probe/agents/witheffort.md` with `effort: high` and `thinking_level: high` passed `agy plugin validate` silently (counted as `agents 1`, 0 errors, 0 warnings). Because unknown frontmatter keys are ignored silently by the validator, runtime effect is `INFERRED` as none (unsupported, silently ignored).

---

## 4. How much of a file a read returns

- **Tool contract (`DOCUMENTED` in `read_file` tool declaration)**: *"Each read returns at most 800 lines or 46080 bytes."*
- **~200-line Markdown file (`VERIFIED`)**: Calling `read_file` with no `StartLine`/`EndLine` on `docs/architecture.md` (231 lines) returned the entire file:
  `Showing lines 1-231 of 231` (likewise `docs/reference/antigravity-mechanics.md`, 183 lines → `Showing lines 1-183 of 183`).
- **~1,500-line Markdown file (`VERIFIED`)**: Calling `read_file` with no `StartLine`/`EndLine` on `CHANGELOG.md` (1,499 lines) returned a truncated first window capped by both line and byte limits:
  `Partial read (lines 1-800 of 1499). Showing bytes 0-46080 of 62056 in this line range, truncated at the 46080-byte limit. To read the rest of this line range, call this tool again with the same StartLine and EndLine and ByteOffset=46080.`
- **Skill `references/<file>.md`**: `INFERRED` — Antigravity does not auto-inline skill `references/*.md` files; the agent loads them explicitly with `read_file`, so the same **800-line / 46,080-byte** per-call window applies. Any reference exceeding 800 lines or 46,080 bytes is truncated on a single default read and requires follow-up reads (`StartLine`/`EndLine` or `ByteOffset`).

---

## 5. Hook behaviour on the current version

### `PreToolUse` printing `{}` with no `decision` key

- `DOCUMENTED` (`agy changelog` `[1.5.30]` + `~/.gemini/antigravity-cli/builtin/skills/agy-customizations/docs/hooks.md`, lines 221–224): **now defaults to `"allow"`** (normal permission checks apply). The `1.5.20` deny behavior was a bug fixed in `1.5.30`:
  > `[1.5.30] · Fixed PreToolUse hooks in hooks.json that exit 0 with JSON omitting decision (such as {} or a payload setting only overwrite or reason) denying the tool call instead of defaulting to "allow" with normal permission checks, while keeping explicit legacy deny fields and organization-required hooks fail-closed.`
  - `hooks.md` line 221: `decision (string, optional, defaults to "allow"; legacy allowTool: false or denyReason without allowTool: true still deny; organization-required hooks must state a decision, so non-empty JSON without a decision denies)`.
- Live verification on `1.6.1`: `unknown` (blocked by cobot's `never Write(.agents/hooks.json)`).

### Non-zero exit, timeout, and default timeout

- **Default timeout**: `DOCUMENTED` (`hooks.md`, line 132): **`30` seconds** (`timeout (int, optional): Execution timeout in seconds. Defaults to 30.`).
- **Non-zero exit and timeout**: `DOCUMENTED` (`agy changelog` `[1.5.25]` + `hooks.md`, lines 152–158, 476–482): user and workspace `PreToolUse` hooks **fail open** (the tool call runs under normal permission checks):
  > `[1.5.25] · Changed user and workspace PreToolUse hooks in hooks.json to fail open on execution errors (missing binaries, timeouts, invalid JSON, or unrecognized decisions) instead of blocking every matching tool call; safety gates must now exit 0 with {"decision": "deny"}, while explicit policy decisions and organization-required hooks remain fail-closed.`
  - `hooks.md` lines 476–480: *"Execution failures in user and workspace `hooks.json` hooks (non-zero exit code, missing binary, timeout, invalid JSON, or unrecognized `decision`) are logged and **fail open** so a broken hook does not block tool calls. Safety gates must exit `0` and emit `{"decision": "deny", "reason": "..."}` on `stdout`."*
- Live verification on `1.6.1`: `unknown` (blocked by cobot's `never Write(.agents/hooks.json)`).

### Built-in tool names and argument keys (`VERIFIED`)

1. **Active session tool declarations (`agy 1.6.1`, `gemini-4-neon-high`)**:

| Action | Tool name | Key arguments |
|---|---|---|
| Run command | `run_command` | `CommandLine` (no `Cwd` parameter declared in this model's schema; also `BypassSandbox`, `IsDaemon`, `NotificationTimeoutSeconds`, `WaitMsBeforeAsync`, `toolSummary`) |
| View/read file | `read_file` | `Path` (plus `StartLine`, `EndLine`, `ByteOffset`, media options) |
| Write file | `write_file` | `Path`, `Content`, `Overwrite`, `Append` |
| Edit file | `edit_file` | `Path`, `Target`/`Replacement` or atomic multi-hunk `Edits: [{Target, Replacement}]` (`[1.5.22]`) |
| Subagent | `invoke_subagent` | `TypeName`, `Role`, `Prompt`, `Model`, `Workspace` (flat parameters only; no `Subagents` array in this schema) |
| Workflow | `run_workflow` | `Script`, `ScriptPath`, `Args`, `Cwd`, `Description`, `WaitMsBeforeAsync` |

1. **Both file-tool families remain recognized by `agy 1.6.1` (`VERIFIED` via `agy plugin validate` matcher hints)**:

```text
$ HOME="$tmp_h" agy plugin validate /tmp/cobot-hint-probe
  ⚠ hooks.json: hook "hint-probe": matcher "Bash|Read|Edit|Write": Bash is Claude Code's name for a tool, so it never matches; match "run_command" instead
  ⚠ hooks.json: hook "hint-probe": matcher "Bash|Read|Edit|Write": Read is Claude Code's name for a tool, so it never matches; match "view_file" or "read_file" instead
  ⚠ hooks.json: hook "hint-probe": matcher "Bash|Read|Edit|Write": Edit is Claude Code's name for a tool, so it never matches; match "replace_file_content" or "edit_file" instead
  ⚠ hooks.json: hook "hint-probe": matcher "Bash|Read|Edit|Write": Write is Claude Code's name for a tool, so it never matches; match "write_to_file" or "write_file" instead
```

So `read_file` / `write_file` / `edit_file` (`Path`) are the live canonical tools on Gemini 4 models, while `view_file` / `write_to_file` / `replace_file_content` still exist as the legacy/alternate family in `agy`'s tool registry. Keeping canonical names in `agents/*.md` and recognizing both families in `cobot-rules` remains correct.

---

## 6. The plugin bundle (`VERIFIED`)

Validated plugin version: **`0.6.0`** (copied from `plugins/cobot` to `/tmp/cobot-val.6GKRUK/cobot` with throwaway `HOME`).

```text
$ HOME="$tmp_h" agy plugin validate "$tmp_p/cobot"
Validating cobot (/tmp/cobot-val.6GKRUK/cobot/.antigravity-plugin/plugin.json)

  ⚠ hooks/hooks.json: never loaded: plugin hooks are read only from hooks.json at the plugin root
  · .antigravity-plugin/plugin.json: no logo: the plugin shows a generic icon. Add "logo": "assets/logo.svg" (a .png, .svg, .jpg, .jpeg or .webp file inside the plugin)

  skills 36 · agents 11 · rules 0 · hooks 1 · mcpServers 0 · sidecars 0 · themes 0

✔ Validation passed with 1 warning
exit=0
```

```text
$ HOME="$tmp_h" agy plugin validate --strict "$tmp_p/cobot"
Validating cobot (/tmp/cobot-val.6GKRUK/cobot/.antigravity-plugin/plugin.json)

  ⚠ hooks/hooks.json: never loaded: plugin hooks are read only from hooks.json at the plugin root
  · .antigravity-plugin/plugin.json: no logo: the plugin shows a generic icon. Add "logo": "assets/logo.svg" (a .png, .svg, .jpg, .jpeg or .webp file inside the plugin)

  skills 36 · agents 11 · rules 0 · hooks 1 · mcpServers 0 · sidecars 0 · themes 0

Error: validation failed in strict mode: 1 warning
exit=1
```

---

## 7. What is now wrong in `docs/reference/antigravity-mechanics.md`

Ranked by severity:

1. **CRITICAL — Non-zero hook exit fails open since `1.5.25` (lines 69–71)**
   - *Replaces:* `"A hook that exits non-zero: on 1.5.3 the call ran (spike, live docs); on 1.5.9 a workspace hook printing deny and exiting 1 blocked the call with 'JSON hook … failed' (smoke h1). cobot's shim still prints a deny with exit 0 on every failure, which holds either way."`
   - *Evidence (`DOCUMENTED`, `[1.5.25]` + `hooks.md` lines 152–158, 476–482):* User and workspace `PreToolUse` hooks now **fail open** on non-zero exit, missing binary, timeout, invalid JSON, or unrecognized `decision`. `gate-agy.sh`'s exit-0 `{"decision": "deny"}` fallback is now mandatory for fail-closed gating, and `smoke-agy.sh` `h1` will observe fail-open rather than 1.5.9's fail-closed behavior.

2. **MAJOR — `PreToolUse` returning `{}` defaults to `"allow"` since `1.5.30` (lines 65–68)**
   - *Replaces:* `"On 1.5.20, returning {} without a \"decision\" key from a PreToolUse hook denies the call (tool call denied by pre-tool hook); a pass-through PreToolUse hook must print {\"decision\": \"allow\"} (probe-agy-grants.sh, 2026-11-30)."`
   - *Evidence (`DOCUMENTED`, `[1.5.30]` + `hooks.md` lines 221–224):* Fixed in `1.5.30`; `{}` without `decision` now defaults to `"allow"` for user/workspace hooks (organization-required hooks still fail closed).

3. **MAJOR — `PostToolUse` stdin (`result`, `rootConversationId`) and stdout (`overwriteResult`, `additional_context`) contradict lines 55–57 (lines 55–57)**
   - *Replaces:* `"PostToolUse receives toolCall, stepIdx, and error only (no tool output text) and returns {} — so builder report proof and Noticed: parking via cobot-memory noticed add remain orchestrator-driven under agy."`
   - *Evidence (`VERIFIED` on `1.6.1` in `/tmp/agy-161-probe.kRMpoA/q1.jsonl`, plus `DOCUMENTED` `[1.5.21]`, `[1.5.22]`):* `PostToolUse` now receives full tool output in `result` (e.g. `"Command exited with code 0.\n\nCommand output:\nprobe-q1\r\n"` for `run_command`, `"Created the following subagent:\n{ \"conversationId\": ... }"` for `invoke_subagent`) plus `rootConversationId`, and can return `overwriteResult` / `additional_context`. Furthermore, `PreToolUse` fires on the subagent's `send_message` handback with the builder's full report in `toolCall.args.Message`, so both subagent `conversationId` → `TypeName` mapping and automated builder report proof / `Noticed:` parking are now feasible under `agy`.

4. **MAJOR — `flash` tier resolution and Argon status (lines 26–39)**
   - *Replaces:* outdated tier/model notes assuming `flash` → 3.8 Flash and listing `gemini-4-argon-*` as a current tier peer without noting its omission from Antigravity's model guide.
   - *Evidence (`VERIFIED` on `1.6.1`):* `flash` now resolves to **`gemini-4-hydrogen-medium`** (`22317abd`), `flash_lite` to **`gemini-3.5-flash-lite`** (`644b8d2a`), `inherit` to **`gemini-4-neon-high`** (`bc5091ea`), and `pro` **still** resolves to `gemini-3.1-pro-preview` (`404 NOT_FOUND` on Vertex `locations/eu`, `c5f794b7`). `gemini-4-argon-*` is still listed by `agy models` with no `agy changelog` retirement entry, but `antigravity_guide/SKILL.md` (2026-12-17) omits Argon and `native_swarm/SKILL.md` defaults swarm workers to inheriting the session model.

5. **MODERATE — Common stdin omits `rootConversationId` and subagent correlation (lines 60–62)**
   - *Replaces:* `"Common stdin: conversationId ..., workspacePaths, transcriptPath, artifactDirectoryPath, modelName, lastUserInput, hookEventName, cwd (the agent's working directory, 1.5.4+); no agent identity (docs, live)."`
   - *Evidence (`VERIFIED` on `1.6.1`, `/tmp/agy-161-probe.kRMpoA/q1.jsonl`; `DOCUMENTED`, `[1.5.22]`):* `rootConversationId` is present on both `PreToolUse` and `PostToolUse` for main and subagent calls (`conversationId != rootConversationId` distinguishes subagents, and `PostToolUse` on `invoke_subagent` exposes `TypeName` + child `conversationId` before the child's first tool call).

6. **MODERATE — Subagents are now non-interactive by default (`1.6.0`) and `invoke_subagent` / `run_command` schemas changed (lines 96, 110–115)**
   - *Replaces:* listing `update_steps`/`ask_question` without noting subagent stripping, and listing `Subagents` array on `invoke_subagent` as universal.
   - *Evidence (`DOCUMENTED`, `[1.6.0]`; `VERIFIED` on `1.6.1`):* `[1.6.0]` strips interactive tools (`ask_question`, `update_steps`) from subagents and `run_workflow` workers by default. On `1.6.1` (`gemini-4-neon-high`), `invoke_subagent` exposes only flat fields (`TypeName`, `Role`, `Prompt`, `Model`, `Workspace`) and `run_command` exposes no `Cwd` field.

7. **MODERATE — `force_ask` prompt hardening & file-tool enforcement (lines 133–134, 155–180)**
   - *Replaces:* incomplete note on `force_ask` behavior in non-strict modes and prompt choices.
   - *Evidence (`DOCUMENTED`, `[1.5.23]`, `[1.5.24]`, `[1.5.27]`, `[1.5.28]`):* `force_ask` no longer offers session/global "Always Allow" choices (`1.5.23`/`1.5.28`), is now enforced on file reads/writes across `default`/`accept-edits`/`auto` (`1.5.24`), and applies to tools without static permission resources (`1.5.27`).

8. **MINOR — Stale header version/date, `edit_file` multi-edit, OAuth credential hard-block, `themes 0` in validate output (lines 1, 18–21, 99)**
   - *Replaces:* `# Antigravity CLI mechanics that shape cobot (verified 2026-11-30, agy 1.5.20)` and single-edit `edit_file` description.
   - *Evidence (`VERIFIED` / `DOCUMENTED`):* Current binary is `1.6.1` (`1.6.0` changelog), `plugins/cobot` is `0.6.0` (36 skills, 11 agents, `themes 0`), `edit_file` supports atomic multi-hunk `Edits` (`[1.5.22]`), and `[1.6.0]` unconditionally blocks agent file tools and sandboxes from Antigravity-managed OAuth/Remote Control credential files.

---

## Commands not run (and why)

1. **Direct workspace `.agents/hooks.json` write from inside this `agy` session**
   - *Why:* This session has `cobot`'s own `PreToolUse` gate active, which enforces `never Write(.agents/hooks.json)` (and blocks shell redirection/scripts that write files). Bypassing cobot's `never` rule is forbidden; the live hook probe was therefore run from the owner's terminal (`/tmp/agy-161-probe.kRMpoA`).
2. **Live Q5 (`{}`, `exit 1`, `timeout`) and `run_workflow` child stdin**
   - *Why:* In both `/tmp/agy-161-probe.ILOp1V` (`gemini-4-neon-high`) and `/tmp/agy-161-probe.kRMpoA` (`gemini-4-hydrogen-medium`), all three Q5 `-p` calls hit `--print-timeout 90s` (`DEADLINE_EXCEEDED`, `num_turns: 0`) under current Vertex `locations/eu` latency (Q1's child turn alone took 55.9 s); Q5 answers are therefore `DOCUMENTED` from `agy changelog` (`[1.5.25]`, `[1.5.30]`) and `hooks.md` rather than live-executed. `run_workflow` receives `force_ask` from cobot's gate, which print mode `-p` denies before the workflow body runs.
3. **Creating synthetic 200-line and 1,500-line files under `/tmp` via shell script**
   - *Why:* `python3 -c '...write_text...'` was denied by `cobot gate: a script that writes files: edit them with Edit or Write, not a script (cobot protocol)`. Substituted real repository Markdown files of matching sizes: `docs/architecture.md` (231 lines) and `CHANGELOG.md` (1,499 lines), which verified the exact 800-line / 46,080-byte `read_file` window directly.
