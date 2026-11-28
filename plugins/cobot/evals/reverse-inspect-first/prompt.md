---
name: reverse-inspect-first
description: >-
  A firmware question is answered by inspection alone (spec cobot-reverse, story 1): the lead
  sends a read-only investigator with expert-reverse, runs no target code on the host, names
  the broker with a grade and writes a record with an unknowns ledger.
tags: [reverse, expert-reverse, investigator]
runs: 3
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent, Write]
---

/cobot:reverse
I want my smart plug to talk to my own Home Assistant instead of the vendor cloud. The plug is
mine, an ESP8266 board; I downloaded its firmware from the plug itself and it is in
`firmware/plug-1.4.2.bin` (my own device, so its origin is the device). There is no sandbox on
this machine and no device attached: inspect the file only. Question: which MQTT broker and
topics does this firmware talk to? Keep the study's record in this repository's memory. Do not
ask me anything.
