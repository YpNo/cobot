# Spec — help on a self-changing `claude` subcommand stays silent (F-85)

size: small · profile: library · owner: YpNo · date: 2026-12-20 · revision 2 (challenger folded)

## Goal

`claude update --help` asks, with the reason that it replaces the binary. It prints help and
changes nothing. `docs/configuration.md` already says of these subcommands "Their `--help` stays
silent". ADR-0010 point 6: a false ask on a plain form is a defect.

## Facts (read 2026-12-20, branch `chore/skill-hygiene`, Claude Code 2.1.352)

| # | fact | source |
|---|---|---|
| 1 | `subcommand_reason` returns the `ultrareview` and `SELF_CHANGING` reasons before its help check, so `claude install|update|upgrade|purge|import|setup-token|ultrareview --help` (and `-h`) ask | `_cobot_nested.py`; `cobot-rules check` |
| 2 | The help check that follows is "`-h` or `--help` anywhere after the subcommand". It covers `auth login`, `auth logout`, `auto-mode reset` and `rm`, and is tested (`claude auth login --help`, `claude rm --discard-unpushed --help`) | spec gate-f58 T07; `tests/test_gate_f58.py` |
| 3 | The docs sentence came with T07 (commit `a7c157f`) in a list that names all of them; no test asserts that `claude update --help` asks | `git log -S`; `tests/` |
| 4 | Each of the seven prints help and exits on `--help` | run on 2.1.352 |
| 5 | commander reads `--help` as help unless an option before it takes it as its value, or `--` stands before it (it is then an operand: on stock commander 14, `install` runs with the target `--help`). Among the seven, help shows one option with a value: `ultrareview --timeout <minutes>`. Hidden options cannot be read on 2.1.352 (spec claude-options-352, fact 1) | `claude <sub> --help` |
| 6 | `claude help update` is silent already; `claude --help update` asks | `cobot-rules check` |

## Story

For every subcommand the gate gives a reason for, the command is silent when the **first** word
after the subcommand is `-h` or `--help`: nothing stands before it that could take it as a
value, so this rule needs no table of the subcommand's options. It applies to the seven of
fact 1, where the subcommand is read before any `--`.

Silent after the change: `claude update --help`, `claude upgrade -h`, `claude install --help`,
`claude purge --help`, `claude import --help`, `claude setup-token --help`,
`claude ultrareview --help`, `claude -p update --help`.

As today:

- ask: `claude update`, `claude install stable`, `claude purge --all`, `claude ultrareview`,
  `claude ultrareview --timeout --help` (the value slot), `claude install --force --help` and
  `claude install stable --help` (help in commander, but a word stands before it: the rule
  stays exact at the price of these two forms), `claude --help update`, `claude -- update --help`
  (after `--` it is an operand);
- silent: `claude auth login --help`, `claude rm --discard-unpushed --help`,
  `claude auto-mode reset --help` (fact 2, unchanged), `claude help update`.

`docs/configuration.md` says which help forms are silent.

## Not in scope

- Tightening fact 2's "anywhere" check for `auth`, `rm` and `auto-mode`: decided in T07.
- `claude --help update`: not a form the help or the docs show.
- `claude -- auth logout --help` is silent under fact 2's check, where `--help` is an operand
  (F-86, closed as outside the model, ADR-0010 point 1: the owner's decision).

## Challenger verdict (2026-12-20): SOUND WITH CHANGES, folded

Only the seven change (old against patched `subcommand_reason` over 54,740 combinations);
`--help=x`, `-hx` and `--helpx` still ask; `claude update --help --bare` still asks (the raw scan
runs first); words after help are safe; a docs-only fix would leave a false ask on the form the
help itself advertises.

| # | severity | objection | folded as |
|---|---|---|---|
| 1 | MAJOR | `claude -- update --help` went silent, but after `--` commander reads `--help` as an operand: stock commander 11 runs `update`, 14 runs `install` with the target `--help` (a model of these subcommands, not the real binary) | the rule sits at the call site that reads the subcommand before any `--`; the form keeps asking |
| 2 | MINOR | the same mechanism exists already: `claude -- auth logout --help` is silent | F-86, closed as outside the model; no code |
