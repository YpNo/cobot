# Backlog after 0.4.0

What is still wanted after the 0.4.0 release, gathered on 2026-11-28 from FINDINGS, the
specs, the journal, the ADRs, the design and switch plan, the harness table and the blocked
evals. Each item names where it comes from, who it waits on, and what done looks like. Start
the next session from here: pick one item, then `/cobot:spec` it (one spec, one branch, one
PR).

Dropped as already done: 62 of the 75 findings, every idea in owner-ideas-03 §1–§4, all of
owner-ideas-02 except the rest of I-9, and about 30 journal `Open:` lines that later work
resolved.

## 1. Security gaps in the gate

| item | source | waits on | done looks like |
|---|---|---|---|
| **F-72**, MEDIUM: a git verb's own options run commands (`git clone -c core.fsmonitor=x`, `--upload-pack`, `-u`, `gh repo clone -- -c`), plus `rsync -e` and `RSYNC_RSH` | FINDINGS F-72 | a spec | these ask, in both runtimes |
| **F-50**: `python3 -m homeassistant_cli` is not read as `hass-cli` (`pipx run` already asks) | FINDINGS F-50 | a spec | read as `hass-cli` |
| **F-51**: a token inside an option, `docker run --env=HASS_TOKEN=…`, only asks as `docker run` (`-e` is already refused) | FINDINGS F-51 | a spec | the joined form is judged like `-e` |
| **F-74**, LOW: the words after `claude mcp serve` are not read | FINDINGS F-74 | a spec | read as a nested claude, once commander's handling is checked |
| **F-71**, LOW: does agy's `run_command` have a terminal? | FINDINGS F-71 | the owner's terminal | `test -t 1 && echo tty` run through agy; if it has a terminal, the pager half of story 6 is built |
| **Unfiled residuals**: build-tool variables (`GOFLAGS`, `MAVEN_OPTS`, `GRADLE_OPTS`, `JAVA_OPTS`); a read stuck on a hung NFS or FUSE mount; no deadline on the report and handback hooks; `gh api repos/*` GETs silent for read-only agents; the "Not covered" lists in `docs/configuration.md` | JOURNAL, spec gate-f63-f65, configuration.md | a decision | each filed as a finding, or accepted in writing |
| **Grant coverage**: `gcloud storage`, IAM bindings and `kubectl patch` without `--patch-file` stay asking; no workflow agent was probed with a grant | ADR-0008 | a decision | a probe, or "they stay asking" recorded |
| **Accepted risks**: F-26 (`.git/config` in an archive), F-59 (run-time data in a whole word), F-67 (renamed `claude` copies), F-68 (inherited `CLAUDE_CODE_*`) | FINDINGS | their reopen condition | nothing, unless a condition fires |

## 2. Features

| item | source | waits on | done looks like |
|---|---|---|---|
| **Sweep checks for AX (F-75)**: an AX Task with `spec.debug: true`, and an `ax-server` Service exposed outside the cluster | FINDINGS F-75; the owner chose "1 and 2" | a spec | both rule-pack checks merged with tests |
| **Gate the Read tool for agents** (`.env`, `~/.kube/config`), shared by the sweep and consult paths | spec debug-path; ADR-0008 residuals | a spec | the Read tool is denied those paths for read-only agents |
| **Switch to user scope** (F-04): cobot enabled for every repository, the legacy scaffold retired | docs/03-switch-plan.md, design §12 | the owner's go (its preconditions look met) | the eight steps run, a fresh session lists only `cobot:*`, rollback tested once, then the workstation-starter PR |
| **The rest of R3**: `expert-iot-protocols`, `expert-electronics` (with evidence grades), Jira and Confluence through the Atlassian MCP (writes ask), an MCP builder skill, `cobot-delivery-extra` (ArgoCD, Crossplane, OPA), a GDC/S3NS expert | design §12; owner-ideas-02 I-9 | the owner's priority | each specced and built, or dropped |
| **`deep-review`** | design §12 | an eval showing inconsistent fan-out | parked until then |
| **Eval `debug-reproduce-first`** | spec debug-path | a spec | the case exists and passes |

## 3. Evals and proofs not run

| item | source | waits on | done looks like |
|---|---|---|---|
| **`reverse-inspect-first` grades in the reply**: on CI 2.1.331 (run 46170320106, main deb733e) it passed 1 of 3; the two others answered well but gave their value table file offsets, not a grade column, because the reverse skill asks for grades in the record only (`debug-routes-by-evidence` 3/3 in run 46169945298 and `reverse-device-declared` 3/3 passed) | CI runs 46170320106, 46169945298 | a small PR | the reverse skill's answer carries a grade per claim, as evidence.md R-1 says; the case passes 3 of 3 |
| **Harness table**: no row for the CI pin 2.1.331; the 2.1.322 row is mostly `not run`; under agy, agents, `w1`, `m1` and S4 not run | docs/harnesses.md | named runs | each cell filled from a run |
| **Nested bypass-mode spike**: the gate inside a nested `--dangerously-skip-permissions` or `--restricted` claude | spec gate-f58 | the owner's terminal | run and journaled |
| **cobot-reverse facts**: `podman network create --internal` egress under rootless netavark; binwalk 3 flags against `--help`; `tshark -z` options | spec cobot-reverse | a machine with those tools | each verified, the allowlists widened or kept |
| **Small probes**: zsh dotglob rows (zsh not installed here); plugin ids matched without case; whether a plugin can ship rules | JOURNAL; claude-code-mechanics.md | a probe each | each answered in the mechanics reference |

## 4. Upstream and external

| item | source | waits on | done looks like |
|---|---|---|---|
| `builder-routing` proof grader (rustup has no toolchain in a fresh eval HOME) | evals-blocked/README.md | upstream | grader back under `evals/` |
| `onboard-runs-question` graders (`AskUserQuestion` denied under `dontAsk`) | evals-blocked/README.md | upstream | graders back, with a way to answer |
| anthropics/claude-code#104631 (eval Bash cannot write under `/tmp`) | claude-code-mechanics.md | upstream | the `TMPDIR` workaround removed |
| Plugin `bin/` not on PATH under `claude plugin eval` | claude-code-mechanics.md | the owner, if worth filing | filed, or left with its workaround |
| agy hook groups not namespaced per plugin | ADR-0007 | **frozen by the owner (2026-11-16)**: not raised until the owner brings it back | — |
| AX v0.4.0 final; Substrate `threat-model.md` and `extensibility.md` unread | JOURNAL (PR 90) | upstream release | version lines re-checked, both pages read |
| F-02: two `reported` lines (Dependabot groups for github-actions, LuCI) | FINDINGS F-02 | an official page / a probe | both verified or dropped |
| F-11: Tasshack's workflows | FINDINGS F-11 | the owner (the target repository's follow-up) | through contribute, or left in the fork |

## 5. Housekeeping

| item | waits on | done looks like |
|---|---|---|
| Tag `v0.4.0` and the GitHub release | the owner, after PR 91 | release published |
| Currency: Claude Code 2.1.332 (CI pins 2.1.331), `markdownlint-cli2-action` v25.1.0 (pinned v25.0.0), `zizmor-action` v0.9.2 (pinned v0.8.1) | the owner | pins bumped in one PR, or the gap accepted |
| Journal compaction: `.agent/JOURNAL.md` is about 785 lines, past its 400-line mark | the owner | `cobot-memory compact` run |
| 76 `reported` knowledge lines across the skills | `/cobot:learn` passes | refreshed or dropped |
| CLI help gaps: `cobot-memory --help` omits `stamp --tree`, `journal add --check`, `learn --allow-reported` and `reverse list [--open]`, and says `check` fails on a bad debug record but not a reverse one; `cobot-rules --help` omits `report` and `handback`; `check`/`explain --tool T --agent A` and `risks`/`compact` are in no user doc | a small PR | each usage line and `docs/configuration.md` name them |
| The 0.4.0 docs audit (README, architecture, configuration, development, harnesses, 02-design) was folded into the release PR; `docs/01-decisions.md`, `03-switch-plan.md` and `SECURITY.md` were found accurate | — | — |
