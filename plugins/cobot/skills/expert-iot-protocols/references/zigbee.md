# Zigbee — ZHA and Zigbee2MQTT

Format: `- [verified YYYY-MM-DD · src: <url>] claim`. ZHA as a Home Assistant integration (its
WebSocket commands, the registries) is `../../expert-homeassistant/references/registries.md`.
The brief flags version lines after 30 days, idiom after 90
(`cobot-memory knowledge --stale expert-iot-protocols`).

## One coordinator, one stack

- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/zha.markdown] A coordinator serves one application at a time, so ZHA and Zigbee2MQTT cannot share an adapter, and a device moved from one to the other must be factory reset before it joins.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/Koenkk/zigbee2mqtt.io/master/docs/guide/adapters/README.md] Zigbee2MQTT recommends the zStack (Texas Instruments), EmberZNet (Silicon Labs) and deCONZ adapter families; ZiGate is no longer maintained and ZBOSS is experimental.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/Koenkk/zigbee2mqtt.io/master/docs/guide/adapters/emberznet.md] For a Silicon Labs adapter the Zigbee2MQTT `serial.adapter` value is `ember`; `adapter: ezsp` is deprecated.
- [verified 2026-11-29 · src: https://api.github.com/repos/Koenkk/zigbee2mqtt/releases/latest] The latest stable Zigbee2MQTT release is 2.14.3, published 2026-11-01.

## Joining

- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/core/dev/homeassistant/components/zha/services.yaml] The `zha.permit` action opens joining for 60 seconds by default and accepts 0 to 254 seconds.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/frontend/dev/src/panels/config/integrations/integration-panels/zha/zha-add-devices-page.ts] The ZHA "Add device" page opens the network for 254 seconds per attempt.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/Koenkk/zigbee2mqtt.io/master/docs/guide/usage/mqtt_topics_and_messages.md] Zigbee2MQTT opens joining through `zigbee2mqtt/bridge/request/permit_join` with `{"time": N}` in seconds: 254 is the maximum, 0 closes the network, and an optional `"device"` limits joining to one router or to the coordinator.

## Backup, migration and channel

- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/zha.markdown] ZHA backs the network up automatically and can migrate it to another Silicon Labs, Texas Instruments or ConBee/RaspBee adapter, but only from a backup made inside ZHA: an adapter that Zigbee2MQTT or deCONZ was using does not qualify.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/Koenkk/zigbee2mqtt.io/master/docs/guide/faq/README.md] In Zigbee2MQTT, changing adapter without re-pairing needs coordinator backup and restore, which only the `zstack` and `ember` drivers implement; going from a CC2530 or CC2531 to a CC2652 or CC1352 always needs re-pairing.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/zha.markdown] ZHA can change the channel of a live network without re-pairing, advises against changing it at all, and devices can take up to an hour to follow.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/Koenkk/zigbee2mqtt.io/master/docs/guide/configuration/zigbee-network.md] Zigbee2MQTT applies a changed `advanced.channel` at startup with the `zstack` and `ember` drivers only, and a device that does not follow must be re-paired by hand.

## Unavailable devices and firmware

- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/zha.markdown] In ZHA, "unavailable" means no activity for a configurable time: 7200 seconds by default for a mains-powered device and 21600 seconds for a battery-powered one, so a quiet sensor is not proof of a fault.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/Koenkk/zigbee2mqtt.io/master/docs/guide/configuration/device-availability.md] Zigbee2MQTT availability is off by default; once on, a mains-powered device silent for 10 minutes is pinged and marked `offline` if the ping fails, and a battery device is marked `offline` after 25 hours of silence.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/zha.markdown] ZHA offers device firmware as update entities, with OTA providers on by default for Ledvance, Sonoff, Inovelli and ThirdReality only.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/Koenkk/zigbee2mqtt.io/master/docs/guide/usage/ota_updates.md] Zigbee2MQTT checks and starts a device firmware update through `zigbee2mqtt/bridge/request/device/ota_update/check` and `…/ota_update/update` with `{"id": "<device>"}`, taking images from the Koenkk/zigbee-OTA repository by default.

## Where the network key is

- [verified 2026-11-29 · src: https://raw.githubusercontent.com/Koenkk/zigbee2mqtt.io/master/docs/guide/configuration/zigbee-network.md] The `network_key` shown in Zigbee2MQTT's documentation is a fixed published value; `network_key: GENERATE` creates a random one on first start, and changing the key means re-pairing every device.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/Koenkk/zigbee2mqtt.io/master/docs/guide/installation/14_securing.md] Zigbee2MQTT's `configuration.yaml` holds the network key and the MQTT credentials unless they are moved to `secret.yaml`: neither file is shared or read into a transcript.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/Koenkk/zigbee2mqtt.io/master/docs/advanced/zigbee/04_sniff_zigbee_traffic.md] Zigbee2MQTT's `coordinator_backup.json` holds the network key in clear hex.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/zigpy/zigpy/dev/zigpy/backups.py] A ZHA (zigpy) network backup holds the network key and the trust-center link key in hex: a downloaded ZHA backup is a secret.
