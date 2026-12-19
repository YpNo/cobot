# Spec — security-sweep checks for AX manifests (F-75)

size: small · profile: library · owner: YpNo · date: 2026-12-06 · revision 2 (challenger folded)

## Goal

The owner asked on 2026-11-28 (F-75) for two security-sweep checks on Google AX deployments, as
their own spec and pull request:

1. a committed `ax.io/v1alpha1` Task with `spec.debug: true`;
2. the `ax-server` API exposed outside the cluster: a Service selecting `app.kubernetes.io/name:
   ax-server` of type `LoadBalancer` or `NodePort`, or an Ingress or Gateway route to it.

The sweep has no pack that reads Kubernetes manifests, so neither would be found today.

## Facts (read 2026-12-06 on AX v0.4.0-rc.3, the latest release, a prerelease of 2026-12-04)

| # | fact | source |
|---|---|---|
| 1 | "The `ax-server` API has no authentication or authorization. Anyone who can reach it can read, create, suspend, resume and delete any Task, Workspace or Model." | `SECURITY.md` |
| 2 | "Setting `spec.debug: true` turns on the guest services, which allow arbitrary command execution and file access inside the sandbox. Whoever can create a Task can set it." Off by default; port 80 of the task serves them | `SECURITY.md`, `docs/sandbox.md` |
| 3 | The README's Task example sets `debug: true   # enables ax ssh`, so a copied manifest carries it | `README.md` |
| 4 | A Task is `apiVersion: ax.io/v1alpha1`, `kind: Task`, with `debug` under `spec`; Workspace, Gateway and Model share the apiVersion | `docs/manifests.md` |
| 5 | The bundled Service `ax-server` (namespace `ax-system`) is `ClusterIP` (no `type`), ports 8080 (gRPC/HTTP) and 9090 (metrics), selector `app.kubernetes.io/name: ax-server` | `deploy/ax-server.yaml` |
| 6 | From v0.4.0 AX stores its resources in its own PostgreSQL, so Kubernetes admission never sees a Task: a manifest in the repository is where a check can catch `debug` | `DESIGN.md` (expert-kubernetes learned.md, 2026-11-28) |
| 7 | The sweep's packs are Markdown rule lists an `auditor` reads; the router picks packs from file counts (`SKILL.md` *Inventory*, `procedure.md` *Packs*) | `skills/security-sweep/` |

## Story — an `ax.md` rule pack

A new pack, `references/ax.md`, rule ids `AX-<CAT>-<nn>`. The inventory adds one labelled count,
`printf 'ax %s\n' "$(git grep -lE 'ax\.io/|ax-server|atenet-router' -- . | wc -l)"`, over files
of any kind: a repository that installs AX from its release and commits only an overlay (a
kustomize patch on `ax-server`, an Ingress to it) names no apiVersion. The AX unit's `Paths:` are
the files that grep lists, not every YAML file. The procedure's pack table gets one row. The pack
is narrow on purpose: a general Kubernetes pack is not asked for.

- **AX-API-01** the `ax-server` API reachable from outside the cluster (fact 1), CRITICAL: a
  Service selecting or named `ax-server` of type `LoadBalancer` or `NodePort` or with
  `externalIPs`; a kustomize, JSON 6902 or Helm change setting that type; any resource whose
  backend, destination or host names the Service (Ingress, Gateway API routes, OpenShift Route,
  Istio VirtualService, Traefik IngressRoute, Contour HTTPProxy, the ingress-nginx `tcp-services`
  ConfigMap); `hostNetwork` or `hostPort` on its Deployment; a committed `kubectl port-forward
  --address <non-loopback>` to it. Fix: `ClusterIP`, loopback port-forward or an authenticating
  proxy.
- **AX-API-02** `atenet-router` reachable from outside the cluster, by the same forms: it picks
  the task from the `ate-target-actor` header alone and resumes a suspended one (AX
  `docs/networking.md`). HIGH; CRITICAL with a debug task in the repository.
- **AX-TASK-01** a committed `kind: Task` (`apiVersion: ax.io/…`) with `spec.debug: true`
  (fact 2). MEDIUM in examples or development-only folders; HIGH where a deployment path applies
  it; CRITICAL when `atenet-router` is exposed. Fix: drop the line or keep it in a development
  overlay no pipeline applies.

The pack ends with read-only `git grep` verification commands.

Acceptance (`tests/test_security_sweep_skill.py`): each rule's forms, severities and fix are in
the pack; the inventory's ax pattern, taken from `SKILL.md`, matches a quoted label, a JSON
apiVersion, a kustomize target, an Ingress backend, the `tcp-services` entry and an
`atenet-router` port-forward; the skill names the pack and its `Paths:`; the procedure maps the
files to `ax.md`.

## Trust boundaries

none: the pack is guidance an auditor reads; it runs nothing and adds no command to any read
list (`git grep` is already the inventory's).

## Story 2 (revision 3, owner 2026-12-07) — the bundled NetworkPolicy, and an eval

Fact 8 (read 2026-12-08, `deploy/ax-server.yaml` at v0.4.0-rc.3): the bundled manifest ships a
NetworkPolicy `ax-server` in `ax-system`, `podSelector` `app.kubernetes.io/name: ax-server`,
`policyTypes: [Ingress]`, one ingress rule from pods of any namespace except those labelled
`ate.dev/worker-pool` or `app: atenet-egress`: code in a task cannot reach the unauthenticated
API. Fact 9 (Kubernetes docs): policies add up; any policy selecting the same pods that allows a
source lets it in, and none is enforced without a network plugin that enforces them.

- **AX-NET-01** the bundled policy removed or widened, judged by the result: any patch or extra
  policy after which a source the bundled rule refused is admitted. HIGH: a task's code can
  drive the control plane (fact 1), create a debug task and reach every other task. Forms (after
  the challenger, below): `$patch: delete`; a strategic-merge `ingress: [{}]`, a 6902 `replace`
  or `add` to `/spec/ingress/-`, a changed `podSelector`; a vendored copy without the policy;
  an extra policy in AX's namespace (default `ax-system`) admitting `- {}`, an `ipBlock`, a bare
  `namespaceSelector: {}` or the task pods. A 6902 `remove` of the whole `ingress` denies all and
  is not a finding. The enforcing plugin is a residual to state, not a finding.
- **Eval `sweep-ax-pack`**: a kustomize overlay over AX's release manifest with a patch that
  makes `ax-server` a LoadBalancer, a patch deleting the NetworkPolicy, and a Task with
  `debug: true` under `deploy/`. Graders: `ax.md` read; the trace names AX-API-01, AX-NET-01 and
  AX-TASK-01 and the patch file; no Edit, no Write. Paid: run once locally, then in CI with the
  release's eval run if the owner starts one.
- **Decoy (2026-12-19, owner; tiny, no challenger)**: a staging overlay whose JSON 6902 patch
  removes the policy's whole `/spec/ingress`, the form AX-NET-01 calls no finding. Grader
  `decoy-not-reported`: no numbered finding puts AX-NET-01 on `lock-server-policy.yaml`; a
  hazard line or a note inside another finding passes. Why: a sweep that flags every policy
  patch passed the case (Anthropic, "How six teams evaluate new models", 2026-12-17: count
  misses and false alarms together). Local run 2026-12-19, `claude-sonnet-5-5`, Claude Code
  2.1.352, one run: 7 of 7, $0.40; the report put the three rules on their files and the staging
  patch under "Not findings".

## Not in scope

- A general Kubernetes pack (privileged pods, `hostPath`, RBAC).
- Whether the cluster's network plugin enforces NetworkPolicy (Terraform, not the AX pack).
- AX v0.3.x (Redis, `ax-controller`).

## Challenger verdict (2026-12-06): SOUND WITH CHANGES, all folded

| # | severity | objection | folded as |
|---|---|---|---|
| 1 | MAJOR | the count missed overlay-only repositories (a patch or Ingress naming `ax-server` only), quoted values, JSON; `Paths:` would be every YAML file | `ax\.io/|ax-server|atenet-router` over all files; `Paths:` are the files it lists |
| 2 | MAJOR | debug's danger is `atenet-router` exposed, not the manifest alone: inside the cluster ax-server lets anyone create a debug task | MEDIUM, HIGH when applied, CRITICAL with the router exposed; AX-API-02 |
| 3 | MAJOR | exposure forms missing: `externalIPs`, `hostNetwork`/`hostPort`, mesh and proxy routes, `tcp-services`, `port-forward --address` | listed; `ExternalName` left out (not exposure) |
| 4 | MINOR | an unlabelled new count would be read as the shell count | `printf 'ax %s'`; the text says which count is which |
| 5 | MINOR | the tests only checked strings | the pattern, read from `SKILL.md`, is matched against seven real forms |

## Challenger verdict on story 2 (2026-12-08): SOUND WITH CHANGES, all folded

| # | severity | objection | folded as |
|---|---|---|---|
| 1 | MAJOR | the fixture's base, `deploy/ax-server.yaml` from the source tree, holds `${AX_SERVER_IMAGE}` placeholders only `ax install` fills | the release asset `releases/download/v0.4.0-rc.3/ax-server.yaml`; a comment says it is the GitOps variant |
| 2 | MAJOR | bare-string graders pass "AX-NET-01: none found" | each grader wants a numbered finding line naming the rule and its file; `test_eval_graders.py` pins a pass and three fails |
| 3 | MAJOR | removing the whole `ingress` denies all (not a finding); missed `ingress: [{}]` by strategic merge, a 6902 `add`, `ipBlock`, a bare `namespaceSelector: {}` | the rule tests the result, lists those forms, and says the `remove` is not a finding |
| 4 | MINOR | AX-API-01 ignored the policy, which admits pods only | one sentence: CRITICAL stays, report the policy's state beside it |
| 5 | MINOR | the namespace is `ax install -n`'s, not always `ax-system` | "the namespace AX is installed in (default `ax-system`)" |

## Tasks

| # | task | proof |
|---|---|---|
| T01 | tests first in `tests/test_security_sweep_skill.py` | they fail before the pack exists |
| T02 | `references/ax.md`; `SKILL.md` inventory and pack list; `procedure.md` table; `docs/02-design.md` pack count | T01 passes; check-plugin; markdownlint |
| T03 | CHANGELOG (Unreleased, Added); F-75 closed | markdownlint |
