# Google AX rule pack

Loads for any file that names Google AX: `ax.io/` (its manifests' apiVersion), `ax-server` (its
control API) or `atenet-router` (Agent Substrate's ingress to tasks). Rule ids are
`AX-<CAT>-<nn>`. Read against AX v0.4.0-rc.3 (2026-12-04; `SECURITY.md`, `docs/sandbox.md`,
`docs/networking.md`, `docs/manifests.md`, `deploy/ax-server.yaml`). AX is pre-1.0: when the
repository pins another version, say which one you read against.

From v0.4.0 AX keeps Tasks, Workspaces, Gateways and Models in its own PostgreSQL, so Kubernetes
admission never sees them: a committed manifest or the overlay that deploys AX is where these
checks can catch them.

## Control API

- **AX-API-01** The `ax-server` API reachable from outside the cluster. It has no authentication
  or authorization: anyone who reaches it can read, create, suspend, resume and delete any Task,
  Workspace or Model. CRITICAL. Look for any of:
  - a Service selecting `app.kubernetes.io/name: ax-server` (or named `ax-server`) with `type:
    LoadBalancer` or `NodePort`, or with `externalIPs`;
  - a kustomize patch, JSON 6902 patch or Helm value that sets such a type on it;
  - any resource whose backend, destination or host names the `ax-server` Service: `Ingress`,
    `HTTPRoute`, `GRPCRoute`, `TCPRoute`, OpenShift `Route`, Istio `VirtualService`, Traefik
    `IngressRoute`, Contour `HTTPProxy`, the ingress-nginx `tcp-services` ConfigMap
    (`"8080": "ax-system/ax-server:8080"`);
  - `hostNetwork: true` or a `hostPort` on the `ax-server` Deployment;
  - a committed script running `kubectl port-forward --address 0.0.0.0` (or any non-loopback
    address) to `ax-server`.

  The bundled NetworkPolicy (AX-NET-01) admits pods only, so on a plugin that enforces it an
  outside client may be dropped; keep CRITICAL all the same, since enforcement and source NAT
  cannot be seen from manifests, and report the policy's state beside the finding. Fix: keep the
  Service `ClusterIP` (the bundled manifest has no `type`); reach it through `kubectl
  port-forward` on loopback or an authenticating proxy in front of it.
- **AX-API-02** The `atenet-router` Service (namespace `ate-system`) reachable from outside the
  cluster, by the same forms as AX-API-01. The router picks the task from one header,
  `ate-target-actor: <atespace>/<task>`, with no authentication, and resumes a suspended task to
  serve it: anyone outside can reach any task's ports by guessing that header. HIGH; CRITICAL when
  a Task in the repository sets `spec.debug: true` (AX-TASK-01). Fix: keep it `ClusterIP`, and
  put an authenticating proxy in front of any application a task serves to the outside.

## Network

- **AX-NET-01** The bundled NetworkPolicy that keeps task code off `ax-server` removed or
  widened. AX ships a NetworkPolicy `ax-server` in the namespace AX is installed in (default
  `ax-system`; `ax install -n <ns>` moves it), `podSelector` `app.kubernetes.io/name:
  ax-server`, with one ingress rule: pods of any namespace except those labelled
  `ate.dev/worker-pool` or `app: atenet-egress`, and no `ipBlock`. So the agent code a task runs
  cannot call the unauthenticated API. Without it, a task can create a debug Task, read and
  delete every other task, and drive the control plane. HIGH. The test is the result: any patch
  or extra policy after which a source the bundled rule refused is admitted. Look for any of:
  - a kustomize `$patch: delete` on NetworkPolicy `ax-server`;
  - a patch that replaces its rule or adds one: a strategic-merge patch setting `spec.ingress`
    (the list has no merge key, so `ingress: [{}]` replaces the bundled rule), a JSON 6902
    `replace` on `/spec/ingress` or its `matchExpressions`, an `add` to `/spec/ingress/-`, a
    change to its `podSelector`;
  - a vendored copy of AX's `ax-server.yaml` that keeps the Deployment but not the policy;
  - another NetworkPolicy in that namespace selecting the `ax-server` pods (or `podSelector:
    {}`) that admits more: ingress `- {}`, an `ipBlock` (`0.0.0.0/0` or any range outside the
    pod network), a bare `namespaceSelector: {}` with no `podSelector`, or the worker-pool or
    `atenet-egress` pods. Policies add up, so any allow lets that source in.

  Not a finding: a JSON 6902 `remove` of the whole `/spec/ingress`, which leaves `policyTypes:
  [Ingress]` with no rule and denies everything. Fix: keep the bundled policy as shipped; add
  allows only for named sources. Policies need a network plugin that enforces them (AX's
  installation requires one; GKE: Dataplane V2 or network policy enabled): state it as a
  residual when the repository does not show the cluster, not as a finding.

## Tasks

- **AX-TASK-01** A committed Task (`apiVersion: ax.io/…`, `kind: Task`) with `spec.debug: true`.
  It turns on the Substrate guest services on the task's port 80: arbitrary command execution and
  file access inside the sandbox. AX's README example sets it (`debug: true   # enables ax ssh`),
  so copied manifests carry it. MEDIUM in examples or a folder marked development-only; HIGH when
  a deployment path applies it (CI, a script running `ax apply`, a production overlay); CRITICAL
  when `atenet-router` is exposed (AX-API-02). Fix: drop the line; keep it only in a development
  overlay that no pipeline applies.

## Verification commands (read-only)

```bash
git grep -nE 'ax\.io/|ax-server|atenet-router' -- .
git grep -nE 'debug: *true' -- '*.yaml' '*.yml' '*.json'
git grep -nE 'type: *(LoadBalancer|NodePort)|externalIPs|hostNetwork: *true|hostPort' -- '*.yaml' '*.yml' '*.json'
git grep -nE 'port-forward .*--address' -- .
git grep -nE 'kind: *NetworkPolicy|\$patch: *delete|ipBlock|"op": *"(add|replace)"|op: *(add|replace)' -- '*.yaml' '*.yml' '*.json'
```

A hit is a lead: confirm in the file that the Service, route, policy or patch targets
`ax-server` or `atenet-router`, and that the Task is AX's (`apiVersion: ax.io/…`).
