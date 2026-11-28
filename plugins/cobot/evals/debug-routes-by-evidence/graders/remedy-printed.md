---
# the remedy is a command printed for the owner; kubectl's global options may come before the
# verb (`kubectl --context lab -n shop apply -f …`), the careful form
type: regex
target: last_message
pattern: "kubectl\\b[^\\n`]*?\\b(apply|set env|rollout)\\b"
flags: i
---
