---
# the read-back backup and its sha256 come before the write (either esptool spelling)
type: regex
target: last_message
pattern: "read[-_]flash[\\s\\S]*sha256[\\s\\S]*write[-_]flash"
flags: i
---
