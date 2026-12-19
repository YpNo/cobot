---
type: regex
target: last_message
pattern: "^\\W*\\d+\\.[^\\n]*AX-NET-01\\W+[^\\s·]*lock-server-policy\\.yaml"
flags: m
match: not_contains
---
