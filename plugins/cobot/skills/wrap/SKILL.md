---
name: wrap
description: Close a working session. Converge against the spec (what is missing), run the full verified command set with output tails, fan out the reviews (/code-review, /security-review, domain consultants) in parallel, fold or journal every finding, triage FINDINGS.md rows, refresh CONTEXT.md if commands changed, write the journal entry with the verified stamp (commit, commands). Use once at the end of a session, before any commit, push or pull request is proposed.
argument-hint: [spec slug]
---

# /cobot:wrap — converge, prove, review, remember

1. **Converge.** If a spec is given: for every story, state whether its acceptance command passed
   today; list what is missing under *Converge* in the spec. No story is "done" without its proof.
2. **Full run.** Run the complete verified command set from CONTEXT.md (tests with coverage, lint,
   format check, type check, security scan, plugin or schema validation, whatever the table lists).
   Keep the output tails; do not condense failures (`rtk proxy` if needed).
   Then the **pre-PR currency check** (decision 21): `cobot-deps check --fresh` runs the
   ecosystems' own outdated and advisory tools (cargo, go, npm or pnpm, uv or poetry, the
   Terraform registry) and names the tools that are missing. Report the gap in the journal;
   upgrade nothing unasked. A `knowledge_delta` in any review or consult report goes through
   `cobot-memory learn --dry-run`, then `learn`; general entries wait for `learn --promote`.
3. **Review fan-out**, in one message: `/code-review` at the size's level, `/security-review` when
   the diff touches inputs, auth, secrets, shell or infra, and one `cobot:consultant` per relevant
   domain (`run_in_background: false` where the host offers it; wait for every hand-back; under
   Antigravity invoke `challenger`, `auditor`, and unprefixed `consultant` on `git diff` via
   `invoke_subagent`) with the prompt of `/cobot:consult` step 2 (workflows changed → `gha`; a Dockerfile or
   compose file → `containers`; a `google` provider or `cloudbuild.yaml` → `gcp`; manifests,
   kustomizations or charts → `kubernetes`; Istio or mesh policies → `service-mesh`). A reviewer
   that did not run is `not run` in the journal, never clean. Picking `gcp` while CONTEXT.md has
   no valid `gcp-mcp:` line asks expert-gcp's opt-in first, before the fan-out.
   Propose `/cobot:security-sweep` (the owner types it), the whole-tree pass, before a release or handover, not at
   every wrap; a finding the owner accepts becomes a row in `.agent/accepted-risks.md`
   (`why · by · expires`, at most 90 days). On a bug or security fix, flag any new regression test
   that lacks bi-directional proof (a recorded failing run without the fix) as a vacuous-pass risk.
   Fold what is cheap and safe; everything else is journaled
   under `Open` with the finding text, or becomes a findings row.
4. **Findings triage.** First the parked notices: `cobot-memory noticed list` shows the
   builders' `Noticed:` items the report hook kept. Each becomes `cobot-memory findings add`, or
   is dropped with its reason in the journal's `Open:`; then `cobot-memory noticed clear`. Then
   `cobot-memory findings list --open`: each row becomes a spec task, an issue the owner may open
   (propose the `gh issue create` command, do not run it), or
   `cobot-memory findings close F-nn "<reason>"`.
5. **Memory.** If a verified command changed or a new one was proven, update CONTEXT.md's table
   with today's date. Keep CONTEXT.md under 120 lines.
6. **Journal and commit**, one commit for the code and its entry (decision 31):
   1. Stage the code the full run tested (`git add`).
   2. Run `cobot-memory stamp --tree`. It prints `tree <key>`, or exits 1 with
      `stamp: not ready — <reason>` when code is unstaged or untracked: stage it, or say why not.
   3. Write one entry through `cobot-memory journal add`: `## YYYY-MM-DD — <title>`, then
      `Changed:` `Why:` `Proof:` (commands, exit codes, tails) `Open:` `Next:`, and the stamp
      `verified: tree <key> · <commands run>`. An invalid entry exits 1, so a chained commit
      stops; `journal add --check` validates first.
   4. Run `git add .agent/JOURNAL.md` (skip it in foreign mode, where the journal lives outside
      the tree), then one `git commit`.

   Never write `+working-tree`. The older form, `verified: <commit sha>` in an entry committed
   after the code, is still read. `cobot-memory stamp` is what `contribute`, `ship` and the gate's
   `git push` reason read: `ok` while HEAD's tree matches the key outside the doc entries.
7. **Hand over.** The spec's branch becomes **one PR** (decision 20): check the commit log for an
   attribution footer or an AI named as author (decision 18) before proposing it, then list what
   the owner may now do (push, `gh pr create` with the body you drafted), each as a command the
   owner runs or approves. Nothing outward happens here.
