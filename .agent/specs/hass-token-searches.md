# Spec — a search for a Home Assistant token name is not a setting (F-80)

size: small · profile: library · owner: YpNo · date: 2026-12-05 · revision 2 (challenger folded)

## Goal

`sets_variable` reads any word `NAME=…`, anywhere in a segment, as a setting of `NAME`. So a
search for the name is refused as if it set a token: `grep HASS_TOKEN= .env`, `git grep -e
HASS_TOKEN=`, `rg HASS_TOKEN= .`, `grep -n "HASS_TOKEN=" .env` (all deny today), and `grep
HASS_SERVER= .env` asks with the server note. ADR-0010 point 6: a false refusal on a plain form
is a defect. A search is how an operator checks whether a `.env` or a config names the token.

## Facts (read 2026-12-05, branch `fix/agy-installed-folder-reads`)

| # | fact | source |
|---|---|---|
| 1 | `strip_wrappers` drops leading assignments and wrappers (`sudo`, `timeout`, `env` without options) and returns the command from its program on | `bin/cobot-rules` |
| 2 | real settings that must stay refused: `HASS_TOKEN=x cmd`, `sudo HASS_TOKEN=x cmd`, `env HASS_TOKEN=x cmd`, `env -i HASS_TOKEN=x cmd`, `export HASS_TOKEN=x`, `make HASS_TOKEN=x`, `kubectl set env deploy/x HASS_TOKEN=x`, `docker run -e HASS_TOKEN=x img` | `cobot-rules check` |
| 3 | a search program's operands are patterns and files and set no variable, except a pager option that runs a command line: `git grep -O`, `ack --pager`, `ag --pager` | grep, rg, git-grep, ack, ag man pages |
| 4 | `NAME=` with an empty value writes no secret into the command | — |

## Story — searches and empty values set nothing

1. When the segment's program (after `strip_wrappers`, and git's global options) is a search
   program — `grep`, `egrep`, `fgrep`, `zgrep`, `xzgrep`, `bzgrep`, `ugrep`, `rg`, `ag`, `ack`,
   `git grep`, `git log`, `git diff`, `git rev-list` — its operands are not read as settings,
   unless one is `-O`, `--open-files-in-pager` or `--pager`. The words before the program
   (assignments, wrappers) still are.
2. A bare `NAME=` word with nothing after `=` sets nothing (as F-51's option forms already
   require a value).

Silent after the change: `grep HASS_TOKEN= .env`, `git grep -e HASS_TOKEN=`, `rg HASS_TOKEN= .`,
`grep -n "HASS_TOKEN=" .env`, `grep "HASS_TOKEN=.*" .env`, `timeout 5 grep HASS_TOKEN= .env`,
`grep -c HASS_TOKEN= .env | wc -l`, `git log --grep HASS_TOKEN=x`, `grep HASS_SERVER= .env`,
`echo HASS_TOKEN=`, `ugrep HASS_TOKEN= .env`, `xzgrep HASS_TOKEN= .env.xz`, `git diff -G
HASS_TOKEN=`, `git rev-list --all --grep HASS_TOKEN=`, `git -C repo grep -e HASS_TOKEN=`.

Still refused: every line of fact 2; `HASS_TOKEN=x grep foo .env`, `sudo HASS_TOKEN=x grep foo
.env`; `echo HASS_TOKEN=abc`; `git commit -m HASS_TOKEN=abc`; `printf "HASS_TOKEN=%s\n" x`;
`export HASS_TOKEN` and `read HASS_TOKEN` (setters, unchanged); `sudo -E HASS_TOKEN=x grep foo
.env`, `nice -n5 env HASS_TOKEN=x grep foo .env`; `git grep -O 'HASS_TOKEN=abc vim' foo`, `ack
--pager 'HASS_TOKEN=abc less' foo`.

Changed, harmless: `export HASS_TOKEN=` and `HASS_TOKEN= hass-cli state list` (an empty value)
are no longer refused; they write no secret.

## Not in scope

- `grep HASS_TOKEN=abc .env` with the value written in the pattern: silent after the change.
  The value is already in the transcript if the model can write it; the refusal prevents nothing.
- Other secret names; the expansion check (`$HASS_TOKEN`), unchanged.
- A search run through another program: `find . -name .env -exec grep -H HASS_TOKEN= {} +` stays
  refused (the head is `find`), `xargs grep HASS_TOKEN= < files` too (xargs is opaque).
- `ag --pager='HASS_TOKEN=abc less' foo` (value attached): silent before and after, a pager
  command spelling outside the model.

## Challenger verdict (2026-12-05): SOUND WITH CHANGES, all folded

No real setting stops being refused on a plain form (checked: wrappers, `env -S|-i|-u`, joined
segments, heredocs, substitutions and escapes in a value, output of a search).

| # | severity | objection | folded as |
|---|---|---|---|
| 1 | MINOR | fact 3 false: `git grep -O`, `ack --pager`, `ag --pager` run a command line | fact 3 reworded; a pager option keeps every operand read; tests |
| 2 | MINOR | `ugrep`, `xzgrep`, `bzgrep`, `git diff -G`, `git rev-list --grep` missed; `find -exec grep`, `xargs grep` | added; the two runners in Not in scope |
| 3 | MINOR | the words before the program must come from the suffix `strip_wrappers` returns | `segment[: len(segment) - len(plain) + 1]`; `sudo -E` and `nice … env` tests |

## Tasks

| # | task | proof |
|---|---|---|
| T01 | tests first in `tests/test_hass_cli_gate.py` | the silent ones fail before the change |
| T02 | `cobot-rules`: `sets_variable` skips a search program's operands and empty values | T01 and the gate test files pass |
| T03 | CHANGELOG; F-80 closed | markdownlint |
