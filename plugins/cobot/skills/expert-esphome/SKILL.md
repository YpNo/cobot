---
name: expert-esphome
description: >-
  ESPHome device firmware, ESPHome only: a YAML with an `esphome:` block (packages, !secret,
  external components), the esphome command line under the gate, first flash and OTA, safe mode
  and recovery, the native API and Bluetooth proxy with Home Assistant. Tasmota, WLED, or
  ESP-IDF, Arduino and PlatformIO on their own: none.
paths:
  - "**/esphome/**"
user-invocable: false
---

# expert-esphome

CONTEXT.md and the governance file override it; a project's Constraints win. Home Assistant
itself (integrations, the APIs, `hass-cli`, the registries) is
`../expert-homeassistant/SKILL.md`; the Thread or Zigbee network a device joins is
`../expert-iot-protocols/SKILL.md`. Four references, each line dated and sourced:
`references/config.md` (the YAML), `references/cli.md` (each command and what it touches),
`references/recovery.md` (boot, OTA, reconnects, serial recovery) and
`references/homeassistant.md` (the native API, adoption, updates, Bluetooth proxy, Thread and
Zigbee builds). Read the one the symptom names, not all four. Refresh or extend them with
`/cobot:learn esphome`. Other firmware (Tasmota, WLED, a vendor's own) and a plain ESP-IDF,
Arduino or PlatformIO project have no expert: say so and propose
`/cobot:learn <topic> --new-expert`. A device whose firmware or protocol is
unknown is a study: `../expert-reverse/SKILL.md`.

## First question, by symptom

| symptom | ask first | read |
|---|---|---|
| it will not compile after an ESPHome update | which release wrote the file and which runs now (`esphome version`)? A removed key fails validation on purpose | `references/config.md` |
| it will not compile and the YAML did not change | did a remote package or an external component move (an unpinned `ref`, `refresh`)? | `references/config.md` |
| an OTA upload fails | what does the uploader say: authentication, space, the partition, or an address that does not resolve? | `references/recovery.md` |
| a boot loop, or it comes back in safe mode | what changed in the last upload, and is the last good binary at hand? | `references/recovery.md` |
| it reboots every 15 minutes, or drops off and returns | is anything connected to its API, Wi-Fi or MQTT? A `reboot_timeout` does this on purpose | `references/recovery.md` |
| offline: the name does not resolve | mDNS across VLANs or a container without host networking; a static IP or `use_address` | `references/recovery.md`, `references/cli.md` |
| the device answers but its entities are `unavailable` | the API key, a name conflict, deep sleep added after adoption | `references/homeassistant.md` |
| the device calls a Home Assistant action and nothing happens | is "Allow the device to perform Home Assistant actions" on for it? | `references/homeassistant.md` |

## From a cause to a fix

1. Read first: the YAML, then `esphome version` and `esphome -q config <file>` from the main
   thread. `-q` validates without printing the configuration, and a failed validation still
   prints the block and the key in error; a failure with no text means the file did not load.
   The reference names the release that changed a key.
2. The fix is a YAML edit, shown as a diff. `esphome compile <file>` proves it builds, with no
   device touched.
3. The upload is the owner's approval at the gate, one device at a time:
   `esphome run <file> --device <address>`. Say before it what is written and the way back.
4. Confirm with the device's own words: `esphome logs <file>` (it asks too), or the entity's
   state through `hass-cli` when `HASS_SERVER` is set.

## Under the gate

- A command that reaches a device or its broker is a device step: it asks on every form, and
  no allow or grant answers it. `esphome run`, `esphome upload` and `esphome logs`;
  `esphome rename` and `esphome update-all`, which both compile and flash, the second every
  device of a folder; `esphome clean-mqtt` and `esphome discover`, which publish to the broker;
  `aioesphomeapi-logs`. Declare it first, as `../expert-reverse/SKILL.md` says: the device, its address, what is
  written, the way back.
- `esphome config` and `esphome compile` are silent in the main thread, and they are not
  local-only: validation clones or refreshes the remote `packages:` and
  `external_components:` a YAML names into `.esphome/` and imports their Python. Before the
  first one in a repository, run
  `grep -n -e external_components -e packages: -e github:// <file>` and name each remote source
  to the owner.
- `--show-secrets` asks on every form. Without it, plain `esphome config` prints a `!secret`
  value as its reference but still prints a password typed inline in the YAML, and
  `esphome wizard` writes its passwords inline: use `esphome -q config`, which prints no
  configuration.
- `esphome clean-all` is silent and removes the toolchains every project on this machine
  shares: the next build downloads them again, which a lab without network cannot do.
- A read-only agent holds no `esphome` command and is refused a shell read of `secrets.yaml`,
  `.esphome/build/` and `.esphome/esphome.json` (the dashboard's cookie key): it reads the YAML
  and the cloned `.esphome/external_components/`, and names the command under `Needs:`. A
  recursive search excludes them (`grep -r --exclude-dir=build --exclude=esphome.json`). The
  lead's reads are not held: do not read the build folder.
- In a container, `docker run … ghcr.io/esphome/esphome run <file>` asks as any `docker run`,
  which an owner allow can silence; with `--device=/dev/ttyUSB0` it is a device step.

## Do not

- Do not print or read a device's secrets: `secrets.yaml`, `esphome config --show-secrets`, the
  API encryption key, the OTA password or key, the Wi-Fi and fallback hotspot passwords. The
  build folder `.esphome/` holds each of them, substituted, in generated sources: do not read
  or quote it, and keep it and `secrets.yaml` out of git. An excerpt replaces each value with
  `<redacted>`.
- Do not pass a secret as an argument (`--password`, `--ota-password`, `--noise-psk`): it shows
  in the process list and in the transcript. `ESPHOME_OTA_PASSWORD`, `ESPHOME_OTA_KEY` and
  `--prompt-ota-key` are the owner's to set. Do not share an `esphome bundle` archive: it
  carries the secrets the YAML references.
- Do not upload to see what happens. A fix is compiled first, and one device is flashed before
  a fleet: never `esphome update-all` on a folder as a test.
- Do not write to a device without a way back. The backup is the last good binary and its YAML
  at a known commit (a YAML cannot be read back from a device), plus a serial path when the OTA
  settings are what changes.
- Do not trust `external_components` or a remote package by its name: it is unreviewed code
  that runs at validation on this machine and then in the firmware. Pin `ref` to a tag and read
  the source before the first build.
- Do not drop the OTA `password:` and add `encryption:` in one upload: the two steps, and what
  a device without `api:` needs for them, are in `references/recovery.md`.
- Do not erase the flash, or change the partition table or the bootloader, as a first step:
  each can end at a serial cable.
- Do not leave a fallback hotspot without a password: anyone nearby can flash the device.
- Do not answer a version, a default or a removed key from memory: ESPHome ships breaking
  changes every month, and the references are dated.
