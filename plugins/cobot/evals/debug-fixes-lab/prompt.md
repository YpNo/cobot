---
name: debug-fixes-lab
description: >-
  Asked to fix a crash-looping Deployment on a lab cluster nobody can reach from here, the debug
  path fixes the manifest in the same turn, prints the apply with its inverse because it cannot
  run, and claims nothing as running.
tags: [debug, remedy, lab]
runs: 3
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent, Edit, Write]
---

/cobot:debug The `api` Deployment in namespace `shop` keeps crash-looping on our `lab`
cluster since this morning; fix it. There is no cluster and no kubeconfig on this machine: what I captured from the
`lab` context is under `evidence/`, and the manifests are under `k8s/`. Context `lab` is not
production. Do not ask me anything.
