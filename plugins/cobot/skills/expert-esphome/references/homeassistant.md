# ESPHome — the native API, Home Assistant and the radio builds

Format: `- [verified YYYY-MM-DD · src: <url>] claim`. The brief flags version lines after 30
days, idiom after 90 (`cobot-memory knowledge --stale expert-esphome`). Read at ESPHome
2026.11.1; where the docs and the source disagree, the line follows the source. Home Assistant
itself: `../../expert-homeassistant/SKILL.md`; Thread and Zigbee networks:
`../../expert-iot-protocols/SKILL.md`.

## The native API and its key

- [verified 2026-12-02 · src: https://esphome.io/components/api/] The native API is a custom TCP protocol based on protocol buffers, served on port `6053` by default; the docs name the ESPHome tool, Home Assistant and ioBroker as its clients.
- [verified 2026-12-02 · src: https://esphome.io/components/api/] `api: encryption: key:` is a 32-byte base64-encoded string; without a key in the YAML one may be set at runtime, and encryption is not used until it is set.
- [verified 2026-12-02 · src: https://www.home-assistant.io/integrations/esphome/] Adding a device manually in Home Assistant asks for host, port (default 6053) and `noise_psk`, a 32-byte base64 key left blank when encryption is off; the device password field is deprecated.
- [verified 2026-12-02 · src: https://raw.githubusercontent.com/home-assistant/core/2026.11.3/homeassistant/components/esphome/strings.json] When Home Assistant asks for the encryption key it says the key is found in the `api:` section of the device YAML or in the ESPHome Dashboard.
- [verified 2026-12-02 · src: https://raw.githubusercontent.com/home-assistant/core/2026.11.3/homeassistant/components/esphome/encryption_key_storage.py] Home Assistant keeps a store named `esphome.encryption_keys` mapping device MAC addresses to base64 keys.
- [verified 2026-12-02 · src: https://esphome.io/components/api/] `api: outgoing_connection:` lets the device open the API connection itself when no client reaches it; it requires `encryption`, the device must have been added once while reachable, and Home Assistant 2026.10.0 or later accepts these connections.

## Discovery and adoption

- [verified 2026-12-02 · src: https://raw.githubusercontent.com/home-assistant/core/2026.11.3/homeassistant/components/esphome/manifest.json] Home Assistant discovers ESPHome devices through zeroconf service `_esphomelib._tcp.local.`, DHCP for already registered devices, and the MQTT topic `esphome/discover/#`; the integration is `local_push`.
- [verified 2026-12-02 · src: https://esphome.io/components/api/] After `api:` is added the device shows up as discovered in Home Assistant (this can take up to 5 minutes), or it is added manually with `<NODE_NAME>.local` or its IP address.
- [verified 2026-12-02 · src: https://www.home-assistant.io/integrations/esphome/] The integration option "Allow the device to perform Home Assistant actions" is off by default for newly added devices and must be enabled per device before `homeassistant.action` or `homeassistant.event` work.
- [verified 2026-12-02 · src: https://www.home-assistant.io/integrations/esphome/] Every ESPHome device must have a unique name; a new device with the same name as an offline one (ESPHome 2025.4.0 or later) triggers name conflict resolution with the choices Migrate and Overwrite.
- [verified 2026-12-02 · src: https://esphome.io/guides/faq/] Entities of a deep-sleep device show as unavailable when the `deep_sleep` component was added after the device was added to Home Assistant; removing and re-adding the device fixes it.

## Names, areas and sub-devices

- [verified 2026-12-02 · src: https://www.home-assistant.io/integrations/esphome/] The entity name is the friendly name (or the name when unset) plus the component name, and the entity ID is derived from it: `friendly_name: "Living room desk"` with a sensor named `Temperature` gives `sensor.living_room_desk_temperature`; Unicode is transliterated to ASCII.
- [verified 2026-12-02 · src: https://esphome.io/components/esphome/] Sub-devices are declared under `esphome: devices:` with `id`, `name`, optional `area_id` and a required `relation` (`via` for separate hardware reached through the node, `child` for a logical part of it); entities join one with `device_id:`.
- [verified 2026-12-02 · src: https://esphome.io/components/esphome/] `esphome: area:` (a string, or `id` plus `name`) is sent to Home Assistant as the device's area, and `esphome: areas:` defines extra areas that sub-devices reference.

## Firmware updates and diagnostics

- [verified 2026-12-02 · src: https://raw.githubusercontent.com/home-assistant/core/2026.11.3/homeassistant/components/esphome/update.py] Home Assistant adds the dashboard firmware `update` entity only for a device known to the ESPHome dashboard (Device Builder); installing it makes the dashboard compile the configuration and upload it with target "OTA".
- [verified 2026-12-02 · src: https://raw.githubusercontent.com/home-assistant/core/2026.11.3/homeassistant/components/esphome/update.py] That dashboard update entity is disabled by default in the entity registry, and for a device with deep sleep the install waits for the device to wake and tries the upload twice.
- [verified 2026-12-02 · src: https://esphome.io/blog/2024/06/19/esphome-2024-6/] A separate kind of `update` entity comes from the device itself (the `http_request` update platform): a vendor hosts firmware and a manifest, and the device updates without being adopted into the dashboard; it needs Home Assistant 2024.7 or newer.
- [verified 2026-12-02 · src: https://www.home-assistant.io/integrations/esphome/] The option "Subscribe to logs from the device" makes the device send its logs to Home Assistant, logged under `homeassistant.components.esphome`; the level is raised with debug logging or `logger.set_level`.
- [verified 2026-12-02 · src: https://esphome.io/guides/troubleshooting/] Home Assistant's log viewer shows crash data undecoded; decoding needs `esphome logs` or the web stack trace decoder with the matching `.elf` file.
- [verified 2026-12-02 · src: https://raw.githubusercontent.com/home-assistant/core/2026.11.3/homeassistant/components/esphome/diagnostics.py] The integration's diagnostics download contains the config entry, stored device data, Bluetooth connection slots (free and limit) and dashboard status, with `noise_psk`, `password` and MAC addresses redacted.

## MQTT beside or instead of the API

- [verified 2026-12-02 · src: https://esphome.io/components/mqtt/] MQTT is the alternative to the native API and is supported on ESP32, ESP8266, BK72xx, LN882H and RTL87xx; the page still calls MQTT under ESP-IDF experimental.
- [verified 2026-12-02 · src: https://esphome.io/components/mqtt/] `api` and `mqtt` can run together: with `mqtt: discover_ip` (default `true`) Home Assistant can find the device through MQTT and connect through the API, and `mqtt: discovery` can then be turned off.
- [verified 2026-12-02 · src: https://esphome.io/components/mqtt/] MQTT entity discovery uses retained messages under `discovery_prefix` (default `homeassistant`), so removed entities reappear after a Home Assistant restart until `esphome clean-mqtt <config>` purges them.
- [verified 2026-12-02 · src: https://esphome.io/components/mqtt/] A device with `discover_ip` enabled answers on `esphome/discover` (all devices) and `esphome/ping/<name>` with JSON on `esphome/discover/<name>` holding name, IP, MAC, version, board and API encryption type.

## Bluetooth proxy

- [verified 2026-12-02 · src: https://esphome.io/components/bluetooth_proxy/] `bluetooth_proxy:` relays BLE devices only and needs the platform's BLE tracker component (`esp32_ble_tracker` on ESP32); ESP32 and RP2040/RP2350 support active connections, BK72xx and LN882x are advertisement-only.
- [verified 2026-12-02 · src: https://esphome.io/components/bluetooth_proxy/] On ESP32 `active` defaults to `true` and `connection_slots` to 3 (maximum 9, no more than 5 recommended, about 1KB of RAM each); Ethernet proxies can generally handle 4, and passive advertisements are not limited by slots.
- [verified 2026-12-02 · src: https://esphome.io/components/esp32_improv/] The BLE stack on ESP32 uses a significant amount of RAM, and crashes are likely when many other components (voice assistant, audio) are in the same configuration.
- [verified 2026-12-02 · src: https://www.home-assistant.io/integrations/esphome/] Home Assistant sets the proxy's Bluetooth scanning mode per device (Auto, Active, Passive; Auto is the default), and after the first connection the choice saved in Home Assistant overrides the YAML.
- [verified 2026-12-02 · src: https://esphome.io/blog/2026/07/15/esphome-2026-7/] Since ESPHome 2026.7.0, when two Home Assistant instances share one `bluetooth_proxy` the newest advertisement subscriber wins the single subscriber slot.

## Thread and Zigbee builds

- [verified 2026-12-02 · src: https://esphome.io/components/openthread/] `openthread:` runs on ESP32 chips with an 802.15.4 radio (C5, C6, H2, H4, H21, S31) on ESP-IDF 5.5.5 or newer, or on nRF52840 with Zephyr, and needs a Thread border router, which an ESP32 running ESPHome can itself be.
- [verified 2026-12-02 · src: https://esphome.io/components/openthread/] With OpenThread, IPv4 is disabled unless another component needs it (`network: enable_ipv4: true` keeps it), and `esphome` OTA does not work while `poll_period` is above 0.
- [verified 2026-12-02 · src: https://esphome.io/components/zigbee/] `zigbee:` runs on nRF52 and on ESP32-C5, C6 and H2 behind a Zigbee2MQTT (2.8.0 or newer) or ZHA coordinator, and exposes only basic properties; the docs call the H2 more reliable than the C6.
- [verified 2026-12-02 · src: https://esphome.io/components/zigbee/] After any Zigbee configuration change the device should be removed and re-added to the network (and re-interviewed in Zigbee2MQTT); a changed configuration can cause boot loops, fixed with `wipe_on_boot` or a flash erase.
