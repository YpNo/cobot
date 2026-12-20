# Spec — every reference is reachable, and a long one says what it holds

size: small · profile: library · owner: YpNo · date: 2026-12-20 · revision 1

## Goal

Google's skill rules ("How we ship Google Agent Skills like products", read 2026-12-19) ask
that every reference be one hop from `SKILL.md` and that a reference over 100 lines open with
its contents, because an agent may read the head of a file and stop. Surveyed against cobot:

## Facts (read 2026-12-20, branch `chore/skill-hygiene`)

| # | fact | source |
|---|---|---|
| 1 | Three references are named by no `SKILL.md`: `references/learned.md` in `expert-gcp`, `expert-gha` and `expert-kubernetes`. `cobot-memory learn --promote` appends promoted lines there, so an expert never reads what was learned | `_cobot_knowledge.py`, a loop over `skills/*/references/*.md` |
| 2 | Every other reference is named in its `SKILL.md`. References that name a sibling (`versions.md`, `core.md`) point to a file the skill already names, so no file is reachable only through another | the same loop |
| 3 | Eleven references exceed 100 lines (103 to 199); ten have two or more `##` sections and none lists them at the top; `expert-containers/references/ci.md` is one workflow without sections | `wc -l`, `grep '^## '` |
| 4 | The 36 descriptions already say where a sibling takes over when two compete (`expert-esphome`, `expert-iot-protocols`, `lang-fallback`, `lang-terraform`, `expert-cicd`, `security-sweep`); knowledge skills are capped at 350 characters and sit between 293 and 361 | `scripts/check-plugin.py`, the descriptions |
| 5 | The eleven Claude Code agent files already set `effort` (`claude_effort` in `agent-defs/`, written by `scripts/sync-agents.py`); the field is supported for plugin subagents | `claude-agents/*.md`; code.claude.com/docs/en/sub-agents, read 2026-12-20 |

## Story

`scripts/check-plugin.py` gains two rules, so CI holds them:

1. A file in `skills/<name>/references/*.md` that `SKILL.md` does not name by its file name is
   a problem.
2. A reference over 100 lines with two or more `##` sections (code fences left out) carries,
   before its first section, a paragraph `Contents: a · b · c`: one entry per section, in
   order, each the start of that section's heading.

The three `SKILL.md` files name `references/learned.md`; the ten long references gain their
contents paragraph.

## Not in scope

- Descriptions (fact 4) and agent effort (fact 5): nothing to change.
- Per-skill version numbers, a link checker, scripts inside skills: cost over return for one
  plugin and one owner.
- Teaching `learn --promote` to write the pointer: the contract check fails the promotion's
  pull request until `SKILL.md` names the file, which is enough.

No challenger: no gate code, two rules in a contract check, content edits a test reads back.

## Tasks

| # | task | proof |
|---|---|---|
| T01 | tests first in `tests/test_check_plugin.py` | fail before the rules exist |
| T02 | the two rules in `scripts/check-plugin.py` | T01 passes; the real plugin then fails on 13 files |
| T03 | name `learned.md` in three skills; contents in ten references | `scripts/check-plugin.py` prints ok |
| T04 | CHANGELOG | markdownlint |
