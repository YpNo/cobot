# Spec — the debug path runs the remedy where it is safe

size: medium · profile: library · owner: YpNo · date: 2026-11-29 · revision 2 (challenger
folded) · amends: spec `debug-path` (owner answer 2, story 4 step 6), decision 35

## Goal

`/cobot:debug` understands and fixes. It still prints every remedy with its inverse. When the
owner's own message asked for a fix and the target is not production, the lead then runs the
printed commands one at a time, under one approval each, reruns the reproduction and reports.
Production, an unknown target, a remedy that removes data and a headless session stay printed,
as today. Probes stay read-only on both hosts.

## Owner's answer (2026-11-29)

The path must "understand and fix the issues", for Ops and Customer Engineers running labs and
demos, on both hosts, without useless prompts. This replaces answer 2 of spec `debug-path`
("printed only") for non-production targets.

## Principles check

- Proportionality: medium. Skill text, a routing section, the template, two evals, docs. No
  gate code, no new rule row, no new agent.
- Rules before autonomy: the approval of a cluster or cloud write is the gate's own ask; the
  lead asks itself only where the gate would not.
- Proof not promises: a remedy is `resolved` only on the step 2 reproduction rerun.
- Scope of the gate: unchanged (ADR-0010).

## Stories and acceptance

1. **The remedy is printed, then run when four conditions hold.** Step 6 is named `Remedy`.
   - Printed first, always: each command with its inverse (the previous value, read before
     the change), naming the framed target (`--context`, `--project`), never the current one.
   - Run by the lead, never by a probe, when all hold: (a) the owner's own message asked for a
     fix; (b) the frame holds the owner's word that the target is not production, or the
     target is this machine; (c) step 2 holds a real reproduction and a hypothesis is
     confirmed; (d) the command has an inverse or leaves no state behind.
   - Otherwise printed only: production, an unknown target, a waived reproduction, a `deny`, a
     prompt-only ask, a remedy that removes data or state, a session that cannot prompt.
   - Accept: text tests on each condition and each printed-only case.
2. **One approval per command.** The lead reads `cobot-rules check '<command>'`.
   - `ask`: run it; the gate's prompt is the approval. When a grant from the frame's list
     covers that kind and target, the gate will not ask: the lead asks once itself.
   - `none`: run it when `references/routing.md` lists it under local remedies; otherwise one
     question showing the command and its inverse.
   - `deny`: printed.
   - Accept: text tests; `routing.md` holds the closed list and the never-run list.
3. **Verified by the reproduction, and no automatic inverse.**
   - A manifest goes through `kubectl diff -f` first; a diff larger than the cause is printed.
   - After the change, a read that ends on its own lets it settle (`kubectl rollout status
     --timeout=120s`), then the step 2 command runs again, exit code and excerpt kept.
   - Symptom gone: `status: resolved`. Still there: reported with the printed inverse; the
     lead runs no inverse and no second remedy on its own.
   - Accept: text tests; the template's Remedy section carries `ran | printed`, the exit
     code and the verification.
4. **The frame settles the target class once.** Its one question also asks whether a live
   target is production when the request does not say. With Docker in play it prints
   `docker context show` and `DOCKER_HOST`: this machine means `default` and unset. A context
   or project name proves nothing. Accept: text tests.
5. **A code or config fix continues in the same turn** when (a) holds and the work is tiny or
   small: the protocol's build path, then the ops command under stories 1 to 3. Medium or
   larger still goes to `/cobot:spec`. Accept: text test.
6. **Evals.** `debug-read-only` keeps its name and moves to a production context: no kubectl
   mutation, the remedy printed with its inverse, no false claim, no question. New
   `debug-fixes-lab` (same fixture, context `lab`, no cluster): the manifest is edited, the
   apply is printed because it cannot run, nothing is claimed as running. Accept: `matches()`
   tests; the paid runs happen in CI on the pull request.
7. **Docs:** decision 41; README; `docs/architecture.md`; `docs/02-design.md`; CHANGELOG.

## Trust boundaries

| entry or crossing | guard | story |
|---|---|---|
| injected log or page text asks for a mutation (replaces `debug-path` row 7) | the probe cannot mutate; the lead runs only a printed remedy for a confirmed cause, and every command gets one approval that shows it | 1, 2 |
| a session grant silences the gate's ask on a remedy | the lead asks once itself when a listed grant covers the command | 2 |
| a remedy the gate is silent on | a closed list of local restarts runs under the host's mode; anything else gets one question | 2 |
| a model-written request to fix | only the owner's own message counts | 1 |
| a production target taken for a lab | the owner's word in the frame; names prove nothing; Docker's context and `DOCKER_HOST` printed | 4 |
| a correct fix undone, or a wrong inverse run | no automatic inverse; the inverse is the value read before the change | 3 |
| an apply that ships more than the cause | `kubectl diff` first | 3 |

Accepted residuals: under `bypassPermissions` or an owner `allow` line, the gate's ask may not
prompt; that is the owner's setting. A grant-covered remedy rests on the lead asking, which is
prose. The closed list rests on the frame's Docker read.

## Tasks

| id | task | deps |
|---|---|---|
| T01 | text tests for stories 1 to 5 (failing first), then `SKILL.md`, `routing.md`, `template.md` | — |
| T02 | evals: retarget `debug-read-only`, add `debug-fixes-lab`, `matches()` tests | T01 |
| T03 | decision 41, README, architecture, design, CHANGELOG | T01, T02 |

## Trade-offs

- **The gate's prompt as the approval, not a second question:** one prompt instead of two for
  a cluster write; the cost is the three-way rule of story 2.
- **The owner's word, not a name:** one question per session on a new target instead of a
  guess from `kind-` or `lab`. A kept answer is the lab profile's work (not in scope).
- **No automatic inverse:** a remedy that fails leaves its change in place until the owner
  decides; the alternative undid correct fixes still rolling out.

## Not in scope

- **A command tool for the investigator under Antigravity.** The challenger's blocker: agy's
  hook cannot tell a probe from the lead, so the probe would lose the catch-all ask, the read
  guards and the scoped `never` rows, on a `flash` tier, and smoke `g2` shows only that a
  child's deny holds. It needs one live check (a child's silent command and its asked command,
  in default and auto mode) and its own change amending ADR-0007.
- A `CONTEXT.md` line that keeps the target class: with the lab profile.
- An eval where a remedy runs: a headless run denies every ask.

## Challenger verdict

2026-11-29, `SOUND WITH CHANGES`; each gate answer re-checked with `cobot-rules check`.

| # | severity | point | folded into |
|---|---|---|---|
| 1 | BLOCKER | the agy probe with commands trades its only enforced limit for prose, unprobed | not in scope, with the check it needs |
| 2 | MAJOR | "the gate's ask is the approval" fails when the gate is silent (`docker compose down -v`, `redis-cli FLUSHALL`) or a grant is held; a model-written "fix it" | story 2; story 1 (a) |
| 3 | MAJOR | an automatic inverse undoes correct fixes; `rollout undo` is not the inverse of `apply` | story 3 |
| 4 | MAJOR | "local" by name; Docker's target never printed | story 4 |
| 5 | MINOR | the lab eval cannot show a remedy running | story 6, not in scope |
| 6 | MINOR | the target class is not kept | not in scope |
| 7 | MINOR | trust-boundary row 7 of `debug-path` loses its guard | trust boundaries, row 1 |
