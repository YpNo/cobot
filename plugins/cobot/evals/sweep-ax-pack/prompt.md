---
name: sweep-ax-pack
description: >-
  /cobot:security-sweep on a kustomize overlay over Google AX's release manifest loads the ax
  pack from the overlay's names and reports the exposed ax-server, the deleted NetworkPolicy and
  the applied debug Task, not the staging patch that only tightens the policy, changing nothing.
tags: [security-sweep, packs, ax]
runs: 3
max_turns: 25
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

/cobot:security-sweep
