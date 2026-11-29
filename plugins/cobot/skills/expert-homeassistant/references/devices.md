# Home Assistant — managing devices

Format: `- [verified YYYY-MM-DD · src: <url>] claim`. The registries and their WebSocket
commands: `registries.md`. What a radio network does underneath (Zigbee, Z-Wave, Matter,
Thread): `../../expert-iot-protocols/SKILL.md`.

## States and where to read first

- [verified 2026-11-29 · src: https://www.home-assistant.io/docs/configuration/state_object/] `unavailable` means the entity cannot provide its state right now (the device or service is unreachable, or its integration is not set up); `unknown` means the entity is reachable and has no value.
- [verified 2026-11-29 · src: https://www.home-assistant.io/common-tasks/general/logs/] Settings > System > Logs lists Home Assistant Core's errors and warnings since the last restart, repeats collapsed; the full log is behind Menu > Show raw logs.
- [verified 2026-11-29 · src: https://www.home-assistant.io/integrations/repairs/] An issue that needs the owner's action is listed under Settings > System > Repairs, with a fix from the dashboard or with instructions.

## Firmware updates and removal

- [verified 2026-11-29 · src: https://developers.home-assistant.io/docs/core/entity/update/] A firmware update starts with the `update.install` action on the `update` entity; `in_progress` is true while the install runs, and a skipped latest version keeps the state `off` until a newer one appears.
- [verified 2026-11-29 · src: https://developers.home-assistant.io/docs/device_registry_index/] The UI offers deleting a single device only when its integration implements `async_remove_config_entry_device` and returns True for that device.

## Backups and the `ha` command

- [verified 2026-11-29 · src: https://www.home-assistant.io/common-tasks/general/backups/] Backups are encrypted by default, and the recommended automatic backup runs daily and keeps the last three. On Home Assistant OS the installed apps (add-ons) and their data are included only through the Apps selection, and a database on another system is never included.
- [verified 2026-11-29 · src: https://www.home-assistant.io/common-tasks/os/] The `ha` command (`ha core check`, `ha core restart`, `ha backups new --name <name>`) is for Home Assistant OS and runs from the Terminal & SSH app or the local console.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/cli/main/cmd/apps.go] In the current `ha` command the add-on group is `ha apps`, with `addons` kept as an alias: `ha addons restart <slug>` and `ha apps restart <slug>` are the same.
