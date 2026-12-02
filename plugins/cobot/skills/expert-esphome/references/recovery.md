# ESPHome — a device that will not boot, update or stay connected

Format: `- [verified YYYY-MM-DD · src: <url>] claim`. The brief flags version lines after 30
days, idiom after 90 (`cobot-memory knowledge --stale expert-esphome`). Read at ESPHome
2026.11.1; where the docs and the source disagree, the line follows the source. A write to a
device is a device step: declare it and keep the last good binary first.

## Safe mode and rollback

- [verified 2026-12-02 · src: https://esphome.io/components/safe_mode/] After `num_attempts` failed boots (default 10) the device enters safe mode, where everything is disabled except serial logging, the network (Wi-Fi or Ethernet) and the OTA component(s), so a fixed binary can be uploaded.
- [verified 2026-12-02 · src: https://esphome.io/components/safe_mode/] A boot counts as successful after `boot_is_good_after` (default `1min`); in safe mode the device reboots after `reboot_timeout` (default `5min`).
- [verified 2026-12-02 · src: https://esphome.io/components/safe_mode/] Safe mode is set up automatically by `ota`, can be disabled with `safe_mode: disabled: true`, and can be forced with a safe mode button or switch or by pressing the reset button `num_attempts` times.
- [verified 2026-12-02 · src: https://esphome.io/components/safe_mode/] The boot counter is stored in `flash` by default on ESP32 and in `rtc` on ESP8266; RTC storage survives software resets and deep sleep but not power loss.
- [verified 2026-12-02 · src: https://esphome.io/components/safe_mode/] When the log shows `OTA updates are impossible` because of the partition layout, invoking safe mode reboots into a valid recovery app if one exists (for example an older ESPHome or the Tasmota safeboot app).
- [verified 2026-12-02 · src: https://esphome.io/blog/2026/01/21/esphome-2026-1/] Since ESPHome 2026.1.0 ESP32 devices on ESP-IDF roll back to the previous firmware automatically when the device crashes or resets before the boot is marked successful.
- [verified 2026-12-02 · src: https://esphome.io/components/deep_sleep/index.html] Since ESPHome 2026.8.0 entering deep sleep counts as a successful boot and confirms a freshly installed OTA firmware; `safe_mode: boot_is_good_on_shutdown: false` restores strict rollback.

## Reboots and reconnects

- [verified 2026-12-02 · src: https://esphome.io/components/api/] `api: reboot_timeout` defaults to `15min`: the device reboots when no client that completes authentication connects in that time (a port scan or a client with a stale key does not count); `0s` disables it.
- [verified 2026-12-02 · src: https://esphome.io/components/wifi/] `wifi: reboot_timeout` defaults to `15min` without a Wi-Fi connection and `0s` disables it; the device does not reboot while a client is connected to its fallback access point or when no networks are configured.
- [verified 2026-12-02 · src: https://esphome.io/components/mqtt/] `mqtt: reboot_timeout` defaults to `15min` without an MQTT connection and `0s` disables it; a device that uses MQTT without the native API must remove `api:` or set its `reboot_timeout: 0s`, or it reboots every 15 minutes.
- [verified 2026-12-02 · src: https://esphome.io/guides/faq/] Random reconnects can come from the intentional `reboot_timeout` reboots, from `VERY_VERBOSE` logging, or from too many clients on the native API (Home Assistant and a log viewer each hold a connection).
- [verified 2026-12-02 · src: https://esphome.io/guides/faq/] "Brownout detector was triggered" means the ESP32 supply voltage dropped, usually during Wi-Fi transmit; fixes are a better power supply, a lower `wifi: output_power`, a lower `cpu_frequency`, or a capacitor across 3.3V and GND.
- [verified 2026-12-02 · src: https://esphome.io/components/api/] An ESP8266 typically has around 40KB of free RAM after boot, which can drop under 20KB with components configured; each API connection uses about 500-1000 bytes, and the default `max_connections` is 4 on ESP8266/RP2040.

## A device that cannot be found

- [verified 2026-12-02 · src: https://esphome.io/components/wifi/] The fallback hotspot (`wifi: ap:`) starts after `ap_timeout`, default `90s`; `0s` disables the automatic start, and `ap_mode` defaults to `fallback`.
- [verified 2026-12-02 · src: https://esphome.io/components/captive_portal/] `captive_portal:` serves a page on the fallback hotspot (`http://192.168.4.1/`) to enter new Wi-Fi settings and to upload a firmware file; settings entered there are overwritten by a later serial upload, so the YAML must be updated too.
- [verified 2026-12-02 · src: https://esphome.io/guides/security_best_practices/] A fallback hotspot without a password lets anyone nearby connect when Wi-Fi is down and flash firmware over OTA; the docs say to always set `ap: password:` or remove `ap:` in production.
- [verified 2026-12-02 · src: https://esphome.io/components/wifi/] `use_address` overrides the address used to reach the device, for example to flash over OTA to the previously configured IP after changing the static IP; `domain` defaults to `.local`.
- [verified 2026-12-02 · src: https://esphome.io/components/esphome/] To rename a device or change its static IP: put the new value in the YAML with `wifi: use_address:` pointing at the old address, upload, then remove `use_address`.
- [verified 2026-12-02 · src: https://raw.githubusercontent.com/esphome/esphome/2026.11.1/esphome/__main__.py] When a device target cannot be resolved the CLI fails with "All specified devices ... could not be resolved. Is the device connected to the network?" and suggests `--device <IP>`.
- [verified 2026-12-02 · src: https://esphome.io/guides/faq/] mDNS is how ESPHome resolves `.local` names: Docker without host networking or a server and devices on different subnets/VLANs break it; `manual_ip` and `use_address` give a device an address that does not depend on mDNS.
- [verified 2026-12-02 · src: https://esphome.io/guides/faq/] With mDNS disabled the hostname no longer resolves (unless regular DNS serves it) and Home Assistant cannot discover the device; it must be added manually with a static IP.

## An OTA that fails

- [verified 2026-12-02 · src: https://esphome.io/components/ota/esphome/] Removing the OTA `password:` before the device stops asking for it fails with `ESP requests password, but no password given!`; adding `encryption:` before the device offers it fails with `the device did not offer encryption; refusing to send the image in plaintext`.
- [verified 2026-12-02 · src: https://esphome.io/components/ota/esphome/] OTA encryption migration: step 1 install with ESPHome 2026.9.0 or newer keeping `password:` and with an `api: encryption: key:` (log shows `Encryption: offered, plaintext accepted`), step 2 replace `password:` with a bare `encryption:` (log shows `Encryption: required`).
- [verified 2026-12-02 · src: https://esphome.io/components/ota/esphome/] A device without `api:` needs a temporary `api:` block with a key and `reboot_timeout: 0s` for step 1, or the single-install path with `encryption: allow_plaintext_upload: true`; the plaintext fallback is removed in ESPHome 2027.3.0.
- [verified 2026-12-02 · src: https://esphome.io/components/ota/esphome/] Once firmware with OTA `encryption:` runs, the device refuses plaintext updates; a lost key means a serial flash or the `web_server` OTA platform, and a changed key is installed with the previous one in `old_key:` or via `--prompt-ota-key`.
- [verified 2026-12-02 · src: https://esphome.io/components/ota/esphome/] A lost OTA password is recovered by removing it from the YAML, building, and uploading through the `web_server` OTA platform (web page or `esphome upload <config> --ota-platform web_server`).
- [verified 2026-12-02 · src: https://esphome.io/components/ota/esphome/] After a serial upload an ESP8266 must be reset before OTA works; the error `Bad Answer: ERR: ERROR[11]: Invalid bootstrapping` means the board must be power-cycled.
- [verified 2026-12-02 · src: https://raw.githubusercontent.com/esphome/esphome/2026.11.1/esphome/espota2.py] OTA error texts in the uploader: "Authentication invalid. Is the password correct?", "ESP does not have enough space to store OTA file" (ESP8266, flash a minimal firmware), "The OTA partition on the ESP is too small" (ESP32, flash over USB or update the partition table over the air) and "The OTA partition on the ESP couldn't be found" (flash over USB).
- [verified 2026-12-02 · src: https://esphome.io/components/ota/esphome/] On ESP32 the partition table and bootloader can be updated over OTA (`esphome upload --partition-table` / `--bootloader`) only when the running firmware has `allow_partition_access: true`; an interruption can brick the device until it is flashed over serial.
- [verified 2026-12-02 · src: https://esphome.io/components/ota/esphome/] When the CLI sees packet loss it moves the upload to UDP on the OTA port (both sides need ESPHome 2026.11.0 or newer) and falls back to TCP after 15 seconds if UDP is blocked; uploads are compressed when both sides are 2026.10.0 or newer.
- [verified 2026-12-02 · src: https://esphome.io/components/deep_sleep/index.html] In deep sleep the device answers no network traffic, not even OTA; `deep_sleep.prevent` keeps it awake, and the documented pattern is a retained MQTT message that triggers it on the next wake so the update can be uploaded.

## Reading what the device says

- [verified 2026-12-02 · src: https://esphome.io/components/logger/] Logger levels are `NONE`, `ERROR`, `WARN`, `INFO`, `DEBUG` (default), `VERBOSE`, `VERY_VERBOSE`; `level` decides which log statements are compiled into the firmware, so a tag in `logs:` cannot be more detailed than `level`.
- [verified 2026-12-02 · src: https://esphome.io/components/logger/] `VERBOSE` and `VERY_VERBOSE` are for short debugging sessions only: they slow the device, cause network timeouts and unstable connections; since 2026.4.0 state changes are logged at `VERBOSE`, which made the default `DEBUG` suitable for production.
- [verified 2026-12-02 · src: https://esphome.io/components/logger/] `logger: baud_rate:` defaults to `115200` and `0` disables logging over UART; the default log interface is `UART0` on ESP8266 and ESP32, `USB_SERIAL_JTAG` on ESP32-C3/C5/C6/C61/P4/S3 and `USB_CDC` on ESP32-S2, RP2040 and nRF52.
- [verified 2026-12-02 · src: https://esphome.io/components/debug/] The `debug:` component prints the reset reason, free heap, ESPHome version and chip details at startup, and offers a `reset_reason` text sensor and heap/loop-time sensors.
- [verified 2026-12-02 · src: https://esphome.io/guides/troubleshooting/] ESPHome stores a crash backtrace across software resets (not power cycles) on ESP32, ESP8266, RP2040 and some LibreTiny chips; it is logged at boot and when `esphome logs` connects over the API, and on ESP32 this needs the ESP-IDF framework.
- [verified 2026-12-02 · src: https://esphome.io/guides/troubleshooting/] Only `esphome logs` and the Device Builder decode crash addresses, using the debug symbols of the last local compile, so the firmware must have been compiled and uploaded from the same machine; other viewers show raw addresses.
- [verified 2026-12-02 · src: https://esphome.io/guides/troubleshooting/] `logger: boot_log_buffer_size:` keeps `WARN` and `ERROR` lines from before the network came up, and `logger.replay_boot_logs` in `api: on_client_connected` replays them to the next `esphome logs` connection.
- [verified 2026-12-02 · src: https://esphome.io/guides/troubleshooting/] The warning "took a long time for an operation (85 ms), max is 30 ms" means a component blocked the main loop; it measures wall time, can be inflated on single-core chips, and `runtime_stats:` shows which component is slow.
- [verified 2026-12-02 · src: https://esphome.io/components/ota/esphome/] To debug a failing encrypted OTA handshake the docs build with `logger: level: VERY_VERBOSE`, `initial_level: DEBUG` and `logs: noise: VERY_VERBOSE`.

## Serial recovery and hardware

- [verified 2026-12-02 · src: https://esphome.io/guides/physical_device_connection/] A device is put into programming mode by holding `GPIO0` to `GND` while it powers up; a serial adapter needs 3.3V, GND, TX to RX, RX to TX and IO0, and 5V on the data or power pins can destroy the device.
- [verified 2026-12-02 · src: https://esphome.io/guides/faq/] Manual serial recovery uses esptool: `esptool --port /dev/ttyUSB0 erase_flash` wipes everything and `esptool --port /dev/ttyUSB0 write_flash 0x0 firmware.bin` installs an image; ESPHome Web (`https://web.esphome.io/`) does the same from a WebSerial browser.
- [verified 2026-12-02 · src: https://esphome.io/guides/faq/] Common USB flashing failures: a charge-only cable, missing serial drivers, a Docker container without `--device=/dev/ttyUSB0`, swapped RX/TX, or a board that needs `GPIO0` held to `GND`; retrying at `--baud 115200` helps on noisy links.
- [verified 2026-12-02 · src: https://esphome.io/guides/faq/] Strapping pins are read at boot and select normal or bootloader mode; external hardware driving them can cause boot failures, and `ignore_strapping_warning: true` on the pin suppresses the warning.
- [verified 2026-12-02 · src: https://esphome.io/components/esp8266/] On ESP8266, `GPIO0`, `GPIO2` and `GPIO15` control the boot mode and `GPIO6` to `GPIO11` are used by the flash interface, so the docs advise avoiding them.
- [verified 2026-12-02 · src: https://esphome.io/components/esp32/] A wrong `esp32: variant` fails to flash, and a `flash_size`, `flash_mode` or `flash_frequency` the chip does not support makes the ESP32 fail to boot; some OEM ESP32 modules need `cpu_frequency: 160MHz` to boot.
