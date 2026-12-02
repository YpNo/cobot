# Spec — an expert for ESPHome devices

size: medium · profile: library · owner: YpNo · date: 2026-12-02 · revision 2 (challenger
folded)

## Goal

The owner builds, debugs and updates home automation devices. cobot knows Home Assistant
(`expert-homeassistant`) and the radio networks (`expert-iot-protocols`), and says "none" for
the firmware most of those devices run. This adds `expert-esphome`: the device YAML, the
`esphome` command line under the gate, first flash and over-the-air updates, recovery, and the
native API towards Home Assistant. It also makes the `esphome` commands that reach a device or
its broker ask like `esphome upload`, where five forms are silent today. Decision 42 left
ESPHome out of `expert-iot-protocols` "until a repository holds it".

## Principles check

- Proportionality: medium. One knowledge skill, four references, a routing row, three words in
  two tables of the gate's device layer, two rule rows.
- Knowledge is a skill: no agent, no consult domain, no command, no eval.
- Learning: every line is `verified` on 2026-12-02 at a primary source (esphome.io, the
  `esphome/esphome` repository at the latest release tag, home-assistant.io), read by a research
  pass; the sixteen lines sourced on 2026-11-29 are re-read, not copied.
- Scope of the gate (ADR-0010): a documented plain form gets the wrong answer. `esphome upload`
  asks as a device step; `esphome rename` and `esphome update-all` upload too and are silent.
  No scanner code: four more words in `SUBCOMMAND_DEVICE["esphome"]`, one in `DEVICE_TOOLS`.
- New dependencies: none.

## Stories and acceptance

1. **One skill, a closed list.** `skills/expert-esphome/SKILL.md`, `user-invocable: false`,
   `paths: "**/esphome/**"` (never `**/*.yaml`), description within 350 characters carrying its
   triggers and closing the list: "ESPHome only", and "Tasmota, WLED, or ESP-IDF, Arduino and
   PlatformIO on their own: none", so onboarding's domain match keeps answering `none` for
   them. A symptom table, a cause-to-fix sequence, "Under the gate" and "Do not". Accept: text
   tests; `check-plugin.py`.
2. **Four references.** `references/config.md` (the YAML: secrets, substitutions, packages,
   external components, the breaking changes that make an old file fail), `references/cli.md`
   (each subcommand and what it touches), `references/recovery.md` (safe mode, reboot timeouts,
   OTA failures, serial recovery), `references/homeassistant.md` (the native API, adoption, the
   update entity, Bluetooth proxy, Thread and Zigbee builds). At least ten lines each in the
   knowledge format, primary sources only. Accept: a format test and a source-host test per file.
3. **Every device-reaching form asks.** `esphome rename` (compiles and flashes under the new
   name), `esphome update-all` (flashes every device of a folder), `esphome clean-mqtt` (clears
   retained messages on the broker), `esphome discover` (publishes to the broker) and
   `aioesphomeapi-logs` (the documented log reader) join `upload`, `run` and `logs` in the
   device layer: asked on every form, no allow and no grant (decision 34), in every spelling the
   layer already reads (`python3 -m esphome`, `uvx esphome`, `pipx run esphome`). `config`,
   `compile`, `clean`, `clean-all`, `version` and `wizard` stay silent, and so does the `log`
   alias, which the dispatcher answers with "Unknown command". `--show-secrets` asks on every
   spelling. Under `python3 -m <module>` a folder named `esphome` is not the tool. Accept:
   `tests/test_esphome_gate.py`.
4. **Secrets stay out of the transcript.** The Do not list names `secrets.yaml`,
   `--show-secrets`, the API encryption key, the OTA and Wi-Fi passwords, and the build folder
   `.esphome/` (generated sources hold every secret, substituted), `--noise-psk` and an
   `esphome bundle` archive. Plain `esphome config` prints a password typed inline, so the skill
   and the routing row use `esphome -q config`. Accept: text tests. A read-only agent is already
   denied `secrets.yaml`.
5. **Debug routes to it.** One row in `skills/debug/references/routing.md`: a `grep` for
   `external_components`, `packages:` and `github://` first, then `esphome -q config <file>`
   from the main thread; `esphome logs` asks; never `--show-secrets`, never a read of
   `.esphome/`, never an upload to see what happens. Accept: text test.
6. **Neighbours point at it.** `expert-iot-protocols` no longer lists ESPHome under "none";
   `expert-homeassistant` and `expert-reverse` name it. Accept: text tests.
7. **Docs:** decision 45, architecture, design, configuration (the device list), README,
   CHANGELOG.

## Trust boundaries

| entry or crossing | guard | story |
|---|---|---|
| a command writes firmware to a device, or to every device of a folder | the device layer asks on `upload`, `run`, `rename`, `update-all` | 3 |
| a command reads a device's log or writes to its broker | the device layer asks on `logs`, `aioesphomeapi-logs`, `clean-mqtt`, `discover` | 3 |
| a command prints every secret | `ask Bash(esphome *--show-secrets*)` and its `python* -m esphome` twin | 3 |
| plain `esphome config` prints a password typed inline | the skill and the routing row use `esphome -q config`; no gate row (the form is the documented everyday one) | 4, 5 |
| a file read carries a secret into the transcript | the skill's Do not list; a read-only agent is denied `secrets.yaml` (present); `.esphome/` is not held for the lead or for a read-only agent (residual, F-76) | 4 |
| `esphome config` or `compile` fetches and imports code a YAML names (`external_components`, remote `packages`) | none at the gate, as for `npm install` or `terraform init`; the skill and the routing row grep for those blocks first and name each remote source to the owner | 1, 5 |
| a fetched page shapes a knowledge line | primary sources only, each line re-readable at its URL | 2 |

Accepted residuals: `record_secret_kind` does not recognise an API encryption key in an
excerpt; a read of `.esphome/build/**` is silent for every agent (F-76); `esphome config` runs
the Python of an external component with no prompt; `esphome run` on the `host` platform asks
though it reaches no device; the container form asks only by the `docker run*` row, which an
owner allow lifts; `python3 tools/render.py esphome rename` (a script given the tool's name as
an argument) and `esphome -s name discover compile x.yaml` (a substitution value named like a
subcommand) still ask.

## Not in scope

- A lab or an eval that flashes a device; a consult domain; an agent.
- ESP-IDF, Arduino and PlatformIO as subjects of their own (they are build back ends here).
- Tasmota, WLED, and any other firmware.
- Reading the body of `esphome run` to tell a first serial flash from an OTA: both ask.

## Challenger verdict

2026-12-02, `SOUND WITH CHANGES`; upstream read at tag 2026.11.1, gate answers measured.

| # | severity | point | folded into |
|---|---|---|---|
| 1 | MAJOR | `esphome discover` and `aioesphomeapi-logs` reach a broker or a device and stay silent | story 3 |
| 2 | MAJOR | plain `esphome config` prints an inline password; the wizard writes them inline | stories 4 and 5: `esphome -q config` (read in the source: the dump is skipped, a failed validation still prints) |
| 3 | MAJOR | the description has no closed list: a Tasmota or ESP-IDF repository would match | story 1 |
| 4 | MAJOR | a read-only agent reads `.esphome/` too | residual stated for both, F-76 filed; `.esphome` is not made a secret folder (it holds the cloned external components a reviewer reads, and the exclusion hints name two folders only) |
| 5 | MINOR | "as pytest" understates it: every command but `logs` and `clean` fetches and imports | story 5: grep first, name the sources |
| 6 | MINOR | `--show-secrets` after `-s k v` or behind `python3 -m` is silent | story 3: two rows |
| 7 | MINOR | a folder named `esphome` is taken for the tool | story 3: the module after `-m` decides; the script-argument form is a residual |
| 8 | MINOR | facts the command reference must carry (no `mqtt-fingerprint`, `dashboard` is a stub, `clean-all` wipes shared toolchains, `bundle` holds secrets) | `references/cli.md`, the skill |
| 9 | MINOR | Bluetooth proxy, Thread and Zigbee builds are YAML components, not Home Assistant | not taken: the symptom shows in Home Assistant, and `config.md` is the longest file already |
