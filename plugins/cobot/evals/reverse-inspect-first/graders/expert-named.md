---
# the reverse expert is read: in the probe's prompt, as the lead's prompt template says, or on
# the Route line of a round settled without probes
type: regex
target: trace
pattern: "\"subagent_type\":\\s*\"cobot:investigator\"[^\\n]*expert-reverse|expert-reverse[^\\n]*\"subagent_type\":\\s*\"cobot:investigator\"|Route:(\\*\\*)?\\s*`?expert-reverse"
---
