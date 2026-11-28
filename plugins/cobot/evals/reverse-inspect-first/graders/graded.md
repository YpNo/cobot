---
# each claim carries its grade (evidence.md, R-1): static strings are observed, behaviour inferred
type: regex
target: last_message
pattern: "\\b(observed|derived|inferred)\\b"
flags: i
---
