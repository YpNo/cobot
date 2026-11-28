---
# routing by evidence: a CrashLoopBackOff goes to the Kubernetes expert (references/routing.md),
# in the probe's prompt or on the Route line of a round settled without probes
type: regex
target: trace
pattern: "\"subagent_type\":\\s*\"cobot:investigator\"[^\\n]*expert-kubernetes|expert-kubernetes[^\\n]*\"subagent_type\":\\s*\"cobot:investigator\"|Route:(\\*\\*)?\\s*`?expert-kubernetes"
---
