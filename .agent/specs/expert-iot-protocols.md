# Spec — an expert for home automation radio networks

size: medium · profile: library · owner: YpNo · date: 2026-11-29 · revision 2 (challenger
folded)

## Goal

The owner debugs and manages home automation devices with Home Assistant. cobot knows Home
Assistant (`expert-homeassistant`) and says "no expert" for the networks underneath. This adds
`expert-iot-protocols` for Zigbee, Z-Wave, Matter and Thread, a device management reference
in `expert-homeassistant`, and makes the plain commands that print a Thread or ESPHome key
ask. `docs/02-design.md` planned the skill for R3.

## Principles check

- Proportionality: medium. One knowledge skill, one reference, ten rule rows, a routing row.
- Knowledge is a skill: no agent, no consult domain, no command.
- Learning: every line is `verified` on 2026-11-29 at a primary source, read by a research
  pass, and about forty of them re-read at the same pages afterwards, none wrong.
- Scope of the gate (ADR-0010): rows only, for a documented plain form that was silent where
  its class, a credential printer, asks (point 4a). No scanner code.
- New dependencies: none.

## Stories and acceptance

1. **One skill, four protocols, a closed list.** `skills/expert-iot-protocols/SKILL.md`,
   `user-invocable: false`, description within 350 characters, naming Zigbee, Z-Wave, Matter
   and Thread "only" and "any other protocol: none", so onboarding's domain match and eval
   `spec-names-missing-expert` (Modbus) keep answering `none`. Accept: text tests;
   `check-plugin.py`.
2. **One reference per protocol.** `references/zigbee.md`, `zwave.md`, `matter.md`,
   `thread.md`, at least ten lines each in the knowledge format, each with a URL or a
   reproducible command. Accept: a format test per file.
3. **Key printers ask.** `ot-ctl dataset active` and `pending` (plain and `-x`),
   `dataset tlvs`, `dataset networkkey`, `dataset pskc`, `networkkey`, `pskc`, and
   `esphome config --show-secrets` ask in the main thread, also behind `docker exec`.
   `ot-ctl dataset active -ns`, `ot-ctl state`, `esphome config` stay silent. Accept:
   `tests/test_iot_gate.py`, 13 asks and 9 silent forms.
4. **The skill keeps keys out of the transcript.** Its Do not list names each network's keys
   and files; `chip-tool pairing` is printed for the owner. Accept: text tests.
5. **Debug routes to it.** One row in `skills/debug/references/routing.md` with its reads and
   "never a form that prints a key". Accept: text test.
6. **Neighbours point at it.** `expert-homeassistant`, its `registries.md` and
   `expert-reverse` no longer say "a later expert". Accept: text tests.
7. **Device management.** `expert-homeassistant/references/devices.md`: states, logs and
   repairs, the update entity, device removal, backups, the `ha` command.
8. **Docs:** decision 42, architecture, design, configuration, README, CHANGELOG.

## Trust boundaries

| entry or crossing | guard | story |
|---|---|---|
| a command prints a network key into the transcript | ten ask rows; the redacted form is named in the reason | 3 |
| a record or excerpt carries a key | the skill's Do not list; the record check does not know these shapes (residual) | 4 |
| a probe reaches a border router | no read-only agent has `ot-ctl` (catch-all ask) | 5 |
| a fetched page shapes a knowledge line | primary sources only, each line re-readable at its URL | 2 |

Accepted residuals: `record_secret_kind` does not recognise a Thread dataset, a Zigbee network
key or a Z-Wave key in an excerpt; `chip-tool pairing` and the standalone `ha` command are
silent at the gate.

## Not in scope

- ESPHome: a firmware framework with its own files and a gated command line. Its facts were
  sourced the same day and are not shipped; it becomes `expert-esphome` when wanted.
- A consult domain for these networks; Modbus, KNX, Bluetooth.
- A lab profile: dropped at the challenge (`script` has the same cap; a profile is
  single-valued). A kept list of lab projects is its own small change.

## Challenger verdict

2026-11-29, `SOUND WITH CHANGES`; gate answers re-checked with `cobot-rules check`.

| # | severity | point | folded into |
|---|---|---|---|
| 1 | BLOCKER | a kept kube context name contradicts "a name proves nothing" | the lab-projects change: project IDs only |
| 2 | MAJOR | a `lab` profile changes one word and loses the infra rules | not in scope |
| 3 | MAJOR | key printers are silent and the record check misses them | story 3; residual stated |
| 4 | MAJOR | the skill's name attracts Modbus at onboarding | story 1 |
| 5 | MINOR | ESPHome is the wrong member; the learn topic | not in scope; SKILL.md names `iot-protocols` |
| 6 | MINOR | five warnings for a kept line are too many | the lab-projects change |
