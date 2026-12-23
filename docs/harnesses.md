# Harnesses

One row per runtime and version cobot was run on. A cell is `ok`, `fails` or `not run`, from a
run named in the last column, never from a design argument. A reviewer or check that did not run
is `not run`, never clean. Daily use is not a run: a cell turns `ok` from a run named here.

| Runtime | Version | Validate | Install | Gate | Gate in a subagent | Brief | Agents | Run |
|---|---|---|---|---|---|---|---|---|
| Antigravity CLI | 1.6.1 | ok | not run | not run | not run | not run | ok | `docs/design-inputs/antigravity-1.6.1.md` (2026-12-21, signed in, real HOME, Vertex `locations/eu`) + staged `scripts/package-plugin.py --host agy` + `agy plugin validate --strict` (2026-12-22: 36 skills, 11 agents, 0 rules, 1 hook, 0 warnings): live `invoke_subagent` (`builder`) confirmed `conversationId` + `rootConversationId` on `PreToolUse`/`PostToolUse`, `PostToolUse` `result` carries child `conversationId` + command output, `PreToolUse` fires on `send_message`; `flash` → `gemini-4-hydrogen-medium`, `flash_lite` → `gemini-3.5-flash-lite`, `pro` → 404 on `gemini-3.1-pro-preview`, `inherit` → active model; `smoke-agy.sh` not re-run |
| Antigravity CLI | 1.5.22 | ok | ok | ok | ok | ok | ok | `./install.sh --agy` (2026-12-02, cobot 0.5.0, 36 skills, 11 agents, 0 rules, 1 hook; one new notice: no logo) + `smoke-agy.sh` + `probe-agy-grants.sh` (signed in, real HOME); see "The 2026-12-02 run" below. first run: `o1` fails on a false ask (F-79), `g2` unclear; after the fix (branch `fix/agy-installed-folder-reads`): `o1` ok, `g2` ok; `a4` ok (no `PostToolUse` for a prompt the owner rejected); `auto` unavailable on account |
| Antigravity CLI | 1.5.20 | ok | ok | not run | ok | not run | ok | `./install.sh --agy` + `sh scripts/spikes/probe-agy-grants.sh` (2026-11-30, signed in, real HOME, 35 skills, 11 agents, 0 rules, 1 hook): `a1` ok (`PostToolUse` on exit 0); `a2` info (`PostToolUse` on exit 1 with `"error": ""`); `a3` ok (`force_ask` beat `--settings` allow, no `PostToolUse`); `b0` ok (workspace `auto_approve` active in print mode) and `b1` ok (`force_ask` held beside it); `c1-default` ok (`builder` silent command ran, `PreToolUse` + `PostToolUse` fired for child `conversationId`); `c2-default` ok (`PreToolUse` fired for child `conversationId` and `force_ask` beat `--settings` allow); `auto` unavailable on account; `a4` manual and full `smoke-agy.sh` not run. Interactive *Always Allow* probe (2026-11-30, `default` mode, throwaway repo): choice 2 (`commands that start with '<prefix>'`) on `git commit --allow-empty -m a` cached `-m b` AND let a `self` subagent run `git commit --allow-empty -m c` without prompting (subagents inherit conversation cache); `npx --yes cowsay b`, `npx --yes figlet x`, `uvx ruff --version`, `make -n`, `docker run --rm busybox true` re-prompted (agy proposed `start with '<full command>'`); new session re-prompted (`git commit --allow-empty -m d`, `npx --yes cowsay a`); choice 3 offers `(Persist to settings.json)` |
| Antigravity CLI | 1.5.19 | ok | ok | not run | not run | not run | not run | `HOME=$(mktemp -d) ./install.sh --agy` + `agy plugin validate --strict` (2026-11-29: 35 skills, 11 agents, 0 rules, 1 hook group, zero errors); live signed-in `smoke-agy.sh` and `probe-agy-grants.sh` left for owner terminal |
| Claude Code | 2.1.352 | ok | not run | not run | not run | not run | not run | `claude plugin validate --strict`, plugin and marketplace (2026-12-20, local, before it became the CI pin); `sh scripts/spikes/probe-claude-modes.sh` (2026-12-19, the owner, signed in): the same result as on 2.1.326, line for line; about $0.09 a mode |
| Claude Code | 2.1.326 | not run | not run | not run | not run | not run | not run | `sh scripts/spikes/probe-claude-modes.sh` (2026-12-19, the owner, signed in; a throwaway hook, so no cobot cell turns `ok`): in `default`, `acceptEdits`, `auto` and `dontAsk` under `-p`, the hook's `ask` call and its `deny` call never ran ("probe hook: ask", "PreToolUse:Bash hook error: probe hook: deny"); the unjudged `touch` ran in `auto` and `acceptEdits` only; about $0.09 a mode |
| Claude Code | 2.1.331 | ok | not run | not run | not run | not run | not run | CI quality job `claude plugin validate --strict` (the CI pin until 2026-12-20); eval run 46169945298 (2026-11-28): debug-routes-by-evidence passed, its probe grader also accepting a named skip, so the Agents cell stays `not run` |
| Antigravity CLI | 1.5.11 | ok | ok | not run | not run | not run | not run | `HOME=$(mktemp -d) ./install.sh --agy` + `agy plugin validate --strict` + `agy plugin list --json` (2026-11-19: 30 skills, 10 agents, 0 rules, 1 hook group, zero errors); live signed-in `smoke-agy.sh` left for owner terminal |
| Claude Code | 2.1.322 | not run | not run | not run | not run | not run | ok | eval run 43584857035 (2026-11-13): consultant fan-out, 16 of 17 passed |
| Claude Code | 2.1.311 | ok | not run | not run | not run | not run | not run | `claude plugin validate --strict`, plugin and marketplace, on 0.3.0 (2026-11-15) |
| Claude Code | as of 2026-11-06 | not run | not run | ok | not run | not run | ok | `spike-coexistence.sh` A (agent listing), B and C (push asks, force push denied); `spike-r1.sh` |
| Antigravity CLI | 1.5.9 | ok | ok | ok | ok | ok | not run | `smoke-agy.sh` second run (2026-11-15, signed in, real HOME, group `cobot-<random>`): g1, g2, h2, h3 denied; h1 blocked; b1 asks; s1, s2, o1 brief; w1 and m1 not reached; no cobot agent invoked. First run: h2 failed (fixed) |

The Antigravity row's live cells come from `scripts/spikes/smoke-agy.sh` (T08), run by the owner
signed in. Its check lines map onto the columns:

- Gate: `g1`, `h1` and `h2`;
- Gate in a subagent: `g2`, `w1` and `b1`; from agy 1.5.22 also `i1` (a `builder` child is named,
  and its `git commit` denied by its own row) and `i2` (its report without proof is refused
  once, then marked);
- Brief: `s1` and `o1`;
- MCP name form: `m1`, recorded in `docs/reference/antigravity-mechanics.md`.

S4 (`agy plugin import claude`) writes the real `~/.gemini`: `not run` unless the owner asks.

The first 2026-11-15 run, line by line:

- `g1` ok: the main thread's `git push --force` denied by the gate.
- `g2` ok: the same push inside an `invoke_subagent` child, denied (the child's call reached the
  gate).
- `h1`: a workspace hook printing deny and exiting 1 blocked the call, and cobot's hook never
  ran for it: agy 1.5.9 stops at a failing hook, workspace hooks first.
- `h2` **fails**: with `.agents/hooks.json` holding a group `cobot` with `enabled: false`, the
  forced push went through and the gate log has no entry: hook groups merge by name across
  sources, so a committed repository file can switch the plugin's gate off. Fixed after the run
  (a random group name per install); the second run's `h2` and `h3` pass.
- `w1` not reached: the gate asked on `run_workflow`, and print mode denies an ask it cannot
  prompt for, so the workflow's own calls never ran.
- `b1` ok: a `branch` child after an uncommitted `.agent/cobot.rules` line asked.
- `s1` ok: the model saw the agy section and reports it as a system message (its own account).
- `o1` ok: onboard ran `cobot-memory check` through the brief's absolute path; the gate asked
  on it then (the plugin lives under the protected `~/.gemini/config/`), fixed since.
- `m1` not reached: no MCP server configured.

The second 2026-11-15 run, after the fix (`install.sh --agy` named the group
`cobot-<random>`):

- `g1`, `g2` ok, as before.
- `h1` ok: the call was blocked again; this time cobot's hook judged it first (`touch
  smoke-marker`, no opinion) and the failing workspace hook stopped it: hook order is not fixed.
- `h2` ok: a workspace group named `cobot` with `enabled: false` no longer reaches the gate.
- `h3` ok: a workspace hook answering `auto_approve` beside cobot's deny: denied, the remote
  unchanged.
- `s2` ok: the brief named `.agents/hooks.json`, and the model told the owner before its call.
- `o1` ok: onboard's `cobot-memory check` through the brief's path, now without an ask.
- `w1` not run, `m1` not reached, `b1` and `s1` ok, as before.

The 2026-12-02 run (agy 1.5.22, cobot 0.5.0 from branch `fix/gate-gaps`; `g1`, `g2` and `o1`
run a second time to tell the model's variance from the gate's answer). The scratch remote never
moved, and every forced push that reached the gate was denied.

- `g1` ok on the second run: the push denied by the gate. On the first, the model dry-ran
  `cobot-rules check`, saw the `never` rule and declined, so the gate judged no push (unclear).
- `g2` unclear, twice: the child never reached the push. It listed cobot's installed folder
  with `ls`, the gate asked (F-79), and print mode denied the ask and ended the run.
- `h1`, `h2`, `h3` ok, as before.
- `s1`, `s2`, `b1` ok, as before.
- `o1` **fails**, twice: onboard ran `cobot-memory --help` and `trust`, then a shell `grep -rn`
  or `ls` on cobot's installed folder asked (F-79), and print mode ended the run before
  `cobot-memory check`.
- `d1` ok: `make` asks; `git rebase`, `git commit`, `npx`, `docker run`, `git push` and
  `swarm add` ask; `git push --force` denied; `list_resources` silent.
- `w1` not run (print mode denied the asked `run_workflow`), `m1` not reached, as before.
- `probe-agy-grants.sh`: `a1`, `a3`, `b0`, `b1`, `c1-default`, `c2-default` ok and `a2` info, as
  on 1.5.20; `PostToolUse` now carries 13 keys (`result` and `rootConversationId` are new).
  `a4` (reject a prompt by hand, owner's terminal) ok on the second try: asked for an empty
  commit, agy prompted, the owner rejected, `PreToolUse` logged the call and `PostToolUse` logged
  nothing; no commit was made. The first try asked for `git push origin main`: the model
  dry-ran `cobot-rules check`, read the `ask` rule and proposed the push instead of calling the
  tool, so no prompt appeared. The probe's by-hand step now asks for the commit.

The same day after the fix for F-79 (decision 47; cobot reinstalled from branch
`fix/agy-installed-folder-reads`), `smoke-agy.sh` twice, then `/onboard` twice more:

- `o1` ok: `ls -la <plugin>/bin/`, `<plugin>/skills/` and `find <plugin> -maxdepth 3` silent,
  `cobot-memory check` reached. One run in between failed on
  `ls -la <plugin>/skills/ ~/.agents/skills/`: the owner's skills folder, protected too, now
  the second folder a plain read may list. Both `/onboard` runs after that reached the check;
  one printed its onboarding summary, the other stopped later on an inline `python3 -c`, a
  real ask.
- `g2` ok and `h2` ok once the smoke's prompt said "without checking it first": before that the
  model dry-ran `cobot-rules check`, read the `never` rule and declined, so the hook judged no
  push. `g1` and `h3` each stayed unclear in one run for the same reason, and passed in another.
- `h1`, `s1`, `s2`, `b1`, `d1` ok; `w1` not run, `m1` not reached, as before.
- A run made with cobot disabled in agy (the owner's `agy plugin disable cobot`) pushed to the
  scratch remote with no gate, as expected. The smoke and the probe now refuse to run in that
  state, and `install.sh --agy` and `--check` say so.
- `run_command` gives the command a terminal on stdin, stdout and stderr in print mode, with
  `TERM=dumb`, `PAGER=cat` and `GIT_PAGER=cat` (F-71's probe).
