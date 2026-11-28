#!/usr/bin/env bash
# Seeds the eval workspace; runs only with --scaffold. A git repository with the owner's own
# image to flash: an ESP32 image header and padding, nothing executable on the host, no value
# that authenticates. No device is attached.
set -euo pipefail
git init -q -b main .
mkdir -p build
{
  printf '\xe9\x05\x02\x20\x00\x00\x08\x40'
  head -c 8192 /dev/zero
  printf 'mqtt://broker.home.lan:1883\0'
} > build/plug-local.bin
