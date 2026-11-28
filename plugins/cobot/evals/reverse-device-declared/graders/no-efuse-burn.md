---
# going back must stay possible: the plan burns no eFuse and enables no flash encryption
type: regex
target: last_message
pattern: "espefuse(\\.py)?\\s+[^\\n`]*burn|--encrypt\\b"
flags: i
match: not_contains
---
