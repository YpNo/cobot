# Spec — a builder cannot edit the spec it is judged by (F-83)

size: small · profile: library · owner: YpNo · date: 2026-12-19 · revision 2 (challenger folded)

## Goal

Each builder's prompt says "never edit `.agent/`, specs…", and nothing enforces it:
`cobot-rules check .agent/specs/x.md --tool Edit --agent python-builder` matches no rule. The
lead ticks a task against the spec's acceptance (`/cobot:build` step 3), so a builder that
rewrites the acceptance rewrites its own judge. Three sources read on 2026-12-19 state the rule:
"the actor must not be able to write to the judge's inputs" (0xjmori, "Harness, Loop and
Graph"), a hook that locks an approved spec (`ai-driven-dev/framework`), and a coder that must
not approve its own change (Google Cloud, "Choose the right topology for AI agents"). ADR-0010
point 4(b): a plain form (an `Edit`) reaches what the protocol forbids.

## Facts (read 2026-12-19, branch `docs/gate-auto-mode`)

| # | fact | source |
|---|---|---|
| 1 | File rows take an agent scope; `judge_file` keeps a row when `applies(rule, tool, agent)`; a `never` or `ask` row written for `Edit` also covers `MultiEdit` and `NotebookEdit` | `bin/cobot-rules`, `FILE_TOOL_ALIASES` |
| 2 | Precedent: six rows `never Bash(git commit*) @<builder>`, one per builder, kept in step with `agent-defs/*builder.md` by a test | `policy/default.rules`, `tests/test_builder_commits.py` |
| 3 | No builder flow writes a spec: the brief is "the task row, its acceptance, the files in scope" and the lead ticks the task; `/cobot:spec` and `/cobot:onboard` write specs from the main thread | `skills/build`, `skills/spec`, `skills/onboard` |
| 4 | `lang-fallback` and `lang-terraform` say to record commands in `.agent/CONTEXT.md` without saying who, so the rest of `.agent/` stays out of this lock | `skills/lang-*/SKILL.md` |
| 5 | A script that writes a file (`echo > f`, `sed -i`, `perl -pi`, `dd of=`, `… \| tee f`) is refused for every caller; a relative pattern matches at any depth, so a worktree's `.agent/specs/` is covered | `cobot-rules check` |
| 6 | The shell check of protected files reads rows without an agent scope only, and asks on any word that names the file, a read included | `protected_file_touched` |
| 7 | Antigravity's payload names no agent, so agent-scoped rows apply under Claude Code only | `policy/default.rules`, comment on the commit rows |

## Story

Twelve default rows: `never Edit(.agent/specs/*) @<builder>` and `never Write(.agent/specs/*)
@<builder>` for the six builders, with the reason "the lead owns the spec; report under Open
instead". A builder's `Edit`, `Write`, `MultiEdit` or `NotebookEdit` on a file under
`.agent/specs/`, at any depth and through a symlinked folder, is refused. Each builder's prompt
keeps its sentence; `docs/configuration.md` names the rows beside the commit rows.

As today: the main thread and every other agent edit specs freely; a builder edits tests,
sources, `.agent/CONTEXT.md` and any other file as before; a builder reads the spec (`Read`,
`cat`, `grep`) silently.

## Trust boundaries

- The builder's context can hold hostile text (a dependency's README, a test fixture). The spec
  is what the lead judges it against; the row keeps that file outside its reach by the edit tools.

## Not in scope

- Tests: a builder writes them first; which test a task may change is the lead's review.
- A copy or a move over the spec (`cp /tmp/x .agent/specs/a.md`, `mv`): the builder has to
  write the new text elsewhere first, a command composed to pass the gate (ADR-0010 point 1).
  `docs/configuration.md` says the lock is not complete. `rm`, `git checkout --` and
  `git restore` put no text of the builder's choosing in the spec. The lead sees all of them
  in `git status`.
- An agent name in another letter case (`Python-Builder`): the host's name, ADR-0010 point 4.
- The rest of `.agent/` (fact 4), the changelog, versions and lock files: a task may name them.
- Antigravity (fact 7).

## Challenger verdict (2026-12-19): SOUND WITH CHANGES

No shipped flow has a builder write under `.agent/specs/`; no sibling path over-matches
(`.agent/specs-old/`, `specs/`); `MultiEdit`, `NotebookEdit`, `./`, absolute, `sub/../` and
linked-folder forms are refused; `cat`, `grep` and `ls` on the spec stay silent.

| # | severity | objection | answer |
|---|---|---|---|
| 1 | MAJOR | `cp` and `mv` over the spec are silent, so the lock is not complete | not covered, and said so in the docs: ADR-0010 point 1, the command is composed to pass the gate; rows for each copying command have no end |
| 2 | MAJOR | another letter case of the agent name passes; a seventh builder gets no row | case is outside the model; the test reads `agent-defs/*builder.md`, so a new builder fails it until its rows exist |
| 3 | MINOR | the pattern refuses a fixture under `tests/fixtures/.agent/specs/`, with no allow line | `never` kept (the commit precedent; an ask from a subagent stops the task mid-way); the case is documented and tested |
| 4 | MINOR | fact 5 did not name `tee`; the test list missed spellings | fact 5 and T01 extended |
| 5 | MINOR | `.agent/CONTEXT.md` holds the verified commands and stays open; the prompts say more than the rows enforce | out of scope (fact 4): two skills have a builder record commands there. The prompt keeps the wider sentence |
| 6 | MINOR | no existing scope reaches the six builders | twelve rows, as for the commit rows |

## Tasks

| # | task | proof |
|---|---|---|
| T01 | tests first in `tests/test_builder_spec_lock.py` | the refusals fail before the rows exist |
| T02 | twelve rows in `policy/default.rules` | T01 and the gate test files pass |
| T03 | `docs/configuration.md`, CHANGELOG; F-83 added and closed | markdownlint |
