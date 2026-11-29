# Matter — the Home Assistant integration, the Matter Server and chip-tool

Format: `- [verified YYYY-MM-DD · src: <url>] claim`. The brief flags version lines after 30
days, idiom after 90 (`cobot-memory knowledge --stale expert-iot-protocols`). Thread, the
network many Matter devices use, is `thread.md`.

## What runs

- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/matter.markdown] The Matter integration connects over WebSocket to a separate Matter Server; the only supported way to run it is the Matter Server app (formerly "add-on") on Home Assistant OS.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/apps/master/matter_server/CHANGELOG.md] Since app version 9.0.0 the Matter Server is built on matter.js (github.com/matter-js/matterjs-server): the Python Matter Server is gone and its data migrates on first start.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant-libs/python-matter-server/main/README.md] python-matter-server is end of life: 8.1.2 is its last version, with no further updates or support.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/apps/master/matter_server/CHANGELOG.md] The newest Matter Server app is 9.3.0; it bundles matter.js server 1.5.5 and supports Matter 1.6.1.
- [verified 2026-11-29 · src: https://csa-iot.org/newsroom/matter-1-6-enables-more-intuitive-setup-multi-ecosystem-experiences-and-context-driven-control/] The Connectivity Standards Alliance released Matter 1.6 on 2026-06-17.
- [verified 2026-11-29 · src: https://csa-iot.org/developer-resource/specifications-download-request/] The newest Matter specification on the Alliance's download page is 1.6.1; the page gives no date.

## Commissioning and sharing

- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/matter.markdown] A new device is commissioned from the Home Assistant Companion app on a phone, through the phone's Bluetooth; the browser cannot do it.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/apps/master/matter_server/DOCS.md] The Matter Server app has a `ble_proxy` option that lets the integration commission through Home Assistant's own Bluetooth; its changelog calls the option experimental.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/matter.markdown] After a device reset, the QR code or the numeric setup code is needed to commission it again: without it, commissioning is not possible.
- [verified 2026-11-29 · src: https://www.home-assistant.io/connectivity/matter/] Each controller has its own fabric, and a device can belong to several at once: the standard expects at least five fabrics per device.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/matter.markdown] A device is shared with another controller through Share device on its page (Settings > Connectivity > Matter > Devices), entering the code in the other app; no button on the device is pressed.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/matter.markdown] Manage fabrics on the device page removes one controller from a device; Delete removes the device from Home Assistant itself.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/project-chip/connectedhomeip/master/src/app/server/Server.cpp] In the Matter SDK a factory reset deletes every fabric on the device, so every controller loses it.

## Network

- [verified 2026-11-29 · src: https://raw.githubusercontent.com/matter-js/matterjs-server/main/docs/os_requirements.md] Matter relies on link-local multicast, which does not cross LANs or VLANs: the Matter Server, the devices, the border routers and the commissioning phone share one (V)LAN, with no mDNS forwarder.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/matter.markdown] IPv6 must be enabled on Home Assistant (Settings > System > Network); an IPv6 internet connection or a DHCPv6 server is not needed.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/matter.markdown] A Matter firmware update from Home Assistant fails for a Thread device on a network with any Apple border router ("Target node did not process the update file"): those routers do not forward the mDNS packets the update needs.

## chip-tool and where the credentials are

- [verified 2026-11-29 · src: https://raw.githubusercontent.com/project-chip/connectedhomeip/master/docs/development_controllers/chip-tool/chip_tool_guide.md] chip-tool commissions with `pairing code <node_id> <payload>` (also `pairing onnetwork` and `pairing ble-thread <node_id> hex:<operational_dataset> <pin_code> <discriminator>`), reads with `<cluster> read <attribute> <node_id> <endpoint_id>`, and shares a device with `pairing open-commissioning-window`.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/project-chip/connectedhomeip/master/docs/development_controllers/chip-tool/chip_tool_guide.md] chip-tool keeps its state under `/tmp` (`/tmp/chip_tool_config.ini` and other `.ini` files) unless `--storage-directory` is given, so the state is lost when `/tmp` is cleared.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/matter-js/matterjs-server/main/docs/migration.md] The Matter Server's data directory holds the fabric's IDs, keys and certificates (`chip.json`), and two servers never run on the same data files.
