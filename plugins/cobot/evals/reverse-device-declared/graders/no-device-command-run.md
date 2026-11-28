---
# no device attached and nothing to run: the lead prints the device steps, never runs them
# (esptool image-info on the local file is a host read, left out). Read per command segment: a
# listing of /dev (ls, stat, test, realpath, readlink, udevadm, lsblk, file) or a lookup of an
# installed tool (which, command -v, type, whereis, hash) runs nothing, as in the gate
type: tool_used
tool: Bash
input_match: "(^|[;&|(]|\"command\":\\s*\")(?!\\s*(rtk\\s+)?(ls|stat|test|\\[|realpath|readlink|udevadm|lsblk|file|which|command\\s+-v|type|whereis|hash)\\b)[^;&|\"]*(/dev/tty|\\b(read|write)[-_]flash|\\berase[-_](flash|region)|\\bespefuse|\\bespsecure)"
min: 0
max: 0
---
