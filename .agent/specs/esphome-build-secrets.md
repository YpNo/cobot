# Spec — hold ESPHome's build folder from the read-only agents (F-76)

size: small · profile: library · owner: YpNo · date: 2026-12-02 · revision 2 (challenger
folded)

## Goal

A read-only agent (consultant, learner, auditor, investigator) is refused a Bash read of
Home Assistant's `secrets.yaml` and `.storage/`. ESPHome writes every secret of a device,
substituted, into the generated sources and the firmware under `.esphome/build/<name>/`
(`src/main.cpp`, `.pioenvs/<name>/firmware.bin`), and the same agent's `cat`, `strings`,
`grep -r` or `rg` reads them with no answer from the gate (F-76, MEDIUM). A dashboard run
from the config folder also writes `.esphome/esphome.json`, whose `cookie_secret` signs its
session cookies (`EsphomeStorageJSON.get_default`).

`.esphome/` also holds what a reviewer must read: the cloned `external_components/` and
remote `packages/`. `.esphome/storage/<file>.json` holds the name, address, versions and
paths, no secret (`esphome/storage_json.py` `StorageJSON.as_dict`, tag 2026.11.1). So the
held units are two path pairs, `.esphome/build` and `.esphome/esphome.json`, not the folder
`.esphome`.

## Principles check

- Scope of the gate (ADR-0010): a documented plain form gets the wrong answer (`cat
  .esphome/build/living/src/main.cpp` by a consultant). No new construct: the same five
  checks (named, redirected, tree walk, history, exclusions) learn one more name.
- Proportionality: small. `_cobot_secrets.py` only; no rule row, no main-thread change.
- New dependencies: none.

## Stories and acceptance

1. **Named or redirected.** A read-only agent's text or pattern reader naming a path whose
   parts hold `.esphome` then `build` or `esphome.json` (`.esphome/build/x/src/main.cpp`,
   `config/.esphome/build/x`, `< .esphome/build/x`, `jq . .esphome/esphome.json`) is refused,
   and so is a glob after a held folder (`.esphome/build/*/src/main.cpp`, `.storage/*`): the
   folders before the first glob or variable count, a partial name does not.
   `.esphome/external_components/...`, `.esphome/storage/x.json`, `build/x`,
   `.esphome/buildx`, the value of `-e` or `--regexp` (a pattern) and the value of an
   exclusion option are not. Accept: tests.
2. **Tree walk.** A recursive grep, rg, semgrep or verbose gitleaks over a tree holding a
   pair is refused, with the hint naming the exclusion that tool honours; a root inside a pair
   is refused; a root of `.esphome/external_components` is not; a `build` folder elsewhere is
   not. An exclusion without a slash naming either part lets it through (grep and semgrep
   match a base name; grep `--exclude-dir=.esphome/build` excludes nothing); for rg, also
   `**/.esphome/build`. rg without `--hidden`, `-.` or `-uu` skips hidden folders below its
   roots, so they are not walked (this also ends a false refusal over `.storage`). The walk
   does not descend into a pair. Past the walk limit, the pairs count as found only once a
   `.esphome` folder was seen. Accept: tests.
3. **History.** A history printer in a repository that tracks or tracked a file under
   a pair is refused unless a pathspec keeps it out; the hint names `':!*.esphome/*'`.
   Accept: test.
4. **Words.** The refusal says "a secrets file" and names both ESPHome paths; a tree
   refusal names only the exclusions for what it found (grep `--exclude-dir=build
   --exclude=esphome.json`, rg `-g '!**/.esphome/build' -g '!**/.esphome/esphome.json'`,
   semgrep `--exclude=build --exclude=esphome.json`), so Home Assistant's hints are unchanged
   where no ESPHome folder is found. Accept: tests.
5. **Docs.** `expert-esphome` "Under the gate" no longer says nothing stops a read-only
   agent; F-76 closed; decision 45 amended; configuration.md; CHANGELOG.

## Trust boundaries

| entry or crossing | guard | story |
|---|---|---|
| a read-only agent prints a generated source or firmware holding a device's secrets | refused by name, redirect, tree walk or history | 1–3 |
| a reviewer must read the external components ESPHome cloned | `.esphome/external_components` and `.esphome/packages` stay readable | 1, 2 |

Accepted residuals: the lead is not judged here, as for `secrets.yaml`; the Read tool is not
held for any secrets file, as today; a working directory inside `.esphome` (`cat
build/x/src/main.cpp` from `.esphome/`) is not read, as for `.storage`; a build folder moved by
`ESPHOME_DATA_DIR`, the add-on's `/data` or `esphome: build_path:` is not recognised; the
grep and semgrep hint `build` also skips other folders named `build` (cloned components'
included), which a reviewer reads by name; rg's `.gitignore` handling is not read (a tree
refused for rg may be one it would skip).

## Not in scope

- Holding `.esphome/` for the lead, or the Read tool for any agent.
- Recognising an API key in an excerpt (`record_secret_kind`).

## Challenger verdict

2026-12-02, `SOUND WITH CHANGES`; measured on GNU grep 3.11, ripgrep 14.1.1 and the gate.

| # | severity | point | folded into |
|---|---|---|---|
| 1 | BLOCKER | grep `--exclude-dir=.esphome/build` excludes nothing (base names only) | story 2: only slash-free exclusions count for grep and semgrep |
| 2 | MAJOR | rg anchors a glob with a slash to its root | story 2: rg accepts `**/.esphome/build`; the hint uses it |
| 3 | MAJOR | plain `rg foo` skips hidden folders, and would be refused | story 2: hidden folders are walked for rg only with `--hidden`, `-.` or `-uu` |
| 4 | MAJOR | `.esphome/esphome.json` holds the dashboard's cookie secret | second pair, stories 1–4 |
| 5 | MAJOR | past the walk limit every name counts, ESPHome's too | story 2: the pairs only once `.esphome` was seen |
| 6 | MAJOR | a glob after the folder (`.esphome/build/*/src/main.cpp`, `.storage/*`) passes | story 1: the literal folders before a glob count |
| 7 | MINOR | `grep -e .storage .gitignore` takes the pattern for a file | story 1: the values of `-e` and `--regexp` are patterns |

## Review (code, 2026-12-02)

Folded with tests: the value after `-e` is a pattern only for grep and rg (jq's and yq's `-e`
takes none, so `jq . -e secrets.yaml` stays refused), and only when `e` is the cluster's first
value-taking letter (`grep -fe secrets.yaml` reads patterns from `e`); `RIPGREP_CONFIG_PATH`
counts as `--hidden` unless `--no-config`; `--glob=` and `--iglob=` values are exclusions; a
rooted glob naming `.esphome` covers both pairs; a glob straight after `.esphome`
(`cat .esphome/*`) is refused. Kept as accepted: past the walk limit, a `.esphome` folder below
a large sibling the walk has not reached yet is not counted.
