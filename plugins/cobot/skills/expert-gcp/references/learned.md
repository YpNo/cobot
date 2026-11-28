# expert-gcp — learned lines

Promoted by `cobot-memory learn --promote`; move a line to its topical file at review.
Format: `- [status YYYY-MM-DD · src: <url or exp: command>] claim`.

- [verified 2026-11-28 · src: https://docs.cloud.google.com/kubernetes-engine/ai-ml/install-overview-substrate] Agent Substrate on GKE (page last updated 2026-11-12): Standard clusters only (Autopilot unsupported), GKE 1.37 or later on control plane and node pools, not on the Extended channel (it does not support explicitly enabled beta APIs), Dataplane V2, c3-standard-4 or larger nodes and no mixed-architecture series such as E2; the installer turns on Workload Identity Federation for GKE, Managed OpenTelemetry and the beta podcertificaterequests and clustertrustbundles APIs.
- [verified 2026-11-28 · src: https://github.com/agent-substrate/substrate/blob/v1.0.1/docs/guides/authentication.md] On GKE a Substrate API call is allowed if either IAM or RBAC allows it, and an IAM grant covers every namespace: Kubernetes Engine Developer can create a token for any ServiceAccount and basic Editor can create pods anywhere, either of which can impersonate an atespace principal. Give Substrate users only Kubernetes Engine Cluster Viewer in IAM and grant the rest through RBAC.
