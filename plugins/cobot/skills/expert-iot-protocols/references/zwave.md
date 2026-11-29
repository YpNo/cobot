# Z-Wave — the Home Assistant integration and Z-Wave JS

Format: `- [verified YYYY-MM-DD · src: <url>] claim`. The brief flags version lines after 30
days, idiom after 90 (`cobot-memory knowledge --stale expert-iot-protocols`).

## What runs

- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/zwave_js.markdown] The Z-Wave integration needs a running Z-Wave JS Server and connects to it over WebSocket (`ws://localhost:3000` by default); with Z-Wave JS UI, the WS Server must be switched on in its Home Assistant settings.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/zwave_js.markdown] The separate Z-Wave JS UI app is being phased out: its interface is now part of the Z-Wave JS app.
- [verified 2026-11-29 · src: https://api.github.com/repos/zwave-js/node-zwave-js/releases/latest] The latest stable zwave-js driver is v15.32.4, published 2026-11-19; the `node-zwave-js` repository now resolves to `zwave-js/zwave-js`.
- [verified 2026-11-29 · src: https://api.github.com/repos/zwave-js/zwave-js-ui/releases/latest] The latest stable Z-Wave JS UI is v11.27.0, published 2026-11-16.

## Security and inclusion

- [verified 2026-11-29 · src: https://github.com/zwave-js/zwave-js/blob/473703662970725e75fcf8d6f2d226c48dc4f3ba/docs/getting-started/security-s2.md] Z-Wave JS uses four security classes, each with its own 16-byte key: S2 Access Control (highest), S2 Authenticated, S2 Unauthenticated and S0 Legacy (lowest).
- [verified 2026-11-29 · src: https://github.com/zwave-js/zwave-js/blob/473703662970725e75fcf8d6f2d226c48dc4f3ba/docs/getting-started/security-s2.md] The 5-digit PIN printed on a device is the first part of its DSK and is required for S2 Authenticated and Access Control inclusion; the prompt times out after 240 seconds and the inclusion is aborted.
- [verified 2026-11-29 · src: https://www.home-assistant.io/connectivity/z-wave/] A SmartStart device is added by scanning its QR code first; it then joins by itself within 10 minutes of being powered on. Not every device supports SmartStart.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/zwave_js.markdown] A device still paired to another controller cannot be included until it is excluded, and any controller can run that exclusion (Options > Remove foreign device).
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/zwave_js.markdown] A factory reset of the adapter makes it forget every device; a device that was not excluded first must be excluded before it can be paired again.
- [verified 2026-11-29 · src: https://github.com/zwave-js/zwave-js/blob/473703662970725e75fcf8d6f2d226c48dc4f3ba/docs/getting-started/long-range.md] Z-Wave Long Range is a star network outside the mesh: node IDs start at 256, inclusion is SmartStart only, and only S2 Access Control and S2 Authenticated exist, with keys separate from the classic ones (`securityKeysLongRange`).

## Region, routes and migration

- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/zwave_js.markdown] The radio region can be changed on 700 and 800 series adapters only, never on an end device; the Z-Wave JS app sets it from Home Assistant's country unless the app configuration overrides it.
- [verified 2026-11-29 · src: https://github.com/zwave-js/zwave-js/blob/473703662970725e75fcf8d6f2d226c48dc4f3ba/docs/getting-started/migrating/v12.md] "Heal" became "rebuild routes" in zwave-js v12 (`healNode` is `rebuildNodeRoutes`). It does not repair a physically bad link and can replace working routes with worse ones: never run it on a schedule.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/zwave_js.markdown] In Home Assistant the network-wide operation is Options > Discover and assign new routes and the per-device one is Rebuild routes; the network-wide one generates heavy traffic.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/zwave_js.markdown] The Z-Wave backup in Home Assistant is a binary dump of the adapter's NVM, paired devices included (Download backup, Restore from backup): take one before a migration or an adapter reset.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/zwave_js.markdown] Migrating a network off a 500 series adapter needs that adapter on SDK 6.61 or later, and one Z-Wave JS app instance cannot drive two adapters at once.

## Where the keys are

- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/zwave_js.markdown] With the Z-Wave JS app, the S0 key and the three S2 keys are in the app's Configuration tab and must be entered again when the adapter moves to another system: without them, securely paired devices cannot be reached.
- [verified 2026-11-29 · src: https://github.com/zwave-js/zwave-js-ui/blob/406ad2442658dea54035a0b2a196b691b015b3bb/docs/guide/faq.md] In Z-Wave JS UI the keys are in the `store` directory, and its Backup & Restore zip holds them: neither is shared or read into a transcript.
- [verified 2026-11-29 · src: https://github.com/zwave-js/zwave-js/blob/473703662970725e75fcf8d6f2d226c48dc4f3ba/docs/api/driver.md] Driver logs taken with `ZWAVEJS_LOG_SECURITY_DETAILS=true` contain key material and the decrypted commands: never share them.
