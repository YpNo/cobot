# Spec — the command uvx and pipx run start is judged too (F-50)

size: small · profile: library · owner: YpNo · date: 2026-12-06 · revision 2 (challenger folded)

## Goal

`uvx`, `uv tool run` and `pipx run` fetch a package and run one of its commands. The gate asks
on the whole command as opaque and never reads the command it starts, so the rows written for
that command don't apply: `uvx --from homeassistant-cli hass-cli --token x state list` and
`pipx run hass-cli --token x` ask where `never Bash(hass-cli*--token*)` refuses `hass-cli --token
x`. With an owner `allow Bash(uvx*)`, `uvx hass-cli --token x` is even silent. `uv run --with
homeassistant-cli hass-cli --token x` is already refused: the part that
fetches asks (`uv_package_prefix`) and the command after it is judged on its own. ADR-0010
point 4(b): a plain form reaching a `never` target is a defect.

## Facts (read 2026-12-06, branch `fix/agy-installed-folder-reads`)

| # | fact | source |
|---|---|---|
| 1 | `is_opaque` holds for `uvx`, `uv tool run` and `pipx run`/`runpip`; `expand_runner` has no case for them, so `expand_plain` keeps the segment whole | `bin/cobot-rules` |
| 2 | `expand_plain` places `uv_package_prefix` beside the expanded command: the prefix asks as opaque, the inner command's rows hold under any allow on the prefix | same |
| 3 | `uvx [options] <requirement> [args]`: the command word is a PEP 508 requirement (`hass-cli@1.0.0`, `hass-cli>=1.0`, `black[jupyter]`) and uvx runs its bare name; the value options and flags are in `UVX_VALUE_OPTIONS` and `UVX_FLAGS`; `--directory`, `--project`, `--env-file` and `--config-file` change what runs or where | `uvx --help`, uv 0.12.23; re-read on 0.13.13 (2026-12-08): 18 options and 3 flags added to the tables (`-C`, `--allow-insecure-host`, the `*-package` forms, `--no-build-isolation`, …), none removed |
| 4 | `pipx run [options] app [args]`: argparse with `app` as a remainder; options with a value `--spec`, `--with`, `--python`, `--python-args`, `-i/--index-url`, `--pip-args`, `--backend`; flags `--no-cache`, `--refresh`, `--no-path-check`, `--path` (the app is a local path), `--pypackages`, `-q`, `-v` | pipx 1.19.2 `src/pipx/main.py`; 1.19.3 (2026-12-06) changes no `run` option |

## Story — judge the started command beside today's ask

When the segment is `uvx`, `uv tool run` or `pipx run`, its own options are all in a known
table, and the command word is a plain name (no `/`, no `:`), the gate places two entries:

1. the whole segment, as today: it asks as opaque, and an owner allow on it (`allow
   Bash(uvx ruff*)`) still lifts that ask;
2. the started command, `<name> [args]`, the name cut at the first of `@ = < > ~ ! [ ;`
   (`ruff@0.17.6`, `hass-cli>=1.0`), judged by every row and check like a command typed alone.
   A glob in its words is a word of the started command (`argv_runner`).

The strictest answer wins, so nothing that asked becomes silent. An option outside the table,
`--directory`, `--path`, or a command word that is a path or URL keeps today's single opaque
entry.

Refused: `uvx --from homeassistant-cli hass-cli --token x state list`, `uvx hass-cli --token x`,
`uv tool run --from homeassistant-cli hass-cli --token x`, `pipx run hass-cli --token x`,
`pipx run --spec homeassistant-cli hass-cli --password x state list`, `uvx --from
homeassistant-cli@1.0.0 hass-cli --token=x state list`.

Asking, as today: `uvx ruff check .`, `pipx run cowsay hi`, `uvx --from homeassistant-cli
hass-cli state list`, `uvx --directory /x ruff check`, `pipx run --path ./app.py`, `uvx
git+https://example.com/r.git`.

Unchanged with an owner allow: with `allow Bash(uvx ruff*)`, `uvx ruff check .` is silent.

Changed with an owner allow on the launcher, as under `uv run --with`: with `allow Bash(uvx*)`,
`uvx ansible-playbook site.yml` asks through `ask Bash(ansible-playbook*)` and `uvx --with numpy
python -c "…"` asks as inline code, where both were silent; `uvx hass-cli --token x` is refused.

Also refused now: `uvx bash -c 'rm -rf /'`, as `bash -c 'rm -rf /'` is.

## Trust boundaries

- The started command is fetched code. The gate reads names, not files (F-67): judging it by
  name only adds the rows its name carries; it never lifts the outer ask.

## Not in scope

- `npx`, `pnpm dlx`, `bunx`: their packages rarely share a name with a command the rules govern.
- An option before `tool` (`uv -q tool run …`) keeps the single opaque ask, as `uv -q run` does.
- An owner allow that names the started command alone (`allow Bash(hass-cli state list)`) does
  not lift the outer ask.

## Challenger verdict (2026-12-06): SOUND WITH CHANGES, all folded

Nothing that asks or refuses today goes silent (checked: session grants, `spare_installed_reads`,
agy dev-opaque handling, `@reader` rows, the protected-file and hass checks, name collisions with
`never` targets, nested runners).

| # | severity | objection | folded as |
|---|---|---|---|
| 1 | MINOR | uvx takes any PEP 508 requirement: `uvx 'hass-cli>=1.0' --token x` would stay an ask | cut at the first of `@ = < > ~ ! [ ;`; tests |
| 2 | MINOR | an owner `allow Bash(uvx*)` no longer silences the started command's asks | stated above and in the CHANGELOG; pinned by a test |
| 3 | MINOR | fact 3 listed no flags: `uvx -q hass-cli --token x` would stay an ask | `UVX_FLAGS` from `uvx --help` |
| 4 | MINOR | a glob kept the segment unexpanded | `argv_runner` holds for uvx, `uv tool run`, `pipx run` |

## Tasks

| # | task | proof |
|---|---|---|
| T01 | tests first (`tests/test_fetched_tool_commands.py`) | the refused ones fail before the change |
| T02 | `cobot-rules`: `expand_fetched` in `expand_runner`; `expand_plain` keeps the whole segment beside it | T01 and the gate test files pass |
| T03 | CHANGELOG; F-50 closed | markdownlint |
