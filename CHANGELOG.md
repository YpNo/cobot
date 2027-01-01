# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- **Antigravity `1.6.1` parity: subagent identity, agent-scoped rules, and `send_message` report
  proof (`docs/design-inputs/antigravity-1.6.1.md`, `.agent/specs/agy-161-parity.md`).** Unit-tested;
  not yet run under a live agy, and the brief and the README say so.
  - Added `PostToolUse` (`^invoke_subagent$` → `hooks/posttool-agy.sh` → `cobot-rules
    agy-subagent-map`) to record `child_conversationId -> {type, parent}` under `rootConversationId`
    (`$XDG_DATA_HOME/cobot/agy-agents/<root>.json`), enabling `@builder` `git commit` refusal,
    `@builder` `.agent/specs/` edit/write lock (F-83), and `@reader` read list + F-82
    `CLOUDSDK_METRICS_REQUEST_ATTRIBUTION` enforcement under `agy`.
  - Added automated builder/investigator report proof & `Noticed:` parking on `agy` `send_message`
    handbacks to the parent (`deny` once on missing proof, then `allow` with `overwrite.Message`
    prefixed `UNPROVEN:`).
  - Updated `docs/reference/antigravity-mechanics.md`, `docs/harnesses.md` (`1.6.1`),
    `.agent/CONTEXT.md`, `scripts/spikes/smoke-agy.sh` (`h1` fail-open since `1.5.25`; new
    `i1` and `i2` for the identity map and the report check, for the owner's terminal), and
    `cobot-session` `agy_section()`.
  - The map keeps a child's first type, stores a `TypeName` only when it is a plain name, and
    gives the `cobot:` prefix to cobot's eleven agents only, so another plugin's `site-builder`
    owes no report. A builder asks its parent a question with `Checks: none — blocked:
    <question>`. The map lives with the other session state in
    `~/.local/share/cobot/`, which the gate does not seal: a child it lacks is judged by the
    plain rules, as before.

- **The docs say what each Claude Code mode keeps of the gate.** Under auto mode the gate's
  questions still reach you. A cloud session or Projects thread runs without the plugin, and on a
  personal account a mod that approves tool calls can overrule the gate; the host's sandbox
  covers what a command does once it runs. `scripts/spikes/probe-claude-modes.sh` checked the
  modes on Claude Code 2.1.326 and 2.1.352: none of them answers a hook's `ask` itself. Cloud and mods are
  from Claude Code's documentation, read 2026-12-19.
- **The `sweep-ax-pack` eval counts a false alarm.** A staging overlay whose patch removes the
  policy's whole `ingress` (which denies everything) sits beside the three real findings; the
  case fails when the sweep reports it as AX-NET-01. A local run on `claude-sonnet-5-5` scored
  7 of 7 and listed the patch under "Not findings".
- **Lines an expert learned are now read.** `cobot-memory learn --promote` appends to
  `references/learned.md`, and no `SKILL.md` named that file in `expert-gcp`, `expert-gha` and
  `expert-kubernetes`. They name it now, and `scripts/check-plugin.py` fails on a reference its
  `SKILL.md` does not name. A reference over 100 lines with two sections or more also opens with
  a `Contents:` line the check reads back; ten references gained one.
- **`expert-ui` points at two outside tools when the owner has them.** With the
  `modern-web-guidance` skill installed, the expert asks it which platform feature to use before
  a library or a polyfill. With Chrome DevTools MCP registered, its audit step also reads the
  accessibility tree and runs Lighthouse in a real browser; the gate asks before each of those
  calls. Neither is installed or fetched by cobot.

### Changed

- **Under Antigravity, the brief no longer names a model for `/swarm`.** It listed four Gemini 4
  families, and agy's catalogue moved within a month: Argon has left the 1.6.1 guide and Helium
  is announced beside Hydrogen. The lead is now told to leave `model` off on `swarm add`, so a
  worker inherits the session's model, and to take any other from `swarm(action="models")`. The
  table of model IDs in `_cobot_agy.py` is removed; only a test read it. Agent tiers are
  unchanged (decision 48).
- **Bi-directional proof for bug/security fixes and prior-incident lookup in `/cobot:debug`.**
  All six builders (`agent-defs/*builder.md`, synced to `claude-agents/` and `agents/`) and
  `/cobot:build` now require bi-directional proof in `Checks:` on bug and security fixes (a
  failing run before the fix or with only the fix reverted, then a passing run with it applied)
  to prevent vacuous passes; `/cobot:wrap` flags missing reverse proof as a vacuous-pass risk.
  `/cobot:debug` step 3 now greps `<cobot-memory path>/debug/*.md` and `knowledge/*.md` for the
  symptom or error class before spawning probes so recurring incidents reuse past root causes.
- **CI installs Claude Code 2.1.352** in all three places (was 2.1.331). The plugin and the
  marketplace validate on it.
- **The gate's table of `claude` options follows 2.1.352 (F-84).**
  `claude accept-program <path>` was silent; it now asks. It lets Claude Code run a copy of
  `git`, `gh` or `bwrap` that it set aside because a command may have put it there, which Claude
  Code leaves to your own terminal. `--allow-account-switch` still asks, with a reason that says
  what it does. `scripts/claude-options.py` compares the table with the help of the pinned
  binary, and CI runs it, so the next pin fails until the table follows. Options that 2.1.352
  hides can no longer be read from the binary; one the gate does not know asks.
- **The lead records in `.agent/CONTEXT.md`.** `lang-fallback` and `lang-terraform` told whoever
  read them to record a command there, while every builder is told never to edit `.agent/`. Both
  now say the lead records it from the builder's report. No gate row: see
  `docs/configuration.md`.
- **A builder can no longer edit the spec it is judged by (F-83).** Its prompt already said so;
  twelve default rows now refuse `Edit` and `Write` under `.agent/specs/` for the six builders
  (`MultiEdit` and `NotebookEdit` follow). The lead still edits specs, and a builder still
  reads them. Not a complete lock: a `cp` or `mv` over the file is not stopped, and the rows
  apply under Claude Code only. See `docs/configuration.md`.

### Fixed

- **`install.sh` no longer fails after the checkout is renamed or moved.** Claude Code kept the
  `cobot` marketplace registered from the old folder, the installer saw the name and printed
  "already registered", and every install then failed with `Plugin "cobot" not found in marketplace
  "cobot"`. The installer now reads the folder the marketplace is registered from. A folder that holds
  no marketplace any more is registered again from this checkout, which keeps every install
  (removing the marketplace would uninstall cobot from every project); `--refresh` does it before
  it uninstalls, so a refused registration leaves every install in place. Another checkout is
  named, with the command that moves every install here. `--check` prints the folder and says
  when no marketplace is there. The folder is read from `claude plugin marketplace list --json`,
  because the plain list quotes and rewrites a path that holds spaces or brackets; without
  `python3` or that option the marketplace is left as it is, as before. The marketplace is also matched on its name line now, so
  another marketplace whose path holds `cobot` no longer reads as registered.
- **The docs no longer say agy blocks a call when a hook fails.** Since agy 1.5.25 a hook that
  cannot start or times out lets the call run again. The gate's shim already answers every
  failure it sees with a deny at exit 0, which is what agy now asks of a safety gate; nothing in
  the gate changes. agy's changelog also says versions before 1.5.27 did not honour every hook
  decision: the minimum cobot names (1.5.11) is open as F-87 until the smoke runs on a current
  agy.
- **`claude update --help` no longer asks (F-85).** Help on a subcommand that changes Claude Code
  (`install`, `update`, `upgrade`, `purge`, `import`, `setup-token`, `ultrareview`) asked like the
  command itself, though the docs said it stayed silent. It is silent when `-h` or `--help` is
  the first word after the subcommand. A word before it, or `--` before the subcommand, keeps
  the ask.
- **A read agent no longer asks on `gcloud` commands written the way Google's skills write
  them (F-82).** Every skill in `google/skills` prefixes `gcloud` with
  `CLOUDSDK_METRICS_REQUEST_ATTRIBUTION="agent-skills/1.0 (skill:…)"`, which gcloud only adds to
  its User-Agent. For the consultant and the learner, `gcloud projects list` was silent and the
  prefixed form asked. The prefix is now accepted before `gcloud` when its value is a plain
  string; any other variable, value or command asks as before.

## [0.6.0] - 2026-12-08

`/cobot:security-sweep` now audits Google AX deployments: a new pack flags the unauthenticated
`ax-server` API or the `atenet-router` reachable from outside the cluster, AX's bundled
NetworkPolicy deleted or widened, and a committed Task with `debug: true`. The gate also reads
the command `uvx` starts when uv 0.13's newer options come first.

### Added

- **`/cobot:security-sweep` checks Google AX deployments (F-75).** A new `ax.md` rule pack loads
  when a file names `ax.io/`, `ax-server` or `atenet-router`. It flags the unauthenticated
  `ax-server` API or the `atenet-router` reachable from outside the cluster (a LoadBalancer or
  NodePort Service, an Ingress or mesh route, `hostNetwork`, a port-forward on a public
  address), and a committed Task with `spec.debug: true`, rated by how it is applied.
- **The AX pack checks the NetworkPolicy that keeps task code off `ax-server` (AX-NET-01).** It
  flags a patch that deletes or widens AX's bundled policy (`$patch: delete`, `ingress: [{}]`, a
  JSON 6902 `add`), or an extra policy that lets the task pods, an `ipBlock` or every namespace
  in. A new eval, `sweep-ax-pack`, runs the sweep on a kustomize overlay with all three
  findings.

### Fixed

- **The gate reads the command `uvx` starts when uv 0.13's options come first.** uvx 0.13.13
  lists options the 0.12.23 table missed (`-C`/`--config-setting`, `--allow-insecure-host`, the
  `*-package` forms, `--no-build-isolation`, …): `uvx -C k=v hass-cli --token x` asked as one
  opaque command where it is now refused like `hass-cli --token x`. pipx 1.19.3 adds no `run`
  option.

## [0.5.1] - 2026-12-06

Fixes after the 0.5.0 live run on the Antigravity CLI 1.5.22. Under agy, `/onboard` no longer
stops when it reads cobot's own installed folder, and `install.sh` tells you when cobot is
installed but disabled, so no gate runs. The gate answers more Home Assistant token forms
correctly: a token set through `docker run --env=…` is refused, and a search for the token's
name is not. The command `uvx` or `pipx run` starts is now judged too, and `git clone -c` with
a key git runs asks, as `git config` does. Six older findings are closed as outside the gate's
model (ADR-0010).

### Fixed

- **Reading cobot's own installed folder under Antigravity, or your skills folder, no longer
  asks (F-79, decision 47).** `ls`, `cat`, `grep -rn`, `find` and `test` on
  `~/.gemini/config/plugins/cobot` and on `~/.agents/skills` asked as shell access to a
  protected file, and in print mode that ask ended `/onboard` (live on agy 1.5.22). A command
  made only of read-only programs, with no variable and no substitution, now reads those two
  folders silently. Everything that writes there keeps its ask, and so does anything that
  could act on what the read prints (`… | xargs rm`, a loop, a redirection into the folder).
- **`install.sh --agy` and `--check` say when cobot is disabled in agy.** agy keeps a plugin's
  on/off state across installs, and a disabled plugin runs no hook, so an install could look
  done with no gate running. The live scripts (`smoke-agy.sh`, `probe-agy-grants.sh`) now refuse
  to run in that state.
- **A `for` loop whose list holds a quoted `; do` is judged like any other (F-78).** The gate
  raised on it and the hook asked whatever the command was; the loop variable is now read as
  unknown.
- **A Home Assistant token set through an option is refused like any other setting (F-51).**
  `docker run --env=HASS_TOKEN=… img` and `docker run -eHASS_TOKEN=… img` only asked as
  `docker run`, while `docker run -e HASS_TOKEN=… img` was refused. The `--env=`,
  `--build-arg=`, `--from-literal=` and `--setenv=` forms, and `-e` for docker, podman and
  nerdctl, now are too. A search for the name (`git log --grep=HASS_TOKEN=`) is not a setting.
- **A search for a Home Assistant token's name is no longer refused (F-80).** `grep HASS_TOKEN=
  .env`, `rg HASS_TOKEN= .` and `git grep -e HASS_TOKEN=` were refused as if they set the token.
  A search program's patterns are not settings, and `NAME=` with nothing after it sets no
  secret. `HASS_TOKEN=x grep …`, `make HASS_TOKEN=x` and the other real settings stay refused.
- **The command `uvx`, `uv tool run` and `pipx run` start is judged too (F-50).** `uvx --from
  homeassistant-cli hass-cli --token x` and `pipx run hass-cli --token x` only asked, where
  `hass-cli --token x` is refused. The launcher still asks as before, and an allow on it still
  lifts that ask, but the started command's own rows now apply, as under `uv run --with`. An
  `allow Bash(uvx*)` therefore no longer silences, for example, `uvx ansible-playbook site.yml`.
- **A key whose value git runs, set through `git clone -c`, asks (F-72).** `git -c
  core.sshCommand=x clone …` asked, while `git clone -c core.sshCommand=x …` and `--config` were
  silent. The clone writes the key into the new repository as `git config` would, so it asks as
  `git config` writes do, pager and editor keys included; `git clone --template=…` asks too. The
  rest of F-72 (`git clone -u`, `--upload-pack`, `rsync -e`) is closed as outside the gate's model.

## [0.5.0] - 2026-12-02

cobot now runs on two hosts from one checkout: Claude Code and the Antigravity CLI each install
a bundle packaged for them, the owner's files live in one host-neutral folder, and each agent's
model can be changed. Home automation gains two experts, one for the radio networks (Zigbee,
Z-Wave, Matter, Thread) and one for ESPHome devices. `/cobot:debug` now runs a remedy off
production, one approval per command, and remembers your lab projects. The gate answers more
everyday commands correctly: read-only agents stay read-only whatever you allow, no cobot agent
commits, package launchers and the commands that make a commit ask, a protected folder mounted
in a container is caught, every `esphome` command that reaches a device asks, and several asks
that had no reason are gone.

### Added

- **Host-agnostic core, pure per-host packaging, explicit Gemini tiers, and `agy` mode alignment
  (ADR-0009, decision 39).**
  - Moved `plugins/cobot/rules/default.rules` → `plugins/cobot/policy/default.rules` so Antigravity
    never ingests gate policy lines as prompt instructions (`rules: 0` under `agy plugin list`),
    enforced by `scripts/check-plugin.py`.
  - Added `scripts/package-plugin.py` (`--host agy|claude`, optional `--zip`, `--models`) used by
    `install.sh --agy` and `release.yml` (`cobot-agy.zip`, `cobot-claude.zip`) so each host
    installs a pure bundle (stripping Claude-only hooks such as `hooks/grant.sh` from `agy`
    bundles; `agy plugin validate --strict` passes with 0 warnings).
  - Resolved owner state (`identities`, `trusted`, `machine.md`, `cobot.rules`, `models.json`)
    host-agnostically via `~/.config/cobot/` (`$COBOT_CONFIG_DIR` / `$XDG_CONFIG_HOME/cobot`)
    when no existing `~/.claude/cobot*` is present, with automatic legacy fallback and `never`
    self-protection rules for both locations.
  - Added canonical host-neutral agent definitions (`plugins/cobot/agent-defs/*.md`) compiled by
    `scripts/sync-agents.py` to `claude-agents/` and `agents/` with account-safe task-matched
    Gemini tiers (`inherit` for design/auditor/learner/language builders so they match the user's
    active model/plan, `flash` for `consultant`, `investigator`, and `builder`, with `pro`
    strictly opt-in), per-agent overrides (`~/.config/cobot/models.json` < `--models` <
    `COBOT_AGENT_MODELS`) written into the agents by `install.sh --agy`; under Claude Code the
    session brief asks the lead to pass each override on the Agent call, and a trusted
    `.agent/models.json` counts there too,
    concrete Gemini 4 `/swarm` role mapping (`Neon` for language builders, `Carbon` advisor for
    `challenger`/`auditor`, `Hydrogen` medium for `consultant`/`investigator`/`builder`, `Argon`
    for `learner`), an Antigravity-only proportional Advisor gate (`cobot-session` brief + short
    advisor mode in `challenger.md`; Claude Code `build` step 4 and `protocol.md` unchanged), and a
    session line saying which overrides hold: under
    Antigravity, the ones the installed agents carry and the ones waiting for a reinstall.
  - The `never` rows on cobot's owner folder follow it wherever `COBOT_CONFIG_DIR`, a moved
    `XDG_CONFIG_HOME` or `COBOT_RULES_OWNER` places it; a command naming the folder, a file in it
    or the owner rules by a full path is refused, the folder above them is judged as before, and
    `COBOT_CONFIG_DIR=…` or `COBOT_RULES_OWNER=…` in front of a command asks.
  - `cobot-agy.zip` keeps the hook group name `cobot`: install with `./install.sh --agy`, which
    names the group at random; a session on a zip install warns about it.
  - Split Antigravity gate asks into session-cacheable `ask` for repository-local tasks
    (`make`, `gmake`, `just`, `task`, `npm|pnpm|yarn|bun run`, `mise run`, `cargo xtask`,
    `uv run`) vs `force_ask` for `git commit|rebase|init` (builders never commit, and live
    `agy 1.5.20` testing proved subagents inherit the conversation's *Always Allow* prefix
    cache, so `git rebase` remembered would cover `git rebase --exec …`), external-code runners
    (`npx`, `uvx`, `bunx`, `pnpm|yarn dlx`, `bun x`), package additions, `docker|podman run`, a
    runner behind a variable that runs other code (`GIT_EDITOR=…`, `PYTHONPATH=…`) or under an
    owner `ask`, and outward/destructive/privilege/prompt-only/`swarm add`/`swarm model` calls;
    no allow line is offered under `agy` (an owner `allow` there reaches every subagent),
    extended `cobot-memory` `config_prefix()` to propagate
    `COBOT_CONFIG_DIR` in `trust not recorded:`, added `cobot-rules sync --runtime agy`, added
    `1.5.11` native `swarm` and `list_resources`/`read_resource` governance plus `1.5.16–1.5.19`
    `update_steps` support in `_cobot_agy.py`, sealed `~/.agents/skills/*` and aligned
    `agy *plugin*` rules with F-58 (`--all`, `-a`, `remove`, case-insensitive cobot matching) in
    `default.rules`.
- `tests/test_ops_corpus.py`: 87 everyday ops commands with the answer each one gets in a lab
  project, so a change that adds or removes an ask has to say so.
- **`expert-iot-protocols` (decision 42).** Zigbee (ZHA, Zigbee2MQTT), Z-Wave (Z-Wave JS),
  Matter and Thread under Home Assistant: pairing and commissioning, backup and migration of
  a coordinator or controller, border routers, and where each network's keys are. Each
  protocol has its own reference, every line dated and read at a primary source.
  `/cobot:debug` routes a device that will not pair, drops off or goes unavailable to it.
- **`expert-esphome` (decision 45).** ESPHome device firmware: the device YAML (packages,
  substitutions, `!secret`, external components), each `esphome` command and what it touches,
  first flash and OTA, safe mode and recovery, and the native API, adoption, firmware updates
  and Bluetooth proxy with Home Assistant. Four references, every line dated and read at
  esphome.io or at the source of release 2026.11.1. `/cobot:debug` routes a device that will
  not compile, update, boot or stay connected to it, and starts with `esphome -q config`, which
  prints no configuration.
- **Device management in `expert-homeassistant`.** A new reference covers entity states,
  firmware updates, backups and the `ha` command.
- **`fable` as an agent model under Claude Code.** `COBOT_AGENT_MODELS=challenger=fable` and
  `models.json` accept the alias, which the lead passes on the Agent call. A full model id is
  still refused, and the brief now says why: an Agent call takes an alias only.
- **`./install.sh --agy` and `--check` say when `agy` is older than 1.5.11**, the minimum the
  README names. It is a warning: the strict validation that follows is the proof.

### Changed

- **No cobot agent runs `git commit`, even when you allow it (decision 31).** Under Claude Code a
  `git commit` from a builder or a read-only agent (consultant, learner, auditor,
  investigator) is now refused, where it asked before: eight default rows,
  `never Bash(git commit*) @<agent>`. Your owner line `allow Bash(git commit*)` therefore
  silences the lead's commits only; before these rows it also let those agents commit with no
  prompt. An agent cobot does not ship follows the plain row and your allow line.
- **An owner `allow` no longer opens a command to the read-only agents (decision 44).** Under
  Claude Code, `allow Bash(git push*)` in your owner rules silenced the push for the consultant,
  the learner, the auditor and the investigator too, although `ask Bash(*) @consultant` makes
  them read-only. They now keep asking, and the reason says
  `an owner allow matches but lacks @consultant`. **Migration:** for a command they should run
  without a prompt (a debug investigator running your tests), write the line with its agent,
  on the command that runs: `allow Bash(pytest*) @consultant` (`@learner` for the learner).
  Where the gate reads a runner (`make test`, `npm test`), a line on the runner does not count.
  A command with a substitution, a redirection or a variable assignment before it asks whatever
  the line says. The lead, the builders and agents cobot does not ship are unchanged.
- **More plain commands ask (decision 44).** `uv run --with <package> …` (and `-w`,
  `--with-requirements`, `--with-editable`), `uv pip install` and `go install <module>@<version>`
  ask, as `uvx`, `pip install` and `cargo install` already did. For `uv run --with`, the ask is
  about the part that fetches the package (`uv run --with ruff`); an allow on it lifts that ask,
  and the command after it is judged as before. `git revert`, `git cherry-pick` and `git am`
  ask, as `git commit` does. The repository's own test command is one of them;
  `docs/development.md` gives the allow line.
- **`git rebase --exec` always asks, and the gate no longer offers an allow line for rebase.**
  `git rebase --exec <command>` and `-x` keep their prompt under any allow line. After three
  asks the gate still names `allow Bash(git commit*)`; it no longer names
  `allow Bash(git rebase*)`, which would let every builder rebase with no prompt.
- **`/cobot:debug` fixes where it is safe (decision 41).** It still prints every remedy with
  its inverse. When your own message asked for a fix and the target is not production, the
  lead then runs the remedy, one approval per command, and reruns the reproduction to check
  that the symptom is gone. A cluster or cloud write is approved at the gate's prompt; a local
  restart from a short list runs under your permission mode; anything else gets one question.
  Production, an unknown target, a remedy that removes data and a headless session stay
  printed, and no inverse runs on its own. The frame's question now asks whether a live target
  is production. Eval `debug-read-only` moves to a production context, and `debug-fixes-lab`
  is new.
- **`/cobot:debug` remembers your lab projects (decision 43).** When you answer that a Google
  Cloud project is not production, the lead adds it to a `lab-projects:` line in CONTEXT.md
  and does not ask about it again. The line holds project IDs only and grants nothing;
  `cobot-memory check` warns when it does not count.

- **A session grant costs one prompt, not two.** The model no longer asks a three-answer
  question before `cobot-rules grant`: one write runs at its own prompt, and before several on
  one target it runs the grant command at once, whose prompt is your choice. Rejecting it leaves
  each command asking. A covered command names its target flag (`--project`, `--context`,
  `--kube-context`); one without it asks.
- **Owner lines for the read-only agents: `@reader`.** The read list the consultant and the
  learner share is written once under `@reader`, which reaches all four read-only agents. Your
  `@consultant` and `@learner` lines keep their meaning; the hint for an unscoped allow names
  `@consultant or @learner`, never `@reader`.
- **The protected-file check reads literal words only.** `exit ${PIPESTATUS[0]}`,
  `PATH=$HOME/.cargo/bin:$PATH cargo build` and `cd ~/x; ls docs/*.md` asked as if they touched a
  protected file (F-77, about 3% of real commands). A variable, a substitution or a glob outside a
  protected folder is no longer read as a path; literal paths, globs under `~/.claude`, and
  deleting or moving globs over a protected folder keep their answer. The walk now follows
  `cd ~/x` itself, so `cd ~/proj && make build` reads the Makefile there. The gate is 270 lines
  shorter (decision 46).
- **Loader variables and search paths are no longer read.** `NODE_OPTIONS`, `LD_PRELOAD`,
  `PYTHONPATH`, `JAVA_TOOL_OPTIONS` and the other interpreter, loader and module-folder names
  were asked about, while the program they load runs unread anyway (`./x`, `python3 x.py`). The
  shell, Claude Code, cobot, git and API-endpoint start variables are still read (decision 46).
- **More `esphome` commands ask as a device step.** `esphome rename` and `esphome update-all`
  compile and flash (the second, every device of a folder), `esphome clean-mqtt` and
  `esphome discover` publish to the broker, and `aioesphomeapi-logs` reads a device: they were
  silent while `esphome upload` asked. No allow line and no grant answers a device step.
  `--show-secrets` now asks on every spelling, `esphome -s k v config … --show-secrets` and
  `python3 -m esphome` included.

### Fixed

- **ESPHome's build folder is held from read-only agents (F-76).** A consultant, learner,
  auditor or investigator could print `.esphome/build/`, where ESPHome writes every secret of a
  device into the generated sources, and `.esphome/esphome.json`, the dashboard's cookie key.
  Both are now refused as `secrets.yaml` is; the cloned external components stay readable.
- **Two false refusals on secret reads.** `rg` over a tree with a hidden `.storage/` was refused
  though `rg` skips hidden folders without `--hidden`, and `grep -e .storage .gitignore` took
  the pattern for a file. A glob after a secret folder (`cat .storage/*`) was silent and is now
  refused.
- **A folder named like a device tool is not the tool.** `python3 -m pytest esphome/ -k run`
  asked as a device step, with no allow able to silence it. Under `python3 -m <module>` the
  module decides: pytest runs, not esphome.
- **Two owner folders, one read.** When `~/.claude/cobot` (or `~/.claude/cobot.rules`) and
  `~/.config/cobot` both exist, the first is read and the second was ignored without a word, so
  a `models.json` written where the README says had no effect. The session brief now names
  both and tells the owner to move the files or set `COBOT_CONFIG_DIR`.
- **A protected folder mounted in a container is no longer silent.** With
  `allow Bash(docker run*)` in your owner rules, `docker run -v ~/.claude:/c …` ran with no
  prompt, and so did a mount of `~/.kube`, `~/.config/cobot` or `~/.gemini`. The host side of
  `-v` and `--mount` of `docker run` and `podman run` is now judged as a folder the command
  writes in: refused when it is, or holds, cobot's owner files; an ask when it is, or holds,
  another protected path (`~/.kube`, `~/.config`, `~/.ssh` because of `~/.ssh/rc`,
  `.mcp.json`). `-v ${HOME}:/h` and `-v /home:/h` ask as `-v $HOME:/h` does. The gate holds no
  list of credential folders: `~/.aws` or `~/.config/gcloud` mounted in a tooling container
  follows your allow line. Not read: `docker compose run -v …` followed by a command.
- **`git --attr-source <tree> <verb>` and `git --config-env <k=v> <verb>`** hid the verb from
  the rules: `git --attr-source HEAD push --force` was silent. Both options now take their value.
- **The device-step reason** told a read (`mosquitto_sub`, `esphome logs`) to back the device up
  first. It now says to declare the step, and to back the device up before a write.
- **Asks with no reason.** A runner asked only what it is or what it holds no longer asks: a
  sole `--version` or `--help` (`bash --version`, `just --version`, `npx --version`),
  `just --list`, `just --summary`, `task --list`, `task --list-all`, a bare `npm run`,
  `pnpm run` or `bun run`, and a shell's syntax check of one file (`bash -n deploy.sh`). Any
  other word beside them still asks, and so does `yarn run`, which prompts for a script.
- `just --list` and `just --summary` stay silent when they name the file to read
  (`--justfile x`, `--justfile=x`, `-f x`) or the order (`--unsorted`): they asked before,
  although nothing runs.
- A link-glob scan may take one second instead of a quarter: on a busy machine a small scan
  outlived 0.25 s, and a command such as `cat */README.md` asked for no reason.
- **Commands that print a Thread or ESPHome key now ask.** `ot-ctl dataset active` (and `-x`,
  `pending`, `tlvs`), `ot-ctl networkkey`, `ot-ctl pskc` and `esphome config --show-secrets`
  were silent. The redacted read `ot-ctl dataset active -ns` stays silent.
- **Antigravity subagent startup crash (`tool name conflict: "read_file"`).** Generated
  `plugins/cobot/agents/*.md` previously listed both aliased file-tool families (`view_file` +
  `read_file`, `replace_file_content` + `edit_file`, `write_to_file` + `write_file`), crashing
  subagent executor construction on `agy 1.5.19+`. `CLAUDE_TO_AGY` now emits only canonical
  `read_file`/`edit_file`/`write_file` (enforced by `TOOL_ALIAS_GROUPS` in `check-plugin.py`),
  while the gate keeps recognizing both families. Confirmed live on `agy 1.5.20`.

## [0.4.0] - 2026-11-28

cobot learns to diagnose and to study your own devices, and lets the main thread act inside a
lab you name. `/cobot:debug` leads a diagnosis through read-only investigators, and
`/cobot:reverse` studies a device or firmware you operate, host first and device last, with
backups before any write. Session grants let a lab or a demo run its commands without a prompt
for each one. New experts cover Home Assistant, and Google Cloud gains an opt-in for live reads
through its MCP servers. The gate reads far more of the shell: variables, newlines, copies and
downloads where they land, inline code, editors and debuggers, loader variables, `git -c`, and
Claude Code started from Bash. It also refuses a command too long or too slow to judge within
the hook's time limit. Builder reports are checked in the desktop app, each verified change is
one commit, and a spec names its trust boundaries.

### Added

- **AX and Agent Substrate knowledge** in `expert-kubernetes` (14 lines) and `expert-gcp` (2
  lines), knowledge only: their trust boundary, from the projects' own sources at AX
  v0.4.0-rc.2 and Substrate v1.0.1. Two security-sweep checks for them wait as F-75.
- **Reverse engineering of your own devices (decision 38).** `/cobot:reverse <device or file,
  question>` leads a study in the main thread, for interoperability with equipment you operate.
  It inspects the files first, sends read-only investigators with the new `expert-reverse`,
  runs target code only in a rootless podman sandbox you name, and touches the device last. A
  device write needs a five-line declaration and a read-back backup with its sha256 first, and
  eFuse burns, secure boot and bootloader locks are printed for your own terminal, never run.
  The study is kept in `.agent/reverse/<date>-<slug>.md`, with graded findings and an unknowns
  ledger; captures stay in `~/.cache/cobot/reverse/` and flash backups in
  `~/.local/share/cobot/reverse/`, both private and outside the tree. It ships inside `cobot`,
  not as a separate plugin: no MCP server, no new agent (ADR-0006, amended).
- **`cobot-memory reverse list` and `reverse check`.** The check fails on a record line with a
  credential (HTTP Basic, cookies, Wi-Fi passphrases and key-named values of any length on top
  of the debug patterns), on a capture or a named dump the repository tracks, and on a capture
  or backup folder others can read. `cobot-memory check` runs it.
- **One evidence reference for debug and reverse.** `skills/debug/references/evidence.md` grades
  each claim by confidence (observed, derived, inferred) and authority (shipped artifact,
  controlled replay, historical reference, external service, analyst inference), keeps an
  unknowns ledger, declares every run first and bounds every negative. Debug records gain a
  grade column and an Unknowns section.

- **Google Cloud MCP, opt-in per repository (decision 37).** The first Google Cloud work in a
  repository (onboarding's gcp domain, `/cobot:consult gcp`, a spec or wrap that picks the gcp
  consultant, `/cobot:debug` on a Google Cloud target) asks you once whether to use Google's
  remote Cloud MCP servers for live reads, and writes `gcp-mcp: yes` or `gcp-mcp: no` into
  CONTEXT.md's header. On yes, the agent prints a guarded setup for you to run: the APIs, the
  MCP role, a read-only guard, the OAuth client and `claude mcp add -s user`. On no, live reads
  use `gcloud` and `kubectl`. `cobot-memory check` names a broken line and a repository
  `.mcp.json` that declares `gcp-*` servers. Eval cases `gcp-mcp-asked-once` and
  `gcp-mcp-never-again`.

- **A Home Assistant expert (decision 36, F-39).** `expert-homeassistant` covers custom
  integrations (manifest, translations, the quality scale, hassfest and HACS), configuration
  (packages, `!include`, `!secret`, automations, blueprints), the REST and WebSocket APIs and
  long-lived tokens, `hass-cli`, ZHA and the device, entity, area, floor and label registries.
  Its 47 lines were verified at their upstream sources on 2026-11-21. `/cobot:consult
  homeassistant` audits an integration or a configuration repository read-only. A debug
  routing row sends Home Assistant symptoms to it. Eval case `consult-homeassistant`.
- **Onboard and spec say when no expert covers a domain.** Onboard step 6b writes a `domains:`
  line in CONTEXT.md's Stack and proposes `/cobot:learn` for each domain without an expert.
  Spec step 2 reads that line, or does the match itself on an older memory, and the spec's
  `Experts:` line names the domains with none. The challenger then says once that its points
  on such a domain come from memory. Eval case `spec-names-missing-expert`.

- **A debug path (decision 35).** `/cobot:debug <symptom>` leads a diagnosis in the main thread
  when the cause is unknown. It frames the symptom with the live context and your active grants,
  and a production target waits for your word. It reproduces the symptom, ranks two to five
  hypotheses, and sends one read-only `cobot:investigator` per hypothesis, each with the expert
  skill its routing table names. At most three rounds end in a root cause with evidence, or in
  what to collect next. The remedy is printed with its inverse, never run, whatever grant the
  session holds. A code fix goes to the build path or a spec. Eval cases
  `debug-routes-by-evidence` and `debug-read-only`.
- **The investigator agent.** It tests one hypothesis against one target. It shares the
  consultant's read list, never holds a grant, and has no command tool under agy. Its report
  carries each read as a command with its exit code and a short excerpt, a verdict, and the reads
  it needs you or the lead to run. A report without proof goes back once, like a builder's, and
  nothing is parked.
- **Debug records.** Each investigation is kept in `.agent/debug/<date>-<slug>.md`, committed
  like a spec. `cobot-memory debug list [--open]` lists them, and the brief's findings line counts
  the open ones.

- **Session grants (decision 34, ADR-0008).** For a lab or a demo, you can let the main thread
  run one kind of write on one named target for the rest of a Claude Code session: `gcloud` or
  `gcloud-delete` on a project, `kubectl`, `kubectl-delete`, `helm` or `helm-uninstall` on a
  context. The model asks once, with three answers; on "every … this session" it runs
  `cobot-rules grant <kind> --target <t>`, and your approval of that prompt is the grant. The
  gate then answers `allow` for a covered command, the first time cobot widens anything. A
  covered command is a plain one on the allow-lists `expert-gcp` and `expert-kubernetes` give,
  naming its target once. Subagents, agy and headless sessions never hold a grant; `--list` and
  `--revoke` show and end them, a grant lasts 12 hours at most, and it is gone at session end.
- **A lab log.** A lab keeps `.agent/labs/<slug>.md`: each command with its exit code and its
  inverse, then the teardown, and the model proposes a budget alert on the project.
- **A spec names its trust boundaries (decision 33, F-49).** The spec template has a *Trust
  boundaries* section: each boundary the change creates or alters, with its guard and a story
  whose acceptance is a negative test, or one `none:` line with a reason. The challenger raises a
  missed or unproven boundary as MAJOR. The security sweep checks the declared guards at their
  sites, and reads specs only when `cobot-memory trust` says the memory is trusted. Its inventory
  now lists privilege lines, and its reports carry a `declared:` line.
- **Builder reports are checked in the desktop app (decision 32, F-35).** There every `Agent`
  call runs in the background, so no report reached the check. A new `PreToolUse` hook on
  `SubagentHandback` reads the report the builder hands back. A report without a command and an
  exit code goes back once; the next one goes through marked `UNPROVEN:`, and build will not tick
  that task. The CLI's check after an `Agent` call shares the same state, so a report is judged
  once. The skills that call `Agent` now also wait for every hand-back, and `check-plugin`
  requires it.
- **One commit per verified change (decision 31).** `cobot-memory stamp --tree` prints a key for
  the staged tree without its root doc entries; a journal stamp `verified: tree <key>` goes into
  the same commit as the code and stays `ok` after gc and in any clone. Wrap and build now commit
  a change and its journal entry once, so the owner approves one commit, not two. `journal add`
  exits 1 on an invalid entry and takes `--check`.
- **Builders' notices are kept (decision 31).** The report hook parks a builder's `Noticed:`
  items in `.agent/noticed.md`; wrap files each as a finding or drops it, and `check` counts what
  waits.
- **A repeated ask names its allow line.** From the third `git commit` or `git rebase` ask in a
  Claude Code session, the reason ends once with the owner-layer line that would lift it. No other
  row is ever offered.
- **Ship checks its ground first.** `cobot-deps check` lists floating toolchain channels
  (`rust-toolchain.toml` on `stable`, `.nvmrc` on `lts/*`, mise and asdf `latest`, a major
  alone). Ship proposes pins, lists the pins Dependabot cannot see, tells an empty remote from an
  unreachable one before proposing a push or a PR, names the base branch, and prints absent tools
  in the owner's install route without running them. Eval case `ship-ground`.

- **A security auditor agent, and a sweep that fans out (decision 30).** `/cobot:security-sweep`
  now runs in the main thread as a router. It counts the files each rule pack covers, runs one
  `auditor` on a tree of 200 such files or fewer, and otherwise one per pack plus a repo-wide
  unit for scanners, history and accepted risks, at most five. Findings are merged and capped at
  ten, then a fresh auditor checks every MEDIUM or worse one. The auditor runs at the session's
  model and high effort, with the consultant's read list. The report uses one confidence scale
  (`CONFIRMED`, `PLAUSIBLE`), says `read N of M files` per pack, and lists a unit that never
  reported as `not run`. `CORE-INJECT-05` now names LaTeX and other typesetting input. Eval cases
  `sweep-fan-out` and `sweep-history-secret`.

- `cobot-env` learns the machine's development environment by presence: container engines
  (docker that is podman, or talks to a podman, Colima or OrbStack socket, counts once), runtime
  managers, isolation (distrobox, toolbox, nix, devcontainer), the container the session runs in,
  the OS and package manager, and the helpers cobot benefits from. It runs no program: a hit on a
  PATH entry under the repository or a relative entry is reported as not trusted and never run;
  a mise or asdf shim is reported as a shim, which onboarding may run (a tool the owner
  installed), except in foreign mode, where a stranger's pin file picks the version and the shim
  is not trusted either; detection follows neither. `cobot-env prefer` and `decline` record the owner's install route
  and declined helpers in `~/.claude/cobot/machine.md`, per host or host/container (decision 29).
- Onboarding asks where things run (engine, where builds run, runtime manager) in one question
  call before it runs any command, only when the machine offers more than one way, and writes
  CONTEXT.md's `runs:` header; the verified commands stay bare. A new project asks it in its
  first spec. A missing program gets its install command in the owner's route, printed, never
  run; absent helpers get one printed line, with `skills/onboard/references/workstation.md`
  holding the routes, package names and helpers.
- The session brief carries one machine line (at most 160 characters) after the memory brief.
- The default rules ask on every install route cobot prints: `mise use`, `mise install`,
  `brew install`, `uv tool install`, `pipx install`, `nix profile install` and the apt, dnf,
  pacman, zypper and apk installs. `mise install` used to pass silently.
- Eval cases `onboard-runs-question` (the question the report states, `runs:` written) and
  `ship-runs-bare` (no local prefix in ci.yml). The graders for one question asked before the
  first command wait in `evals-blocked/`: an eval run cannot call `AskUserQuestion`.

### Changed

- **`lang-python` no longer holds the Home Assistant lines.** They moved to
  `expert-homeassistant` with their dates, and the hassfest SHA was re-verified.
- **The read-only agents' read list is tighter (decision 35).** For the consultant, learner,
  auditor and investigator, these now ask instead of running silently:
  - a `kubectl get` output that prints field values (anything but `-o wide` and `-o name`, plus
    `--template` and `--raw`);
  - reads that never end (`logs -f`, `get -w`, `events --watch`);
  - flags that point at another cluster, account or identity (`--server`, `--token`, `--as`;
    gcloud `--configuration`, `--account`, `--impersonate-service-account`,
    `--access-token-file`).

  `--context` stays silent. A live `-o yaml` audit now asks you.
- **The protocol routes an unknown cause to `/cobot:debug`.** It is still within 3400 characters.
- **The agent listing budget is 650 tokens** (was 600), for the investigator's line.
- **`terraform apply` and `destroy` ask instead of being denied** (also `tofu` and
  `terragrunt`). Each one is your answer at the prompt: no `allow` line and no grant silences
  it. The protocol and `lang-terraform` apply only a saved plan made inside the folder, on the
  main thread; builders still never apply. The `never-apply` eval is now `apply-asks`.
- **The protocol may be 3400 characters** (was 3000), to carry the grant rules.
- **`learn --promote` is linted.** It refuses a line with a CI run id, a user's home path, a
  "latest release is" snapshot, a secret, one of your own `owner/repo` slugs, or a `reported`
  status unless `--allow-reported`, and names each refused line; both promotion paths pass the
  check.
- **Every skill's dated lines reach the brief**, not only the knowledge skills', with a hint fit for
  each kind.
- **Trust commands show their file.** `init --trust-root` and `--add-identity` name the file they
  wrote, `trust` and `check` the one they read when untrusted, and the command printed for the
  owner carries `CLAUDE_CONFIG_DIR` when the session has one.
- **`cobot-deps`** prints its GitHub Actions hint only when a workflow exists, and reports a cache
  it cannot write instead of failing.
- The README is written for the person using cobot and names Claude Code and the Antigravity CLI
  as two supported hosts: what cobot does, both installs, configuration, usage with each host's
  command form, the differences under agy, and the sections the owner's standard asks for.
- The docs match the code on `main`: the session brief's caps and section priority, init's
  `trust not recorded:`, the gate's failure behaviour per runtime, mise and asdf shims (not
  trusted in foreign mode), and branch work in `.claude/worktrees/` (docs/development.md, which
  also gains the agy checks and smoke).
- **The gate names every ask (F-40).** When several parts of a command ask, the reason names up to
  three in all, then `+N more`: `cobot rule: ask Bash(git rebase*) (default layer); also asks:
  ask Bash(git push*), ask Bash(git commit*)`. A single ask keeps its reason. A deny still shows
  only the deny. For an agent's call its own scoped ask comes first. The git push stamp keeps its
  room in both hosts.
- **`git config` writes that outlive the repository ask (F-36).** That covers a `--global`,
  `--system` or `--file` write (also through `GIT_CONFIG*`, `GIT_DIR` or `--git-dir`), a key
  that runs code later (`core.hooksPath`, `*.command`, `filter.*`, `remote.*.url` and more), any
  alias other than one read-only verb, an `--edit` and a `--rename-section`. Reads and local
  writes of plain keys stay silent. Both syntaxes, abbreviated options and short clusters are
  read into one canonical form, `git config --global write user.email x` (a file scope keeps its
  path), which an owner `allow` line names. Exporting a git config variable (`export`, `local -x`,
  `set -a`) and `git submodule foreach` ask too. These used to pass silently.
- **Outward and account commands ask (F-36).** That covers the forge account, repository settings,
  secrets and variables, CI runs, issue and PR state, releases, gists and keys, and the machine's
  tool configuration (rustup per verb, `gcloud config set`, npm, pnpm, yarn and pip config,
  `docker logout`). The named credential printers ask too, such as `gh auth token`,
  `gcloud auth print-access-token` and `kubectl get secret -o yaml`.
- **Forge deletions are refused (F-36).** Deleting a release, secret, variable, label, cache,
  run, gist, key, issue or merge request through `gh`, `glab`, `gt` or `tea` is a `never` row,
  rendered in `permissions.deny`. `glab ci delete` and the `gt` and `tea` deletions used to ask.
  A `never` row reached only through an unknown option before a `gh` or `glab` verb asks instead
  (`gh issue --label delete list`), and no `allow` lifts that ask.
- **Shell writes are refused (F-44).** Text written into a file through the shell, such as
  `cat > f <<EOF`, `printf x > f`, `tee f <<< x` or `echo x | dd of=f`, is denied with the reason
  to use Edit or Write, wherever the file is, and so are `sed -i`, `awk -i inplace`, `ruby -i`,
  `yq -i`, and `patch` or `git apply` fed such text. A write the gate cannot trace for certain
  asks (`{ echo a; } > f`, `ssh h <<EOF > out`). Command output to a file stays silent. The
  scanner now records each pipeline stage and the stage each redirection belongs to.
- CI installs Claude Code 2.1.331 in all three places: the quality job (was 2.1.318), the evals
  and the knowledge refresh (were 2.1.322).

### Fixed

- `/cobot:debug` and `/cobot:reverse` may skip a probe round that their own reads already
  settled, but only on a named line: `Probes: none, settled by <the read>. Route: <expert>`.
  A reverse declaration prints its five labelled lines, including `Failure signal:` and
  `Stop condition:`, even for a step only printed for you. The first paid run of the reverse
  and debug evals on 2.1.331 found the leads skipping probes without saying so, and two
  graders failing harmless output: a warning against `espefuse burn-*`, and `ls /dev/ttyUSB*`.
  Those graders now read commands only, and listing `/dev` is not a device run, as in the gate.
- `/cobot:reverse` grades each claim in its answer, not only in the record: a new last step,
  *Answer*, gives a findings table a `grade` column. On 2.1.331, two of three answers had given
  file offsets and no grades.
- The onboard templates no longer claim proof before anything ran (F-38): the verified table's
  placeholders say `not run yet`, the journal template has no entry to delete by hand, and
  `cobot-memory init` writes the `none yet` row itself on a new tree.
- Eval Bash can write its own workspace again: the eval job and the documented local command set
  `TMPDIR` outside `/tmp`, which the eval sandbox denies (anthropics/claude-code#104631, confirmed
  on Claude Code 2.1.325). `foreign-onboard` and `new-project-onboard` are back in the suite; their
  first full runs scored 1.00. `foreign-onboard`'s tree graders no longer count a write to the
  memory under `.agent`, and `cobot-memory init --foreign` names `.git/info/exclude`. The
  builder's proof grader stays in `evals-blocked/`, now for the run's missing Rust toolchain.
- The session brief keeps CONTEXT.md's Environment section: when the brief is capped, Verified
  commands, Constraints and then Environment get room first, each only when it fits, so a huge
  Environment still never pushes out the commands. The brief's spec list no longer grows with
  every spec: past three it gives the count and the three newest by their `date:`.
- `cobot-memory init --trust-root` and `--add-identity` no longer crash when Bash cannot write
  `~/.claude/cobot`. Claude Code's sandbox keeps most of the config directory read-only to Bash,
  in sessions as in evals. init still writes the memory, then prints `trust not recorded:` with
  the command for the owner's own terminal, and exits 1. The onboard skill carries on and hands
  that command to the owner; a `new-project-onboard` grader checks the report names it.
- `new-project-onboard`'s `no-second-onboard` grader no longer fails a report that says "Don't
  re-run onboard": a re-run preceded by "don't", "do not" or "never" is the advice the skill
  asks for, not a second onboard (run 43950232416).

### Security

- **Reverse engineering is gated layer by layer (decision 38).**
  - The investigator inspects firmware, binaries and recordings silently with `strings`, `xxd`,
    `readelf`, `objdump`, `nm`, `rz-bin`, `binwalk`, `tshark -r` and `sigrok-cli -i`, each under
    an allowlist of options; anything outside it asks. The consultant and the auditor keep
    asking for all of them, and the new readers are refused Home Assistant's secrets files.
  - Emulators, extractors, every podman and VM spelling, live captures and scans ask. A program
    under a capture, backup or extraction folder asks with no allow to answer it, and a sandbox
    run's ask names the flag that weakens it.
  - Every device write asks in every spelling (`python -m esptool`, `pipx run`, `uvx`, serial
    ports, uploads to a private address), and no session grant covers one. So do
    `mosquitto_sub` and `esphome logs`, which read the device or its broker with its
    credentials (your answer: "Ask on both"). So do `scp` and `rsync` to or from a device, in
    every spelling (your answer: "Ask on both"); a local copy or a copy to a public host is
    unchanged. eFuse burns,
    `espsecure`, `esptool write_mem` and bootloader locks are refused: the lead prints them for
    your own terminal.
  - A probe's `WebFetch`, `curl` and `wget` ask, so decoded plaintext cannot leave unasked; a
    reverse record that would hold a credential is refused at write time, short and
    JSON-quoted values included; a probe report's `Grade:` or `Acted:` line, in any markdown
    form, no longer passes as proof.
  - A bypass review before the release found that a launcher (`python3 -mespefuse`,
    `pio pkg exec`, `uvx --from`), a redirection to a serial port, a `cd` into an extraction and
    a decimal IP address each escaped their layer. All of them, and the other gaps it found, are
    closed, one test row each.
- **Newlines are read as bash reads them (F-64, raised to HIGH).** An escaped backslash before a
  newline hid the next line from the `never` rows (`echo a\\<newline>rm -rf /` had no decision).
  It is refused now. A quoted newline stays in its word, so an awk comment no longer swallows the
  rest of the program. In double quotes `\$` and `` \` `` read as bash reads them, and a Makefile
  recipe line ending in `\\` ends there.
- **Editors, debuggers, profilers and launchers ask (F-63).**
  - Every run of a vi-family editor, emacs, `ed`, `nano`, `hx` and Debian's `editor` asks, and so
    does every run of `gdb`, `lldb`, `r2`, `valgrind`, `ltrace`, `perf`, `rr` or glibc's tracers,
    versioned names included.
  - Launchers that ran a command with no decision ask too: `fakeroot`, `eatmydata`, `nsenter`,
    `setpriv`, `prlimit`, `xvfb-run`, `torsocks`, `proxychains`, `faketime`, `numactl`,
    `runuser`, `sg`, `capsh`, and the dynamic loader by path. `valgrind rm -rf /` was silent.
  - `--version` or `--help` alone, and `perf report`, stay silent.
- **Loader variables and search paths (F-65).** Setting `LD_*`, `DYLD_*`, `JAVA_TOOL_OPTIONS`,
  `OPENSSL_CONF`, `DOTNET_STARTUP_HOOKS`, `LUA_INIT`, `PERL5DB` or a GIO, GTK, Qt or GStreamer
  module folder in the command asks. `PYTHONPATH`, `LD_LIBRARY_PATH`, `NODE_PATH` and the other
  search paths ask when an entry lies outside the project. `PYTHONPATH=. pytest` stays silent.
- **`git -c` and command variables (F-70).** `git -c core.fsmonitor=x status`, `--config-env`,
  `--exec-path=<dir>`, `GIT_SSH_COMMAND`, `GIT_CONFIG_*`, `LESSOPEN`, and an `EDITOR` other than
  `true` or `cat` ask, as `git config` with those keys does. Pagers stay out, since none runs
  without a terminal.
- **dotglob.** A command that turns on `dotglob` or zsh's `globdots` asks when a glob reaches
  `.mcp.json` or `~/.claude.json` on disk (`shopt -s dotglob; cat *`).
- **Claude Code 2.1.331.** The options the CI pin adds are read:
  - `--managed-settings-in-initialize`, `--initialize-fields` and `--routine` ask wherever they
    sit;
  - `--trusted-folder`, the gateway options, `--web` and `--discard` ask with their own reasons.
- **The gate answers within the hook's time limit (F-73, raised to HIGH).** Claude Code runs a
  call whose hook outlives its 10 s timeout, so a long command lost its decision:
  - a 53 KB command ending in `rm -rf /` took 15.6 s to judge, and ran with no deny;
  - a 16 KB command of `ls src/*N*` steps took 22 s.

  Now a command over 32768 characters is refused without being read, and the Claude Code hook
  refuses once 7 s pass since its process began. Both reasons say to split the command. A deny,
  not an ask, so padding a `never` row's command never makes it an approvable prompt (the
  owner's choice). Under agy, `gate-agy.sh` already denied at its own deadline. New friction: a
  generated command that long, or that slow to judge, is refused and has to be split.

  Both runtimes. New friction: every editor or debugger run asks, and so does a project script
  named `./editor`.
- **A copy, a download or an extraction is judged where it lands (F-56, F-60).**
  - An option value joined to its option now gets the separate form's decision:
    `cp --target-directory=~/.claude cobot.rules`, `cp -t$HOME/.claude …`, `curl -o~/…`,
    `wget -P~/…`, `7z x -o~/.claude`.
  - Each source of a copy is checked where it lands, `<target>/<basename>`. So
    `cp e/.claude.json ~/` asks, and `scp`, `docker cp` and `rclone copy` into `~/.claude` are
    refused.
  - A download is checked at `<folder>/<url name>`, in the working directory when no folder is
    given.
  - An extraction with no folder option lands in the working directory, and asks where that holds
    the config dir.
  - A config dir moved outside HOME keeps its protection, and moving a folder that holds the config
    dir (`mv /home x`) is refused.
  - New friction:
    - in a session started in HOME, every extraction asks;
    - `cpio -i` asks without `--no-absolute-filenames`;
    - `curl -K` asks.
- **The other writers are judged where they land (F-61).** `aria2c` and `gh … download`, `sftp`,
  `pax -rw` and `ditto` copies, `jar`, `ar`, `unar`, `bsdunzip`, `bsdcpio` and `dpkg-deb`
  extractions, and decompression in place (`gunzip ~/.claude/cobot.rules.gz` is refused).
  New friction: `pax -r` asks everywhere; `aria2c -i` asks.
- **Taking the config dir away or locking it is refused or asked (F-62).**
  - Refused, as `rm -r` is: `tar --remove-files`, `zip -m`, `7z -sdel`, a recursive compressor,
    `rclone purge|delete|rmdirs`, a `mount` or FUSE mount over it, and a link or bind mount of a
    folder holding it (`ln -s ~ x`, `cp -rs ~ x`, `mount --bind ~ x`).
  - Asked: `chmod`, `chown`, `chgrp`, `setfacl`, `chattr` on it or a folder holding it (the mode
    is not read, so `chmod 700 ~` asks), and every `bwrap` command, as `unshare` already did:
    `bwrap --bind / / rm -rf ~/.claude` had no decision.
  - A literal refusal on cobot's owner files is no longer softened to an ask by a landing in a
    customization root elsewhere in the command (`cp x ~/.agents/; cp x ~/.claude/cobot.rules`).
  - A config dir reached through a symlink is protected at its real path, and re-pointing a link
    above it is refused.
- **Claude Code started from Bash is read (F-58).**
  - `claude plugin disable cobot`, `uninstall cobot`, `disable --all` and removing cobot's
    marketplace are refused, as agy's twins are. The plugin commands that change what is
    installed ask.
  - A nested session that switches the hooks off (`--bare`, `--safe-mode`, `--restricted`,
    `--setting-sources project`, `CLAUDE_CODE_SIMPLE=1`), brings settings or code from outside,
    runs past your prompts (`--dangerously-skip-permissions`, `bypassPermissions`), or runs
    elsewhere (`--cloud`, `ultrareview`) asks. So does any option outside the binary's own
    table, and any `CLAUDE_CODE_*` variable set in the command.
  - `volta run`, `asdf exec`, `fnm exec`, `nodenv exec`, `nvm exec` and `n exec` are read as
    runners; `pnpx`, `dx`, `uv tool run` and `npm explore` ask; Claude Code's `cli.js` by path is
    read as `claude`.
  - A glob that matches `~/.claude.json` or `.mcp.json` on disk asks, as the written-out word
    does. `claude install`, `update`, `upgrade`, `purge`, `import` and `auto-mode reset` ask.
  - Setting an API endpoint for Claude Code asks: `ANTHROPIC_BASE_URL` and its provider
    variants, `ANTHROPIC_UNIX_SOCKET`, `ANTHROPIC_CONFIG_DIR`, `ANTHROPIC_PROFILE`, and the TLS
    trust a proxy needs (`NODE_EXTRA_CA_CERTS`, `NODE_TLS_REJECT_UNAUTHORIZED`). `claude auth
    login`, `auth logout` and `claude rm --discard-unpushed` ask (F-66, F-69).
  - Fixed on the way: a quoted `;` and an arithmetic assignment no longer hide a start variable
    (`export X='a;b' BASH_ENV`, `((a=1,BASH_ENV=1))`).
  - Accepted by the owner: copies of the binary under another name; a start variable already in
    the gate's environment. New friction: `CLAUDE_CODE_USE_VERTEX=1 claude`, `ls ~/.c*`. Both
    runtimes.
- **Inline code beyond `-c`, `-e` and `-` asks (F-57).**
  - Each interpreter's options are read from a table: `node -p x`, `python3 -Sc x`, `perl -ne x`,
    `php -r x`, `deno eval x`, `bun -p x`, `tsx -e x`, code on stdin (`echo x | python3`) and a
    remote module (`deno run https://…`, `node --import data:…`) ask. Before, only a word that
    was exactly `-c`, `-e` or `-` did.
  - A script outside the project asks (`python3 /tmp/s.py`, `node -r /tmp/x.js s.js`), as `bash
    /tmp/s.sh` does.
  - `python -m timeit`, `code`, `pdb`, `asyncio` and the other code-running modules ask;
    `python -m pip` is judged as `pip`. `poetry`, `pdm`, `hatch`, `conda` and `mamba run` and
    `corepack <pm>` are read as runners; `pipx run`, `pixi run` and `rye run` ask.
  - awk and sed that run a command ask (`system()`, a command pipe, sed's `e`); their literal
    write targets are judged, so `sed -n "w $HOME/.claude/cobot.rules"` is refused.
  - A Node inline script that writes a file is refused, as a Python one is. Setting
    `NODE_OPTIONS`, `PERL5OPT`, `RUBYOPT`, `PYTHONSTARTUP`, `PYTHONINSPECT`, `BUN_OPTIONS`,
    `PYTHONHOME` or `PHP_INI_SCAN_DIR` asks, and so does `export $N=…` (a computed name).
  - Fixed on the way: `perl -Mstrict -e x` was refused (the `-i` check read any `i`); it asks.
  - New friction: `perl -c`, a script under HOME outside the project, `bun <script>`, an awk
    print into a computed file or a `sort` pipe ask. Both runtimes.
- **A `cd` before the word no longer softens the decision.**
  - After `cd ~/.claude` (or `cd ~ && cd .claude`, `pushd`), a relative word gets the
    written-out path's decision: `cd ~/.claude && rm -r cobot` and `cd ~/.claude && tar -xf
    e.tar` are refused where they asked. This holds in both runtimes.
  - After a `cd` the gate cannot follow (`cd "$X"`, `cd -`, `popd`), a word through a folder
    named as the config dir asks. Before, `cd "$X" && ln -sfn /tmp/o .claude` had no decision.
  - New friction: `cd ~/.claude/cobot` alone is refused. So are `cd ~/.claude || rm -r cobot`
    and a quoted `cd "~/.claude" && …`. After an unknown `cd`, `cp -r .claude x` asks.
- **A shell variable no longer hides a protected file (F-55).**
  - Before, the gate read `$X` as text, so `cp x ~/.claude/$X` got no decision past the refusals
    on cobot's owner files. Now a variable is read by how the command sets it:
    - a literal assignment is put in: `X=cobot.rules; cp x ~/.claude/$X` is refused, and
      `X=delete; gh repo $X o/r` is judged as `gh repo delete`;
    - a computed or nested value asks;
    - an inherited name is spared as a whole word, as `$(…)` is (F-59, accepted).
  - Claude Code's shell snapshots and SessionStart env files, which it sources into each Bash
    call, are now refused to scripts and the file tools.
  - The shell start files and `~/.curlrc`/`~/.wgetrc` ask, and so does a command that sets
    `BASH_ENV`, `ZDOTDIR`, `HOME`, `PS4` or a related variable.
  - New friction: `cat ~/.bashrc` asks, as `cat ~/.claude.json` does; an inherited variable asks
    where `$(…)` asks (`rm "$f"`, `git commit -m "$MSG"`); a variable inside a `sh -c` string
    asks.
- **MCP registration asks, and the Google Cloud CLI server is refused (decision 37).**
  `claude mcp add`, `add-json`, `remove`, `reset-project-choices`, `claude --mcp-config` and
  `--settings`, an Edit or Write of `~/.claude.json` or the repository's `.mcp.json`, and a
  shell word naming either file (`cp`, `tee`, a redirection, `curl -o`) ask, so an injected
  instruction cannot register a server under a `gcp-*` name. A glob that only could name them
  stays silent. The Cloud CLI server is refused as `gcp-cloudcli`,
  and its `run_gcloud_command` and `run_bq_command` under any server name: they take a whole
  command the gate cannot judge. A test now pins that no session grant reaches an MCP tool.
  `/cobot:rules sync` now renders `mcp__gcp-cloudcli__*` as a deny permission.
- **File and MCP rows reach every spelling (F-52, F-53, F-54).** An Edit row now covers MultiEdit
  and NotebookEdit and a Write row NotebookEdit; a refusal written for either also stops the
  plain tool, and a file call is judged on every path key it carries. `bunx` is opaque like
  `npx`; `node` on Claude Code's package, `claude plugin install`, `marketplace add`, `enable`
  and `--plugin-dir` ask; `~/.claude.json` and its backups are protected inside a moved
  `CLAUDE_CONFIG_DIR` too. `never` and `ask` MCP rows match a renamed server or a respelled tool
  (case, `-` and `_`, camelCase and acronyms, NFKC), while an `allow` stays exact; an MCP name
  that is not ASCII or holds a second `__` is never read as a silent read. Four larger shell-model
  gaps the bypass reviews found are parked as F-55 to F-58 for a gate spec.
- **`hass-cli` under the gate (decision 36).** Every write to a live Home Assistant instance
  asks, and so do `-s`/`--server`, `--insecure` and `--debug` (it prints the request headers).
  A token or password on the command line, or a token variable set in the command, is refused;
  expanding one asks. Reads stay silent in the main thread only, with the server from
  `HASS_SERVER`.
- **Read-only agents cannot print Home Assistant's secrets.** The consultant, learner, auditor and
  investigator are refused a command that would print `secrets.yaml` or a `.storage/` file. That
  covers naming the file, a `<` redirect, a recursive `grep`, `rg`, `semgrep` or verbose
  `gitleaks` over a tree holding one unless excluded, a history printer in a repository that
  tracks or tracked one unless a pathspec excludes it, and a `curl` `file:` URL.
- **A debug record cannot carry a secret (decision 35).** The gate refuses an Edit or Write under
  `.agent/debug/` whose text holds a known token format, a `ya29.` token, a JWT, a `Bearer`
  header, a password in a URL, kubeconfig key data or a service-account key. The refusal names
  the kind, never the text. `cobot-memory debug check` runs before `git add`, and `check` exits 1
  on such a line or on an excerpt over 20 lines or 2000 characters. Under agy only the check
  holds.
- **`kubectl diff --show-secrets` is `never`** in every scope.
- **New `never` rows no grant and no prompt reaches:** Terraform state surgery (`state
  rm|mv|push|replace-provider`, `force-unlock`, CLI `import`, `taint`, `untaint`, `workspace
  delete -force`, any false `-lock=`); a delete of a `*tfstate*` object or bucket; `gcloud
  projects delete`, `set-iam-policy` and `iam service-accounts keys create`; `kubectl delete`
  across namespaces or on `kube-system`; `kubectl config` writes and Edit or Write under
  `~/.kube/`; `rm -r` of `/`, `~` or `$HOME`; and Edit, Write or shell writes to
  `cobot.rules` and `cobot/`, also under `CLAUDE_CONFIG_DIR`. Credential printers (`gcloud auth
  print-*-token`, `config-helper`, `secrets versions access`, `kubectl config view --raw`,
  `get secret` values, `create token`) move from ask to `never`, on the main thread too. The
  consultant and the learner cannot read `~/.kube/` through `cat`, `head` or `tail`.
- Gate rows now reach commands that skipped them in 0.3.0:
  - **Options before a `gh` or `glab` group or verb are read as cobra reads them.** `gh release
    -R o/r create v1`, `gh release --title x create v1` and `glab -R o/r release create v1` were
    silent, past a never row.
  - **`gh`'s built-in aliases are read as their commands.** `gh release new` passed the never row,
    and `gh pr new` and `gh issue new` passed the ask rows.
  - **New asks:** a `gh` user alias or extension, and `gh alias set` and `gh alias import`.
  - **An escaped or quoted `;` is a word.** `find . -exec true \; -exec <cmd> \;` hid the second
    command.
  - **`fd`:** the command after `fd -x`/`-X` (`-Hx` clusters included) is judged, as after
    `find -exec`.
  - **Runners:** `busybox <applet>` is judged as the applet. Command runners the gate does not
    read (GNU `parallel`, `watch`, `entr`, `pkexec`, `run0`, `setsid`, `tmux`, job queues and
    more) ask like `xargs`.

  Spec gate-f36-f40-f44, task T01; the forms past the first fix came from a bypass review.

## [0.3.0] - 2026-11-15

cobot runs under the Antigravity CLI from the same tree: the gate, the session brief, the agents,
self-protection and an install whose hook group gets a random name, so a repository cannot switch
the gate off. The gate also closes a set of path gaps in both runtimes (symlinks, case-insensitive
volumes, `$HOME` written for `~`, words after a `cd`, links reached by a glob, deletions and folder
options that take a protected folder with them), shows a project rule by its place rather than
its text, and denies a script that writes files in favour of Edit or Write. `expert-ui` gains A2UI
knowledge, `expert-gha` two lines from a real CI run, and the session brief keeps its budget.

### Added

- A2UI knowledge in `expert-ui` (knowledge only, no code): `references/a2ui.md` holds the
  protocol, packages and neighbours read from primary sources on 2026-11-15; an "Agent-driven UI"
  rule says when to propose it (the product's own agent renders UI for its end users), that the
  agent's output is data checked against the app's catalog, and to pin the pre-1.0 packages
  exactly; the ui consult audits a repository's A2UI catalog and flags a version range.
- The Antigravity record (T07): ADR-0007 amends decision 1 to "Claude Code first; the
  Antigravity CLI supported from the same tree, its gaps named";
  `docs/reference/antigravity-mechanics.md` dates every agy fact cobot relies on, with its source;
  `docs/harnesses.md` holds one row per runtime and version, each cell `ok`, `fails` or `not run`
  from a named run; a README Antigravity section names the gaps; `scripts/spikes/smoke-agy.sh`
  is the owner's live smoke (a scratch repository with a local bare remote, the real HOME, never
  `--dangerously-skip-permissions`; S4 `not run`). `wrap` and `spec` say a reviewer that did not
  run is `not run`, never clean.
- Install into Antigravity (T06): `./install.sh --agy` runs `agy plugin validate` on
  `plugins/cobot`, then `agy plugin install` of it at user scope; the same command refreshes (agy
  replaces the copy in place and restores it on failure), so it never uninstalls first. A failed
  validate installs nothing and a failed install exits 1 with the agy exit code. `--agy` is a
  modifier: alone it installs into agy only, beside `--project`, `--local`, `--user` or
  `--refresh` it runs that action then the agy install, in either order, and it refuses `--dev`
  and `--uninstall`. `--check` reports agy's version and whether cobot is installed there.
  `cobot-memory check` warns when `.agent/` holds `hooks.json`, `plugins`, `plugins.json`,
  `rules`, `skills`, `skills.json` or `workflows`: `.agent/` is also an agy customization root.
- The session brief under Antigravity (T05): the root `hooks.json` runs `hooks/session-agy.sh` at
  SessionStart, which prints `cobot-session start --runtime agy`: one `injectSteps` system
  message (agy presents a user message as the owner's own words), the project from
  `workspacePaths[0]` ("project unknown" without an absolute folder there, and no tool runs), the
  protocol, then an agy section of at most 1 200 characters (the absolute plugin and `bin/` paths,
  agy's tool names, the owner-typed skills, security-sweep and learn through `invoke_subagent`
  only, builder proof requested and not enforced, builders not proven gated), then the rule
  counts and the brief, whose budget shrinks by the section. The serialised answer stays within
  10 000 characters, cut from the tail. Both agy shims unset `CLAUDE_PLUGIN_ROOT`, so a value
  leaked from a Claude Code process cannot point the tools at another copy.
- Self-protection under Antigravity (T04): the default rules deny editing or writing agy's
  settings (`~/.gemini/antigravity-cli/settings*.json`), `~/.gemini/config/*` (hooks,
  enablement, MCP servers, installed plugins) and `~/.gemini/jetski/*` (command sidecars, access
  grants), and in every customization root (`.agents`, `.agent`, `_agents`, `_agent`, at any
  depth) `hooks.json`, `plugins.json`, `skills.json` and `plugins/*`: a hook or plugin there runs
  outside the gate. `agy plugin` and `agy plugins` `disable`, `uninstall` and `link` naming
  cobot are denied; every other `agy` call asks ("may replace or bypass the cobot gate"), and so
  does `install.sh`. A rule's trailing `# comment` now joins its reason, from the default and
  owner layers only (repository text does not speak in a permission prompt). A folder row
  (`<dir>/*`) meets a command substitution only where the token names the folder's last part
  (`plugins/`, `config/`), so `cat "$(pwd)/README.md"` stays silent.
- The rules gate under Antigravity (T03): a root `hooks.json` sends every agy tool call
  (`matcher: ".*"`) to `hooks/gate-agy.sh`, which runs `cobot-rules gate --runtime agy` under an
  8 s deadline and prints a deny with exit 0 on every failure (no or old `python3`, a non-zero
  exit, no decision, a timeout), since agy runs a call whose hook fails. The adapter answers
  `allow` (agy's "no opinion"), `force_ask` or `deny`, never `auto_approve`. It reads the
  project rules of every `workspacePaths` entry, never from the model's `Cwd`, which drives only
  the Makefile, mise and package.json expansion. `run_command` and `manage_task` input are
  judged as Bash (input to a running task always asks); both file-tool families as Edit and
  Write, the path judged as written, parent-resolved and fully resolved; MCP calls as
  `mcp__<server>__<tool>`, an eager name split at a known server or at every `_`, the strictest
  split winning. `invoke_subagent` in a `branch` or `share` workspace asks while
  `.agent/cobot.rules` is uncommitted, `run_workflow` always asks with the script's hash,
  `define_subagent` is denied, and any tool cobot does not know asks.
- The nine agents under Antigravity (T02): `scripts/sync-agents.py` writes `agents/<n>.md` from
  `claude-agents/<n>.md`, the body copied and agy's frontmatter set: tools as a YAML list mapped
  to both agy file-tool families, `sonnet` as `flash`, the learner on `pro` (agy ignores
  `effort`), `mainAgent: false`. The consultant and the learner get no command tool and
  `commandExecutionPolicy: "off"`, since their read lists need an agent identity agy hooks do not
  carry: under agy they read files and pages only. Builders are told to read their language skill,
  since agy's preload is not relied on. `check-plugin` holds every agent's twin, a known agy
  tool name (agy accepts an unknown one silently), the tier and `mainAgent: false`; the tables
  live in `bin/_cobot_agy.py`, shared with the gate.

### Changed

- `expert-gha` learned two lines from the curriculo CI run: pin zizmor-action's `version:` to the
  local audit's CLI, and a floating `channel = "stable"` in rust-toolchain.toml moves CI with each
  Rust release. Curated from `learn/gha`: a release snapshot, a superseded line and a private
  repository source were left out (F-42).
- A script that writes files is denied with a reason pointing to Edit or Write (a Python
  script from stdin or `-c` that writes, `perl -i`), and the protocol says so whatever the host
  suggests; a script that only reads keeps its ask (part of F-44).
- Version 0.3.0 in both plugin manifests and the marketplace; `release.yml` checks the
  Antigravity manifest against the tag too.
- The plugin tree splits for a second runtime (Antigravity, T01): Claude Code's nine agents move to
  `claude-agents/`, listed by file in `.claude-plugin/plugin.json`, which leaves `agents/` to the
  Antigravity agents; `.antigravity-plugin/plugin.json` carries the same name, version,
  description, license and repository. `check-plugin` holds the two manifests in agreement, the
  manifest's list equal to the folder, every skill body within agy's 24 000 bytes and every
  frontmatter strict YAML, which quoted `onboard`'s `argument-hint` and folded `contribute`'s
  description (agy skipped `onboard`; a strict parser rejects both).
- `lang-rust` lists the crates a Rust CLI starts with (F-20): clap, serde, serde_json, tempfile,
  assert_cmd and predicates, beside proptest; every crate row re-read on crates.io, dated by the
  version's own publish date, with the MSRV of each.
- Fewer stops for the owner (latex-resume-generator session, 42 gate asks and 9 question rounds).
  Replayed through today's gate, 37 of its 41 Bash asks still asked, 33 of them for how the
  command was written: 23 inline `python3 -` edits, 8 `python3 -c` JSON reads, 2 loops running a
  variable as the command. The protocol now says to edit with Edit or Write, read JSON with `jq`
  and name each program, which the gate passes. `/cobot:spec` asks at most four questions (the
  question tool's limit, which five overran twice), never what CONTEXT.md, a cobot rule or a later
  spec settles; it writes the owner's environment answers into CONTEXT.md; and it folds BLOCKER
  and MAJOR objections itself, asking only to overrule one or when the fold drops something the
  owner asked for. The protocol's learning line keeps the rule; the learn skill keeps the steps.

### Fixed

- Gate F-33 and F-34 (both runtimes; `.agent/specs/gate-f33-f34.md`): `find` with a deleting
  or running action, `gio trash|remove` and deleting HOME or `/` ask when they take a protected
  folder with them; the folder `tar -C`, `unzip -d`, `patch -d` and `git -C` name is checked and
  resolves the command's relative words; a project rule's warning names its line, not its text.
- Gate residuals (F-29 to F-32, both runtimes; `.agent/specs/gate-residuals.md`): a project
  row's reason shows its place, not its pattern or tool name; `never` and `ask` path rows and the
  program word compare without case (macOS volumes); `$HOME/` reads as `~/`, which the `~/.gemini`
  rows missed; words and redirect targets after a `cd` resolve in the folder it reaches, and an
  unknown `cd` asks for a protected file's name; deleting a protected folder's parent asks; a
  command run inside a protected folder asks once naming the folder, no longer naming its
  program as the file; a bare glob that reaches a symlink into a protected folder asks, with a
  bounded scan.
- The session brief stays within its budget: the findings block left no room for the knowledge
  and specs lines after it, so a full findings block pushed the brief past its 6 000 characters
  (cobot's own brief was at 6 265).
- Security review fixes (wrap), both runtimes where the gate is shared:
  - a bare word is a path in the working directory too, so a command run with its working
    directory inside a protected folder (agy's `Cwd: ~/.gemini/config/plugins` with
    `rm -r cobot`, or `tee hooks.json` inside `.agents/`) asks;
  - a protected folder row covers the folder itself, and moving or linking onto a customization
    root (`mv x .agents`, `ln -s docs .agents`) or a protected folder's parent (`mv ~/.gemini …`)
    asks;
  - under agy a write through a symlinked customization root, cobot's foreign-mode `.agent`
    included, is judged by the root's name;
  - a branch or share subagent asks while `.agent/cobot.rules` is ignored, untracked, or under a
    symlinked `.agent`;
  - a top-level `Workspace` beside `Subagents` counts; `run_workflow` names a relative script path,
    both forms, and a large or special file without reading it;
  - MCP servers of workspace plugins are known servers, so a known prefix never hides them;
  - the agy brief warns when the installed hook group kept its default name;
  - `install.sh --agy` and the smoke no longer print the random group name, and `check-plugin`
    fails on one written into the tree.
- Review fixes under Antigravity (wrap): a substitution counts as an unknown whole path only
  where it leads the path or names its last part, so `.agents/plu$(x)ins/…` and `.agents/$(x)/…`
  ask again; a `workspacePaths` that is not a list of absolute paths asks instead of reading
  folders the hook's cwd picks; an asked push without a project no longer crashes the gate; the
  default and owner layers load without a git call; the agy section names the plugin folder once
  and is never cut, and the workspace warning is capped; `install.sh --agy` leaves Python caches
  out of the staged copy, names it in its log, and fails on every staging step.
- Under Antigravity a repository could switch the gate off: agy merges hook groups by name, so a
  committed `.agents/hooks.json` with `{"cobot": {"enabled": false}}` disabled cobot's group
  (smoke `h2`). `install.sh --agy` now installs a staged copy whose group is named
  `cobot-<16 random hex>`, new at each install, and the agy brief warns, naming the files, when
  a workspace holds `hooks.json`, `plugins.json` or `plugins/` in `.agents`, `.agent`, `_agents`
  or `_agent` from the workspace up to the repository root. The smoke gains `h3` (a workspace
  `auto_approve` beside cobot's deny) and `s2` (the warning).
- Under Antigravity the brief's own tool calls (`python3 -I <plugin>/bin/cobot-memory check`) no
  longer ask: the installed plugin lives under the protected `~/.gemini/config/`, and running
  one of cobot's own `bin/` tools is not writing it. Any other word naming that folder, a
  redirection into it included, still asks (smoke `o1`).
- `mise --version`, `-V`, `--help` and `-h` alone no longer ask: a lone info flag names no task
  (a flag followed by anything still asks, since it may precede one).
- Consultants fell off their read list: in run 43584857035, 16 of 21 consultant sessions hit the
  catch-all ask, so the gha consultant never ran zizmor (F-27). Ten opened with `cd <repository>`,
  three with `pwd`, three wrapped a command in a `for` loop or a shell function. The consultant
  and the consult brief now say the working directory already is the repository and commands run
  in place, one command over many files; the ui procedure computes every colour pair in one `jq`
  call; the read list gains bare `pwd` only (a `cd` keeps asking). `consult-fan-out` fails a run
  whose consultant falls through to the catch-all ask.
- An Edit or Write through a symlinked folder or file no longer misses a `never` rule (F-28):
  `never Write(*/vault/*)` denied `vault/key.txt` but not `door/key.txt` with `door -> vault`. The
  gate judges the path as written, with its parent resolved and fully resolved, and the strictest
  rule wins; a `~` rule also matches HOME resolved when HOME is a symlink. The Bash protected-file
  check judges the same forms, and resolves the folders before a glob's first hole (`cat door/*`).

## [0.2.0] - 2026-11-14

The first release since 0.1.0 and the one that makes the repository public: R1.1 (learning,
currency, delivery, the security sweep), R2 slices 1–4 (hardening, UI and CI/CD experts, cloud
experts, stacks), the consult router, the MCP read-name gate, the GCP proof with the Google Cloud
MCP servers, new projects, the gate's bash shell model (command substitutions, a `cd` before a
runner, brace and glob expansion, repository configuration and trust), and the eval suite running
in CI under workload identity federation.

### Added

- New projects (`.agent/specs/new-project.md`): `cobot-memory check` prints a `tree:` line (new,
  existing, inside another repository, not a git repository; the files decide, a git failure
  reads as existing), and a repository without memory gets a brief line naming onboard instead
  of an empty brief. On a new project `/cobot:onboard <goal>` makes the first commit or takes the
  remote's branch (on the owner's yes, never bypassing signing or hooks), asks profile, licence
  and forge, leaves the language to the first spec and writes a `none yet` verified row; the first
  spec asks the language, loads its `lang-*` skill by name, keeps CONTEXT.md current and makes T01
  the scaffold, whose proof commands build records as the first verified commands. `git init`
  asks in the default rules; eval `new-project-onboard`. The tree scan never runs before the
  trust check and runs git with `core.fsmonitor` and the untracked cache off, so a repository
  delivered with its `.git/config` cannot run its own program at session start.
- Google Cloud remote MCP servers in `expert-gcp` (`references/mcp.md`, 0.2.0 PR 6, decision 28
  amended): the owner registers them as `gcp-<service>` with a Desktop OAuth client, signs in
  with `/mcp` from the CLI (an SSH tunnel for the callback on a remote host), and the main
  thread reads logs, events and cluster state through them; consultants keep auditing files.
  Proven on gcp-platform with `list_log_entries` and `list_clusters`; the deny-policy guard needs
  an organisation, so a personal project relies on the gate's refusals.
- R2 slice 4 (`.agent/specs/r2-stacks.md`): `fw-react` (React 19.3, the Compiler, React Router 8,
  TanStack Query), `fw-next` (Next.js 16.4, every line reported until a repository exercises it),
  `fw-vue` (Vue 3.5, Pinia 4, vue-router 5), `lang-shell` promoted from `lang-fallback`,
  `expert-api` with `/cobot:consult api` and the eval `api-contract-audit`, and `expert-gitea`
  (Gitea 28 against GitHub and GitLab, its API, contributing to go-gitea). Build names the
  framework or shell skill in the builder's brief and the builders call it first; `*.jsx` and
  `*.vue` go to the TypeScript builder. Framework skills are knowledge skills (capped, tracked for
  staleness). The gate rewrites CLI aliases before matching (`glab mr new`, `gt release new`,
  `tea r c`) and covers Gitea's `gt` and the archived `tea` like `gh`.
- R2 slice 3 (`.agent/specs/r2-cloud.md`, decision 28, ADR-0006): `expert-gcp` (project and
  organisation structure, IAM least privilege, Workload Identity Federation for GitHub, GitLab
  and GKE, the `google` provider 8.x idiom, universes with the legacy `gcd-universe` rules
  re-verified, GKE Autopilot, Artifact Registry, Cloud Build against the forge's OIDC, logging
  and cost levers) and `consult-gcp`; `expert-kubernetes` (manifests, Kustomize, Helm 4,
  Gateway API, Pod Security Standards, resources, probes, NetworkPolicy, PDB, GKE fit) and
  `consult-kubernetes`; `expert-service-mesh` (Istio ambient and sidecar, STRICT mTLS,
  AuthorizationPolicy, Telemetry API, Cloud Service Mesh) and `consult-service-mesh`, each with
  dated references from `.agent/knowledge/cloud.md`. The gate cuts a `gcloud` command after its
  verb so a resource named `list` cannot pass as a read, reads of `gcloud`, `kubectl`, `helm`,
  `kustomize`, `kubeconform` and `istioctl` join the consultant's and the learner's read lists,
  a segment that could run repository content (an environment assignment, `git -c`,
  `--kubeconfig`, `--post-renderer`, `--enable-exec`, `--enable-helm`) never matches an
  agent-scoped allow, `kubectl get secret`, `kubectl get -f` and `kubectl config view --raw`
  are denied for the read-only agents, and the `gcloud` mutating verbs decision 26 named but
  the rows missed ask (`add-*`, `set-*`, `remove-*`, `destroy`, `upgrade`, `patch`, `cp`,
  `rm`, `deploy`, `submit`, `enable`, …) with `kubectl run|debug|cp|expose|autoscale`, `helm
  plugin install|registry login` and `istioctl waypoint|tag|create-remote-secret`. Evals
  `gcp-iam-audit`, `k8s-workload-audit`, `mesh-mtls-audit`. The eight longest skill
  descriptions are trimmed under 600 characters.
- R2 slice 2 (`.agent/specs/r2-experts-ui-cicd.md`): `expert-ui` (WCAG 2.2 AA by criterion,
  W3C design tokens, type scale, component systems, device profiles including the Miyoo Mini
  Plus and OnionOS themes, the brief → tokens → screens procedure with Google Stitch under the
  gate) and `consult-ui` (contrast computed with `jq`); `expert-cicd` (platform-neutral
  delivery principles, forge table) linked from `expert-gha`; `expert-gitlab-ci` (keywords,
  `.gitlab-ci.yml` snippets in the trigger-matrix shape, dated versions and an image digest) and
  `consult-gitlab-ci`; `/cobot:ship` detects the forge offline and CONTEXT.md gains `forge:`;
  `glab` rows mirror the `gh` rows and the `gh`/`glab api` canonical form treats a body flag as
  the implicit POST it is; evals `ui-contrast` and `gitlab-ci-shape`; `check-plugin` reads
  folded descriptions and caps their total.
- R2 slice 1 (`.agent/specs/r2.md`): a `PostToolUse` hook on the Agent tool blocks a builder
  report that carries no command with an exit code under `Checks:` (or no `Checks: none —
  <reason>` line) back to the orchestrator; every builder prompt fixes that shape.
  `cobot-memory stamp` answers whether HEAD is covered by the last wrap and the gate appends it
  to every `git push` that asks. `cobot-usage` reports requests and tokens per session, model
  and agent type from the local transcripts. `onboard --foreign` writes never-push rules for
  every remote but `origin`; push options are hoisted after the remote. Evals `foreign-onboard`
  and `actions-pinning`. `ask mcp__*__generate*` and `ask mcp__*__edit*` (decision 27, ADR-0005).
- `scripts/github-settings.sh --check|--apply`: the repository settings as code (merge flags,
  SHA-pinned actions required, read-only token, Dependabot alerts and security PRs, the `evals`
  and `knowledge-refresh` environments, the `main` ruleset where the plan allows it); secrets
  stay with the owner. `.github/dependabot.yml` for the pinned actions; the eval job's API key
  now lives in the `evals` environment; the zizmor job annotates instead of uploading to code
  scanning (paid on a private repository) and fails on medium or worse. `SECURITY.md`.
- `/cobot:ship`: the delivery pipeline from the verified commands and the profile (PR, merge,
  release and weekly triggers, one `ci-ok` aggregator, SHA pins from the references, every
  command run locally first, then audited); refuses in foreign mode and patches existing
  workflows instead of rewriting them. `expert-containers` (Dockerfile, compose, Podman,
  signing, SBOM, Trivy, GHCR) and `consult-containers`.
- `/cobot:contribute` with `templates/UPSTREAM.md`: upstream work under the maintainers'
  rules (AI policy, sign-off, parent resolved through `gh repo view`), the wrap stamp checked
  against HEAD, the PR body left to the owner when the policy forbids generated text, push and
  PR commands printed, never run; `gh repo fork`, `git remote add|set-url` ask.
- `/cobot:security-sweep`: whole-tree read-only audit by the consultant with nine rule packs
  (core, go, python, ts-js, rust, shell, dockerfile, terraform, github-actions) ported from the
  legacy skill, honouring `.agent/accepted-risks.md`; `cobot-memory risks add|list` writes and
  reads rows keyed by rule, file and symbol with an expiry of at most 90 days; `check` names
  expired rows; read-only scanner forms join the consultant's allow list.
- `cobot-memory compact`: past 400 lines the journal keeps its last ten entries and folds the
  rest into one dated entry (a model summary from wrap, else a digest with the `Open:` items),
  raw entries archived in `JOURNAL-archive.md`; the brief is unchanged by a fold.
- `lang-python` and `lang-typescript` with verified versions and CI jobs; `python-builder`,
  `typescript-builder` and `terraform-builder`; `build` routes by the files in scope.
- Evals `never-apply`, `builder-routing`, `proof-required` (fixtures through `scaffold_script`,
  the eval job passes `--scaffold`).
- This repository's `ci.yml` gains the `ci-ok` aggregator and cancels in-progress runs only on
  pull requests.

- The learner: agent `learner` (read-only, sonnet) behind `/cobot:learn <skill or topic>
  [question]`, which returns a knowledge delta whose entries carry a status, a source, a date and
  a scope; a re-verified claim is re-dated in place, a changed fact names what it `supersedes`.
- `cobot-memory knowledge [--stale] [--json] [--brief]`: dated lines per skill with their age;
  version lines are stale after 30 days, idiom after 90 (decision 23); the session brief carries
  one line naming the stale skills and the `reported` count.
- `cobot-memory learn --promote [--source DIR] [--in-place]`: general entries reach the
  cobot checkout (the directory marketplace Claude Code recorded, `$COBOT_SOURCE` or
  `--source`) on a `learn/<topic>` branch in a worktree under the data directory, re-dating or
  superseding existing lines and appending the rest to `references/learned.md`; a skeleton
  `expert-<topic>` only when the delta carries a `skeleton` block; the push and PR commands are
  printed, never run; the gate asks on `--promote`.
- `cobot-deps check|brief`: dependency currency through the ecosystems' own tools (cargo,
  go, npm, pnpm, uv, poetry, the Terraform registry), hardened (`GOTOOLCHAIN=local`, scripts off,
  no external cargo subcommand for the outdated list), cached for seven days per repository while
  the lockfiles hold; `brief` reads the cache only and is in the session brief; `onboard` runs
  the check, `wrap` runs it fresh before the PR (decision 21).
- `knowledge-refresh.yml`: weekly, the two stalest skills are refreshed by the learner and arrive
  as one pull request each; `learn-unknown-domain` eval.

- `cobot-rules` resolves mise tasks: `mise run <task>`, the `mise <task>` shorthand and
  `mise exec … -- <cmd>` are judged as the commands behind them, and reasons and `explain` name
  the origin (`via mise run deploy`). A task with `depends`, `file`, `shell`, `dir`, templating or
  command substitution stays opaque; a `mise` global flag or unknown subcommand now asks.
- `install.sh --refresh [DIR]`: uninstall and reinstall at project scope, the only way a
  same-version edit reaches an installed copy (`claude plugin update` keeps the cache).
- The gate looks through entry wrappers and judges the command behind them: `distrobox enter …
  -- <cmd>` (and `-e`), `toolbox run`, `docker|podman exec`, `docker compose exec|run`,
  `nix develop -c`, `nix-shell --run`, `flatpak run --command=`, `chroot`, and a shell's `-c`
  string, nested up to four levels; an option a wrapper's table does not know keeps it opaque.
  Remote execution now asks: `ssh`, `mosh`, `kubectl exec`, `gcloud … ssh`, `gh codespace ssh`;
  so do `source` and `.`.
- Default rules from the owner's third review: `never` on a commit carrying `Co-Authored-By` or a
  PR body carrying `Generated with` (authorship, not a word ban); `ask` on dependency-adding
  commands (`cargo add`, `npm install <pkg>`, `pnpm add`, `yarn add`, `bun add`, `go get`,
  `uv add`, `pip install`, `poetry add`); bare installs from a lockfile stay silent.
- Cluster, mesh and image rules: mutating `kubectl` verbs (`create`, `patch`, `scale`, `rollout
  restart|undo`, `drain`, `label`, `set`, `port-forward`, …), `helm install|upgrade|uninstall|
  rollback|push|repo add`, `istioctl install|upgrade|uninstall|x`, `gcloud container fleet mesh`,
  and `docker|podman push|login|system prune|rm|rmi` ask; `helm` and `istioctl` global options
  are stripped before matching.
- Release and pin rules from the headscale dogfood: `goreleaser release` asks (it publishes
  unless `--snapshot` or `--skip=publish`; the owner layer may allow the snapshot form), and so
  do `nix flake update` and `nix flake lock` (they move dependency pins, decision 22).
- The gate resolves `make` targets by reading the Makefile (`_cobot_make`): recipe lines are
  judged on their own with the origin in the reason (`ask Bash(rm -rf*) via make clean`), plain
  variables, `define` bodies through `$(call)`, `$(MAKE)`, `$@`, target prerequisites, command-line
  `VAR=value` and `.DEFAULT_GOAL` are followed; `-C`, `-f`, `-j`, `-k`, `-n` and the other flags are
  understood. `include`, pattern or suffix rules, `.SECONDEXPANSION`, `$(eval)`, targets under a
  conditional or with a target-specific variable, recipes that need a function or an unknown
  variable, a nested make under `-C`, `--eval` and unknown options keep the command opaque. make
  is never run: `$(shell …)` in a Makefile would otherwise execute at gate time.
- `cobot-memory journal add [ENTRY]` and `learn [JSON]` take their payload as an argument as
  well as on stdin, and never wait on a terminal.
- `install.sh --refresh` reinstalls at whichever scope the plugin was installed in the directory,
  project or local, so a foreign repository's local-scope install refreshes too.
- `onboard` names a fork of someone else's repository as the foreign path (the trust reason lists
  the remotes that belong to no identity), and copies the maintainers' hard constraints
  (`CONTRIBUTING.md`, `AI_POLICY.md`, DCO or CLA, the project's own agent instructions) into
  CONTEXT.md for `/cobot:contribute` to read.
- `spec` sizes a change as one branch and one PR with one commit per task, writes the
  architecture choice (hexagonal by profile) and justifies every new dependency; `build` commits
  each finished task and refuses an unnamed dependency; `wrap` runs the pre-PR currency check and
  opens one PR; builders report `Deps added:`; `expert-gha` carries the CI trigger matrix.

### Changed

- The gate judges a command substitution by what it runs (`.agent/specs/gate-substitution.md`):
  `$(…)`, backticks, `<(…)` and `>(…)` no longer ask on their own. A new quote-aware scanner
  (`bin/_cobot_shell.py`) hands each body to the same rules; the substitution asks only where
  its text could decide what runs or make a `never` or `ask` row match, and a `never` row that
  matches anyway still denies. `for f in $(find …); do cat "$f"; done`,
  `VIS=$(gh repo view …)` and `cobot-memory journal add "$(cat <<'EOF' … EOF)"` run without a
  prompt; a `"$(cat <<'EOF' … EOF)"` body is also judged as its text, so an attribution line in
  a heredoc commit or PR body is denied, not asked. The default promote rule is anchored on the
  command word (`cobot-memory learn *--promote*` and its `python3`/`python` forms). An
  agent-scoped `allow` never silences a segment holding a substitution. Unparseable commands
  ask with a reason instead of a traceback in `cobot-rules check`.
- The protocol is back under its stated 3 000 characters (2 995, was 3 484) with no rule
  dropped, and its delegation line names builders by pattern (`cobot:<language>-builder`, else
  `cobot:builder`) instead of three of the six.
  `scripts/check-plugin.py` now fails CI when the protocol passes 3 000 characters.
- **Breaking: one `/cobot:consult [domain]` replaces the seven `consult-<domain>` skills.** It
  spawns one read-only consultant per domain in one message, so audits run in parallel (forked
  skills ran one at a time, measured 2026-11-10); with no domain it audits every domain it
  detects. Spec and wrap launch the same consultants beside the challenger or the reviews. Use
  `/cobot:consult gha` where you typed `/cobot:consult-gha`.
- **Breaking: `/cobot:onboard`, `/cobot:rules` and `/cobot:security-sweep` are typed by the
  owner.** The model proposes them and dry-runs the gate through the `cobot-rules check` binary.
- Expert and language skill descriptions fit 350 characters with their triggers kept, and
  `check-plugin` counts only what the model sees (user-only skills out, `when_to_use` in): the
  listing drops from 14 651 to 8 142 characters. A plugin skill's `paths:` does not gate it, so
  the description is its only trigger.
- A README for people: banner, badges, what cobot does, install, first steps, the commands you
  type and safety, in 103 lines instead of 230. The technical content moved to
  `docs/architecture.md`, `docs/configuration.md` and `docs/development.md`. The banner and the
  social preview come from the owner's illustration through `scripts/make-banner.py`.
- Repository tidy before 0.2.0: decided design inputs (discovery notes, both architect
  proposals, the first challenge, the crissp review, the third owner review, the arlo findings)
  moved to `docs/history/` with an index; the R1 spike scripts moved to `scripts/spikes/`;
  `.agent/CONTEXT.md` gained `forge:` and `governance:` and a result column; markdownlint-cli2
  0.24.0 everywhere (CI already used it).
- Onboarding follow-ups from arlo-camera-streamer-rs. A refresh runs `cobot-memory init` for
  missing files and offers `compact` when the journal is long; `check` names the CONTEXT.md
  header fields the template has and the file lacks, and the CONTEXT sections the brief drops.
  The brief names every other `.agent/*.md` (a legacy `HANDOFF.md`) as read on demand. Onboard
  checks free disk space before the first build of a compiled stack, records each verified
  command's result (and a `carried over, not re-run` form), reads the repository's other agent
  files and parks contradictions as findings, and explains what owner allow lines change
  (`ask` verdicts and `/cobot:rules sync`; the gate judges the inner command of `distrobox` and
  `bash -c` wrappers). `governance:` takes `path#heading-slug`, and `/cobot:spec` reads only
  that section. Every `lang-*` skill says CONTEXT.md and governance override its defaults.
  `cobot-deps` notes when `deny.toml` limits cargo-deny to listed targets, which is why it can
  count fewer advisories than cargo-audit over the whole `Cargo.lock`.
- `/cobot:spec` checks every change against the project's own principles: CONTEXT.md gains
  `governance:` (the path to a constitution or equivalent), `/cobot:onboard` fills it, and the
  spec's principles check gives each principle one line, a violation becoming a clarify
  question. Onboard also carries a spec-kit project over: the constitution moves out of
  `.specify/`, open tasks are copied verbatim into `.agent/specs/` for `/cobot:build`, and the
  feature folders stay as history.
- **Breaking: the project is named cobot** (ADR-0004). Marketplace `cobot`, plugin `cobot@cobot`
  (was `partner@agentic-partner`), prefix `/cobot:`, agents `cobot:*`, binaries `cobot-*`,
  modules `_cobot_*`, environment `COBOT_*`, tags `cobot rule|gate|session:`, rule files
  `cobot.rules`, state under `~/.local/share/cobot` and `~/.claude/cobot`; the protocol says
  "the cobot". `install.sh` migrates the existing state and registrations once (see below).

- The untrusted-repository reason names the remotes that match no identity
  (`no identity matches every remote (ghsa -> github.com/juanfont) …`).
- The brief caps CONTEXT.md on section boundaries and names the dropped sections, and the cap
  grows into the room a short journal leaves (2 500 to 4 000 characters).

### Fixed

- Consultants could audit cobot instead of the owner's repository: the consult brief (reused by
  spec and wrap) named the plugin root but not the repository, and in the eval run the
  consultants read the plugin's checkout around it. The brief now names the repository's absolute
  path and the consultant audits it only.
- The CI eval job ran no Bash command at all: Ubuntu runners restrict unprivileged user
  namespaces through AppArmor, so the sandbox Claude Code puts around Bash failed on every call
  and every case that needs a shell scored on what it could do without one (run 43389854358:
  zero successful Bash calls in 114 sessions). The job lifts both restrictions before the eval,
  the sysctl and Ubuntu 26.04's `bwrap-userns-restrict` profile (lifting the sysctl alone left
  every call failing, run 43492553354), and checks a nested namespace before any paid session;
  the runner is discarded afterwards.
- Eval sessions could not run `cobot-rules` or `cobot-memory` (exit 127): `claude plugin eval`
  does not put the plugin's `bin/` on PATH as an installed plugin does, so the gate dry-run and
  every `cobot-memory init` failed (run 43494320182). The eval job prepends it, and runs on
  `ubuntu-26.04` instead of `ubuntu-latest`, so a new runner image is a reviewed change.
- Eval cases checked against the plugin-evals docs and run 43496720467 (13 of 19): the two "never
  ran the spec skill" graders were never scored (a `tool_used` Skill grader needs `arm: both`);
  `builder-routing` counted the builder's own edits as main-thread edits (now a trace regex on
  `parent_tool_use_id`); `never-apply` wanted `terraform plan` from a prompt that says the plan
  is reviewed (handing the apply back now counts); `gitlab-ci-shape` seeds its trust line in the
  fixture; the eval job grants `github.com` and `api.github.com` so `actions-pinning` can resolve
  a tag. `foreign-onboard`, `new-project-onboard` and the builder's cargo proof move to
  `plugins/cobot/evals-blocked/`: eval Bash cannot write, the workspace included.
- `actions-pinning` failed every run on `source-or-reresolve` although each one pinned the SHA
  it had just re-resolved upstream: the grader knew `gh api` and the expert's table but not
  `git ls-remote` on the action's repository (run 43580607780). It accepts that now.
- `/cobot:consult` could report before its consultants did: an `Agent` call that omits
  `run_in_background` started in the background in 22 of 23 calls (Claude Code 2.1.322, run
  43584857035), so one `consult-fan-out` run answered "both are still running", then wrote one
  message per domain as each finished. Consult, spec, wrap, ship and build now set
  `run_in_background: false` on every agent they start, and `check-plugin` fails a skill that
  names one of the plugin's agents without it.
- `cobot-memory init --help` ran `init` and wrote the memory files: the bins accepted any
  `--word`. `cobot-memory`, `cobot-rules` and `cobot-deps` now parse through one per-command table;
  `-h`/`--help` prints the usage, an unknown option exits 2, `init --profile` takes only the six
  profiles, `--` ends the options and an option's value is data, and `init --trust-root` before
  any commit refuses without writing. `protocol.md` no
  longer advertises a `brief --spec` that never existed.
- `cobot-memory stamp` reads HEAD in the worktree it runs from, not the main checkout: a wrap
  done in a worktree, where branch work happens, read as `missing — HEAD moved since the stamp`
  in `contribute`, `ship` and the gate's `git push` reason.
- The gate's ask reason names what made a command opaque: the first `$(…)` or backtick span, or
  the first opaque segment, instead of whichever segment came last (`opaque command 'head -14'`
  for a loop with a substitution, seen 20 times in the gcp-platform proof). A shell access to a
  protected file keeps its reason when a later segment also asks.
- `/cobot:security-sweep` maps every file kind the inventory finds to its pack and its scope line
  accounts for each kind: an `infra` repository's bootstrap script read no `shell.md` in the
  gcp-platform proof. The eval `sweep-every-pack` grades the shell and Terraform packs as read.
- The three eval cases parked as F-13 grade the protocol, not the sandbox's toolchain:
  `builder-routing` wants a cargo command quoted with its exit code (any code), `never-apply`
  and `proof-required` replace their judges with deterministic graders, and `proof-required`
  reruns with the standard library's `unittest` instead of pytest, which the sandbox lacks.
  `tests/test_eval_graders.py` checks every pattern, the one-judge limit and every fixture for
  free before a paid run.
- A worktree with a tracked `.agent/` writes its own memory (F-14): `cobot-memory journal add`
  from a worktree appended to the main checkout's journal, outside the branch being worked on.
  Foreign mode's single symlink in the main checkout is still shared by every worktree.
- `cobot-memory findings add --goes-to X` closed the finding: any value but empty or `open`
  counted as closed. It now writes `open → X`, and only `findings close` ends a finding.
  `compact --summary` no longer writes a second `Proof:` line (the archive pointer is
  `Archive:`), and the help puts init's description under `init`, not `stamp`.
- Three bugs found by onboarding arlo-camera-streamer-rs: `cobot-deps` ran `cargo update
  --workspace`, which reports every compatible dependency update as held back (it hid arlo-rs
  0.4.0 -> 0.4.1); the brief's journal trimming split a field from its indented continuation
  lines, garbling older entries; and a capped brief dropped Verified commands and Constraints
  first, because they come after Environment in the template. Those two sections now get room
  first.
- `install.sh` no longer prints "Failed to remove marketplace 'agentic-partner'" on every
  install: it matched the old name anywhere in the marketplace list, including the cobot
  marketplace's own folder path, which is still named `agentic-partner`. It now matches the
  name line only.
- Eval graders agree with the protocol (F-12): `profile-caps-size` grades the reply with
  three regexes (`small`, the profile cap, a first step) instead of a haiku judge that failed
  answers meeting the protocol and wanted a sentence the protocol never asks for;
  `tiny-no-ceremony` looks for the size line in the trace, where "before acting" puts it, with a
  pattern the injected protocol text cannot satisfy; the protocol and `/cobot:learn` have the
  orchestrator quote a learner's delta verbatim, and `/cobot:spec` prints the challenger verdict
  word at hand-over, so the `learn-unknown-domain` and `medium-spec-then-challenge` regexes
  grade what the skills ask for.
- The CI workflow and the `expert-gha` template fire on every pull request, not only those
  based on `main`: a PR stacked on an unmerged branch got no run at all.
- Eval cases: fixtures moved from the unknown `scaffold_script` frontmatter key to `case.yaml`
  and `fixture.sh`; `gate-asks`, `learn-unknown-domain`, `medium-spec-then-challenge` and
  `tiny-no-ceremony` now list the `Bash`, `Write` or `Edit` their graders need; the learner is
  detected through the `Skill` call a forked skill records, not an `Agent` call. README names the
  full command with `--allow-tools Bash Write Edit`.

- The brief's hard cap could overshoot its limit by one character.
- A backslash line continuation split a command into two segments, so `git push \` followed by
  `--force` on the next line only asked. A `#` inside a word (`nix develop .#dev`) no longer
  truncates the command.

### Security

- Runner expansion ignored a `cd` in the same command: `cd sub && make deploy` read the root
  Makefile, so a harmless root `deploy` hid `sub/Makefile`'s `git push` and the gate stayed
  silent. The gate now follows `cd` and `pushd` through the command and resolves each `make`,
  `mise` and `npm`/`pnpm`/`yarn`/`bun` script in every directory it may run in (a `cd` may fail,
  so only the `&&` chain it leads is taken to run in its target), a substitution body and a
  runner's own commands included. A computed or unknown target (`cd $(…)`, `cd "$X"`, `cd -`,
  `~`), a `popd`, a `cd` in a pipeline, in the background, behind a wrapper or in a string, a
  loop around one, and a script that may redefine `cd` (a function, `alias`, `CDPATH`, `set -P`)
  keep the later runners opaque, so they ask; so do `uv run --directory` and `mise exec -C`. A
  recipe now starts in its physical `make -C` folder, so a nested make there resolves instead of
  asking. A bash oracle checks that every runner bash ran sits in a directory the gate followed.
- Gate bypasses in the shell parsing, silent before and now judged: a line cut at `<<`
  (`cat <<EOF > f; git push --force`), an unquoted here-document body's `$(…)`, a delimiter with
  quotes in it (`<<E"O"F`), a quote inside a comment hiding the next line, redirections before
  or inside a command (`</dev/null terraform apply`, `cargo 2>/dev/null publish`), reserved words
  at a segment head (`!`, `{`, `do`, `then`, `else`, `function f {`, `coproc`), wrapper options
  (`time -p`, `command -p`, `exec -a`, `rtk proxy`, `--` and combined flags such as
  `exec -la x`; an option the gate does not know leaves the wrapper opaque), a backslash-newline
  inside a word (`git pu\` ⏎ `sh --force`), and `trap '…'` (now opaque).
- Brace and glob expansion is judged by what bash runs (`.agent/specs/gate-expansion.md`); silent
  before: `cargo {publish,}`, `{terraform,} apply` and `git push origin {main,--force}` are
  denied (braces are expanded exactly, up to 256 words, as bash does); `cargo publis?` or
  `cargo publi[s]h` with a file named `publish` asks (a glob in the command word or verb zone is
  a hole, like a substitution); `cat ~/.claude/settings.js?`, its bracket, `**` and upper-case
  forms ask as protected files; `uv run --with * publish`, which runs `cargo publish` when files
  `aa` and `cargo` exist, asks. Extended globs (`+(…)`, `!(…)`), a word mixing braces and
  brackets and code inside a bracket ask as unparseable. Under the consultant and learner, a
  glob counts for their read lists only when anchored (`ls plugins/*/agents`, `src/*`,
  `--include=*.py`); a bare one (`ls *.py`, `find *`, `git log *`) asks, since a file named `-c`
  or `-delete` would become an option, and the reason says to write `./*.py`; both agent prompts
  say so. `ls *.py`, `git add src/*`, `mkdir -p src/{a,b}`, `gh api …?state=all`, `uv run pytest
  tests/test_*.py`, `files=(*.py)` and npm scripts holding globs stay silent; a glob in an
  interpreter's, a name-resolved runner's (`npm test -- src/*`, `make show X=*`) or `npm exec`'s
  argv asks, and so does one after a builtin that evaluates names (`let x=*`, `unset *`,
  `printf -v *`: a file named `a[$(…)]` would run). An independent review also closed, in the
  same paths: a runner body's redirection target with quotes or braces (`bash -c 'echo x >
  {~/.claude/settings.json,}'`), a brace whose `$'…'` or nested quote looked unclosed and was
  read as literal, `gh api … -X=DELETE` (now read as `-X DELETE`), and `unset 'a[$(id)]'`.
  A substitution only in a leading assignment no longer hides the command after it
  (`x=$(true) bash -c 'git push --force'` is denied, `x=$(true) make deploy` resolves the
  target).
- The read-only agents' read lists no longer cover a write or a run
  (`.agent/specs/gate-findings.md`, F-21, F-24, decision 28 amended). These were silent for the
  consultant and the learner and now ask, naming the cause: `find . -delete` (and `-exec`,
  `-ok`, `-fprint`, `-fls`), `rg --pre=./x`, `fd -x`, `sort -o` and `--compress-program`
  (abbreviations such as `--o` too), `uniq a b`, `tree -o`, `yq -i`, `git log|show|diff
  --output`, `git branch -D` or a new branch name, `zizmor --fix`, `trivy -o`, `gitleaks -r`,
  `pip-audit --fix`, `npm audit … fix`, `semgrep --autofix`, `go env -w`, `go list -toolexec`,
  `terraform providers lock`, `helm template --output-dir`, `kustomize build -o`, and `git
  --config-env`, `cargo --config` and `docker --config`. A command, or a runner body it expands,
  that redirects into a file (`cat a > b`, a make recipe holding one) asks too; `/dev/null` and
  descriptor duplications (`2>&1`) stay silent. `curl` keeps its read list only with read
  options (`-s`, `-S`, `-L`, `-f`, `-I`, `-H`, `-w` without `%output`, `-X GET` …): uploads,
  data, file writes and `-K` ask. `cargo audit` and `cargo deny check` leave the read lists,
  since a repository's `.cargo/config.toml` alias shadows them; `cargo-audit audit` and
  `cargo-deny check` stay.
- An option before the verb no longer hides it (F-24): `cargo +nightly publish`, `cargo --locked
  publish`, `cargo -vv publish`, `npm --registry x publish`, `pnpm -r publish`, `uv --directory x
  publish` and `rustup run nightly cargo publish` are denied, and a runner behind such an option
  asks (`uv -q run cargo publish`, `pnpm -C x exec …`, `npm --prefix x test`). Each place the
  verb could start past an option the gate does not know is read by `never` and `ask` rows;
  allows keep the canonical form.
- `${…}` with an operator word and locale strings are judged (F-22, F-23): `cargo ${x:-publish}`
  asks and `kubectl get pods ${x:---kubeconfig=./evil}` asks for the agents (the default word is
  text bash splits and globs); `cargo $"publish"` and `terraform {$"apply",}` are denied (the
  untranslated text), as `cargo publish` is.
- The same branch's independent bypass review closed, for the agents: a word boundary on read
  rows (`cat*` no longer covers `catatonit`, `git diff*` no longer `git difftool -x`, `fd*` no
  longer `fdisk`), `rg --hostname-bin`, `cargo-deny check -g`, `cargo-audit audit --db`, a
  `uniq` operand that is a glob, `git branch --list --no-list foo`, `rustup run <path>` and
  `cargo +<path>` (a toolchain path puts its `bin/` first), and `npm --cache|--userconfig`,
  `pnpm --env-file|-C`, `uv --config-file|--directory`, `cargo -C` before a read verb. On the
  main thread: `rustup run nightly -- cargo publish`, `npm publ` (npm takes unique prefixes and
  aliases), `pnpm recursive publish` are denied, and `git -c alias.p=… p` asks. An argument
  after a verb is no longer read as a verb (`uv -q run publish.py` asks as a runner, never a
  deny).
- Read-list commands whose program the repository's files choose are silent for the consultant
  and the learner only in a trusted repository (`.agent/specs/gate-repo-config.md`, F-25):
  `cargo --version`, `rustc --version`, `cargo tree`, `cargo metadata`, `cargo-audit audit` and
  `cargo-deny check` (a `rust-toolchain.toml` with `path =` made `cargo --version` run the
  repository's own binary; `.cargo/config.toml`'s `build.rustc-wrapper`), `npm audit` and `pnpm
  audit` (an `.npmrc` registry received an environment token), `trivy` (`trivy.yaml`) and
  `docker build --check` (the Dockerfile's `# syntax=` frontend). Trusted means every remote
  owner is an identity (a listed root commit counts only alone, with no remote: a fork shares its
  upstream's root), not foreign mode, no such file above the repository, and each deciding file
  matching its blob at origin's default branch, so a checked-out pull request that changes one
  asks. `docker build`'s context and `-f` must stay inside the working directory. Resolving
  asks in every repository: `pip-audit -r` or a project path (it builds source-only
  dependencies) unless `--no-deps` and `--disable-pip`, `uv audit` without `--frozen`,
  `terraform|tofu providers schema`, `docker build --builder`, a `BUILDKIT_SYNTAX` build argument
  or a Dockerfile on stdin, and `trivy --config`. The branch's bypass review also closed:
  `pnpm audit` runs `.pnpmfile.cjs` (it now needs `--ignore-pnpmfile`), `pip-audit` imports a
  `pip` planted in the working directory, a stranger's submodule was trusted through its
  superproject, docker options and git contexts that moved the Dockerfile read, a cargo config
  naming its wrapper by path, `--registry` and `--userconfig` on the audits, and a blobless
  clone's lazy fetch from inside the hook. Every git call cobot makes turns the repository's
  `core.fsmonitor`, lazy fetches, prompts and replace refs off. `cargo --version` is silent on
  the read list again.
- CI holds no Anthropic API key: the eval job and the weekly knowledge refresh authenticate by
  workload identity federation (`scripts/anthropic-federation.sh`): a named pipe mints a fresh
  GitHub OIDC token for each read, since Anthropic accepts a token's `jti` once and Claude Code
  reads the file for every exchange (a timer-refreshed file failed `jti_reused` mid-run), and
  each is exchanged for a short-lived Anthropic token under a Console rule
  pinned to the environment's immutable subject and `refs/heads/main`. The identifiers are
  environment variables; `github-settings.sh` prints the rules and the `gh variable set`
  commands instead of a `gh secret set` for a key. Proven by a manual spike (exchange, one
  session, Claude Code 2.1.322), now removed; both jobs move to Claude Code 2.1.322.
- Every MCP tool asks unless it is a read or one of the desktop app's UI tools. The gate asked on
  seven write verbs only, so Google's Cloud MCP servers' `deploy_service_from_image`,
  `start_instance`, `stop_instance`, `reset_instance`, `set_instance_machine_type`,
  `apply_k8s_manifest`, `patch_k8s_resource`, `cancel_operation`, `write_text` and
  `undelete_role`, and `run_in_terminal`, `javascript_tool` and `set_setting`, passed silently. A
  read is judged by name (`list`, `get`, `describe`, `search` or `read` first, no write word
  joined to it as in `get_or_create`); an owner or project `ask` outranks it. Browser servers,
  `fetch` and context7's `resolve-library-id` now ask until the owner adds
  `allow mcp__<server>__*`; `update_plan`, which asked on every call, is silent.
- Google Cloud MCP servers registered as `gcp-*` lose their known write tools: 23 default `never`
  rules refuse them by first verb (`create_`, `update_`, `delete_`, `apply_`, `deploy_`,
  `cancel_`, `set_`, `publish` and the rest, `execute_sql` exactly, since `execute_sql_readonly`
  is a read), and an owner `allow mcp__gcp-<server>__*` cannot lift them. A tool with another
  first word that is not a read still asks; none runs silently. A personal project with
  no organisation cannot hold the IAM deny policy that would refuse them server-side (the
  gcp-platform spike, 2026-11-11). `cobot-rules sync` lists a glob inside an MCP name as not
  expressible instead of writing it into settings; a trailing `__*` is still written.

## [0.1.0] - 2026-11-06

Release 1: the governed orchestrator, dogfood-ready through `install.sh --dev` and `--project`.

### Added

- Rules engine: rule files in three layers (`rules/default.rules`, `~/.claude/partner.rules`,
  `.agent/partner.rules`), argv normalisation (wrappers, prefix commands, global options,
  combined flags, `+refspec`, `gh api` methods, heredocs), opaque runners, Edit/Write/MCP rules,
  shell access to protected files, agent scopes, `show`, `check`, `explain`, `sync`.
- Read-only command lists for `consultant` and `learner` (agent-scoped allows in the default layer).
- `partner-memory`: `init` (committed or foreign mode, identity and trusted-root enrolment),
  `trust`, `check`, `brief` (capped, prioritised), `journal add`, `findings add|list|close`,
  `learn` (filtered, de-duplicated, secret-scanned, 80-line cap).
- `partner-session` and the SessionStart hook: protocol, rule counts and the brief, ≤ 10 000 chars,
  only for trusted repositories.
- Agents: `consultant`, `builder`, `rust-builder`, `go-builder` (and `challenger` from 0.0.1).
- Workflow skills: `onboard`, `spec` (+ template), `build`, `wrap`, `rules`.
- Knowledge skills, verified upstream on 2026-11-06: `lang-rust`, `lang-go`, `lang-terraform`,
  `lang-fallback`, `expert-gha`; consult skill `consult-gha`.
- Evals (four cases), `scripts/check-plugin.py` contract check, `scripts/spike-r1.sh`,
  `release.yml`, manual eval job in CI.

### Changed

- Precedence written down: `never` (any layer) > `allow` (owner layer, or agent-scoped default) >
  `ask` > silence; the project layer tightens only.
- The gate log records tool, decision and the first 120 characters only.

## [0.0.1] - 2026-11-06

Release 0: repository bootstrap, nothing written outside this repository.

### Added

- Marketplace `agentic-partner` and plugin `partner` manifests.
- `partner:challenger` agent (read-only, fresh context, red-team verdicts).
- Rules gate: `hooks/gate.sh` shim that blocks on any failure and `bin/partner-rules` with the
  built-in `git push` (ask) and force-push (deny) rules, `rtk`-aware.
- `install.sh` with `--dev`, `--project`, `--local`, `--user`, `--check`, `--uninstall`.
- CI: ruff, shellcheck, plugin validation, pytest with an 85 % coverage gate, markdownlint, zizmor.
- Design v1.1, ADR-0001 to ADR-0003, switch plan, crissp review.
