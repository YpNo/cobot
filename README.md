<p align="center">
  <img src="docs/assets/banner.jpg" alt="cobot — a governed co-pilot for AI coding agents" width="100%">
</p>

<p align="center">
  <a href="https://github.com/YpNo/cobot/actions/workflows/ci.yml"><img src="https://github.com/YpNo/cobot/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI"></a>
  <a href="https://github.com/YpNo/cobot/releases"><img src="https://img.shields.io/github/v/release/YpNo/cobot?sort=semver" alt="Release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License: MIT"></a>
  <a href="https://code.claude.com/docs/en/plugins"><img src="https://img.shields.io/badge/Claude%20Code-%E2%89%A5%202.1.285-d97757" alt="Claude Code 2.1.285 or newer"></a>
  <a href="docs/harnesses.md"><img src="https://img.shields.io/badge/Antigravity%20CLI-%E2%89%A5%201.5.11-4285f4" alt="Antigravity CLI 1.5.11 or newer"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/python-3.12%2B-3776ab" alt="Python 3.12 or newer"></a>
  <a href=".github/workflows/ci.yml"><img src="https://img.shields.io/badge/coverage%20gate-85%25-brightgreen" alt="Coverage gate 85 %"></a>
</p>

**cobot turns your AI coding agent into a careful teammate: it plans before it builds, proves
what it did, remembers each repository, and asks before anything leaves your machine.**

## Overview

You keep working the way you do: ask for a change, review it, merge it. cobot adds what a
careful colleague would bring:

- **A plan before code.** Bigger changes start with a short spec that a fresh, independent
  reviewer attacks before anything is built. Small changes skip the ceremony.
- **Work with proof.** Rust, Go, Python, TypeScript (with React, Next.js and Vue), shell and
  Terraform work goes to builders that report the commands they ran with their exit codes; a
  report without proof goes back.
- **A diagnosis before a fix.** When the cause is unknown (a pod that crashes, a red CI run, a
  regression), `/cobot:debug` frames it, sends read-only investigators after each hypothesis
  with the right expert, and prints the remedy with its inverse. When you asked for a fix and
  the target is not production, it then runs the remedy, one approval per command, and checks
  that the symptom is gone. On production it only prints.
- **Reverse engineering of your own devices.** `/cobot:reverse` studies a firmware image, a
  binary or a recording for interoperability: files first, target code only in a sandbox you
  name, your device last, with a declaration and a backup before every write. Captures and
  backups stay outside the repository, and nothing irreversible runs from a session.
- **Memory per repository.** Context, verified commands, a journal and open findings live in
  `.agent/`, committed with your code (kept outside the tree in a repository you don't own), so
  each session starts where the last one stopped.
- **A rules gate.** Every shell command, file edit and MCP call passes `never`, `ask` and
  `allow` rules: force pushes, publishing and forge deletions never run on their own, and each
  `terraform apply` asks you. Account and settings changes ask, credential printers ask or are
  refused, state surgery is refused, and files are written with the host's edit tools, whose diff you see, not
  through the shell. For a lab, you can grant the main thread one kind of write (gcloud,
  kubectl, helm) on one project or context for the session.
- **Experts on call.** GitHub Actions, GitLab CI, Gitea, CI/CD, containers, Google Cloud,
  Kubernetes, service mesh, UI, API, Home Assistant, home automation radio networks (Zigbee,
  Z-Wave, Matter, Thread), ESPHome devices and reverse-engineering experts; the audits read your files and change nothing.

cobot is a plugin. It runs inside one of two supported hosts, from the same checkout:

| Host | Version | You type a command as | Status |
|---|---|---|---|
| Claude Code | 2.1.285 or newer | `/cobot:onboard` | reference host |
| Antigravity CLI (`agy`) | 1.5.11 or newer | `/onboard` | pure staged bundle, mode-aware gate, explicit Gemini tiers; [gaps](#differences-under-antigravity) named |

What was run on which version is recorded in [docs/harnesses.md](docs/harnesses.md).

## Architecture

```mermaid
flowchart LR
    you([You]) --> lead[Your agent with cobot]
    lead -->|bigger work| spec[Spec + challenge]
    spec --> build[Builders with proof]
    lead -->|audits| experts[Read-only experts]
    lead -->|unknown cause| debug[Read-only investigators]
    lead -->|your device| reverse[Inspect, sandbox, device last]
    gate{{Rules gate}} -.-> lead
    memory[(.agent memory)] -.-> lead
```

- **The session brief.** When a session starts, cobot hands the agent its working rules, the
  repository's memory (only if you trust the repository), and one line each on stale knowledge,
  outdated dependencies and the machine.
- **The gate.** A hook judges every tool call before it runs, from three rule layers: cobot's
  defaults, yours, and the repository's (which can only tighten).
- **Skills and agents.** Workflow skills (onboard, spec, build, wrap, ship, …), knowledge skills
  per language and domain, and eleven canonical agents defined in `plugins/cobot/agent-defs/` and
  rendered per host (`claude-agents/` and `agents/` via `scripts/sync-agents.py`): a challenger,
  a read-only consultant, learner, security auditor and debug investigator, and six builders.
- **The tools behind them.** `cobot-memory`, `cobot-rules` (reading `policy/default.rules`),
  `cobot-env`, `cobot-deps`, `cobot-session` and `cobot-usage` in `plugins/cobot/bin/`: Python
  standard library only, tested, called by the hooks and skills. `scripts/package-plugin.py`
  stages pure host-specific bundles (`install.sh --agy` and the release archives
  `cobot-claude.zip` / `cobot-agy.zip`) from this single canonical tree.

Small requests are done directly. Bigger ones go spec → build → wrap, one pull request each.

Read further:

| To learn | Read |
|---|---|
| the layers, roster, flow and security model | [docs/architecture.md](docs/architecture.md) |
| install options, rule syntax, files, environment, MCP servers | [docs/configuration.md](docs/configuration.md) |
| checks, evals, CI/CD, releasing, contributing | [docs/development.md](docs/development.md) |
| what ran on which host and version | [docs/harnesses.md](docs/harnesses.md) |
| the design and its decisions | [docs/02-design.md](docs/02-design.md), [docs/01-decisions.md](docs/01-decisions.md), [docs/adr/](docs/adr/) (notably [ADR-0008](docs/adr/0008-session-grants.md) and [ADR-0009](docs/adr/0009-host-agnostic-core-and-agy-modes.md)) |
| the host-agnostic & `agy` implementation plan | [`.agent/specs/agy-agnostic.md`](.agent/specs/agy-agnostic.md) |
| this repository's own working context | [`.agent/CONTEXT.md`](.agent/CONTEXT.md) |

## Prerequisites

- One host: Claude Code 2.1.285 or newer, or the Antigravity CLI 1.5.11 or newer (or both).
  `./install.sh --agy` warns when `agy` is older and installs anyway.
- Python 3.12 or newer on `PATH` as `python3`; cobot's tools use the standard library only.
- POSIX `sh` and `git`.

## Installation

Clone cobot once, at a release tag:

```bash
git clone --branch v0.6.0 https://github.com/YpNo/cobot.git
```

**Claude Code**, in the repository you work on:

```bash
cobot/install.sh --project /path/to/your/repo
```

Use `--local` instead of `--project` in a repository you don't own (nothing is committed
there), or `--dev` to print a one-session alias that installs nothing.

**Antigravity CLI**, once per machine (user scope). Close every agy session first; the same
command refreshes an install:

```bash
cobot/install.sh --agy
```

Install through `install.sh`, not with a bare `agy plugin install`: it gives the gate's hook
group a random name, so a repository's own hooks cannot switch it off. agy keeps a plugin's
on/off state across installs: if cobot is disabled there, no gate runs, `install.sh` says so,
and `agy plugin enable cobot` turns it on.

For both hosts at once, add `--agy` to the Claude Code command. `cobot/install.sh --check`
reports what is installed where. After pulling a new version, `cobot/install.sh --refresh
/path/to/your/repo` (Claude Code) or `cobot/install.sh --agy` picks it up. After renaming or moving the checkout, run `--project` or
`--refresh` once from its new place: the installer registers the marketplace again from there and
keeps every install. Do not run `claude plugin marketplace remove cobot` for this: it uninstalls
cobot from every project. Every option:
[docs/configuration.md](docs/configuration.md#install).

## Configuration

cobot works without configuration. What you can set, all optional:

| File | What it holds |
|---|---|
| `~/.config/cobot/cobot.rules` (or `~/.claude/cobot.rules`) | your rule layer, read under both hosts: `allow` lines quiet a default `ask`, `never` and `ask` lines tighten |
| `.agent/cobot.rules` | the repository's rule layer, committed: `never` and `ask` only |
| `~/.config/cobot/identities`, `~/.config/cobot/trusted` | the repositories you trust, by owner or by root commit; onboarding writes them (`~/.claude/cobot/` if already present) |
| `~/.config/cobot/machine.md` | your answers about this machine: install route, helpers you declined |
| `~/.config/cobot/models.json`, `COBOT_AGENT_MODELS` | optional per-agent model overrides (e.g. switch `consultant` or `builder` to `pro`). Antigravity: written into the agents by `./install.sh --agy`, so reinstall to change them. Claude Code: the session brief asks the lead to pass each one on the Agent call, and a trusted `.agent/models.json` counts too |

A rule is one line, for example `allow Bash(cargo test*)`, `ask Bash(git push*)` or
`allow mcp__claude-in-chrome__*`. `COBOT_CONFIG_DIR` or `CLAUDE_CONFIG_DIR` moves the owner
config folder above (`~/.config/cobot` is the default when no `~/.claude/cobot*` exists).
cobot ships no MCP server and no credentials: register the servers you want yourself, and the
gate judges their tools. The rule syntax, every file and variable, and the MCP setup for Google
Stitch and Google Cloud: [docs/configuration.md](docs/configuration.md).

## Usage

1. **Onboard each repository once.** Run `/cobot:onboard` (agy: `/onboard`). It checks the
   repository is yours, asks where things run when your machine offers more than one way, finds
   the commands that build and test it, and writes the `.agent/` memory. In a new, empty
   repository, add what the project is for (`/cobot:onboard a CLI that renames photos`): it asks
   for the profile, licence and forge, and the first spec picks the language and scaffolds it.
   If it prints `trust not recorded:` (a sandbox kept it from writing your config folder), run
   the command it gives in your own terminal.
2. **Ask for small changes as usual.** cobot names the size and skips the ceremony.
3. **For a bigger change:** `/cobot:spec <what you want>`, then `/cobot:build <spec>`, then
   `/cobot:wrap` to run every check and record the result. You push and open the pull request.
4. **When something is broken and you don't know why:** `/cobot:debug <the symptom>`. It asks
   you to confirm a production target before probing, keeps the investigation in
   `.agent/debug/`, and fixes what you asked it to fix when the target is not production.
5. **When you want to understand a device you own:** `/cobot:reverse <the device or file, and
   the question>`. It asks where the target comes from and which sandbox to use, keeps the
   study in `.agent/reverse/`, and asks before every run, capture and device write.

The commands you type, shown as Claude Code names them (under agy, drop `cobot:`):

| Command | What it does |
|---|---|
| `/cobot:onboard [--foreign] [what a new project is for]` | first contact with a repository: trust, where things run, verified commands, memory |
| `/cobot:spec <what>` | writes the spec and has it challenged |
| `/cobot:build <spec>` | builds the spec task by task, with proof |
| `/cobot:wrap [spec slug]` | full checks, reviews, journal; ready for a pull request |
| `/cobot:debug <symptom>` | diagnoses an unknown cause with read-only investigators; prints the remedy, and runs it on a non-production target when you asked for a fix |
| `/cobot:reverse <device or file, question>` | studies a device you operate: files first, a sandbox for target code, the device last; prints irreversible steps for you |
| `/cobot:rules show \| check "<cmd>" \| explain "<cmd>" \| sync` | shows the rules and what the gate would do with a command; `sync` prints a Claude Code (or `--runtime agy`) settings block for you to apply |
| `/cobot:learn <skill or topic> [question]` | researches a topic from primary sources into dated knowledge |
| `/cobot:ship [ci \| release \| image \| all]` | writes the CI/CD pipeline from your verified commands |
| `/cobot:contribute [spec slug or branch]` | prepares a pull request to someone else's project, under their rules |
| `/cobot:security-sweep [path or subsystem]` | audits the whole repository, read-only |
| `/cobot:consult [domain ...] [path ...]` | expert audits in parallel: `gha`, `gitlab-ci`, `containers`, `gcp`, `kubernetes`, `service-mesh`, `ui`, `api`, `homeassistant`; with no domain, every one found here |

Language skills, experts and builders load on their own when your files need them.

### Differences under Antigravity

The gate, the session brief, the skills and the eleven agents come along. What agy cannot carry:

- **Builder proof, notices and the per-agent rules are not proven live.** From agy 1.5.22 the
  gate learns which agent a subagent is when `invoke_subagent` starts it: a builder is then
  refused `git commit` and edits under `.agent/specs/`, and its report is checked when it hands
  back (refused once without proof, then let through marked `UNPROVEN:`, its `Noticed:` items
  parked). This is unit-tested and has not run under a live agy yet. Until
  `scripts/spikes/smoke-agy.sh` shows it, read the commands and exit codes yourself before
  trusting a task.
- **Some subagents are judged as the main thread.** A `self` subagent, a `run_workflow` worker
  and any child the gate could not name follow the plain rules, with no per-agent row. Review a
  builder's diff before anything outward.
- **The read-only agents read files only.** The consultant, the learner, the auditor and the
  investigator get no command tool under agy: no
  `git log` or `gh api` reads, and `/cobot:debug`'s lead runs the read commands itself. A debug
  record's secret check holds at `cobot-memory debug check`, not at write time.
- **`/onboard`, `/rules` and `/security-sweep` can be started by the model.** agy has no
  owner-only skills; the brief tells the model to wait for you to type them.
- **The gate fails closed by its answer.** It prints a deny on every failure it can see,
  whatever agy does with a failing hook. A machine without `sh` would still fail open, and since
  agy 1.5.25 so does a hook that cannot start or runs past its 10 seconds.
- **A repository's own agy hooks run beside the gate.** The brief warns when a workspace holds
  hooks or plugins: read them before you let the session run.
- **The gate respects `agy` execution modes.** Commands that run the repository's own tasks
  (`make`, `just`, `task`, `npm|pnpm|yarn|bun run`, `mise run`, `cargo xtask`, `uv run`) emit
  `ask` (honoring *Always Allow* per session), while `git commit`, `git rebase` and `git init`
  (subagents inherit agy's conversation cache, and it is keyed by a prefix, so `force_ask` keeps
  builders from committing and `git rebase --exec …` in front of you), external-code runners
  (`npx`, `uvx`, `bunx`, `pnpm|yarn dlx`, `bun x`), package additions, `docker|podman run`,
  outward, destructive, credential, `swarm add`, and shell-wrapper calls emit `force_ask`, and
  `never` rows emit `deny`. A runner asks with `force_ask` too when a variable set before it runs
  other code (`GIT_EDITOR=…`, `BASH_ENV=…`) or when a rule of yours asks about it. No allow line
  is offered under `agy`: its payload names no agent, so an owner `allow` reaches every subagent.
  `/rules sync --runtime agy` renders `~/.gemini/antigravity-cli/settings.json` permissions
  without writing to it.
- **Account-safe Gemini agent tiers + opt-in `pro` overrides.** Agents default to `inherit`
  (matching your active session model/plan, avoiding `pro` 404s on accounts or Vertex regions
  without access) for adversarial/security/language roles and `flash` for parallel `consultant`
  checklists, `investigator` probes, and lightweight `builder` tasks. Opt in to `pro` in
  `~/.config/cobot/models.json` or `COBOT_AGENT_MODELS`, then run `./install.sh --agy` again: the
  tier is written into the installed agents, and the session brief names an override they lack.
- **Every `agy` command asks**, because `agy plugin install` replaces plugins and a nested
  `agy -p` runs outside the gate. To quiet the read-only form, add
  `allow Bash(agy plugin validate*)` to `~/.config/cobot/cobot.rules` (or `~/.claude/cobot.rules`).

The evidence for each line: [docs/harnesses.md](docs/harnesses.md) and
[docs/reference/antigravity-mechanics.md](docs/reference/antigravity-mechanics.md).

## Testing

cobot's own tests are for contributors. The suite, with its 85 % coverage gate on
`plugins/cobot/bin`:

```bash
uv run --no-project --python 3.13 --with pytest==9.2.0 --with pytest-cov==7.1.0 pytest --cov=plugins/cobot/bin --cov-fail-under=85
```

The linters, the plugin contract and validation checks, and the paid evals (real sessions
graded against expected behaviour) are in [docs/development.md](docs/development.md#checks).

## CI/CD

`ci.yml` runs every check on each pull request and each push to `main`, behind one required check,
`ci-ok`; the evals run on manual dispatch. A `vX.Y.Z` tag runs `release.yml`, which attaches pure
host bundles (`cobot-claude.zip` and `cobot-agy.zip`) and publishes the GitHub release from this
changelog. `cobot-agy.zip` keeps the hook group name `cobot`, which a repository's
`.agents/hooks.json` can switch off: install with `./install.sh --agy` from a checkout, which
names the group at random, and a session on a zip install warns about it. `knowledge-refresh.yml` opens a weekly pull request that refreshes the stalest
knowledge. Details: [docs/development.md](docs/development.md#cicd).

## Security

- The gate asks before anything outward or hard to undo, and some things it never allows. It
  never approves a call on its own: the host's own permissions still decide what the gate lets
  through.
- cobot never edits your host's settings. `/cobot:rules sync` (`/rules sync --runtime agy` under
  agy) prints the settings block for you to apply.
- The memory of a repository you don't trust is never loaded into the session.
- A reverse study's limits: a probe's transcript holds what it decoded (the Read and Grep tools
  are not gated), the record check is a pattern list and not a scanner, `git add .` is not
  gated (run `cobot-memory reverse check` first), and a hostile file can still exploit a parser
  bug in an inspect tool: inspect a target of unknown origin inside the sandbox.
- Under Claude Code's auto mode the gate's questions still reach you, but two setups leave it
  out: a cloud session or Projects thread runs without your installed plugins, and a mod that
  approves tool calls can overrule the gate on a personal account. What each mode keeps:
  [docs/architecture.md](docs/architecture.md#what-claude-codes-modes-add-or-take-away).
- The gate matches commands and patterns: it stops honest and careless mistakes, not a
  determined attacker, and it is not a sandbox: a script or program the session runs is not
  read. Its model: [docs/architecture.md](docs/architecture.md#security-model). Where it stops,
  and which findings change it: [ADR-0010](docs/adr/0010-gate-scope.md).

Report a vulnerability as [SECURITY.md](SECURITY.md) says, never in a public issue.

## Contributing

Branches `feat/`, `fix/`, `docs/`, `chore/` or `security/`, Conventional Commits, one spec per
branch and pull request, tests with every behaviour change. Branch work lives in a worktree under
`.claude/worktrees/`, so the main checkout stays on `main`. The full rules:
[docs/development.md](docs/development.md#contributing).

## Changelog

Every release and the unreleased changes: [CHANGELOG.md](CHANGELOG.md), in Keep a Changelog
format with Semantic Versioning.

## License

[MIT](LICENSE).
