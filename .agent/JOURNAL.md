# Journal

Append-only, newest at the bottom. One entry per working session or task group.

## 2026-11-30 — compacted 2026-11-28 → 2026-11-30 (10 entries)
Grants: spec session-grants, ADR-0008, decision 34: gate allows only a granted command, main thread, Claude
  Code. Residuals: gate timeout after pending write; Read tool ungated.
Debug: spec debug-path, decision 35: /cobot:debug lead, read-only investigator, probe report check, secret-
  shaped records refused. Open: unprompted routing to /cobot:debug not graded.
Experts: expert-homeassistant (F-39, decision 36; F-50, F-51 open; paid evals unrun). gcp-mcp-opt-in
  (decision 37): header asked once; second-identity roles and readonly scopes unverified.
Gate F-52..F-54 closed; F-55 closed (variable holes, start files protected), F-59 accepted residual.
Gate F-56, F-60, F-61, F-62 closed (spec gate-f56-f60): where copies, downloads, extractions land; lock
  verbs ask. Accepted: false denies on ||, if, functions, quoted ~.
Gate F-57 (spec gate-f57): interpreter option tables, outside scripts ask, awk/sed, inline writes refused.
  Accepted: planted-module env class, scripts copied in within the same command.
Gate F-58 (spec gate-f58): cobot plugin disable/remove refused, nested claude options, CLAUDE_CODE_* vars
  ask, API base URLs ask (F-66, F-69). F-67, F-68 accepted.
Gate F-63..F-65, F-70, F-73 (spec gate-f63-f65): editors ask, loader vars, git -c, dotglob; size cap and
  deadline deny. Open: F-71 agy terminal, F-72 git verb options and rsync -e, F-74 mcp serve words.
Reverse: spec cobot-reverse, decision 38: /cobot:reverse lead, expert-reverse, inspect and device rows,
  bypass fixes A-H. Open: podman --internal egress, binwalk 3 flags, paid evals.
Evals: leads may skip a probe on one line; CI evals refuse feature branches. Learn: AX, Agent Substrate;
  F-75 open.
Releases: 0.4.0 cut 2026-11-28; tag v0.4.0 only on owner's yes after merge. CI installs Claude Code 2.1.331.
  Currency gaps reported, not fixed: Claude Code 2.1.332, markdownlint-cli2-action v25.1.0, zizmor-action
  v0.9.2.
Antigravity: feat/agy-agnostic rebased on v0.4.0 then PRs #92-#97; ADR-0009, decision 39; 11th agent
  investigator. Subagent crash fixed by decoupling CLAUDE_TO_AGY aliases from the gate's tool sets. Live
  1.5.20: force_ask beats auto_approve and settings allow, also in subagents; PreToolUse {} denies. Pro tier
  opt-in: 8 heavy agents inherit (Vertex eu 404 on pro); consultant, investigator, builder stay flash.
  Always Allow prefix match is inherited by subagents: git commit, npx/uvx/bunx, dlx, package adds, docker
  run are force_ask; only git rebase/init and make/just/task stay session-cacheable.
Challenger: Advisor gate Antigravity-only (PR #100, option b); challenger.md gains a short Advisor mode.
Process: session brief at its 6000 budget.
Open at 2026-11-30: --mode auto unavailable on the account; docker run -v rule-reason discrepancy
  reported. Done since (2026-12-02): smoke-agy.sh and a4 on agy 1.5.22; the agy branches merged.
Archive: raw entries in JOURNAL-archive.md and in git history before 2026-11-30.

## 2026-12-02 — close the gate gaps on plain commands and hold agent-scoped asks
Changed: plugins/cobot/bin/cobot-rules (lifts(): an agent-scoped ask is lifted only by an agent-scoped allow, with the hint "an owner allow matches but lacks @<scope>"; uv run with a package option adds its prefix as an opaque segment while the inner command keeps its rows; mount_hit() judges each docker/podman run -v/--mount host side with the protected-path check; git --attr-source/--config-env read as value options; OFFERED_ROWS keeps git commit only); plugins/cobot/bin/_cobot_reverse.py (mount_sources, host_path, a folder above home and ${HOME} are wide mounts, DEVICE_NOTE reworded); plugins/cobot/policy/default.rules (uv pip install, go install <module>@<version>, git revert/cherry-pick/am ask; git rebase --exec/-x prompt only); new tests/test_gate_gaps.py and rows in test_cobot_rules, test_gate_agy, test_ops_corpus; CHANGELOG.md, docs/01-decisions.md (decision 44, decision 31 amended), docs/02-design.md, docs/configuration.md, docs/development.md, skills rules and onboard.
Why: measured gaps on plain forms (ADR-0010): an unscoped owner allow opened any command to the read-only agents; uv run --with fetched packages silently where uvx asks; commits made by revert/cherry-pick/am were silent for builders; an owner allow on docker run silenced -v ~/.claude; git rebase --exec ran under the offered allow line.
Proof: challenger pass on the design before code, security-reviewer pass on the diff (ten findings, eight fixed, two recorded in decision 44); XDG_CONFIG_HOME=$HOME/.config uv run pytest --cov=plugins/cobot/bin --cov-fail-under=85 exit 0, 0 failed, coverage 98.32%; ruff 0.17.6 check and format clean; shellcheck clean; markdownlint-cli2 0.24.2 0 issues; check-plugin.py ok; sync-agents.py --check in sync; claude plugin validate --strict (plugin and marketplace) ok; zizmor medium clean.
Open: not run live under agy (tests only); docker compose run -v <protected> <command> is not read; go install with an @ inside -ldflags asks; the repository's own test command asks until the owner adds the allow line from docs/development.md; .agent/JOURNAL.md is over 400 lines (cobot-memory compact).
Next: ESPHome expert, then release 0.5.0.
verified: tree 76a7c8e439bde56cee9c73fb6295286410d8d1df · pytest full suite with coverage (98.32%), ruff 0.17.6, shellcheck, markdownlint 0.24.2, check-plugin, sync-agents, claude plugin validate --strict, zizmor

## 2026-12-02 — fable as a Claude Code agent model, a warning for two owner folders, an agy version note
Changed: plugins/cobot/bin/_cobot_common.py (CLAUDE_MODELS in one place with fable; ignored_owner_path() names ~/.config/cobot or the flat ~/.config/cobot.rules when a cobot file under ~/.claude wins, compared by resolved path); plugins/cobot/bin/cobot-session (owner_folder_line() in the brief of both hosts; an invalid Claude Code override says an Agent call takes an alias, never a full model id); scripts/package-plugin.py (the shared model list); install.sh (AGY_MINIMUM 1.5.11, older_version(), agy_version_note() on --agy and --check, a warning only); tests/test_model_overrides.py, tests/test_install.py; README.md, docs/configuration.md, CHANGELOG.md.
Why: three items carried from earlier reviews: challenger=fable was refused by the model list; with ~/.claude/cobot.rules present a models.json written at ~/.config/cobot, where the README says, was ignored without a word; install.sh never looked at the agy version the README requires.
Proof: Claude Code sub-agents docs read 2026-12-02 (agent files take sonnet, opus, haiku, fable, a full id or inherit; an Agent call takes an alias only); pytest test_model_overrides, test_install, test_cobot_session, test_package_plugin, test_owner_config_seal, test_check_plugin 152 passed; shellcheck clean; markdownlint 0 issues; code-reviewer pass on the diff (the symlink, flat-rules-file and missing-sed cases it found are fixed and tested). The full suite ran on the tree of the next commit.
Open: a full model id is still refused for Claude Code (an agent file would take one; cobot applies overrides per call); install.sh warns and does not refuse below agy 1.5.11.
Next: the ESPHome expert.
verified: tree 6745c216a093c1f3d9900c52568dd2815d7de67d · pytest (6 focused files), shellcheck, markdownlint 0.24.2

## 2026-12-02 — expert-esphome, and every esphome form that reaches a device asks
Changed: new plugins/cobot/skills/expert-esphome/ (SKILL.md with a closed list, a symptom table, a cause-to-fix sequence, Under the gate and Do not; references config.md, cli.md, recovery.md, homeassistant.md, 172 dated lines read at esphome.io, the esphome/esphome source at 2026.11.1 and Home Assistant core 2026.11.3); plugins/cobot/bin/_cobot_reverse.py (esphome rename, update-all, clean-mqtt and discover and the tool aioesphomeapi-logs join the device layer; runs_another_module(): under python3 -m <module> a folder named like a device tool is not the tool, read only up to the tool word); plugins/cobot/policy/default.rules (--show-secrets asks on any esphome spelling, python -m and -mesphome too); one row in skills/debug/references/routing.md; expert-iot-protocols, expert-homeassistant and expert-reverse point at it; tests/test_esphome_gate.py, tests/test_esphome_skill.py; spec .agent/specs/expert-esphome.md revision 2; decision 45, architecture, design, configuration, README, CHANGELOG; finding F-76.
Why: the owner builds and debugs home automation devices, and decision 42 left ESPHome without an expert. Reading the source for the skill showed five documented forms that flash a device or write to its broker and were silent while esphome upload asked (ADR-0010).
Proof: research pass at primary sources (81 fetches) with the command list spot-checked against esphome/__main__.py by the lead; challenger verdict SOUND WITH CHANGES, nine points, eight folded and one not taken with its reason (spec table); code-reviewer pass on the diff, two HIGH (the tool's own -m read as Python's; the owner-folder cases) and three MEDIUM fixed and tested, the log alias checked in the source and left out (the dispatcher answers Unknown command); XDG_CONFIG_HOME=$HOME/.config uv run pytest --cov=plugins/cobot/bin --cov-fail-under=85 exit 0, 0 failed, coverage 98.33%; ruff 0.17.6 check and format clean; shellcheck clean; markdownlint-cli2 0.24.2 0 issues; check-plugin.py ok (36 skills, 12587 listed chars); sync-agents.py --check in sync; claude plugin validate --strict ok (plugin, marketplace, packaged claude bundle); agy 1.5.9 plugin validate --strict ok on the packaged agy bundle (36 skills, 11 agents, 0 rules, 1 hook).
Open: ESPHome itself was not run (the session's permission classifier refused a fetched package): esphome -q config and the log alias are proven by source reading only; F-76: .esphome/ holds a device's secrets and is a free read for every agent; not run live under agy; python3 tools/x.py esphome rename still asks.
Next: release 0.5.0 (versions and changelog cut; the owner pushes the tag).
verified: tree f1fb40a2ed02c506e8e84831a3b3a848e3aacc5e · pytest full suite with coverage (98.33%), ruff 0.17.6, shellcheck, markdownlint 0.24.2, check-plugin, sync-agents, claude plugin validate --strict, agy 1.5.9 plugin validate --strict

## 2026-12-02 — release 0.5.0 prepared: versions and changelog
Changed: version 0.5.0 in plugins/cobot/.claude-plugin/plugin.json, plugins/cobot/.antigravity-plugin/plugin.json and .claude-plugin/marketplace.json; CHANGELOG.md Unreleased cut to [0.5.0] - 2026-12-02 with its summary paragraph; README.md clones at v0.5.0.
Why: the owner asked for one release carrying the Antigravity work, the gate fixes and the ESPHome expert (Actions minutes are limited).
Proof: the four greps of release.yml's "Versions agree" step pass for 0.5.0; its awk extracts 176 lines of notes; scripts/package-plugin.py built both bundles into a scratch folder (cobot-agy.zip, cobot-claude.zip); claude plugin validate --strict ok on the plugin, the marketplace and the packaged claude bundle; agy 1.5.9 plugin validate --strict ok on the packaged agy bundle (36 skills); check-plugin.py ok; pytest test_package_plugin, test_check_plugin, test_install 105 passed; markdownlint 0 issues. The full suite ran on the previous commit; only manifests and Markdown changed since.
Open: release.yml itself has never run; the tag v0.5.0 is the owner's to push after the merge, and README's clone line points at it before it exists.
Next: the owner opens the pull request from fix/gate-gaps, merges, and pushes the tag.
verified: tree d9ff896dd94871bf4992efa35f83d79d83882216 · release.yml version greps, package-plugin (both hosts), claude plugin validate --strict, agy 1.5.9 plugin validate --strict, check-plugin, pytest (3 focused files), markdownlint 0.24.2

## 2026-12-02 — read-only agents are refused ESPHome's build folder and dashboard key (F-76)
Changed: plugins/cobot/bin/_cobot_secrets.py (the path pairs .esphome/build and .esphome/esphome.json beside secrets.yaml and .storage: by name, a glob after a held folder included, by redirect, by tree walk with per-tool exclusion hints, by history; rg walks hidden folders only with --hidden, -., -uu or a RIPGREP_CONFIG_PATH; the value of grep's or rg's -e is a pattern, not a file; exclusion values are not read as files); tests/test_esphome_build_secrets.py (new), tests/test_secret_reads_gate.py (the rg case that asserted a false refusal now uses --hidden), tests/conftest.py (RIPGREP_CONFIG_PATH cleared), tests/test_esphome_skill.py; expert-esphome Under the gate; spec .agent/specs/esphome-build-secrets.md; decision 45 amended; configuration.md; CHANGELOG; F-76 closed.
Why: ESPHome writes every secret of a device into .esphome/build and the dashboard's cookie key into .esphome/esphome.json, and a consultant's cat, strings, grep -r or rg printed them while secrets.yaml was refused. The cloned external components in the same folder must stay readable.
Proof: challenger SOUND WITH CHANGES, seven points measured on GNU grep 3.11 and ripgrep 14.1.1, all folded; code-reviewer pass found five defects (jq and yq -e, grep -fe, the rg config file, --glob= values, a rooted .esphome glob) and one extra form (cat .esphome/*), all fixed with tests; XDG_CONFIG_HOME=$HOME/.config uv run pytest --cov=plugins/cobot/bin --cov-fail-under=85 exit 0, coverage 98.37% (_cobot_secrets 95%) on this code plus the next commit's text changes; ruff 0.17.6 check and format clean; markdownlint 0.24.2 0 issues.
Open: the lead's reads and the Read tool are not held, as for secrets.yaml; a build folder moved by ESPHOME_DATA_DIR, the add-on's /data or build_path is not recognised; past the walk limit a .esphome folder not yet reached is not counted.
Next: the one-prompt session grant.
verified: tree 8dcf5f123cfb90b761665c56ba3ecce764b0d9d2 · pytest full suite with coverage (98.37%), pytest (5 focused files on this tree), ruff 0.17.6, markdownlint 0.24.2

## 2026-12-02 — a session grant costs one prompt: the grant command's prompt is the owner's choice
Changed: plugins/cobot/protocol.md (Grants, Claude Code: one gcloud, kubectl or helm write runs at its own prompt; before several on one target the lead runs cobot-rules grant at once, whose prompt is the choice, then names the target flag on each; 3397 of 3400 characters); expert-gcp and expert-kubernetes session-grant paragraphs; docs/configuration.md; decision 34 amended; CHANGELOG; tests/test_grant_texts.py.
Why: the owner chose it on 2026-12-02 (the three-answer question then the gate's prompt cost two interactions for one decision), and a kubectl apply without --context was never covered: the lead now names the flag.
Proof: pytest test_grant_texts, test_check_plugin and the grant and expert tests on this tree pass; check-plugin.py ok (protocol 3397 chars); the full suite with coverage ran exit 0 (98.37%) on this text with the previous commit's code; markdownlint 0.24.2 0 issues. No gate code changed.
Open: a rejected grant prompt stops Claude Code's turn, so the owner then says how to go on; not run live in a lab session.
Next: the gate-size proposal for the owner.
verified: tree d72d52fbc164c088d14f99aef8506429215f1a0d · pytest full suite with coverage (98.37%), check-plugin, markdownlint 0.24.2

## 2026-12-02 — gate size measured; a reduction proposal for the owner
Changed: .agent/specs/gate-size.md (draft, awaiting the owner's choice); findings F-77 (three false asks on plain forms: exit ${PIPESTATUS[0]}, PATH=$HOME/...:$PATH, a glob after cd ~/x) and F-78 (the second lexer crashes on one real command).
Why: the owner asked to measure the gate's size and propose reductions before any code goes.
Proof: a local replay of 3,000 of 32,029 distinct real Bash commands (fixed seed; 7,286 for row reach) through judge_bash, with spot checks against cobot-rules check; per-function stubs replayed on the 919 commands they could change; the three F-77 asks reproduced by the lead with cobot-rules check. No command text is quoted in the spec.
Open: Edit, Write, MCP, grants and the agy adapter were not replayed; line savings for A2, A3 and B1 are estimates; the numbers are a snapshot to re-measure before building.
Next: the owner picks candidates (suggested A1, A4, B1 with F-77, B2); each becomes its own spec.
verified: tree d72d52fbc164c088d14f99aef8506429215f1a0d · cobot-rules check (F-77 forms); no code changed

## 2026-12-02 — one read scope for the read-only agents, three covered rows gone, loader variables not read
Changed: plugins/cobot/policy/default.rules (the 141 rows shared by @consultant and @learner written once under @reader; three covered rows dropped); plugins/cobot/bin/cobot-rules (agent_matches: @reader reaches what @consultant or @learner reaches, never an agent named reader; own_scope() keeps the unscoped-allow hint at @consultant or @learner; START_VARIABLES and START_PREFIXES lose the interpreter, loader and module-folder names; the SEARCH_PATHS reading removed; ASSIGNMENT_SETTERS kept for the editor variables); the consult-fan-out grader matches @(consultant|reader); skills/rules/SKILL.md; tests/test_gate_reductions.py (new) and nine test files whose pinned readings are rewritten as outside the model; spec .agent/specs/gate-reductions.md revision 2; decision 46; configuration.md, README.md, 02-design.md; CHANGELOG.
Why: the owner chose the measured reductions A1, A4, B1 and B2 on 2026-12-02 (spec gate-size); B2 reverses gate-f57 Q5 and gate-f63-f65 Q3 under ADR-0010 point 3. B1 follows in its own commit.
Proof: challenger SOUND WITH CHANGES, ten points, all folded (two blockers in B1's wording; A4 shrank from eight rows to three because sync's del:* needs the long glab rows on the host); rows reached per agent identical before and after for ten agent names (scope_snapshot); sync --runtime claude and agy keep every host line; 24 focused test files pass (every file naming the read scopes, the dropped variables or sync, plus test_check_plugin); ruff 0.17.6 clean; markdownlint 0.24.2 0 issues; check-plugin ok; sync-agents in sync.
Open: the full suite runs after B1 is merged; a library loaded by LD_PRELOAD or a module on PYTHONPATH now runs unread, as ./x does.
Next: merge B1 (literal words in the protected-file check, F-77).
verified: tree ee3d0a708cedfc66773e3e963f1493b46f3f1cec · pytest (24 focused files), ruff 0.17.6, markdownlint 0.24.2, check-plugin, sync-agents

## 2026-12-02 — the protected-file check reads literal words only (B1, F-77)
Changed: plugins/cobot/bin/cobot-rules (no reading of a whole variable or substitution in a word, an assignment value holding one, a glob whose literal part names no protected folder, dotglob, globs on the ask file rows, or a name after a cd the walk lost; the walk follows cd ~, cd $HOME/x and a bare cd; home_cd_reaches gives redirections every ~ folder a cd reached; literal_cd_reach walks the literal cd operands' text, CDPATH roots included, wherever the walk is lost, in both passes; prefix_meets narrows a glob's prefix test to its first hole segment); tests/test_gate_literal_words.py (new, 127 tests) and seven gate test files rewritten as outside the model with their 80e9313 answer; decision 46, configuration.md, CHANGELOG, F-77 closed, specs gate-reductions (Built, Code review) and gate-size (Built).
Why: the owner chose B1 on 2026-12-02; F-77's three false asks were about 3% of real commands; ADR-0010 points 4 and 6.
Proof: built test-first by a builder in its own worktree, cherry-picked with one test conflict resolved; code-reviewer pass comparing the 80e9313 gate and this one in a scratch HOME found two HIGH regressions (literal cds lost after a whole-text trigger word or into a folder made earlier) and one MEDIUM (literal CDPATH), fixed with 14 tests, plus two LOW fixed; XDG_CONFIG_HOME=$HOME/.config uv run pytest --cov=plugins/cobot/bin --cov-fail-under=85: coverage 98.37%, two failures, both the literal-CDPATH tests the review fix reverses, rewritten to ask; then tests/test_cobot_rules.py, test_gate_literal_words, test_gate_cd_gaps, test_gate_differential, test_owner_config_seal pass on this tree; ruff 0.17.6 clean. cobot-rules: 9,009 lines on 80e9313, 8,739 now.
Open: the unscoped-allow hint names @consultant or @learner for both agents; cp /tmp/r ~/.cl*/settings.json still asks (lexical glob match kept); a quoted ~ is read as HOME (outside the model); F-78 and A2, A3, B3 to B6 not taken.
Next: the owner decides on pushing fix/gate-gaps and the pull request.
verified: tree e27ffa3809afb4a6d659e0bb3ae9aefc0c591497 · pytest full suite with coverage (98.37%, 2 failures fixed after), pytest (5 gate files on this tree), ruff 0.17.6

## 2026-12-02 — live run on agy 1.5.22: the gate holds, onboard meets a false ask (F-79)
Changed: docs/harnesses.md (a 1.5.22 row and the run line by line); docs/reference/antigravity-mechanics.md (PostToolUse carries 13 keys on 1.5.22; none for a call the owner rejected); scripts/spikes/probe-agy-grants.sh (the by-hand step a4 asks for an empty commit and matches the logs from the start of the command); finding F-79.
Why: the owner asked for the live checks after the gate reductions; agy had moved from 1.5.20 to 1.5.22.
Proof: agy updated itself from 1.5.9 to 1.5.22; ./install.sh --agy validated and installed cobot 0.5.0 from this branch (36 skills, 11 agents, 0 rules, 1 hook; one new notice, no logo); smoke-agy.sh and probe-agy-grants.sh run signed in with the real HOME, g1, g2 and o1 run twice; the scratch remote never moved; a4 run by the owner in a terminal (prompt rejected, PreToolUse 1, PostToolUse 0, no commit); shellcheck clean, tests/test_probe_report.py passes, markdownlint 0.24.2 0 issues.
Open: F-79 (a shell read of cobot's installed folder asks under agy, so o1 fails and g2 stays unclear in print mode); w1 not run and m1 not reached, as before; auto mode unavailable on the account; cobot is left enabled in the owner's agy.
Next: a spec for F-79; the owner merges the pull request and tags v0.5.0.
verified: tree 6898b0877c922ba03415d76e1f67261fd71eede4 · smoke-agy.sh and probe-agy-grants.sh on agy 1.5.22 (live), shellcheck, pytest (tests/test_probe_report.py), markdownlint 0.24.2

## 2026-12-02 — a plain read may list cobot's installed folder and the owner's skills (F-79); F-78; a disabled plugin is named
Changed: plugins/cobot/bin/cobot-rules (spare_installed_reads, readable_roots, plain_read, inside_installed: in judge_bash's main pass, an operand inside the installed folder or ~/.agents/skills is left out of the protected-file check when the whole command can only read; classify_literally reads a loop variable as unknown when its list cannot be split, F-78); install.sh (--agy and --check say when cobot is disabled in agy); smoke-agy.sh and probe-agy-grants.sh (refuse to run with cobot disabled; the forced-push prompt says "without checking it first"); tests/test_agy_installed_folder_reads.py (new), tests for F-78 and the install warning; spec agy-installed-folder-reads (revision 2, challenger and review tables, live run); decision 47; configuration.md, README, CHANGELOG (Unreleased), harnesses.md, antigravity-mechanics.md; findings F-78 and F-79 closed, F-71 probed; the auto-mode spec brought in from its design branch (7f7ae54); JOURNAL.md compacted (405 to 118 lines, ten entries folded, raw text in the archive).
Why: live on agy 1.5.22 a shell read of cobot's own folder asked and print mode ended /onboard (ADR-0010 point 6); the owner asked to fix it and the open items after 0.5.0.
Proof: challenger SOUND WITH CHANGES, eight points folded (two MAJOR: a substitution into a redirection target; agy's Cwd, checked and left out of scope); code-reviewer REQUEST CHANGES over about 550 before-and-after commands, five points folded (HIGH: find <plugin> -delet? beside a file named -delete; MEDIUM: nothing spared where no row protects the folder); tests written first and seen failing; full suite exit 0, coverage 98.37%; ruff 0.17.6, markdownlint 0.24.2, shellcheck, check-plugin, sync-agents clean; live on agy 1.5.22 after ./install.sh --agy from this tree: smoke o1 ok, g2 and h2 ok, and /onboard twice reaching cobot-memory check with no ask on a read.
Open: F-71 (agy gives commands a terminal; the pager half is the owner's choice under ADR-0010); residual false asks (a wrapper before the reader, a pipe into sed or awk, a variable in the command, a glob through a link); g1 and h3 unclear in one smoke run each (the model declined before the hook); F-50, F-51, F-72, F-74, F-75 untouched; agy validate notes cobot has no logo.
Next: the owner decides on the push and the pull request.
verified: tree ce11f7d173713f26c679d0602d63c32b2fc8a8e4 · pytest full suite with coverage (98.37%), ruff 0.17.6, markdownlint 0.24.2, shellcheck, check-plugin, sync-agents, smoke-agy.sh and /onboard on agy 1.5.22 (live)

## 2026-12-04 — a Home Assistant token set through an option is refused (F-51); F-50 narrowed
Changed: plugins/cobot/bin/cobot-rules (option_assigned, called by sets_variable: --env=, --build-arg=, --from-literal=, --setenv= with a non-empty NAME=value, and -e, -e= or a cluster ending in e for docker, podman and nerdctl, are settings); tests/test_hass_cli_gate.py (refused, still-ask and silent forms); spec hass-token-forms (revision 2); CHANGELOG (Unreleased); F-51 closed, F-50 narrowed, F-80 added.
Why: the owner asked to work on an open finding after pushing fix/agy-installed-folder-reads; docker run --env=HASS_TOKEN=x img only asked while -e HASS_TOKEN=x was refused (ADR-0010 point 4).
Proof: challenger SOUND WITH CHANGES, three points folded (MAJOR: revision 1 refused searches such as git log --grep=HASS_TOKEN=, now silent by test); hass-cli 1.0.0 read through gh api: no __main__ and no main guard in cli.py, so revision 1's python -m homeassistant_cli story was withdrawn; tests written first and seen failing; full suite exit 0, coverage 98.37%; ruff 0.17.6, markdownlint 0.24.2, check-plugin, sync-agents clean.
Open: F-50 (pipx run and uvx --from hass-cli --token ask as opaque where the never row would refuse; the owner decides); F-80 (grep HASS_TOKEN= .env is refused, a pre-existing false refusal); F-71, F-72, F-74, F-75 as before.
Next: the owner decides on the push.
verified: tree 1ec9e6c438eb91a2f8e0cdf4a864eae078b42130 · pytest full suite with coverage (98.37%), ruff 0.17.6, markdownlint 0.24.2, check-plugin, sync-agents

## 2026-12-05 — a search for a Home Assistant token's name is not a setting (F-80)
Changed: plugins/cobot/bin/cobot-rules (assigns and setting_words, called by sets_variable: a search program's operands — grep family, ugrep, rg, ag, ack, git grep, log, diff, rev-list — are not settings unless -O, --open-files-in-pager or --pager runs a command line; NAME= with an empty value sets nothing); tests/test_hass_cli_gate.py (silent searches, still-refused settings); spec hass-token-searches (revision 2); CHANGELOG (Unreleased); F-80 closed.
Why: the owner asked to work on F-80 after pushing c6b85a6; grep HASS_TOKEN= .env was refused as a setting (ADR-0010 point 6).
Proof: challenger SOUND WITH CHANGES, three MINOR points folded (pager options run a command line; more search programs; the words before the program from strip_wrappers' suffix); tests written first and seen failing; full suite exit 0, coverage 98.37%; ruff 0.17.6, markdownlint 0.24.2 clean.
Open: find -exec grep and xargs grep with a token name stay refused (out of scope); ag --pager='NAME=v cmd' silent before and after (outside the model); F-50, F-71, F-72, F-74, F-75 as before.
Next: the owner decides on the push.
verified: tree efd5a550c1d554963c548b61a1fb3ebcd1688b65 · pytest full suite with coverage (98.37%), ruff 0.17.6, markdownlint 0.24.2

## 2026-12-06 — the command uvx and pipx run start is judged too (F-50)
Changed: plugins/cobot/bin/cobot-rules (fetched_argv, operands_after, expand_fetched: uvx, uv tool run and pipx run, with options in UVX_VALUE_OPTIONS, UVX_FLAGS, PIPX_RUN_VALUE_OPTIONS and PIPX_RUN_FLAGS, expand to the command they start, its name cut from a PEP 508 requirement; expand_plain keeps the whole segment beside it so its ask and any owner allow on it hold; argv_runner covers them); tests/test_fetched_tool_commands.py (new); spec fetched-tool-commands (revision 2); CHANGELOG (Unreleased); F-50 closed.
Why: the owner asked to work on F-50 after pushing 33f9ec8; uvx --from homeassistant-cli hass-cli --token x only asked, and with allow Bash(uvx*) was silent, where hass-cli --token x is refused (ADR-0010 point 4).
Proof: uv 0.12.23 uvx --help and pipx 1.19.2 src/pipx/main.py read for the option tables; challenger SOUND WITH CHANGES, four MINOR points folded (PEP 508 names, flags, globs, the owner-allow change stated); tests written first and seen failing; before-and-after answers compared on 21 uvx and pipx commands: one change, uvx bash -c 'rm -rf /' now refused; full suite exit 0, coverage 98.37%; ruff 0.17.6, markdownlint 0.24.2 clean.
Open: an owner allow on uvx* no longer silences the started command's asks (stated in the CHANGELOG); uv -q tool run stays one opaque ask; local uv is 0.12.23, upstream 0.13.13; F-71, F-72, F-74, F-75 as before.
Next: the owner decides on the push.
verified: tree 3a32bceace3e03230685c2cc3b6e194c91cb60b1 · pytest full suite with coverage (98.37%), ruff 0.17.6, markdownlint 0.24.2

## 2026-12-06 — git clone -c asks like git config (F-72); five owner findings closed
Changed: plugins/cobot/bin/cobot-rules (clone_config_reason in judge_bash's segment loop: git clone -c|--config, and after -- in gh repo clone, with a key git_exec_key flags, and --template, ask with git config's note; GIT_CLONE_VALUES for the walk); tests/test_git_clone_config.py (new); spec git-clone-config (revision 2); CHANGELOG (Unreleased); F-72 closed (git half fixed, the rest outside the model); F-59, F-67, F-68, F-71, F-74 closed as outside the model (ADR-0010).
Why: the owner accepted the proposal of 2026-12-06: close five findings with no code, fix F-72's git clone half (git -c core.sshCommand=x clone asked, git clone -c core.sshCommand=x was silent; ADR-0010 point 4(a)).
Proof: claude mcp serve --help (2.1.326) read for F-74; challenger SOUND WITH CHANGES, four points folded (MAJOR: no pager or editor exemption, since the clone writes the key for good as git config does); tests written first and seen failing; full suite exit 0, coverage 98.37%; ruff 0.17.6, markdownlint 0.24.2 clean.
Open: git clone -c credential.helper=store and url.*.insteadOf now ask, as git config does; F-75 is the only open finding (its own session card).
Next: the owner decides on the push and the pull request.
verified: tree 220b8679672cd047bf259d8b58b9856c17f2a1f7 · pytest full suite with coverage (98.37%), ruff 0.17.6, markdownlint 0.24.2

## 2026-12-06 — release 0.5.1
Changed: versions in the three manifests (0.5.1); CHANGELOG section [0.5.1] - 2026-12-06 cut from Unreleased with its summary; README's clone line (v0.5.1).
Why: the owner asked to prepare 0.5.1 after YpNo/cobot#103 merged (F-79, F-78, F-51, F-80, F-50, F-72 and the disabled-plugin warning).
Proof: markdownlint 0.24.2 on CHANGELOG and README, check-plugin, sync-agents clean; the manifests parse; pytest -k "version or manifest or changelog or release or plugin" passes; the code is that of main f82852e, whose full suite passed on the branch (98.38%).
Open: the tag v0.5.1 is pushed by the owner after the merge; release.yml then publishes the two host bundles; F-75 is the only open finding.
Next: the owner merges the release pull request and pushes the tag.
verified: tree 5562caad1169ce2b8098f08edf575c0bd6ffa734 · markdownlint 0.24.2, check-plugin, sync-agents, pytest (version and manifest tests)

## 2026-12-06 — security-sweep checks for Google AX deployments (F-75)
Changed: plugins/cobot/skills/security-sweep/references/ax.md (new pack: AX-API-01 ax-server reachable from outside the cluster, AX-API-02 atenet-router reachable from outside, AX-TASK-01 a committed Task with spec.debug: true, rated MEDIUM, HIGH or CRITICAL by how it is applied); SKILL.md (a labelled ax count over all files in the inventory, the pack in the list, the AX unit's Paths are the files that count lists); procedure.md (pack table row); tests/test_security_sweep_skill.py; spec sweep-ax-checks (revision 2); CHANGELOG (Unreleased, Added); F-75 closed, no finding open.
Why: the owner asked on 2026-11-28 for these two checks as their own spec and pull request, and on 2026-12-06 to work on F-75.
Proof: AX facts re-read on v0.4.0-rc.3 (latest, 2026-12-04) through gh api: SECURITY.md, docs/sandbox.md, docs/networking.md, docs/manifests.md, deploy/ax-server.yaml, README.md; challenger SOUND WITH CHANGES, five points folded (three MAJOR: overlay-only repositories, debug's severity set by atenet-router's exposure, missing exposure forms); tests written first and seen failing, the inventory pattern read from SKILL.md and matched against seven real forms; the inventory command run here (ax 9); full suite exit 0; ruff 0.17.6, markdownlint 0.24.2, check-plugin, sync-agents clean.
Open: the bundled NetworkPolicy being dropped is not checked (another rule if the owner wants it); no eval exercises the pack.
Next: the owner decides on the push and the pull request.
verified: tree d6e60a063dfeb04574e0d35a5f569c9273399706 · pytest full suite with coverage, ruff 0.17.6, markdownlint 0.24.2, check-plugin, sync-agents

## 2026-12-08 — AX NetworkPolicy rule, sweep-ax-pack eval, uvx 0.13 tables, zizmor 0.9.2
Changed: ax.md gains AX-NET-01 (the bundled ax-server NetworkPolicy deleted or widened, judged by the result) and a sentence in AX-API-01 tying exposure to that policy; new eval sweep-ax-pack (kustomize overlay over the release's rendered ax-server.yaml, graders on numbered finding lines); UVX_VALUE_OPTIONS/UVX_FLAGS from uvx 0.13.13 (local uv upgraded from 0.12.23); zizmor-action 0.9.2 folded from Dependabot #106.
Why: the owner asked to treat the gaps left before 0.6.0 (2026-12-07), except the agy install.
Proof: challenger SOUND WITH CHANGES, five objections folded (spec sweep-ax-checks revision 3); new tests failed first; full suite 98.38%; ruff 0.17.6, markdownlint 0.24.2, shellcheck, check-plugin, sync-agents clean.
Open: the eval is unrun: local claude plugin eval is not logged in here ($0.00), and CI evals refuse feature branches; five merged agy branches on GitHub await the owner's delete (the auto-mode check refused it).
Next: release 0.6.0 in the same pull request.
verified: tree 641883696471875f8c66bb888a8e2792b948917c · full suite (98.38%), ruff 0.17.6, markdownlint 0.24.2, shellcheck, check-plugin, sync-agents

## 2026-12-08 — release 0.6.0
Changed: versions in the three manifests (0.6.0); CHANGELOG section [0.6.0] - 2026-12-08 cut from Unreleased with its summary; README's clone line (v0.6.0).
Why: the owner asked to release once the pre-0.6.0 gaps were treated (2026-12-07).
Proof: markdownlint 0.24.2 on CHANGELOG and README, check-plugin, sync-agents clean; the manifests parse; pytest -k "version or manifest or changelog or release or plugin" passes; the code is that of a533f4a, whose full suite passed (98.38%).
Open: the owner pushes tag v0.6.0 after the merge, not before; sweep-ax-pack runs in CI only from main; Dependabot #106 closes once main carries zizmor-action 0.9.2.
Next: the owner merges the release pull request and pushes the tag.
verified: tree a1b842bc166be5746f3145562c0d632b703e2102 · markdownlint 0.24.2, check-plugin, sync-agents, pytest (version and manifest tests)

## 2026-12-19 — what Claude Code's modes keep of the gate
Changed: docs/architecture.md gains "What Claude Code's modes add or take away" (a table per mode and three limits: mods, cloud sessions and Projects threads, the sandbox); README's Security limits link to it; harnesses.md has a not-run row for 2.1.326; new scripts/spikes/probe-claude-modes.sh (a throwaway hook that asks, denies or says nothing, one headless session per mode); CHANGELOG Unreleased; F-81 opened.
Why: the owner asked to check the gate under auto mode after reading Anthropic's "Rethinking Claude Code best practices" (2026-12-16), which says auto mode is the default since August.
Proof: each quoted sentence read in the fetched pages (permission-modes, permissions, hooks, plugins/install, claude-projects, sandboxing, sandbox-setup, auto-mode-config); markdownlint 0.24.2, shellcheck, check-plugin, sync-agents clean; pytest -k "readme or doc or changelog or harness or finding or memory" passes. No code under plugins/ changed, so the full suite was not rerun.
Open: F-81: the probe did not run, the CLI's login had expired; Claude Code 2.1.326 local and 2.1.331 in CI against 2.1.353 upstream; tag v0.6.0 not pushed.
Next: the owner runs claude auth login, then the probe; the sweep-ax-pack decoy and an eval pass without the plugin are the other two follow-ups from the articles.
verified: tree 88fcf003cdfda83d52130e4b7cd22c9dd9e42c07 · markdownlint 0.24.2, shellcheck, check-plugin, sync-agents, pytest (doc and memory tests)

## 2026-12-19 — the mode probe ran: no mode answers a hook's ask
Changed: docs/architecture.md's mode table names which rows the probe proved (default, acceptEdits, auto, dontAsk under -p) and which stay from the documentation; harnesses.md's 2.1.326 row names the run; CHANGELOG entry; F-81 closed.
Why: the owner signed in and ran scripts/spikes/probe-claude-modes.sh.
Proof: the owner's output: in the four modes the hook's ask call ("probe hook: ask") and deny call never ran; the unjudged touch ran in auto and acceptEdits only; about $0.09 a mode. markdownlint 0.24.2 clean; pytest doc and memory tests pass.
Open: the probe ran on 2.1.326 and the local CLI is now 2.1.352; the interactive prompt, plan mode, cloud and mods rows are from the documentation; the branch is not pushed, on the owner's word; tag v0.6.0 not pushed.
Next: the sweep-ax-pack decoy and an eval pass without the plugin, if the owner wants them.
verified: tree 88fcf003cdfda83d52130e4b7cd22c9dd9e42c07 · markdownlint 0.24.2, pytest (doc and memory tests)

## 2026-12-19 — the mode probe on Claude Code 2.1.352: same result
Changed: harnesses.md gains a 2.1.352 row; docs/architecture.md and the CHANGELOG entry name both versions.
Why: the owner upgraded the CLI and ran scripts/spikes/probe-claude-modes.sh again.
Proof: the owner's output on 2.1.352: in default, acceptEdits, auto and dontAsk the hook's ask and deny calls never ran; the unjudged touch ran in auto and acceptEdits only. markdownlint 0.24.2 clean; pytest doc and memory tests pass.
Open: CI still pins Claude Code 2.1.331 (latest 2.1.353); the branch is not pushed, on the owner's word; tag v0.6.0 not pushed.
Next: the sweep-ax-pack decoy, if the owner wants it.
verified: tree 88fcf003cdfda83d52130e4b7cd22c9dd9e42c07 · markdownlint 0.24.2, pytest (doc and memory tests)

## 2026-12-19 — sweep-ax-pack counts a false alarm, and ran once
Changed: the fixture gains a staging overlay whose JSON 6902 patch removes the policy's whole /spec/ingress (deny-all, the form AX-NET-01 calls no finding); new grader decoy-not-reported; prompt description, spec sweep-ax-checks and CHANGELOG.
Why: the owner asked for the decoy: a sweep that flagged every policy patch passed the case (Anthropic, "How six teams evaluate new models": count misses and false alarms together).
Proof: tests first and failing (the grader passes a compliant report, a hazard line and a note inside another finding, and fails a numbered AX-NET-01 finding on the decoy); local claude plugin eval, claude-sonnet-5-5, Claude Code 2.1.352, one run: 7 of 7, $0.40, the staging patch listed under "Not findings"; ruff 0.17.6, markdownlint 0.24.2, shellcheck, check-plugin, sync-agents clean. Tiny change, no challenger; no code under bin/ changed, so the full suite was not rerun.
Open: one run is not three: CI's evals run it at --runs 3 from main only; the branch is not pushed, on the owner's word; tag v0.6.0 not pushed.
Next: on the next paid eval run, a pass without the plugin (--ablation) to find the cases every model now passes.
verified: tree 32f46f3236f57dc08bc14295b5286664a93b6011 · pytest (sweep, eval-grader and package tests), ruff 0.17.6, markdownlint 0.24.2, shellcheck, check-plugin, sync-agents

## 2026-12-19 — a read agent keeps its read list under Google's attribution prefix (F-82)
Changed: executes_foreign accepts CLOUDSDK_METRICS_REQUEST_ATTRIBUTION before the bare word gcloud when its value fully matches an ASCII User-Agent class; new spec attribution-env and tests/test_attribution_env.py; CHANGELOG Fixed entry; F-82 added and closed.
Why: every google/skills skill prefixes gcloud with that variable; for the consultant and the learner the plain command was silent and the prefixed one asked, a false ask on a documented form (ADR-0010 point 6). gcloud only appends the value to its User-Agent.
Proof: 13 cases failed before the change; 47 new tests pass; challenger verdict sound with changes, four objections folded (fullmatch on an ASCII class, the gcloud tie, the exact name, the search limit); full suite exit 0, coverage 98.38%.
Open: the gcloud fact rests on a code search of an unofficial SDK mirror at 595.0.0; the branch is not pushed, on the owner's word; tag v0.6.0 not pushed.
Next: the builder can edit the spec it is judged by: no gate rule backs the prompt's ban.
verified: tree 20a9e3228de10481d3a53bc45026e4aae262b897 · full suite (98.38%), ruff 0.17.6, markdownlint 0.24.2, check-plugin, sync-agents

## 2026-12-19 — a builder cannot edit the spec it is judged by (F-83)
Changed: twelve default rows, never Edit|Write(.agent/specs/*) @<builder> for the six builders; new spec builder-spec-lock and tests/test_builder_spec_lock.py; docs/configuration.md says what the rows cover and their three limits; CHANGELOG Changed entry; F-83 added and closed.
Why: every builder prompt bans editing specs and no rule backed it, while the lead ticks tasks against the spec's acceptance; the owner asked for the lock after three sources made the same point (the actor must not write the judge's inputs).
Proof: 45 tests failed before the rows; the lock and commit tests pass; challenger verdict sound with changes; full suite exit 0, coverage 98.38%.
Open: not a complete lock: cp or mv over the spec, rm and git restore are not stopped (ADR-0010 point 1, documented); Claude Code only, Antigravity's payload names no agent; .agent/CONTEXT.md stays open to builders; the branch is not pushed, on the owner's word; tag v0.6.0 not pushed.
Next: say which agent records the verified commands in .agent/CONTEXT.md, then decide whether a builder may edit it.
verified: tree b3751c5d81b7c1fa18c4ccbdf9a1d697d36de3b9 · full suite (98.38%), ruff 0.17.6, markdownlint 0.24.2, check-plugin, sync-agents

## 2026-12-20 — every reference is reachable, and a long one says what it holds
Changed: expert-gcp, expert-gha and expert-kubernetes name references/learned.md; ten references over 100 lines open with a Contents: line; scripts/check-plugin.py fails on a reference its SKILL.md does not name and on a long reference whose Contents: line does not match its sections; new spec reference-hygiene; CHANGELOG.
Why: the owner asked for a hygiene pass after Google's skill-shipping rules. The survey found one real defect: cobot-memory learn --promote appends to learned.md and no SKILL.md named it, so an expert never read what was learned.
Proof: five contract tests failed before the rules; the real plugin then failed on 13 files and prints ok now; full suite exit 0, coverage 98.38%.
Open: the survey corrected three earlier claims and changed nothing there: the Claude Code agent files already set effort, descriptions already route to siblings where two compete, and references that name a sibling point to a file the skill names. No challenger (no gate code). The branch is local, on top of docs/gate-auto-mode (PR 108).
Next: fold the Antigravity session's report (cobot-agy-brief.md, at the main checkout's root) when the owner has it; say who writes .agent/CONTEXT.md.
verified: tree 9d271e7c992227ca2ce0e143f42041280d0a43b6 · full suite (98.38%), ruff 0.17.6, markdownlint 0.24.2, check-plugin, sync-agents

## 2026-12-20 — CI runs Claude Code 2.1.352, expert-ui names two outside tools, the lead records in CONTEXT.md
Changed: the three workflow installs pin @anthropic-ai/claude-code 2.1.352 (was 2.1.331); expert-ui gains an Outside help section and two dated lines in references/web.md (the modern-web-guidance skill, Chrome DevTools MCP); lang-fallback and lang-terraform say the lead records a command in .agent/CONTEXT.md; docs/configuration.md says who writes that file; docs/harnesses.md turns the 2.1.352 Validate cell to ok; F-84 opened.
Why: the owner asked for the batch. 2.1.352 is npm's stable tag and the version the mode probe ran on. The two skills told whoever read them to record in CONTEXT.md while every builder prompt bans editing .agent/, so a builder had two instructions.
Proof: claude plugin validate --strict passed for the plugin and the marketplace on 2.1.352; every option the eval and learner jobs pass is in its help; two text tests failed before the edits and pass; the gate asks on take_snapshot, lighthouse_audit and press_key (dry run); zizmor gives the same 3 low findings before and after; full suite exit 0, coverage 98.38%.
Open: F-84, the gate's table of claude options was last compared at 2.1.331 (an unknown option asks; --allow-account-switch is the one the help adds). The eval and knowledge-refresh jobs have not run on 2.1.352. No gate row keeps a builder out of .agent/CONTEXT.md: prompt only. No spec and no challenger: text and a version, no gate change.
Next: push with the hygiene commit when the owner says; fold the Antigravity report when the owner has it.
verified: tree a4bbfef826a2193c0de39f6055f83a1f8d348511 · full suite (98.38%), ruff 0.17.6, markdownlint 0.24.2, check-plugin, sync-agents

## 2026-12-20 — the gate's claude options follow 2.1.352, and CI compares them at each pin (F-84)
Changed: claude accept-program followed by any word asks (the word joins SUBCOMMANDS); --allow-account-switch joins the table and asks with its own reason; new scripts/claude-options.py compares the table with claude --help and claude agents --help, and the CI quality job runs it after the plugin validation; new spec claude-options-352 and tests/test_claude_options_352.py; docs/configuration.md and docs/development.md say where the table comes from now; F-84 closed, F-85 opened.
Why: the owner asked for F-84 before the push. accept-program is new in 2.1.352: it lets Claude Code run a copy of git, gh or bwrap it set aside because a command may have planted it, Claude Code says to run it in your own terminal, and the gate was silent on it (ADR-0010 point 4a).
Proof: 2.1.331 (npm pack, read as bytes, never run) holds 219 option declarations as source, the ten the table lacked being the ten left unread; 2.1.352 holds none, so its help was walked (58 commands) and differed by one subcommand and one top-level option. 8 tests failed and 4 errored before the change; the script printed the two differences and exit 1 before, "the table covers the help" after; challenger verdict sound with changes, all folded; full suite exit 0, coverage 98.38%.
Open: hidden options of 2.1.352 cannot be read and ask as unknown; the script has not run in CI yet, and CI's help may differ from a signed-in machine's; how commander treats an option after accept-program was not run. F-85: claude update --help and its like ask while the docs say help stays silent.
Next: F-85, then push when the owner says.
verified: tree 8e0dedf125f602b6fc78d2ca61e9e25deeebd133 · full suite (98.38%), ruff 0.17.6, markdownlint 0.24.2, check-plugin, sync-agents, claude-options

## 2026-12-20 — help on a self-changing claude subcommand stays silent (F-85)
Changed: nested_reason returns nothing when -h or --help is the first word after a subcommand read before any --, so claude install|update|upgrade|purge|import|setup-token|ultrareview --help are silent; new spec claude-subcommand-help and tests/test_claude_subcommand_help.py; docs/configuration.md says which help forms are silent; F-85 closed; F-86 opened and closed.
Why: the owner asked for F-85. claude update --help is the form the help itself advertises; it asked like the command, and the docs said it stayed silent (ADR-0010 point 6).
Proof: ten help forms failed before the change and pass; every still-asks row (a word before help, --help=x, -hx, claude --help update, claude -- update --help) and every silent-as-before row passed before and after; challenger verdict sound with changes, folded; full suite exit 0, coverage 98.38%.
Open: claude install --force --help and claude install stable --help are help in commander and keep the ask, the price of a rule that needs no option table. F-86 (claude -- auth logout --help is silent) was closed by the owner as outside the model, after the suite began; no test reads .agent/. The commander behaviour after -- comes from a model on stock commander 11 and 14, not from the real binary.
Next: push chore/skill-hygiene and open one PR when the owner says; fold the Antigravity report when the owner has it.
verified: tree b3c5e2fa7e70b121ab3f8a599090b4940c247329 · full suite (98.38%), ruff 0.17.6, markdownlint 0.24.2, check-plugin, sync-agents, claude-options

## 2026-12-22 — require bi-directional proof on bug/security fixes and prior-incident lookup in debug
Changed: updated all six builders in plugins/cobot/agent-defs/*builder.md (synced via scripts/sync-agents.py to claude-agents/ and agents/) and plugins/cobot/skills/build/SKILL.md step 3 to require bi-directional proof in Checks: on bug and security fixes (failing run pre-fix or with only the fix reverted, then passing run with it applied); updated plugins/cobot/skills/wrap/SKILL.md step 3 to flag new regression tests without reverse proof as a vacuous-pass risk; updated plugins/cobot/skills/debug/SKILL.md step 3 to grep <cobot-memory path>/debug/*.md and knowledge/*.md before ranking hypotheses; added two TDD contract tests in tests/test_workflow_skills.py and updated CHANGELOG.md.
Why: inspired by Google's BugFixAgent architecture (bi-directional unit test verification against vacuous passes + curated defect-category knowledge lookup), closing two prompt-level proof/reuse gaps without adding hook false positives on docs or refactors.
Proof: both new tests failed before the edits and pass after; ruff 0.17.6 check & format clean (604 files); sync-agents.py --check in sync; check-plugin.py ok (36 skills, 626 agent tokens); markdownlint-cli2 0.24.2 0 issues (181 files); staged package-plugin.py --host agy + agy plugin validate --strict passed on agy 1.6.1 (0 warnings); pytest test_workflow_skills, test_agents_sync, test_check_plugin 116 passed.
Open: check_report in cobot-rules stays unchanged intentionally (mechanically requiring red+green on every task would false-refuse docs/refactors); claude plugin validate --strict and full Linux pytest coverage remain for CI / Claude Code review.
verified: tree 13c04fdcee6a406e9348a1bb0fb6a9e1b663d43a · ruff 0.17.6, sync-agents, check-plugin, markdownlint 0.24.2, agy 1.6.1 validate --strict, pytest (116 passed)

## 2026-12-22 — Antigravity 1.6.1 parity: subagent identity, report proof, and mechanics alignment
Changed: committed cobot-agy-report-2.md (agy 1.6.1 re-verification, 2026-12-21) and spec .agent/specs/agy-161-parity.md; added PostToolUse (^invoke_subagent$ -> hooks/posttool-agy.sh -> cobot-rules agy-subagent-map) recording child_conversationId -> {type, parent} under $XDG_DATA_HOME/cobot/agy-agents/<root>.json; wired _agy_subagent_context() and _agy_send_message_decision() into gate_agy() so mapped cobot subagents enforce @builder commit/spec rules (F-83), @reader read list + F-82 CLOUDSDK_METRICS_REQUEST_ATTRIBUTION, and send_message report proof + Noticed: parking (overwrite.Message UNPROVEN: on second failure, wait=False); stripped posttool-agy.sh from Claude bundles in scripts/package-plugin.py; moved SWARM_GEMINI4_MODELS["learner"] off Argon to gemini-4-hydrogen-high; updated cobot-session agy_section(), smoke-agy.sh (h1 fail-open since 1.5.25), antigravity-mechanics.md (all 8 items from report §7), harnesses.md (1.6.1 row), CONTEXT.md, docs/configuration.md, CHANGELOG.md, and tests/test_gate_agy.py + tests/test_cobot_session.py.
Why: agy 1.6.1 (cobot-agy-report-2.md) added rootConversationId and PostToolUse result (carrying child conversationId before the child's first tool call) and PreToolUse on send_message, closing the subagent-identity and report-proof gaps while changing PreToolUse error/empty-JSON behavior (1.5.25/1.5.30) and flash resolution (gemini-4-hydrogen-medium).
Proof: challenger verdict SOUND WITH CHANGES (folded); ruff 0.17.6 check & format clean (606 files); shellcheck clean; check-plugin.py ok (36 skills, 626 agent tokens); sync-agents.py --check in sync; markdownlint-cli2 0.24.2 0 issues (182 files); staged package-plugin.py --host agy + agy plugin validate --strict passed on agy 1.6.1 (0 warnings); pytest (test_gate_agy, test_cobot_session, test_check_plugin, test_agents_sync, test_workflow_skills, test_builder_spec_lock, test_attribution_env, excluding test_machineLine_realTool_isOneLine) 571 passed.
Open: live signed-in smoke-agy.sh on 1.6.1 and full Linux pytest coverage suite remain for owner/CI; unmapped self/run_workflow subagents continue to follow plain rules.
verified: tree c7feafdba60bc29baaa097326415a1400ad27cf0 · ruff 0.17.6, shellcheck, check-plugin, sync-agents, markdownlint 0.24.2, agy 1.6.1 validate --strict, pytest (571 passed)

## 2026-12-23 — agy 1.6.1 parity reviewed before the merge: the identity map hardened, the claims brought back to what ran
Changed: spec agy-161-parity revision 4 (review rows R1-R12 and a second challenger verdict). cobot-rules: the map keeps a child's first type, stores a TypeName only when it is a plain name, never stores the caller's or the root's id as a child, uses one lock for the folder, logs mapped or unmapped, and gives the cobot: prefix to cobot's eleven agents only. sync-agents: the agy builder prompt says the gate sends a report back once and how to ask a question (Checks: none — blocked: <question>). cobot-session: the brief says the per-agent rows and the report check are unit-tested and not yet run live, and names no model for /swarm; SWARM_GEMINI4_MODELS removed (decision 48). Docs: the map's real folder (~/.local/share/cobot/agy-agents, not sealed), README differences, mechanics reference (fail-open cases, older agy versions, the map's limits), decisions 48 and 49, ADR-0009 amendment, harness mapping for i1 and i2. smoke-agy.sh: i1 and i2. The report moved to docs/design-inputs/antigravity-1.6.1.md with the home folder written ~. debug skill: a past record ranks a hypothesis and settles none; untrusted memory is not read. F-87 opened.
Why: the review of 0e7204e found the docs naming a sealed folder the code does not use, a brief claiming enforcement no live run has shown, a child that could be remapped, a bare *-builder name from another plugin judged as cobot's, and a model table only a test read that already named a family on its way out.
Proof: 87 plain calls for ten agent types, an unmapped child and the main thread: 758 same, 112 stricter, 0 weaker, before and after; the challenger's wider matrix found the investigator's two inspect reads, pinned by a test. New tests seen failing first (15, then 6 after the challenger). ruff 0.17.6 check and format, markdownlint 0.24.2, shellcheck, check-plugin, sync-agents --check, claude-options: clean. Full suite exit 0, coverage 98.31%.
Open: nothing here ran under a live agy: smoke-agy.sh i1 and i2 on 1.6.1 are the owner's terminal, and say whether a plugin's PostToolUse hook fires and what a child does after a refused report. F-87: the agy minimum cobot names. claude plugin validate --strict left to CI. The first commit of this branch still holds the report with the home path.
Next: the owner runs the smoke on agy 1.6.1; then F-87 and the harness row.
verified: tree 25612f3f93ae5015c62d39fdccd5cbcee69be23b · ruff 0.17.6, markdownlint 0.24.2, shellcheck, check-plugin, sync-agents, claude-options, pytest full suite (exit 0, 98.31%)

## 2027-01-01 — install.sh repairs a marketplace registered from a folder that is gone
Changed: install.sh reads the folder the cobot marketplace is registered from (claude plugin marketplace list --json). A folder that holds no marketplace any more is registered again from this checkout, under the same name, which keeps every install; --refresh does it before it uninstalls, and a refused registration stops with nothing installed or uninstalled. Another checkout that still holds a marketplace is named, with the command that moves every install. --check prints the folder and says when no marketplace is there. marketplace_known matches the name line, not any line holding cobot. README, docs/configuration.md and CHANGELOG say so.
Why: the owner's install into a new project failed with "Plugin cobot not found in marketplace cobot". Claude Code still held the marketplace from the checkout's old folder name, the installer matched the name only and printed "already registered". claude plugin marketplace update fails on a missing folder, and marketplace remove uninstalls the plugin from every project (eleven on the owner's machine).
Proof: the failure reproduced word for word in a throwaway CLAUDE_CONFIG_DIR on Claude Code 2.1.352, then the real installer run there: folder gone, folder recreated empty, another checkout under "New Folder (2)", --refresh, --check. Tests written first and seen failing (5, then 7 after the review). A code-reviewer pass found five defects, all folded: a recreated empty folder, a loose sed pattern, two missing tests, --refresh uninstalling before the repair. The live run then showed the plain list quotes and rewrites a path with spaces or brackets, which repointed a live marketplace: the folder now comes from the JSON list, and without python3 or --json the marketplace is left as it is.
Open: a registration refused by Claude Code is covered with a fake claude only. Installs cached at 0.1.0 and 0.3.0 follow the new source after the repair; when Claude Code moves an old cached install was not measured, --refresh forces it. The old-name migration (agentic-partner) still reads the plain list.
Next: the owner runs claude plugin marketplace add from the main checkout, then --project for the new project; merge this branch with the next batch.
verified: tree 84dddf427f05798f19e4da9bfb924d672244885d · ruff 0.17.6, markdownlint 0.24.2, shellcheck, check-plugin, sync-agents, claude-options, pytest full suite (exit 0, 98.31%)
