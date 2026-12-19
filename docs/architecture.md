# Architecture

For agents and architects. The README is for people; the full design and its reasons are in
[02-design.md](02-design.md), the decisions in [01-decisions.md](01-decisions.md) and
[adr/](adr/). This page is the map.

## Layers

| Layer | What | Where |
|---|---|---|
| Protocol | ≤ 3.4k-char orchestrator rules injected at session start | `plugins/cobot/protocol.md` |
| Gate | `PreToolUse` hook on Bash, Edit, Write, MultiEdit, NotebookEdit, WebFetch and MCP tools; three rule layers; never widens, but for a command a session grant covers under Claude Code (ADR-0008); an error while judging asks, a gate that cannot run or exits non-zero blocks (exit 2 in the shim) | `hooks/gate.sh` → `bin/cobot-rules`, `policy/default.rules` |
| Memory | `.agent/CONTEXT.md`, `JOURNAL.md`, `FINDINGS.md`, `noticed.md`, `specs/`, `knowledge/`, `debug/`, `reverse/`, `labs/`; trusted repositories only; foreign mode keeps memory outside the tree; the tree state (new, existing, inside another repository, not a repository) picks onboard's path; `cobot-memory init` writes the memory even when the config folder is read-only, then prints `trust not recorded:` with the command for the owner's terminal and exits 1 | `bin/cobot-memory` |
| Session brief | at most 10 000 characters: the protocol, rule counts, the memory brief (at most 6 000; when capped, Verified commands, Constraints and then Environment get room first, each only when it fits, and dropped sections are named; past three specs, their count and the three newest by `date:`), then the machine, knowledge and dependency lines | `hooks/session.sh` → `bin/cobot-session`, `bin/cobot-memory brief` |
| Learning | dated knowledge lines with a status and a source; staleness in the brief (versions 30 days, idiom 90); deltas applied by `cobot-memory learn`, promoted into this repository by `learn --promote`; a weekly refresh PR | `bin/_cobot_knowledge.py`, `claude-agents/learner.md`, `skills/learn`, `.github/workflows/knowledge-refresh.yml` |
| Currency | how far the lockfiles are behind and whether advisories exist, through the ecosystems' own tools, cached per repository; one line in the brief | `bin/cobot-deps` |
| Environment | the machine by presence (engines, runtime managers, isolation, container, OS and package manager, helpers), executing nothing: a hit on a PATH entry the repository controls is reported as not trusted and never run, a mise or asdf shim as a shim (not trusted in foreign mode); the owner's install route and declined helpers per host in `~/.config/cobot/machine.md` (or `~/.claude/cobot/machine.md`); one line in the brief; the `runs:` header (decision 29) | `bin/cobot-env`, `bin/_cobot_env.py`, `skills/onboard/references/workstation.md` |
| Report check | a builder report without a command and an exit code goes back once, then through marked `UNPROVEN:` (decision 32); an investigator's report is judged by its own probe check (a verdict with a command and an exit code, or `Checks: none` with `inconclusive` and `Needs:`) and parks nothing (decision 35): `PostToolUse` on Agent where the call waits for its result (the CLI), `PreToolUse` on `SubagentHandback` where it runs in the background (the desktop app); one state per session, so a report is judged once; every failure allows | `hooks/report.sh` → `bin/cobot-rules report` and `handback` |
| Session grants | one kind of write on one named project or context for a Claude Code session, main thread only (decision 34, ADR-0008): `cobot-rules grant` is a request the gate asks about, `PostToolUse` on Bash records it only after the owner approved that ask, the gate allows a covered command, `SessionEnd` removes the file; never under agy, never for Terraform | `hooks/grant.sh` → `bin/cobot-rules posttool`, `sessionend`, `grant`; `<config dir>/cobot/grants/` |
| Antigravity adapter | the same policy under agy (ADR-0007, ADR-0009): a root `hooks.json` sends every tool call to the gate, which translates agy's calls (including `swarm`, `update_steps`, and MCP resource tools) and answers `allow` (no opinion), `ask` (local repeatable dev), `force_ask` or `deny`, a deny on every failure; SessionStart prints the brief as one `injectSteps` system message with the agy host adapter and active model overrides; no report check hook (`PostToolUse` sees no tool output under agy); pure host bundles built by `scripts/package-plugin.py` | `hooks.json`, `hooks/gate-agy.sh`, `hooks/session-agy.sh` → `bin/cobot-rules gate --runtime agy`, `bin/cobot-session start --runtime agy`, `bin/_cobot_agy.py`, `scripts/package-plugin.py` |

## Roster

| Kind | Members | Where |
|---|---|---|
| Canonical agents | `challenger` (red team), `consultant` (read-only experts), `learner` (read-only research), `auditor` (read-only sweep unit), `investigator` (read-only debug/reverse probe, decision 35), `builder`, `rust-builder`, `go-builder`, `python-builder`, `typescript-builder`, `terraform-builder` | `plugins/cobot/agent-defs/`, rendered to both hosts by `scripts/sync-agents.py` |
| Claude agents | the same eleven rendered for Claude Code, listed by file in `.claude-plugin/plugin.json` | `plugins/cobot/claude-agents/` |
| Agy agents | the same eleven rendered for agy with account-safe tiers (`inherit` / `flash`; `pro` is opt-in, written at install from `models.json` or `COBOT_AGENT_MODELS`) (`consultant`, `learner`, `auditor`, `investigator` without a command tool) | `plugins/cobot/agents/`, `.antigravity-plugin/plugin.json` |
| Workflow skills | `/cobot:onboard`, `/cobot:spec`, `/cobot:build`, `/cobot:wrap`, `/cobot:debug`, `/cobot:reverse`, `/cobot:rules`, `/cobot:learn`, `/cobot:ship`, `/cobot:contribute`, `/cobot:security-sweep`; onboard, rules and security-sweep are typed by the owner (`disable-model-invocation`) | `plugins/cobot/skills/` |
| Consult router | `/cobot:consult [domain]` spawns one `consultant` per domain in one message (parallel); procedures for `gha`, `gitlab-ci`, `containers`, `gcp`, `kubernetes`, `service-mesh`, `ui`, `api`, `homeassistant` | `plugins/cobot/skills/consult/`, `domains/` |
| Knowledge skills (always listed: `paths:` does not gate plugin skills, so each description carries its triggers, ≤ 350 chars) | `lang-rust`, `lang-go`, `lang-python`, `lang-typescript`, `lang-terraform`, `lang-shell`, `lang-fallback`, `fw-react`, `fw-next`, `fw-vue`, `expert-api`, `expert-gitea`, `expert-gha`, `expert-cicd`, `expert-gitlab-ci`, `expert-ui`, `expert-containers`, `expert-gcp`, `expert-kubernetes`, `expert-service-mesh`, `expert-homeassistant`, `expert-iot-protocols`, `expert-esphome`, `expert-reverse` | `plugins/cobot/skills/` |

Knowledge is a skill, isolation is an agent. Only the orchestrator writes memory, through
`cobot-memory`. Builders never commit (under Claude Code the gate refuses it by agent name). See
ADR-0001 to ADR-0003; experts as skill pairs in
ADR-0005 and ADR-0006.

## Flow

Intake names the size (tiny, small, medium, large) and the profile caps it. Tiny and small work
is done in the main thread with a focused check. Medium and large work goes through
`/cobot:spec` (≤ 4 clarify questions, challenger and consults in parallel), `/cobot:build` (one
builder per task, up to three worktree lanes, proof lines checked), then `/cobot:wrap` (full
checks, reviews, journal with a verified stamp). One spec is one branch and one pull request.
An unknown cause goes to `/cobot:debug` first: the lead frames and reproduces it, one read-only
investigator per hypothesis probes it (at most three rounds), and the remedy is printed with
its inverse. The lead runs it only when the owner's own message asked for a fix and the target
is not production, one approval per command, and reruns the reproduction (decision 41); a tiny
or small code fix continues on the build path in the same turn. The record lives in
`.agent/debug/`.
A study of a device the owner operates goes to `/cobot:reverse` (decision 38): inspect the
files, probe with read-only investigators and `expert-reverse`, run target code only in a named
sandbox, touch the device last with a declaration and a backup. Both paths grade their evidence
from `skills/debug/references/evidence.md`. The record lives in `.agent/reverse/`; captures and
backups stay outside the tree.

## Memory commands

The orchestrator calls these; they also work by hand from a checkout:

```bash
plugins/cobot/bin/cobot-memory check
```

```bash
plugins/cobot/bin/cobot-memory findings add "ci.yml" "checkout is on a floating tag"
```

```bash
plugins/cobot/bin/cobot-memory knowledge --stale
```

```bash
plugins/cobot/bin/cobot-memory debug list --open
```

```bash
plugins/cobot/bin/cobot-memory reverse check
```

```bash
plugins/cobot/bin/cobot-memory learn --promote --dry-run '{"topic": "go", "entries": []}'
```

```bash
plugins/cobot/bin/cobot-deps check --fresh
```

```bash
plugins/cobot/bin/cobot-env detect cargo uv
```

`cobot-usage [--since DATE] [--session PREFIX] [--json]` reads this repository's local Claude Code
transcripts (and its worktrees') and reports requests and tokens per session, model and agent
type plus Skill and Agent call counts, never message text. Claude Code's `/usage` shows the live
session; this is the history a routing decision needs (design §10).

## Security model

The gate is argv and pattern matching: it stops honest and careless attempts, not determined
obfuscation. Interpreters running code, task runners and remote execution are opaque and ask.
A runner asked only what it is or what it holds runs nothing and is silent: a sole `--version` or
`--help`, `just --list`, `task --list`, a bare `npm run`, a shell's `-n` over one file.
`mise` tasks, `make` targets (read from the Makefile), a shell's `-c` string and container or
sandbox entry wrappers (`distrobox enter`, `toolbox run`, `docker exec`, `nix develop -c`, …)
are looked through and the command behind them is judged.

That scope is frozen ([ADR-0010](adr/0010-gate-scope.md)). The gate guards against a command
written the way its tool's documentation writes it; a command composed to pass the gate, and
whatever a script or program does once it runs, belong to the host's sandbox and permission
mode. What is described below stays, and nothing new is modelled: a finding changes the gate
only when a plain form gets the wrong answer or reaches a `never` target, and a false ask counts
as much as a false silence.

A command substitution is judged by what it runs: a quote-aware scanner (`bin/_cobot_shell.py`)
gives each `$(…)`, backtick and process substitution body to the same rules, and the
substitution itself asks only where its text could decide which program runs or make a `never`
or `ask` row match; anything outside the scanner's model asks. A substitution that is a whole
argument is not resolved for the protected-file check, and a variable's value reaching
arithmetic is not followed (`read x < f; echo $((x))`).

A shell variable is a hole too (spec gate-f55). The gate reads each one by how the whole command
gives it its value:

- **Put in.** One plain literal assignment at the top of the list, before its use, is put in,
  split and globbed as bash does; so is a `for` or `select` list.
- **Full hole.** A value the command computes, a second assignment, one inside a compound
  command, `${!…}`, a subscript, `$_`, a positional after `set`, and every variable of a runner
  body: never spared, and a path word.
- **Spared.** An inherited name or run-time data (`read`, `mapfile`) is spared as a whole word,
  like `$(…)`. Glued to path text it is a hole. The whole-word form is an accepted residual (F-59).

`HOME` and `PWD` stay the gate's own values; an assignment in the command adds a reading. What
makes sparing inherited names sound: the files Claude Code sources into later Bash calls
(`~/.claude/shell-snapshots/*`, `~/.claude/session-env/*`) are sealed, the shell start files ask,
and setting `BASH_ENV`, `ZDOTDIR`, `HOME`, `PS4` and their kin asks. The soundness target, in the
scanner's module: a hole in the command's words (a substitution, a glob, a `${…}` with an
operator word) is never silent where some text in its place, for a glob some set of file names,
would change which program runs or make a rule match the form that names what runs.

Home Assistant's secrets are judged in code, not by rows (decision 36): a reader row such as
`cat *secrets.yaml*` would be viable for every globbed or substituted read. `bin/_cobot_secrets.py`
refuses a read-only agent's command that would print `secrets.yaml` or a `.storage/` file: named,
through a redirect, by a recursive `grep`, any `rg`, a `semgrep` scan or a verbose unredacted
`gitleaks` over a tree that holds one (the tree is walked, at most 20 000 entries), by a history
printer in a repository whose history or index tracks one with no pathspec excluding it, or as a
`curl` `file:` URL. `hass_verdict` in `cobot-rules` refuses any setting of the token variables,
refuses their expansion for read-only agents and asks on it in the main thread, and asks on
`HASS_SERVER` set and on `-s` or `-x` in a short cluster.

For the read-only agents, a segment that could write a file or run a program never matches
their read list (the scanner's `Scan.writes` holds the targets a redirection writes), and a read
whose program the repository's files choose counts only in a repository trusted by identity
whose deciding files match origin's default branch. Every git call cobot makes turns
`core.fsmonitor` off.

The scanner also records each pipeline stage and the stage every redirection, here-document and
here-string belongs to. From that, text written into a file through the shell is refused, and a
write it cannot trace for certain asks (spec gate-f36-f40-f44, story 6). Some commands are
judged on a canonical form rather than as written: `git config` (scope, read or write, keys that
run code), credential printers, and gcloud without its release track. The claims are bounded to
the forms named in configuration.md.

Each rule, with the asks it costs and what it does not cover, has one home in
[configuration.md](configuration.md): [Rules](configuration.md#rules) for protected paths,
braces, globs, `${…}`, `$"…"` and options before the verb;
[What the read lists never cover](configuration.md#what-the-read-lists-never-cover) and
[Repository configuration and trust](configuration.md#repository-configuration-and-trust) for
the agents' read lists. The specs behind them: `.agent/specs/gate-expansion.md`,
`gate-findings.md`, `gate-repo-config.md` and `gate-residuals.md`.

MCP tools are judged by name: a read (`list`, `get`, `describe`, `search`, `read` first, and no
write word joined to it as in `get_or_create`) and the desktop app's own UI tools are silent;
every other MCP tool asks, a browser server's clicks and navigation included, since it acts with
the owner's sign-ins. An owner or project `ask` outranks a read; `never` outranks everything.
On Google Cloud servers registered as `gcp-*`, default `never` rules refuse the write tools by
verb, since a personal project cannot hold the IAM deny policy that would refuse them. The Cloud
CLI server's `run_gcloud_command` and `run_bq_command` are refused under any server name. MCP
calls never consult the grant store, so a session grant covers Bash only. Registering a server
asks (`claude mcp add|remove`, `--mcp-config`, `--settings`, an edit of `~/.claude.json` or
`.mcp.json`, or a shell word naming one: an `ask` file row protects a literal word the way a
`never` row does, while a glob that only could name it stays silent):
whether a repository uses Google's servers at all is its `gcp-mcp:` line, asked once in the main
thread (decision 37).

Hooks run as the user. An untrusted repository's `.agent/` is never injected into the session;
that protection is advisory for the model's own reads.

Under agy the project layer comes from every `workspacePaths` entry, never from the model's
`Cwd`; every word is also read as a path in the `Cwd` and in each folder a `cd` reaches, and a
command whose `Cwd` is inside a protected folder asks, naming it, and a write through a
symlinked customization root is judged by the root's name. agy 1.5.3 ran the call when a hook
failed and 1.5.9 stops at one, so the shim does not rely on its exit code: its last word is
always a decision line. Its settings, config, grants and every customization root's hook and
plugin files are `never` rows in the default layer, for both runtimes: a hook written there
would run outside the gate.

### What Claude Code's modes add or take away

Two sources. The owner ran `scripts/spikes/probe-claude-modes.sh` on Claude Code 2.1.326 and
again on 2.1.352, with the same result (2026-12-19, headless, a throwaway hook in place of
cobot's gate): in `default`, `acceptEdits`,
`auto` and `dontAsk`, the call the hook asked about and the call it denied never ran, while the
call it said nothing about ran in `auto` and `acceptEdits`. So no mode answers a hook's `ask`
itself. The rest is from Claude Code's documentation, read the same day (it describes up to
2.1.345): what a prompt looks like in an interactive session, subagents, cloud and mods.

| Where the session runs | The gate's `ask` | The gate's `never` | Source |
|---|---|---|---|
| default (Manual) | prompts you; refused under `-p` | refused | probe; hooks: PreToolUse decision control |
| `acceptEdits` | prompts you; refused under `-p`, where a plain `touch` ran | refused | probe |
| plan | prompts you, by the same rule: the pages state nothing of their own for plan | refused | hooks |
| auto mode (the classifier) | prompts you: "auto mode still shows you those prompts"; refused under `-p`, where the classifier let a plain `touch` run | refused; the classifier runs after | probe; permission-modes, auto-mode-config |
| `dontAsk` | refused: it "auto-denies every tool call that would otherwise prompt you" | refused | probe; permission-modes |
| a subagent | as in its session: plugin hooks "also run inside subagents" | refused | hooks |
| a cloud session, a Projects cloud thread | **no gate**: a plugin installed on your computer is not there | **no gate** | plugins/install, claude-projects |
| any mode, with a mod that answers `tool.check` | the mod can answer for you | the mod can approve the call | permissions: precedence among rules, hooks, and mods |

Three limits follow, none of them the gate's to close (ADR-0010 point 1):

- **A mod outranks the gate on a personal setup.** Without managed settings, a
  `managed-mcp.json` or a Team or Enterprise login, "the mod can approve a call that a
  `PreToolUse` hook blocked" and skip its prompt. With one of those, a blocked call stays
  blocked. Install a mod that approves tool calls only if you would let it overrule cobot.
- **Cloud work runs without cobot** unless you add the plugin to your claude.ai account. The
  gate asks before `claude --cloud`; a thread a Projects session starts never passes the gate.
  What holds there is the repository's CI and branch protection.
- **The gate reads the command, not what the command does.** Claude Code's sandbox covers that
  half: `sandbox.enabled`, and `sandbox.credentials.envVars` with `{"name": "HASS_TOKEN",
  "mode": "deny"}` removes a token from every sandboxed command, whatever its spelling. Hooks,
  the gate included, run outside the sandbox. The sandbox "isn't a security boundary" either.
