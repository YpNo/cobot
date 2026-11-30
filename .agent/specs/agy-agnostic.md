# Spec — Host-agnostic core, pure packaging, explicit Gemini tiers, and agy 1.5.11 alignment

size: large · profile: library · owner: YpNo · date: 2026-11-19 · rebased onto `main` (`e58eac6`, PRs #92–#97, `feat/agy-agnostic`)

## Goal

Keep Claude Code as the full reference host while making `cobot` genuinely host-agnostic in source
and native to Antigravity CLI (`agy >= 1.5.11`): zero context leakage, zero validation warnings on
the installed bundle, XDG owner configuration for agy-only machines, task-matched Gemini model
tiers with owner/project overrides, execution-mode-aware gating (`ask` vs `force_ask`), and
coverage of `agy 1.5.11` `swarm` and MCP resource tools.

## Root causes identified on `agy 1.5.11`

Live probing (`agy plugin install`, `agy plugin list --json`, `agy plugin validate --strict`) and
code inspection exposed six gaps in the single-tree 0.3.0 baseline (`ADR-0007`):

1. **`rules/default.rules` prompt pollution.** `agy` loads files under `plugins/<name>/rules/` as
   system-prompt instructions (truncated at 24 KB from a 20k-token budget). Putting cobot's
   internal policy DSL (`plugins/cobot/rules/default.rules`) there leaked ~24 KB of `never`/`ask`
   patterns into every `agy` turn (`"rules": ["default.rules"]`).
2. **Claude-coupled prompt & config vocabulary.** `protocol.md`, workflow `SKILL.md` files, and
   `cobot-session` hardcoded `/cobot:<skill>`, `cobot:<agent>`, `Explore`, `isolation: worktree`,
   `/code-review`, `/security-review`, `view_file` (absent on Gemini 4 Carbon in main thread, which
   exposes `read_file`/`write_file`/`edit_file`), and `~/.claude/cobot*` owner paths.
3. **Suboptimal agent tiers under `agy`.** Mapping Claude `sonnet` to `flash` forced all six
   builders and `consultant` onto `flash`, while owner intent called for explicit task-matched
   Gemini tiers rather than blanket `inherit`.
4. **Over-aggressive `force_ask` breaking `auto` and `accept-edits` modes.** Emitting `force_ask`
   for every `ASK` bypassed `agy`'s per-session *Always Allow* cache even for local repeatable dev
   steps (`git commit`, `uvx`, `npx`, `uv add`, opaque `make`).
5. **Unmapped `agy 1.5.11` tools.** `swarm`, `post_message`, `read_board`, `swarm_wait`,
   `list_resources`, and `read_resource` fell through as unknown tools.
6. **Lost scanner/history signal in read-only sweeps.** Because `agy` subagent hooks omit agent
   identity, `auditor`/`consultant` lack `run_command`; the main-thread router has `run_command`
   under the gate and can run read-only scanners and `git log` itself and pass outputs as data.

## Owner decisions (2026-11-18 / 2026-11-19)

Recorded in [ADR-0009](../../docs/adr/0009-host-agnostic-core-and-agy-modes.md) and Decision 39 of
[docs/01-decisions.md](../../docs/01-decisions.md):

1. **Packaging architecture — Option C (canonical core + pure per-host build).**
   - Rejected keeping a mixed single-tree install (fails `agy plugin validate --strict` and risks
     cross-host directory collisions) and rejected committing two duplicated `plugins/cobot*`
     copies in git.
   - Adopted one canonical source tree (`plugins/cobot/`) holding host-neutral `agent-defs/*.md`,
     shared `skills/`, `bin/`, and `policy/default.rules` (`rules/` forbidden by `check-plugin.py`).
     `scripts/package-plugin.py --host agy|claude --out <dir>` stages pure, host-clean bundles
     used by `install.sh --agy` (with randomized hook group renaming `cobot-<hex>`) and by
     `release.yml` (`cobot-agy.zip`, `cobot-claude.zip`).
2. **Owner configuration path.**
   - Default to `$COBOT_CONFIG_DIR`, else `$CLAUDE_CONFIG_DIR/cobot`, else existing
     `~/.claude/cobot*` (100% backward compatible), else `$XDG_CONFIG_HOME/cobot` (`~/.config/cobot/`).
   - Protect `~/.config/cobot/*` and `~/.config/cobot.rules` with `never` rules in `policy/default.rules`.
3. **Mode-aware gate granularity & `sync --runtime agy`.**
   - Under `agy`, emit `ask` (honoring session *Always Allow* in `auto`/`accept-edits`/`default`)
     only when every matching ask in a command is a local repeatable dev rule or opaque local dev
     runner (`make`, `just`, `uvx`, `npx`, `npm run`).
   - Emit strict `force_ask` (ignoring *Always Allow*) for outward, destructive, credential,
     privilege, `run_workflow`, `swarm add`/`model`, shell-wrapper, and mixed calls.
   - Keep `never` as `deny` and never emit `auto_approve`.
   - Provide `cobot-rules sync --runtime agy` printing `~/.gemini/antigravity-cli/settings.json`
     diff blocks without editing host settings (ADR-0003).
4. **Account-safe task-matched Gemini tiers + opt-in `pro` overrides (amended 2026-11-30).**
   - Following a live `agy 1.5.20` failure in Vertex `locations/eu` (`model: pro` resolved to
     `gemini-3.1-pro-preview` → `404 NOT_FOUND`, and `invoke_subagent(Model="inherit")` does not
     override a static `model: pro` in `agents/*.md`), `pro` is strictly opt-in: `agents/*.md`
     defaults to `inherit` (the caller's active model/plan) for `challenger`, `auditor`, `learner`,
     and the 5 language builders (`rust-`, `go-`, `python-`, `typescript-`, `terraform-builder`),
     and `flash` for `consultant` (parallel domain checklists), `investigator` (read-only
     debug/reverse probes), and generic `builder`.
   - Runtime/owner/project overrides resolve in order: trusted `.agent/models.json` <
     `~/.config/cobot/models.json` < `--models <file>` < `COBOT_AGENT_MODELS` (including `*`/global
     keys and dynamic `invoke_subagent(Model="pro")`). `swarm` roles map to Gemini 4 `Neon` /
     `Carbon` / `Hydrogen` / `Argon`.

## Implementation plan (`T01` → `T08`, TDD)

All eight tasks landed on `feat/agy-agnostic` (rebased onto `main` `e58eac6`):

| Task | Scope | Commit | Primary files |
|---|---|---|---|
| **T01** | Move `rules/default.rules` → `policy/default.rules`; create pure packager & hook-group randomizer; wire `install.sh --agy` and `check-plugin.py` | `bc7554f` | `plugins/cobot/policy/default.rules`, `scripts/package-plugin.py`, `scripts/check-plugin.py`, `install.sh`, `bin/cobot-rules` |
| **T02** | Host-agnostic XDG `~/.config/cobot/` with `~/.claude/cobot*` fallback and self-protection rules | `fc2db81` | `bin/_cobot_common.py`, `bin/cobot-rules`, `bin/cobot-env`, `policy/default.rules` |
| **T03** | Canonical `agent-defs/*.md`, symmetric `sync-agents.py`, explicit Gemini tiers (`pro`/`flash`), multi-level model overrides, `read_file` in `agy` toolset | `d0f7713` | `plugins/cobot/agent-defs/*.md`, `scripts/sync-agents.py`, `bin/_cobot_agy.py`, `bin/_cobot_common.py`, `scripts/package-plugin.py`, `scripts/check-plugin.py` |
| **T04** | Split `ask` (local repeatable dev) vs `force_ask` under `agy` and add `cobot-rules sync --runtime agy` | `8925109` | `bin/cobot-rules`, `tests/test_gate_agy.py`, `tests/test_cobot_rules.py` |
| **T05** | Govern `agy 1.5.11` `swarm`, board tools (`post_message`, `read_board`, `swarm_wait`), and `list_resources`/`read_resource` | `d642643` | `bin/_cobot_agy.py`, `bin/cobot-rules`, `tests/test_gate_agy.py` |
| **T06** | Neutralize `protocol.md`, `cobot-session` (+ agy host adapter & active model overrides), and 10 workflow `SKILL.md` files | `36178f7` | `plugins/cobot/protocol.md`, `bin/cobot-session`, `plugins/cobot/skills/*/SKILL.md`, `tests/test_cobot_session.py` |
| **T07** | Write ADR-0009 (renamed from 0008 after session-grants), update `antigravity-mechanics.md`, `release.yml`, `README.md`, `architecture.md`, `configuration.md`, `CHANGELOG.md` | `d0c5371` | `docs/adr/0009-*.md`, `docs/reference/antigravity-mechanics.md`, `.github/workflows/release.yml`, `README.md`, `docs/*.md`, `CHANGELOG.md` |
| **T08** | Update `smoke-agy.sh` (pure bundle check + gate mode probe), update `harnesses.md` (`1.5.11` validate/install ok) and `JOURNAL.md` | `53e8709` | `scripts/spikes/smoke-agy.sh`, `docs/harnesses.md`, `.agent/JOURNAL.md` |

## Post-rebase adaptations (`main` `356b6ff` — PRs #74 & #75)

Rebasing `feat/agy-agnostic` onto PR #74 (`memory-and-ship`, Decision 31) and PR #75
(`builder-proof-hosts`, Decision 32) required five targeted parity and conflict adaptations:

1. **Repeated-ask owner allow suggestion in `gate_agy` (`cobot-rules`).**
   - `main` wired `with_offer()` only into Claude Code's `gate()` using `session_id`.
   - Extracted `_judge_plan_with_rules()` (keeping `judge_plan() -> Verdict` unchanged) and wired
     `with_offer(reason, verdict, payload.get("conversationId"), rules)` into `gate_agy()` when
     `name == "run_command"` and `verdict.decision == ASK`, suggesting `allow Bash(git commit*)`
     or `allow Bash(git rebase*)` in `~/.config/cobot/cobot.rules` (or legacy path) from ask #3.
2. **Host-agnostic `COBOT_CONFIG_DIR` prefix in `cobot-memory` & `onboard/SKILL.md`.**
   - `main`'s `config_prefix()` checked only `CLAUDE_CONFIG_DIR`; updated it to check
     `COBOT_CONFIG_DIR` before `CLAUDE_CONFIG_DIR` so `trust not recorded:` owner commands preserve
     XDG/custom `COBOT_CONFIG_DIR` runs. Updated `skills/onboard/SKILL.md` to document both.
3. **`FOREGROUND` dual-host invariant + `stamp --tree` + `noticed` in workflow skills.**
   - Resolved T06 conflicts in `build`, `wrap`, `ship`, `spec`, `consult`, and `security-sweep` by
     keeping both invariants required by `scripts/check-plugin.py` / `tests/test_workflow_skills.py`
     (``"`run_in_background: false` where the host offers it"`` + `"wait for every hand-back"`),
     alongside `agy` (`invoke_subagent`, `Workspace="share"`, `plan` mode), `cobot-memory stamp --tree`,
     `UNPROVEN:`, and `/ship` ground checks (`cobot-deps check` toolchain pins + `git ls-remote`).
4. **Builder proof & `Noticed:` under `agy` (no hook intercept on tool outputs).**
   - Verified in `agy 1.5.11` (`hooks.md`): `PostToolUse` omits tool output (`tool_response`) and
     `SubagentHandback` does not exist. Documented this in `docs/reference/antigravity-mechanics.md`
     and updated `skills/build/SKILL.md` so the orchestrator verifies proof and calls
     `cobot-memory noticed add` manually for both `invoke_subagent` and `swarm` workers.
5. **Decision numbering sync (`Decision 31` → `Decision 33`).**
   - PR #74 and PR #75 claimed Decisions 31 and 32 in `docs/01-decisions.md`; renumbered this
     feature's decision to **Decision 33** across `docs/01-decisions.md`, `CHANGELOG.md`,
     `.agent/CONTEXT.md`, and this spec.

## Gemini 4 Neon & Advisor Gate refinement (2026-11-23, `agy 1.5.14`)

Following the release of **Gemini 4 Neon** (`agy 1.5.13+`, verified live on `agy 1.5.14`), an
external multi-agent prompt was challenged before implementation:

- **Rejected (mechanical & architectural blockers):**
  1. Concrete model IDs (`gemini-4-neon-high`) / `thinking_level` in `agents/*.md` — live probe
     on `agy 1.5.14` fails `agy plugin validate --strict` with `Invalid model tier` and skips the
     agent (`inherit|flash_lite|flash|pro` only).
  2. Routing micro-decisions (tool/path selection, retries) to `gemini-4-hydrogen-low` — impossible
     from a plugin and increases latency; `agy 1.5.13+` already batches independent read/edit steps.
  3. Three dedicated read-only agents (`search`, `grep`, `docs`) — exceeds `check-plugin.py`'s
     600-token agent-listing cap (565 / 600 with 10 agents), violates *knowledge is a skill,
     isolation is an agent*, and duplicates built-in `research`, `learner`, `consultant`, and
     main-thread parallel tools.
  4. `ANTIGRAVITY.md` rule file — ignored by `agy` (only `AGENTS.md` / `GEMINI.md` load; cobot
     keeps orchestration rules in `protocol.md`, `cobot-session`, and skills).
- **Adopted (owner-approved):**
  1. Updated `SWARM_GEMINI4_MODELS` in `_cobot_agy.py` and `cobot-session` (`agy_section()`):
     `gemini-4-neon-high` for the 5 language builders, `gemini-4-carbon-high` (Advisor) for
     `challenger`/`auditor`, `gemini-4-hydrogen-medium` for `consultant`/`builder`, and
     `gemini-4-argon-high` for `learner`.
  2. Added a proportional **Advisor gate** (`build/SKILL.md` step 4 + `cobot-session`): consult
     `challenger` (`pro`/Carbon) only before freezing medium/large plans (`/spec`), after hitting
     the exact same error twice, or before closing small+ work (never on `tiny`).

## Post-`v0.4.0` rebase & `agy 1.5.19` adaptations (2026-11-28)

Rebasing `feat/agy-agnostic` onto `origin/main` `v0.4.0` (`d4b73ca`, PRs #76–#91) and upgrading
to `agy 1.5.19` added six targeted adaptations:

1. **11th agent `investigator`**: added canonical `plugins/cobot/agent-defs/investigator.md`
   (`agy_model: flash`, `claude_model: sonnet`), kept `investigator` in `NO_COMMANDS`, mapped it
   to `gemini-4-hydrogen-medium` in `SWARM_GEMINI4_MODELS`, and synced `agent-defs/challenger.md`
   with `v0.4.0`'s *Trust boundaries* and `Experts:` steps.
2. **Pure `agy` packaging**: added `hooks/grant.sh` to `STRIPPED_PATHS["agy"]` in
   `scripts/package-plugin.py` (34 skills, 11 agents, 0 warnings under `agy plugin validate --strict`).
3. **`agy 1.5.16–1.5.19` tools & global skills**: allowed `update_steps` in `_cobot_agy.py`
   (`ORCHESTRATION_TOOLS` + `NO_OPINION_TOOLS`) and sealed `~/.agents/skills/*` with `never` rules
   in `policy/default.rules` (alongside `~/.config/cobot/*` covering XDG `grants/` and F-58 parity
   for `agy *plugin* disable --all|-a|remove`).
4. **Gate `v0.4.0` strictness**: `verdict_is_session_ask()` rejects any `prompt_only` rule
   (`terraform apply`/`destroy`), keeping all `v0.4.0` critical asks (`terraform`, `hass-cli`,
   `claude mcp add`, `cobot-reverse` layers) in `force_ask`, while `gate_agy()` keeps refusing
   `cobot-rules grant` (`deny`).
5. **Skills & session brief parity**: aligned `/debug`, `/reverse`, `expert-gcp`
   (`~/.gemini/config/mcp_config.json`), `protocol.md`, and `cobot-session` (`Session grants are
   Claude Code only`).
6. **ADR-0009 & Decision 39**: renamed `docs/adr/0008-host-agnostic-core-and-agy-modes.md` →
   `docs/adr/0009-host-agnostic-core-and-agy-modes.md` (after `0008-session-grants.md`) and
   renumbered the decision from `#33` → `#39`.

## Post-PR #92–#97 rebase adaptations (2026-11-29, `main` `e58eac6`)

Rebasing `feat/agy-agnostic` onto PRs #92–#97 (ADR-0010, `fix/gate-false-asks`, `debug-remedy`,
`expert-iot-protocols`, `lab-projects`, `probe-agy-grants.sh`) required three targeted checks:

1. **ADR-0009 & Decision 39 slot preserved**: `main` skipped `0009` → `0010` and `38` → `40–43`,
   so ADR-0009 and Decision 39 merged cleanly in order with zero renumbering.
2. **IoT key printers, debug remedies, and `runs_nothing()` under `agy`**: carried the 10 new
   `ot-ctl` / `esphome` key-printer rules into `policy/default.rules` and verified in
   `test_gate_agy.py` that all IoT key printers and ops remedies (`kubectl apply`, `kubectl rollout
   restart`, `gcloud run deploy`, `hass-cli`) stay `force_ask`, while `ot-ctl dataset active -ns`
   and info-only runners (`npm run`, `just --list`, `bash --version`, `bash -n`) are `allow`,
   opaque `npm run <missing>` is session-cacheable `ask`, and `npm run deploy` is `force_ask`.
3. **Antigravity step 6 *Always Allow* note in `debug/SKILL.md`**: instructed the lead to confirm
   with `ask_question` if a local remedy command (`docker run`, `make`, `npm run`) could have been
   silenced by a session *Always Allow* cache.

## Post-`probe-agy-grants.sh` live runs (`2026-11-29`, `agy 1.5.19` → `1.5.20`)

Live runs of `scripts/spikes/probe-agy-grants.sh` in the owner's terminal exposed and then verified
the fix for a blocking subagent issue (pre-existing since `v0.3.0`) plus key `1.5.20` mechanics:

1. **Subagent file-tool alias conflict fixed (`ea9fb31`)**: declaring both `view_file` and
   `read_file` in `agents/*.md` passed `agy plugin validate --strict` silently but crashed every
   subagent executor at startup (`tool name conflict: multiple tools resolved with name
   "read_file"`). Decoupled `CLAUDE_TO_AGY` (`read_file`, `edit_file`, `write_file` only for
   `agents/*.md`) from the gate's full `READ_TOOLS`/`FILE_TOOLS`/`WRITE_TOOLS` sets (which keep
   both families), and added a `TOOL_ALIAS_GROUPS` check to `scripts/check-plugin.py`.
2. **Confirmed live on `agy 1.5.20` (`ffc2d14`, `docs/harnesses.md` & `antigravity-mechanics.md`)**:
   - `builder` starts cleanly via `invoke_subagent` and reaches `run_command` (`Agents: ok`).
   - `PreToolUse` `force_ask` holds both inside a running `builder` subagent (`c2-default ok`) and
     beside a workspace `auto_approve` hook (`b1 ok`).
   - `PostToolUse` fires on workspace hooks with 11 stdin keys, fires even after a failed
     `run_command` (exit 1) with `"error": ""` and no exit code (`a2`), and does not fire on calls
     denied by print mode (`a1`, `a3`, `b1`, `c1`, `c2`).
   - `permissions.allow` `command(prefix)` matches on word boundaries (`probe_allow` updated).
   - `--mode auto` was unavailable on the test account (fell back to `default`).

## Verification & known gaps

- Passed on rebased branch (`e58eac6` + `agy 1.5.19`/`1.5.20`): `ruff@0.17.6` check & format,
  `shellcheck` (including `probe-agy-grants.sh`), `check-plugin.py` (including `TOOL_ALIAS_GROUPS`),
  `sync-agents.py --check`, `markdownlint-cli2@0.24.2`, `cobot-memory check`, targeted `pytest`
  (including `test_gate_agy`, `test_agents_sync`, `test_check_plugin`, `test_iot_gate`,
  `test_iot_protocols_skill`, `test_ops_corpus`, `test_debug_skill`, `test_lab_projects_check`),
  throwaway-HOME `./install.sh --agy` + `agy plugin validate --strict` (0 warnings, `skills 35 ·
  agents 11 · rules 0 · hooks 1`), and live owner-terminal `probe-agy-grants.sh` on `agy 1.5.20`.
- 15 environment-only upstream test failures on macOS/Python 3.15 (expected green on Linux CI /
  Python 3.13): APFS case-insensitive `Dockerfile` (3) and non-UTF-8 `\xff.rs` (1), `/etc` →
  `/private/etc` symlink (1), Linux `/home` assumptions in `test_gate_f56_f60`/`f61_f62` (9), and
  Python 3.15 iterative JSON decoder in `test_gcp_mcp_check` (1).
- Remaining checks for Claude Code / CI before merge: `claude plugin validate plugins/cobot --strict`
  + `claude plugin validate . --strict`, Linux full `pytest` suite, and `zizmor` on `release.yml`.
- Optional owner-terminal follow-ups: manual TUI prompt-rejection check (`a4` in
  `probe-agy-grants.sh`) if Antigravity session grants are specced later, and a full `smoke-agy.sh`
  re-run on `agy 1.5.20`.
