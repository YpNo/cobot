---
name: expert-iot-protocols
description: >-
  Zigbee (ZHA, Zigbee2MQTT), Z-Wave (Z-Wave JS), Matter and Thread under Home Assistant, these
  four only: pairing and commissioning, backup and migration of a coordinator or controller,
  border routers, where each network's keys are. Any other protocol (Modbus, KNX, Bluetooth):
  none.
paths:
  - "**/zigbee2mqtt/**"
  - "**/zwave-js*/**"
user-invocable: false
---

# expert-iot-protocols

CONTEXT.md and the governance file override it; a project's Constraints win. Home Assistant
itself (integrations, configuration, the APIs, `hass-cli`, the registries, device management)
is `../expert-homeassistant/SKILL.md`; a device's ESPHome firmware (its YAML, flashing, OTA, a
Thread or Zigbee build) is `../expert-esphome/SKILL.md`. One reference per protocol, each line dated and sourced:
`references/zigbee.md`, `references/zwave.md`, `references/matter.md`, `references/thread.md`.
Read the one the symptom names, not all four. Refresh or extend them with
`/cobot:learn iot-protocols`. A protocol outside the four has no expert: say so and propose
`/cobot:learn <topic> --new-expert`. Capturing a device's traffic or replaying a write follows
`../expert-reverse/references/captures.md`.

## First question, by symptom

| symptom | ask first | read |
|---|---|---|
| a device will not pair | is it still bound elsewhere? Zigbee: factory reset it. Z-Wave: exclude it, any controller can. Matter: its setup code is needed again after a reset | the protocol's reference |
| one device shows `unavailable` | is it a battery device inside its silence window? | `references/zigbee.md`, `references/thread.md` |
| many devices drop at once | the coordinator, controller or border router: its USB port, its channel, the host's IPv6 | the protocol's reference |
| trouble after a new adapter or a new host | was the backup restored, and were the keys entered again? | `references/zigbee.md`, `references/zwave.md` |
| a Matter device cannot be reached | one VLAN, IPv6 on, no mDNS forwarder; which Thread network the phone prefers | `references/matter.md`, `references/thread.md` |

## Under the gate

- Talking to a device or its broker is a device step and asks on every form, with no grant:
  `mosquitto_pub` and `mosquitto_sub` on Zigbee2MQTT's bridge topics, a flash, an OTA. Declare
  it and take the backup first, as `../expert-reverse/SKILL.md` says.
- Opening a network for joining is a write: `zha.permit` through `hass-cli service call` asks,
  and so does Zigbee2MQTT's `permit_join` request.
- `ot-ctl` asks before a form that prints or sets a key. The reads to use are
  `ot-ctl dataset active -ns`, `ot-ctl state` and `ot-ctl router table`, from the main thread:
  no read-only agent has `ot-ctl`, it names the command under `Needs:`.
- `chip-tool pairing` joins a device to a fabric and takes the setup code on the command line.
  No rule holds it: it is printed for the owner, never run from a session.

## Do not

- Do not print or read a network's keys. Zigbee: the network key in Zigbee2MQTT's
  `configuration.yaml`, `coordinator_backup.json` or a ZHA backup. Thread: the dataset
  (`ot-ctl dataset active -x`, `thread.datasets` under `.storage/`). Z-Wave: the S0 and S2 keys,
  the `store` folder, a backup zip, a log taken with security details. Matter: the server's
  `chip.json` and a device's setup code. An excerpt replaces each with `<redacted>`.
- Do not leave permit join open: give it a duration, close it with 0, and join through one
  router when the device is far from the coordinator.
- Do not change a coordinator, a controller, an adapter's firmware or a channel without a
  backup taken first, and say what re-pairing the change may cost.
- Do not run rebuild routes on a whole Z-Wave network, or on a schedule, to repair a mesh: it
  does not fix a weak link and can replace working routes.
- Do not factory reset as a first step: a Z-Wave device not excluded first must be excluded
  later, and a Matter device loses every fabric.
- Do not plan Zigbee and Thread on one radio: multiprotocol is no longer supported.
