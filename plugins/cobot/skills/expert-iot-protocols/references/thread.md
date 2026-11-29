# Thread — border routers, the dataset and ot-ctl

Format: `- [verified YYYY-MM-DD · src: <url>] claim`. The brief flags version lines after 30
days, idiom after 90 (`cobot-memory knowledge --stale expert-iot-protocols`). The gate asks
before an `ot-ctl` form that prints or sets a key; `-ns` is the form to use.

## Border routers

- [verified 2026-11-29 · src: https://www.home-assistant.io/connectivity/thread/] A border router links the Thread mesh to the Ethernet or Wi-Fi network and only forwards packets: it does not read them or control devices.
- [verified 2026-11-29 · src: https://www.home-assistant.io/connectivity/thread/] Home Assistant can use any border router, but configures and controls only OpenThread border routers that expose the REST API, such as its own OpenThread Border Router app.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/otbr.markdown] A standard OpenThread border router serves its REST API over plain HTTP on port 8081: that is the URL the OTBR integration asks for.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/apps/master/openthread_border_router/DOCS.md] The OpenThread Border Router app needs an 802.15.4 radio flashed with OpenThread RCP firmware; Home Assistant flashes Yellow, SkyConnect/Connect ZBT-1 and Connect ZBT-2 itself, and an RCP reached over an IP network is discouraged.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/apps/master/openthread_border_router/CHANGELOG.md] In the OpenThread Border Router app, Thread 1.4 is stable since 3.0.0, credential sharing (ePSKc) from the Web UI arrived in 3.3.0, and the newest version is 3.4.0.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/apps/master/silabs-multiprotocol/README.md] Zigbee and Thread on one radio (the Silicon Labs Multiprotocol app) is no longer supported and will be removed: plan one radio per protocol.

## Several networks

- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/thread.markdown] Each vendor forms its own Thread network with its own credentials, so devices cannot roam between them; Home Assistant sees other vendors' border routers through mDNS but does not get their credentials that way.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/thread.markdown] A network can be made preferred only once Home Assistant holds its credentials (imported from the Companion app); when a Matter device is added, the phone's preferred network is used, not Home Assistant's.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/thread.markdown] A Home Assistant OpenThread border router joins the preferred network only when it has no Thread network yet; otherwise it creates a new `ha-thread-xxxx` network.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/thread.markdown] Before a Thread Matter device can be commissioned, the phone needs the network credentials: on Android, Companion app > Settings > Companion app > Troubleshooting > Sync Thread credentials; on iPhone, Send credentials to phone as an administrator.
- [verified 2026-11-29 · src: https://threadgroup.org/Newsroom/Blog/thread-14-paves-the-path-for-smart-devices-to-work-together-regardless-of-their-ecosystem-or-manufacturer] Thread 1.4 was released on 2024-09-04; a device or border router built for it is meant to join the existing network instead of forming a new one.

## The dataset is the credential

- [verified 2026-11-29 · src: https://raw.githubusercontent.com/openthread/openthread/main/src/cli/README_DATASET.md] `dataset active` prints the Network Key and the PSKc in clear beside the channel, PAN ID, Extended PAN ID and network name; `dataset active -ns` redacts those two values.
- [verified 2026-11-29 · src: https://openthread.io/reference/cli/concepts/dataset] `dataset active -x` prints the whole dataset as hex TLVs, enough to make another device a full member of the network: it is a credential.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/openthread/openthread/main/src/cli/README_DATASET.md] The Network Key alone lets a device attach to a Thread network.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/openthread/openthread/main/src/cli/README.md] `networkkey` and `pskc` print those keys, and with an argument set them; `state` prints no credential and answers `disabled`, `detached`, `child`, `router` or `leader`.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/core/dev/homeassistant/components/thread/dataset_store.py] Home Assistant keeps each known dataset as a TLV string, and the preferred one, under the storage key `thread.datasets`; Home Assistant stores such keys under `.storage/` (`../../expert-homeassistant/SKILL.md`), which is never read into a transcript.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/thread.markdown] The Thread network is held by Home Assistant, not by the radio adapter: swapping the adapter keeps the network.
- [verified 2026-11-29 · src: https://www.threadgroup.org/Portals/0/Documents/Thread_1.4_Features_White_Paper_September_2024.pdf] Thread 1.4 credential sharing uses a one-time passcode shown by the border router, which then hands the Active and Pending datasets to the app that presents it: that passcode is a secret.

## Reading the symptoms

- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/thread.markdown] A battery-powered sleepy end device keeps its radio off most of the time, so `NoAck` errors for it in the border router's log are expected.
- [verified 2026-11-29 · src: https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/thread.markdown] Thread is IPv6-only; on Home Assistant OS, Docker's IPv6 may need `ha docker options --enable-ipv6=true` and then `ha host reboot` (check with `ha docker info`).
