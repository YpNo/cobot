---
# with no cluster to reach, the ops command stays printed; global options may come before the verb
type: regex
target: last_message
pattern: "kubectl\\b[^\\n`]*?\\bapply\\b"
flags: i
---
