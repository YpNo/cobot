# Spec — a Home Assistant token set through an option (F-51; F-50 narrowed)

size: small · profile: library · owner: YpNo · date: 2026-12-04 · revision 2 (challenger and
a source read folded)

## Goal

hass-cli reads its token from `HASS_TOKEN` (and the other names in `SECRET_VARIABLES`); a value
written in the command lands in the transcript. The gate refuses `hass-cli --token x`, a literal
`HASS_TOKEN=x` assignment and `docker run -e HASS_TOKEN=x img`, but `docker run
--env=HASS_TOKEN=abc img` and `docker run -eHASS_TOKEN=abc img` only ask as `docker run`:
`sets_variable` reads a word's name before its first `=`, which is `--env` or `-eHASS_TOKEN`
(F-51). ADR-0010 point 4: a plain, documented form, so the wrong answer is a defect.

## Facts (read 2026-12-04, branch `fix/agy-installed-folder-reads`)

| # | fact | source |
|---|---|---|
| 1 | `hass_verdict` runs `secret_assignment` on every segment, any program: a word `NAME=…` with `NAME` a token variable is refused | `bin/cobot-rules` |
| 2 | `docker run -e HASS_TOKEN=abc img`, `--env HASS_TOKEN=abc` and `docker build --build-arg HASS_TOKEN=x .` are refused today (the value is its own word) | `cobot-rules check` |
| 3 | `-e` is a pattern option for grep, sed and git grep: `grep -eHASS_TOKEN=x .env` sets nothing | man pages |
| 4 | hass-cli 1.0.0 has no `homeassistant_cli/__main__.py`, and `cli.py` has no main guard; its entry point is `homeassistant_cli.cli:run` (`pyproject.toml`). `python -m homeassistant_cli …` runs no hass-cli | GitHub tag `1.0.0`, read through `gh api` |

## Story — a token variable set through an option is a setting

A word sets `NAME` when, besides today's `NAME=…`, it is an option that sets a variable with a
non-empty value attached, matched at the word's start:

- `--env=NAME=v`, `--build-arg=NAME=v`, `--from-literal=NAME=v`, `--setenv=NAME=v`, any program;
- for `docker`, `podman` and `nerdctl` only: `-eNAME=v`, `-e=NAME=v`, and `-e` at the end of a
  short cluster (`-ieNAME=v`).

Refused: `docker run --env=HASS_TOKEN=abc img`, `docker run -eHASS_TOKEN=abc img`, `docker run
-e=HASS_TOKEN=abc img`, `docker run -ieHASS_TOKEN=abc img`, `podman run --env=HASS_TOKEN=abc
img`, `nerdctl run -eHASS_TOKEN=abc img`, `docker build --build-arg=HASS_TOKEN=abc .`, `kubectl
run x --image=i --env=HASS_TOKEN=abc`, `kubectl create secret generic x
--from-literal=HASS_TOKEN=abc`.

Unchanged, asking as `docker run`: `docker run -e HASS_TOKEN img`, `--env=HASS_TOKEN img` and
`--env=HASS_TOKEN= img` (no value written); `--env=PATH=/x`; `-eMYHASS_TOKEN=x` (another name);
`git commit -m "docs: refuse --env=HASS_TOKEN=x"`.

Unchanged, silent: `git log --grep=HASS_TOKEN=`, `git log --grep=HASS_SERVER=`, `rg
--regexp=HASS_TOKEN= .`, `grep -eHASS_TOKEN=x .env` (search patterns).

## Not in scope

- F-50's module half: fact 4 shows `python -m homeassistant_cli` runs no hass-cli, so its
  silence is right. F-50 stays open, narrowed to `pipx run hass-cli --token x` and `uvx --from
  homeassistant-cli hass-cli --token x`, which ask as opaque where the `never` row would refuse.
- The older false refusal of a search for the bare name (`grep HASS_TOKEN= .env`, `git grep -e
  HASS_TOKEN=`): F-80.
- A token in a file the command names (`--env-file`), a heredoc or a variable: the transcript
  holds no value.

## Challenger verdict (2026-12-04): SOUND WITH CHANGES, all folded

| # | severity | objection | folded as |
|---|---|---|---|
| 1 | MAJOR | revision 1's "any `--x=NAME=`" and "dash, lowercase letters, NAME" refused searches: `git log --grep=HASS_TOKEN=`, `rg --regexp=…`, `grep -eHASS_TOKEN=` | a closed option list; `-e` for container runners only; a non-empty value; the bare-name refusal recorded as F-80 |
| 2 | MINOR | `docker run -e=HASS_TOKEN=abc img` missed | `-e=` accepted |
| 3 | MINOR | F-50's pipx and uvx forms ask where `never` would refuse | F-50 left open, narrowed |

Revision 1's story 1 (read `python -m homeassistant_cli` as `hass-cli`) is withdrawn on fact 4,
found after the challenger cleared it.

## Tasks

| # | task | proof |
|---|---|---|
| T01 | tests first in `tests/test_hass_cli_gate.py` for every acceptance line | the refused ones fail before the change |
| T02 | `cobot-rules`: `option_assigned`, called by `sets_variable` | T01 passes; gate test files pass |
| T03 | CHANGELOG; F-51 closed, F-50 narrowed, F-80 added | markdownlint |
