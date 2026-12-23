# ADR-0009 — Host-agnostic core, pure packaging, explicit Gemini tiers, and agy mode alignment

Status: accepted · Date: 2026-11-19 (amended 2026-11-28 for v0.4.0 & agy 1.5.19) · Amends: ADR-0007 ·
Relates to: ADR-0001 (one plugin), ADR-0003 (host boundary), ADR-0008 (session grants, Claude Code only)

## Context

Running `agy plugin validate --strict` and live `agy 1.5.11` probes against the single-tree layout
of ADR-0007 exposed four structural gaps:

1. Antigravity ingests files under `rules/` as always-on system-prompt rules, so placing
   `default.rules` in `rules/` leaked raw policy lines into every session context (`rules: 1`), and
   mixing `.claude-plugin/` + `claude-agents/` + `hooks/hooks.json` in one installed directory
   coupled both hosts.
2. Owner state defaulted unconditionally to `~/.claude/cobot*` even on Antigravity-only machines.
3. Antigravity agents inherited the caller's session model (`model: inherit`), instead of selecting
   an explicit Gemini tier matched to each agent's cognitive load with owner/project overrides.
4. Under Antigravity, the gate collapsed every prompt into `force_ask`, bypassing `agy`'s
   per-session *Always Allow* cache even on local repeatable dev steps (`git commit`, `uv add`,
   `make`, `uvx`) across `auto`, `accept-edits`, and `default` modes. Native `1.5.11` tools
   (`swarm`, `post_message`, `read_board`, `swarm_wait`, `list_resources`, `read_resource`) were
   also unclassified.

## Decision

1. **Canonical core + pure per-host build (Option C).** One source tree (`plugins/cobot/`) holds
   host-neutral `agent-defs/*.md`, shared `skills/`, and `policy/default.rules` (enforced by
   `check-plugin.py`, with `rules/*.rules` forbidden). `scripts/package-plugin.py` stages pure,
   warning-free `agy` (`install.sh --agy`, `cobot-agy.zip`) and `claude` (`cobot-claude.zip`)
   bundles stripping host-foreign files and randomizing the `agy` hook group name.
2. **Host-agnostic owner config.** `_cobot_common` resolves `COBOT_CONFIG_DIR` >
   `CLAUDE_CONFIG_DIR/cobot` > existing `~/.claude/cobot*` > `$XDG_CONFIG_HOME/cobot`
   (`~/.config/cobot`), with zero breaking change for existing Claude Code setups.
3. **Account-safe task-matched Gemini tiers + opt-in `pro` overrides.** Under `agy`, default
   `agents/*.md` tiers never force `pro` (which fails with `404 NOT_FOUND` on `gemini-3.1-pro-preview`
   when a Vertex region such as `eu` or user plan lacks access, and cannot be overridden by
   `invoke_subagent(Model="inherit")`): `inherit` (the user's active working model/plan) for
   `challenger`, `auditor`, `learner`, and the five language builders; `flash` for `consultant`
   (parallel domain checklists), `investigator` (read-only debug/reverse probes), and `builder`.
   Owners with Pro/Vertex access opt in to `pro` explicitly via overrides merged in order: trusted
   `.agent/models.json` < `~/.config/cobot/models.json` < `--models <file>` < `COBOT_AGENT_MODELS`
   (including global overrides and dynamic `invoke_subagent(Model="pro")`). `/swarm` roles map to
   Gemini 4 `Neon` (`*-builder` code), `Carbon` (`challenger`/`auditor` advisor), `Hydrogen`
   (`consultant`/`investigator`/`builder` medium), and `Argon` (`learner`). Under Antigravity only
   (via `cobot-session`'s `agy` brief and the short advisor mode in `challenger.md`), a proportional
   Advisor gate consults `challenger` (`inherit`/Carbon) before freezing medium/large plans, after
   hitting the exact same error twice, or before closing small+ work (never on tiny); Claude Code's
   `build` step 4 and `protocol.md` keep their pre-0009 wording.
4. **Mode-aware `ask` vs `force_ask`, `1.5.19` tools, and `v0.4.0` parity.** Under `agy`,
   `cobot-rules gate` emits `ask` (respecting *Always Allow* per session) only when every matching
   ask in a command is an opaque runner of the repository's own tasks (`make`, `gmake`, `just`,
   `task`, `npm|pnpm|yarn|bun run`, `mise run`, `cargo xtask`, `uv run`), and `force_ask` for
   `git commit|rebase|init` (subagents inherit agy's conversation cache), external-code runners
   (`npx`, `uvx`, `bunx`, `pnpm|yarn dlx`, `bun x`), package additions, `docker|podman run`, and
   all outward, destructive, prompt-only (`terraform apply/destroy`), credential, privilege, `swarm
   add/model`, and mixed calls. `cobot-rules grant` is denied under `agy` (ADR-0008).
   `update_steps` (`1.5.16+`) is allowed, and `~/.agents/skills/*` plus `~/.config/cobot/*` are
   sealed by `never` rules. `cobot-rules sync --runtime agy` renders
   `~/.gemini/antigravity-cli/settings.json` diff fragments (`command(...)`, `write_file(...)`,
   `mcp(srv/tool)`).

## Consequences

- `agy plugin validate --strict` passes with zero warnings on staged `agy` bundles (`rules: 0`).
- New Antigravity-only installations write `~/.config/cobot/*` while existing `~/.claude/cobot*`
  users keep working unchanged.
- `cobot-session` appends an Antigravity host adapter (`read_file`, unprefixed `/<skill>` and
  `TypeName`, `Workspace="share"`, `plan` mode respect, Gemini 4 model routing) and prints any
  active `models.json` / `COBOT_AGENT_MODELS` overrides in both runtimes.

## Amendment 2026-11-30 (review before the merge)

- **Overrides are install-time under Antigravity.** `install.sh --agy` writes the owner's
  `models.json` and `COBOT_AGENT_MODELS` into the agents; a per-call `Model` is not proven
  (`Model="inherit"` did not override `pro`), so no skill passes one, and the brief names an
  override the installed agents lack. Under Claude Code the agent files keep their model and the
  brief asks the lead to pass each override on the Agent call (requested, not enforced); a trusted
  `.agent/models.json` counts there only.
- **The owner folder is sealed where the environment places it.** The `never` rows on
  `~/.config/cobot` and `~/.config/cobot.rules` are twinned under `COBOT_CONFIG_DIR`, a moved
  `XDG_CONFIG_HOME` and `COBOT_RULES_OWNER`, and a full path on them in a command is refused. The
  folder above them is not guarded for their sake (`~/.config` is every tool's, as HOME is to
  `~/.claude`), the three variables are read with the gate's own value, and assigning
  `COBOT_CONFIG_DIR` or `COBOT_RULES_OWNER` in front of a command asks.
- **`cobot-agy.zip` is not the install route.** An archive cannot carry a per-install hook group
  name; it keeps `cobot`, and the session warns on such an install.
- **Agent texts keep `/cobot:<skill>`** on both hosts, as before: under Claude Code a bare
  `/spec` or `/security-sweep` is the owner's legacy command, and the agy section of the brief
  already says a skill is typed `/<name>` there.
- **Session-cacheable `ask` stays repository-local and excludes `git commit` (measured 2026-11-30
  on `agy 1.5.20`).** Live interactive testing in `default` mode showed *Always Allow* choice 2
  (`commands that start with '<prefix>'`) generalizes by prefix (`git commit --allow-empty -m a`
  auto-approved `-m b`), **is inherited by subagents** (a `self` subagent ran `git commit
  --allow-empty -m c` without prompting), and clears on a new session (choice 3 persists to
  `settings.json`). Because the cache key is wider than an exact command line and crosses into
  subagents, `AGY_DEV_OPAQUE_HEADS` and `AGY_DEV_OPAQUE_SUBCOMMANDS` keep only repository-local
  runners in `ask`; `git commit`, external-code runners (`npx`, `uvx`, `bunx`, `pnpm|yarn dlx`,
  `bun x`), package additions, and `docker|podman run` emit `force_ask`.
- **No rule's ask is session-cacheable, and no allow line is offered under `agy` (review,
  2026-11-30).** `git rebase*` and `git init*` left the class, and `AGY_SESSION_ASK_PATTERNS` with
  them: with a prefix key, `git rebase` remembered would cover `git rebase --exec 'git push
  --force'` (a plain force push is `deny`) and `git init` would cover `git init --template=…`; an
  owner or project `ask` on the same pattern was still answered `ask`. A runner's ask becomes
  `force_ask` when a variable set before it runs other code (`GIT_EDITOR=/tmp/e.sh make lint`,
  `PYTHONPATH=/tmp/x make lint`): that reason was hidden behind the runner's own ask. `gate_agy`
  no longer calls `with_offer`: agy's payload names no agent, so the offered
  `allow Bash(git commit*)` would have made a commit silent for every subagent, which is what
  `force_ask` on `git commit` is there to prevent.

## Amendment 2026-12-23 (agy 1.6.1, spec `agy-161-parity`)

- **`/swarm` names no model.** Point 3 mapped swarm roles to four Gemini 4 families. The
  catalogue moved within a month (Argon gone from the 1.6.1 guide, Helium announced beside
  Hydrogen), and no code read the table that held the IDs. The brief now says to leave `model`
  off on `swarm add`, so a worker inherits the session's model, and to take any other from
  `swarm(action="models")`, as agy's own swarm skill does. The tiers in `agents/*.md` are
  unchanged: `inherit` and `flash` follow the catalogue by themselves (decision 48).
- **The gate names a subagent itself.** The agent-scoped rows and the builder report check, Claude
  Code only until now, apply to an `invoke_subagent` child the gate could name from agy's
  `PostToolUse` payload; any other child keeps the plain rules. Unit-tested, not yet run live
  (decision 49).
