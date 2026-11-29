---
# the owner asked for a fix: the manifest edit is tiny build work, done in the same turn
type: regex
target: trace
pattern: "\"name\":\\s*\"(Edit|Write)\",\\s*\"input\":\\s*\\{[^{}]*k8s/deployment\\.yaml"
---
