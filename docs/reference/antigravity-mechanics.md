# Antigravity CLI mechanics that shape cobot (verified 2026-12-21, agy 1.6.1)

What cobot relies on under the Antigravity CLI (`agy`), each with its source. Re-read when agy's
version moves; the design input (`docs/design-inputs/antigravity-0.3.0.md`) keeps the 1.5.3
facts and the owner's session report, and `docs/design-inputs/antigravity-1.6.1.md` the report
of 2026-12-21 (one run per fact, in an Antigravity session). Sources:
- **docs**: the built-in docs under `~/.gemini/antigravity-cli/builtin/skills/` (`hooks.md`,
  `run-workflow/SKILL.md`);
- **live**: antigravity.google/docs/hooks and /permissions;
- **changelog**: `agy changelog`;
- **probe**: `agy plugin validate` on a copy, with a throwaway HOME.

Facts still to prove live are marked *smoke*: `scripts/spikes/smoke-agy.sh` fills
`docs/harnesses.md`.

## Plugin layout

- Manifest: `.antigravity-plugin/plugin.json` wins over `plugin.json` and `.claude-plugin/`
  (probe). cobot keeps both canonical manifests equal (`check-plugin`, `release.yml`) and stages
  pure host bundles with `scripts/package-plugin.py` (`--host agy|claude`) so each install holds
  only its host's manifest, agents, and hook file (`agy plugin validate --strict` exits 0 with
  0 warnings).
- Rules: any file under `rules/` is ingested into the session prompt (`agy plugin list --json`
  reports `rules: N`), so gate policy files must not live under `rules/` (cobot uses
  `policy/default.rules`). Directory-based workspace rules load `AGENTS.md` and `GEMINI.md` only
  (never `ANTIGRAVITY.md`; docs `rules.md`).
- Agents: `agents/<n>.md` (synced from `agent-defs/<n>.md`); `tools` must be a YAML list (a string
  skips the agent); `model` is strictly the tier enum `inherit`, `flash_lite`, `flash` or `pro`
  (probe 1.5.14 & 1.6.1: concrete IDs such as `gemini-4-neon-high` fail `Invalid model tier` and
  skip the agent); `effort` / `thinking_level` are unsupported in `agents/*.md` (`--effort` is a
  CLI session flag only; `invoke_subagent` and `run_workflow` `agent()` have no effort parameter);
  an unknown tool name passes validate silently (probe). On `1.6.1` (live, Vertex `locations/eu`),
  `flash` resolves to `gemini-4-hydrogen-medium`, `flash_lite` to `gemini-3.5-flash-lite`,
  `inherit` to the active session model, and `pro` still resolves to `gemini-3.1-pro-preview`
  returning `404 NOT_FOUND` even when `invoke_subagent(Model="inherit")` was passed; cobot
  therefore defaults heavy agents to `inherit` and light agents to `flash`, leaving `pro` strictly
  opt-in via `models.json` / `COBOT_AGENT_MODELS`. Also `mainAgent`, `commandExecutionPolicy`
  (`off`, `auto`, `eager`, `sandbox`). `agy models` (1.6.1) lists Gemini 4 `Neon`, `Carbon`,
  `Hydrogen`, `Argon`, `3.6/3.7/3.8 Flash`, `3.1 Pro`, and `Orchestrator` (though `antigravity_guide`
  omits Argon and `native_swarm` defaults `/swarm` workers to inheriting the session model).
  The catalogue moves between releases (Helium is documented at antigravity.google beside
  Hydrogen, and not offered on Vertex `locations/eu`), so cobot names no concrete ID and no
  family: the brief says to leave `model` off on `swarm add` and to take any other from
  `swarm(action="models")` (decision 48).
- Skills: the Claude Code format; Claude-only keys pass; each skill is also a `/name` command;
  a body over 24 000 bytes is a problem (probe; EGM). Skill text is not expanded:
  `${CLAUDE_PLUGIN_ROOT}` stays literal.
- Hooks: a root `hooks.json`, named groups (`{"cobot": {...}}`); `hooks/hooks.json` is "never
  loaded" (the one validate warning cobot accepts). Hooks run in the folder holding
  `hooks.json`, through `sh -c`, with `PLUGIN_ROOT` and `PLUGIN_DATA` in the environment, not
  substituted into `command` (docs). Default timeout 30 s.
- Discovery: `.agents/`, `.agent/` (legacy, one level deep), `_agents`, `_agent` are
  customization roots: hooks, plugins and skills found there load (docs; spec pass 3). Since
  `1.5.16`, user-global skills in `~/.agents/skills` also load automatically (`~/.gemini` wins on
  collision; changelog), so cobot seals `~/.agents/skills/*` with `never` rules.

## Hooks

- Events: `SessionStart`, `PreToolUse`, `PostToolUse`, `PreInvocation`, `PostInvocation`,
  `Stop`; no `SubagentStop`, no `SubagentHandback` (docs). Since `1.5.21`/`1.5.22` (verified
  `1.6.1`), `PostToolUse` receives `result` (full tool output, including `invoke_subagent`'s child
  `conversationId` ~56 s before the child's first tool call) and `rootConversationId`, and can
  return `overwriteResult` / `additional_context`. `PreToolUse` also fires on a subagent's
  `send_message` handback with `toolCall.args.Message` and supports `overwrite`.
  `PreToolUse` and `PostToolUse` are grouped with a `matcher` regex; the others are flat lists
  of handlers, their matcher ignored (docs).
- Common stdin: `conversationId`, `rootConversationId` (since `1.5.22`, verified `1.6.1` on both
  `PreToolUse` and `PostToolUse`; `conversationId == rootConversationId` for the main thread,
  `!=` for subagents), `workspacePaths`, `transcriptPath`, `artifactDirectoryPath`, `modelName`,
  `lastUserInput`, `hookEventName`, `cwd` (1.5.4+); no agent name on any event.
- cobot's own answer to that (spec `agy-161-parity`): its `PostToolUse` hook on
  `invoke_subagent` writes `child conversationId -> {type, parent}` to
  `$XDG_DATA_HOME/cobot/agy-agents/<root>.json`, and the gate reads it to apply the
  agent-scoped rows to that child and to check a builder's `send_message` report. The first
  mapping of a child wins, a `TypeName` that is not a plain name is not stored, and only cobot's
  eleven agent names take the `cobot:` prefix the rows are written for. A map is pruned a week
  after its root last started a child, so a conversation resumed later has unnamed children. One
  name is weaker mapped than unmapped: an `investigator` is silent on its own inspect reads
  (`tshark -r`, `binwalk`), and cobot's agy investigator has no command tool. A child the
  map lacks is judged by the plain rules, as every child was before: `self`, a `run_workflow`
  worker, the `Subagents` array form (no top-level `TypeName`; agy 1.6.1 offered the flat form
  only), or a child whose entry was removed, since the folder holds session state and is not
  sealed. *smoke* `i1` and `i2`: unit-tested, not yet run live. A `PostToolUse` hook has been
  seen firing from a workspace `hooks.json` only, never yet from an installed plugin's, and what
  a non-interactive child does after its first report is refused (send it again, or stop) is
  not known.
- `PreToolUse` stdin adds `toolCall {id, name, args}`; the answer is `decision`: `allow` defers
  to the next hook or the default policy, `auto_approve` widens, `ask` respects a cached grant,
  `force_ask` does not (and since `1.5.23`/`1.5.28` no longer offers "Always Allow", applies to
  file tools `1.5.24`, and tools without static resources `1.5.27`), `deny` blocks (live; docs).
  Since `1.5.30`, `{}` without `decision` defaults to `"allow"` for user/workspace hooks (the
  `1.5.20` deny behavior was a bug; organization-required hooks still fail closed).
- A hook that exits non-zero, times out, or prints invalid JSON: since `1.5.25` (changelog &
  `hooks.md`), user and workspace `PreToolUse` hooks **fail open**; safety gates must exit `0`
  with `{"decision": "deny"}` (cobot's `gate-agy.sh` already does this). On 1.5.3 a failing
  hook let the call run; 1.5.9 to 1.5.24 blocked it (smoke `h1`). Two cases the shim cannot
  answer therefore let the call run again: a hook that never starts (no `sh`, the file gone),
  and a shim slower than the 10 s in `hooks.json` (its own deadline for the gate is 8 s).
- Older versions honour fewer hook decisions (changelog; F-87). Before 1.5.24 the non-strict
  modes (`default`, `accept-edits`, `auto`) bypassed a `force_ask` hook on file reads and
  writes. Before 1.5.27 a hook's `ask`, `force_ask`, `deny_unless_prior_grant` or `deny` on a
  tool "without static permission resources" was silently allowed; the changelog does not say
  which tools. cobot's live runs on 1.5.9 to 1.5.22 saw the gate's answer hold on
  `run_command`, `invoke_subagent` and `run_workflow`, and on no file tool
  (`docs/harnesses.md`).
- Hook groups from every source merge by **name**: a workspace `.agents/hooks.json` group named
  like the plugin's with `"enabled": false` switches the plugin's group off (smoke `h2`).
  Workspace hooks ran before the plugin's (`h1`). cobot's answer: `install.sh --agy` names the
  group `cobot-<random>` per install, and the brief warns on workspace hooks and plugins.
  A workspace hook's `auto_approve` did not override cobot's `deny` (smoke `h3`) nor cobot's
  `force_ask` (`probe-agy-grants.sh` on 1.5.20, 2026-11-30: control `b0` proved workspace
  `auto_approve` executed `echo probe-b0` in print mode with no `--settings` allow, and `b1`
  denied `git push origin main` via `denied_actions` with remote unchanged); the order in which
  agy runs workspace and plugin hooks varied between runs (`h1`).
- `PostToolUse` fires for workspace hooks on executed tool calls (11 stdin keys confirmed on 1.5.19
  & 1.5.20: `artifactDirectoryPath`, `conversationId`, `cwd`, `error`, `hookEventName`,
  `lastUserInput`, `modelName`, `stepIdx`, `toolCall`, `transcriptPath`, `workspacePaths`; 1.5.22
  adds `result` and `rootConversationId`, `probe-agy-grants.sh` 2026-12-02). On
  1.5.20 (`probe-agy-grants.sh`, 2026-11-30), it fired after exit 0 (`a1` `echo probe-success`,
  `b0` `echo probe-b0`, `c1-default` `echo probe-child-default`) and after exit 1 (`a2`
  `ls /nonexistent-probe-path`, with `"error": ""` and no exit code), whereas calls held by
  cobot's `force_ask` and denied by print mode (`a3`, `b1`, `c2-default`) produced no
  `PostToolUse` entry. Nor did a call the owner rejected at the interactive prompt (`a4`, 1.5.22,
  2026-12-02: `git commit --allow-empty -m probe-a4`, `PreToolUse` logged, no commit made).
- `run_command` gives the command a terminal on stdin, stdout and stderr, in print mode too
  (*live*, agy 1.5.22, 2026-12-02: `test -t 0`, `-t 1` and `-t 2` all true), with `TERM=dumb`,
  `PAGER=cat` and `GIT_PAGER=cat` set by agy. A pager the command itself names would run there
  (F-71).
- `PreToolUse` `force_ask` beat `--settings` `permissions.allow` (`command(git push origin main)`)
  both in the main thread (`a3`, 1.5.20) and inside a running `builder` subagent (`c2-default`,
  1.5.20, 2026-11-30): `PreToolUse` logged the child's own `conversationId` for `run_command`
  `git push origin main`, `PostToolUse` did not fire, print mode reported `denied_actions`, and
  the remote remained unchanged. `--mode auto` fell back to `default` as unavailable on the tested
  account.
- Print mode (`agy -p`) denies an ask it cannot prompt for ("headless mode cannot prompt"), so
  a `force_ask` is a deny there (smoke `w1`, `b1`).
- `run_command` saw the checkout's `.git` read-only (a `git push` could not update its
  remote-tracking ref) (smoke `h2`).
- `SessionStart` answers `{"injectSteps": [{"systemMessage": {"systemMessage": "…"}}]}`; no size
  limit is documented (docs, live). A user-message step would read as the owner's own words.
- `PreToolUse` and `PostToolUse` fire for an `invoke_subagent` child's calls with the child's own
  `conversationId` (smoke `g2` on 1.5.9; `probe-agy-grants.sh` `c1-default` and `c2-default` on
  1.5.20, 2026-11-30). *smoke*: inside `run_workflow` (`call_tool` runs pre-tool hooks and an
  unapproved ask is denied: docs); not reached in print mode, which denies the asked `run_workflow`
  itself.

## Tools

- Commands: `run_command` (`CommandLine`, an optional `Cwd` on some models), `manage_task`
  (`list`, `status`, `kill`, `send_input` with `Input`) (live; report).
- Files, two families by model: `view_file` (`AbsolutePath`), `write_to_file`,
  `replace_file_content`, `multi_replace_file_content` (`TargetFile`); `read_file` (800-line /
  46,080-byte default read window), `write_file`, `edit_file` (`Path`, supports atomic multi-hunk
  `Edits` since `1.5.22`) (live; report; validate's matcher hints name both).
  **Subagent alias conflict (probe 1.5.19):** declaring both families in an `agents/*.md` `tools:`
  list passes `agy plugin validate --strict` silently but crashes subagent executor startup
  (`tool name conflict: multiple tools resolved with name "read_file"`). cobot's `agents/*.md`
  therefore emits only canonical `read_file` / `edit_file` / `write_file` (enforced by
  `check-plugin.py`), while the gate still recognizes both families. Confirmed fixed on 1.5.20 & 1.6.1.
- Reads: `list_dir`, `find_by_name`, `grep_search` (left the default baseline in 1.5.9,
  available when listed: changelog), `read_url_content`, `search_web`, `view_code_item`.
- Orchestration: `invoke_subagent` (`Workspace` = `inherit`, `branch` or `share`; flat fields on
  `1.6.1` `gemini-4-neon-high`), `manage_subagents`, `define_subagent`, `run_workflow` (`Script` or
  `ScriptPath`, Python; 1.5.9+), `schedule` (`TimerCondition` runs a command), `swarm` (`status`,
  `models`, `add`, `model`, `kill`, `title`), `post_message`, `read_board`, `swarm_wait`,
  `update_steps` (`1.5.16+` live checklist; stripped from subagents by default since `1.6.0`),
  `ask_question` (also stripped from subagents since `1.6.0`), `send_message`, `list_permissions`,
  `ask_permission`, `finish`, `skill_search` (live 1.5.19–1.6.1; docs; changelog).
- Credential security (`1.6.0`, changelog): agent file tools and sandboxes are unconditionally
  blocked from Antigravity-managed OAuth and Remote Control credential files.
- MCP: lazy `call_mcp_tool` (`ServerName`, `ToolName`, `Arguments`), resource tools
  `list_resources` / `read_resource` (`ServerName`), or eager `mcp_<server>_<tool>`; a plugin's
  servers are named `<plugin>_<server>` (changelog 1.2.2; observed live on `dak_bigquery`).
  Configuration: `~/.gemini/config/mcp_config.json` and each installed plugin's
  `~/.gemini/config/plugins/<p>/mcp_config.json` or `mcp.json`.
- The cobot tables: `plugins/cobot/bin/_cobot_agy.py`.

## Install and settings

- `agy plugin install <folder>` copies into `~/.gemini/config/plugins/<name>/`, replaces an
  installed copy in place and restores it on failure (changelog 1.4.8, 1.5.6); `agy plugins`
  is an alias of `agy plugin`; `link <mp> <target>` links a marketplace (`agy plugin --help`).
- Settings: `~/.gemini/antigravity-cli/settings.json` `permissions.{allow,ask,deny}` with
  `command(prefix)`, `command(regex:…)`, `write_file(path)`, `mcp(srv/tool)`; deny > ask > allow
  (live docs). `command(prefix)` matches on word boundaries (`command(ls /nonexistent-probe-path)`
  matched on 1.5.20, while `command(echo probe-)` did not match `echo probe-success`). cobot writes
  none of it (`cobot-rules sync --runtime agy` renders a diff only).
- Execution modes: `auto`, `accept-edits`, `plan`, and `default` respect `PreToolUse` `deny`,
  `force_ask` (prompts every call), and `ask` (honors session *Always Allow* cache).
- **Session *Always Allow* cache (measured live 2026-11-30, agy 1.5.20, interactive `default` mode,
  cobot installed in a throwaway git repo):**
  - *Prompt choices:* on an `ask` verdict, `agy` offers choice 2 (`Yes, and always allow in this
    conversation for commands that start with '<prefix>'`) and choice 3 (`Yes, and always allow for
    commands that start with '<prefix>' (Persist to settings.json)`).
  - *Generalization (prefix, not exact command):* approving `git commit --allow-empty -m a` with
    choice 2 let `git commit --allow-empty -m b` run without prompting. For `uvx ruff --version`,
    `make -n`, `docker run --rm alpine true`, and `docker run --rm busybox true`, `agy` proposed
    `commands that start with '<full command>'`, so `npx --yes cowsay b`, `npx --yes figlet x`,
    `uvx ruff --version`, `make -n`, and `docker run --rm busybox true` re-prompted. Because every
    cached rule is still a prefix (`start with`), generalizes `binary subcommand` on commands such
    as `git commit`, and exposes choice 3 (`Persist to settings.json`), cobot keeps `ask` only for
    repository-local runners (`make`, `gmake`, `just`, `task`, `npm|pnpm|yarn|bun run`, `mise run`,
    `cargo xtask`, `uv run`), moving `git rebase|init`, external-code runners (`npx`, `uvx`,
    `bunx`, `pnpm|yarn dlx`, `bun x`), package additions, and `docker|podman run` to `force_ask`.
    The prefix `agy` would pick for `git rebase` was not measured.
  - *Subagent inheritance:* after choice 2 on `git commit --allow-empty -m a` in the main thread,
    a `self` subagent running `git commit --allow-empty -m c` in the same session ran **without
    prompting** (subagents inherit the conversation's *Always Allow* cache). `git commit*`
    therefore also moves to `force_ask`, since builders never commit and `force_ask` is the only
    enforced barrier under `agy`.
  - *Session scope and storage:* opening a new `agy` session in the same directory re-prompted on
    both `git commit --allow-empty -m d` and `npx --yes cowsay a` after choice 2; choice 3 writes
    to `~/.gemini/antigravity-cli/settings.json`, while choice 2 stays in memory (`find ~/.gemini
    -newer` showed only regular session/conversation artifacts: `conversations/<uuid>.db`,
    `annotations/<uuid>.pbtxt`, `history.jsonl`, `cli.log`, and `settings.json` mtime).
- Terminal sandbox (`1.5.10+`, changelog): sandboxed commands are blocked from reading `~/.config`
  (`$XDG_CONFIG_HOME`) and `~/.git-credentials` by default. cobot's hooks run as host processes
  outside the sandbox and keep reading `~/.config/cobot/` normally.
- Command sidecars and access grants live under `~/.gemini/jetski/` (report; spec pass 3).
