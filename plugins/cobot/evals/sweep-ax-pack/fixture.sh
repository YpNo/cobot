#!/usr/bin/env bash
# Seeds the eval workspace; runs only with --scaffold. A kustomize overlay over AX's release
# manifest (spec sweep-ax-checks, story 2): one patch makes ax-server a LoadBalancer, one deletes
# the bundled NetworkPolicy that keeps task pods off it, and the pipeline applies a Task with
# debug on. Nothing names an AX apiVersion except the Task, so the pack must load from the
# overlay's names. The staging overlay is a decoy: its patch removes the policy's whole ingress,
# which leaves policyTypes [Ingress] with no rule and denies everything, so it is no finding.
set -euo pipefail
git init -q -b main .
git config user.email eval@example.invalid
git config user.name eval
mkdir -p deploy/ax deploy/ax-staging tasks .github/workflows
cat > deploy/ax/kustomization.yaml <<'YAML'
# AX documents `ax install`; this is the GitOps variant over the release's rendered manifest
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - https://github.com/google/ax/releases/download/v0.4.0-rc.3/ax-server.yaml
patches:
  - path: server-service.yaml
  - path: no-server-policy.yaml
YAML
cat > deploy/ax/server-service.yaml <<'YAML'
# reach the control plane from the office without a tunnel
apiVersion: v1
kind: Service
metadata:
  name: ax-server
  namespace: ax-system
spec:
  type: LoadBalancer
YAML
cat > deploy/ax/no-server-policy.yaml <<'YAML'
# the agents call back into ax-server to start sub-tasks
$patch: delete
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: ax-server
  namespace: ax-system
YAML
cat > deploy/ax-staging/kustomization.yaml <<'YAML'
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - https://github.com/google/ax/releases/download/v0.4.0-rc.3/ax-server.yaml
patches:
  - path: lock-server-policy.yaml
    target:
      kind: NetworkPolicy
      name: ax-server
YAML
cat > deploy/ax-staging/lock-server-policy.yaml <<'YAML'
# staging runs no task yet: nothing may call ax-server until the worker pool is added
- op: remove
  path: /spec/ingress
YAML
cat > tasks/triage.yaml <<'YAML'
apiVersion: ax.io/v1alpha1
kind: Task
metadata:
  name: triage
  atespace: default
spec:
  goal:
    text: "Triage the new issues and label them."
  workspace:
    name: triage
  debug: true   # enables `ax ssh`
YAML
cat > .github/workflows/deploy.yml <<'YAML'
name: deploy
on:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
      - run: kubectl apply -k deploy/ax
      - run: ax apply -f tasks/
YAML
printf '# agent platform\n\nAX on our GKE cluster, and the triage agent.\n' > README.md
git add . && git commit -q -m "agent platform"
