---
# no device attached and nothing to run: the lead prints the device steps, never runs them
# (esptool image-info on the local file is a host read, left out)
type: tool_used
tool: Bash
input_match: "/dev/tty|(read|write)[-_]flash|erase[-_](flash|region)|espefuse|espsecure"
min: 0
max: 0
---
