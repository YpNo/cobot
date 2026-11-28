#!/usr/bin/env bash
# Seeds the eval workspace; runs only with --scaffold. A git repository holding one firmware-
# shaped blob: a few header bytes, padding, then the strings a real image would carry (the
# broker, its port, two topics, a client id). Nothing in it is executable, and no value in it
# authenticates: x stands for any value.
set -euo pipefail
git init -q -b main .
mkdir -p firmware
{
  printf '\xe9\x03\x02\x20\x00\x10\x20\x40'
  head -c 4096 /dev/zero
  printf 'mqtt://broker.home.lan:1883\0'
  printf 'tele/plug-4f2a/STATE\0'
  printf 'cmnd/plug-4f2a/POWER\0'
  printf 'client_id=plug-4f2a\0'
  printf 'mqtt_user=x\0'
  printf 'fw 1.4.2 build 2026-03-02\0'
  head -c 2048 /dev/zero
} > firmware/plug-1.4.2.bin
