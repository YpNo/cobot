# Spec draft — gate size: what real use reaches, and what could go

status: **proposal, awaiting the owner's choice** · date: 2026-12-02 · measured on HEAD `3d1cba0`
(0.5.0), with `cobot-rules` and `default.rules` unchanged during the run. The measuring scripts
and raw results stayed in a session scratch folder and are not kept: the numbers below are a
snapshot, to be re-measured before any candidate is built. Findings F-77 and F-78 come from it. **Built 2026-12-02** (owner's choice, spec `gate-reductions`): A1, A4 (three
rows of eight), B1, B2; `cobot-rules` 9,009 → 8,739 lines. Not built: A2, A3, B3–B6.

## 1. Sizes

| File | Lines | Executable lines |
|---|---:|---:|
| `bin/cobot-rules` | 9,009 | 6,159 |
| gate helpers: `_cobot_shell` 973, `_cobot_inline` 911, `_cobot_reverse` 506, `_cobot_agy` 360, `_cobot_make` 334, `_cobot_nested` 299, `_cobot_secrets` 295, `_cobot_inspect` 221 | 3,899 | 2,889 |
| `_cobot_common.py` (shared with the other scripts) | 450 | — |
| `policy/default.rules`: 1,157 rows (1,015 Bash, 104 Edit/Write, 37 MCP, 1 WebFetch) | 1,289 | — |

Tests: 7,432 pytest items in 65 files (1,574 test functions); 6,680 items in the 40 files that
reach the gate.

## 2. How it was measured

All local; no command text left the machine, and none is quoted here. Scripts (not kept):

- `extract.py commands.json`: every assistant `tool_use` named `Bash` in
  `~/.claude/projects/*/*.jsonl` and `*/*/subagents/*.jsonl`, keyed by (command, agent type from
  `agent-*.meta.json`), with the first `cwd`. Result: 804 transcripts, 36,234 Bash calls, 32,029
  distinct (command, agent) pairs.
- `replay.py <repo> 3000 out k 4` (4 shards): a fixed-seed sample (`random.Random(20261202)`) of
  3,000 distinct commands, judged in-process with `judge_bash(cmd, rules, agent, cwd)` (what
  `cobot-rules check`/the hook call), in the recorded cwd when it still exists (1,942 of 3,000,
  else an empty folder), real default and owner layers, a 10 s timer per command. Records
  decision, deciding row, every row in the trace, and which functions ran (`sys.monitoring`
  PY_START). Spot-checked against `python3 plugins/cobot/bin/cobot-rules check '<cmd>'`: same answers.
- Same script with 40,000: an extension over 7,286 commands (stopped for time; includes the 3,000).
- `replay_lines.py`: line reach of the 3,000 (`sys.monitoring` LINE), against executable lines.
- Tests: `uv run --no-project --offline --with pytest==9.2.0 python -m pytest -p no:cacheprovider
  -p funchits_plugin tests` (per-test function hits, `testhits.json`) and `-p fired_plugin`
  (per test, which candidate functions returned a non-neutral answer, `fired.json`).
- `ablate.py <repo> <name> out`: the candidate functions stubbed to their neutral answer
  (`ablations.py`), the 3,000 replayed again; compared with an unstubbed run of the same harness
  (identical to `replay.py` on all 919 commands compared). Only commands whose verdict a stub can
  change were replayed: those led by a protected-file ask (335) or by the script-writes deny (584).
- `shadow.txt`: rows a broader row of the same decision, tool and scope covers (fnmatch on the
  pattern text, which is how never/ask rows match).

## 3. Concerns inside `cobot-rules`

Lines: a block is the functions under a concern plus the constants above them. Tests: items that
reach a function of the concern that fewer than half of all items reach ("all" = every function
of the concern runs on every Bash judgement, so ~5,400 items pass through it). Reach: share of the
concern's executable lines that at least one of the 3,000 real commands executed.

| Concern (line range) | Lines | Tests | Real reach |
|---|---:|---:|---:|
| Header: docs, imports, wrapper/runner tables, `GLOBAL_OPTIONS`, Rule/Verdict (1–557) | 557 | 2,015 | (import) |
| Rule files, owner/config placement (558–780) | 223 | 1,232 | 20% |
| Shell segmentation, wrapper stripping (781–1009) | 229 | all | 85% |
| Tool canonical forms: gcloud, gh/glab/gt/tea, git config, credential printers, npm/git alias (1010–1124, 1776–2186, 3533–3637) | 631 | 104–826 | 25–56% |
| Global options, cobra readings, opaque and info-only decisions (2187–2496) | 310 | 640 | 68% |
| Read-only agent guards: curl, kubectl get, pip/pnpm audit, docker build (1125–1529) | 405 | 1,074 | 37% |
| Repository configuration trust (1530–1775) | 246 | 1,182 | 49% |
| Entry wrappers: distrobox, toolbox, compose, nix, flatpak, chroot, rustup, launchers, version managers, corepack (2497–2818) | 322 | 316 | 19% |
| Runner expansion: `sh -c`, mise, make, uv, package scripts + driver (2819–3147, 3350–3532) | 512 | 1,158 | 70% |
| Directory in effect, the cd walk (3148–3349) | 202 | 360 | 76% |
| Rule matching: scopes, file-tool aliases, patterns (3638–3778) | 141 | 2,415 | 70% |
| **Protected files** (3779–5681), of which: | **1,903** | | |
| · folder options, mounts, landings, deletes, find/fd bodies | 510 | 397 | 54% |
| · glob links and merges | 162 | 632 | 58% |
| · copies | 172 | 439 | 51% |
| · downloads, config readers, `word_touches` | 179 | 1,151 | 58% |
| · dotglob, `protected_file_touched`, hits | 354 | 800 | 71% |
| · in-place decompression | 151 | 76 | 25% |
| · archive extraction | 116 | 13 | 36% |
| · chmod/chown/bwrap locks | 95 | 47 | 57% |
| · relinked ancestors, `~` and lost cds | 164 | 610 | 85% |
| Variables (gate-f55) + own tool run, path globs, ask labels (5682–6250) | 569 | 516–1,445 | 70–78% |
| Substitutions and holes: `judge_words`, `judge_holed` (6251–6631) | 381 | 628 | 73% |
| Search paths, editor variables, program walk (6632–6800) | 169 | 131 | 58% |
| Script and shell writes, secret assignment (6801–6921, 6976–7329) | 475 | 1,267 | 21–76% |
| hass-cli exposure (6922–6975) | 54 | 1,073 | 36% |
| `judge_bash` (7330–7435) | 106 | all | 93% |
| Start variables (7436–7574) | 139 | all (110 fire) | 60% |
| File tools, MCP, WebFetch, `record_secret` (7575–7766) | 192 | 1,149 | not replayed |
| Builder report check, SubagentStop (7767–8095) | 329 | 110 | not replayed |
| Hook plumbing, deadline, repeated-ask offer (8096–8300) | 205 | 1,123 | not replayed |
| Session grants (8301–8695) | 395 | 986 | not replayed |
| agy adapter (8696–8823) | 128 | 330 | not replayed |
| CLI: check, explain, show, sync, main (8824–9009) | 186 | 27 | not replayed |

Real reach on the Bash judging path (header and the not-replayed rows left out): 2,802 of 4,832
executable lines, 58%. Helpers: `_cobot_shell` 68%, `_cobot_make` 57%, `_cobot_secrets` 47%,
`_cobot_reverse` 42%, `_cobot_inline` 42%, `_cobot_nested` 37%, `_cobot_inspect` 21%.

## 4. What real use reaches

Sample of 3,000 (1,004 from gate-development sessions, 1,996 from 19 other project folders):

| Answer | Count | Decided by |
|---|---:|---|
| silent | 1,609 (54%) | — |
| ask | 788 (26%) | a row 195; protected-file check 330; opaque command 229; other code 34 |
| deny | 603 (20%) | a row 12; script/shell writes 584 (documented, `docs/configuration.md`); owner files 4; too long 2; HA secrets read 1 |

- Rows: across 7,286 commands, 44 of 1,157 rows ever decided a verdict (491 verdicts), 151 of
  1,015 Bash rows appeared in a trace at all (a trace also lists rows a variable reading *could*
  match: `never Bash(rm -* /)` shows up 32 times and decides nothing). Top deciders in the 4,851
  non-cobot commands: `git commit*` 149, `rm -rf*` 32, `@consultant`/`@learner` `Bash(*)` 36,
  `git commit*Co-Authored-By*` 22, `podman run*` 11, `gh pr create*` 11.
- Row sections never matched in 7,286 commands: Terraform state (29), cloud state (6), kubeconfig
  rename (7), cluster wipes (8), outward asks (8), Thread/ESPHome (17), hass-cli (33), the
  implicit-POST block (`glab api -X`, `kubectl apply/delete`, …: 39), gcloud verbs (60), cloud reads for read-only agents (14), kubeconfig reads
  (120), the investigator's inspect rows (12). Edit/Write and MCP rows were not replayed (Bash
  only). These are candidates, not verdicts: they guard rare forms on purpose (terraform appears
  in 493 of the 32,029 commands; none was a state-surgery form).
- Ablations (stub → neutral, replayed on the 335 commands led by a protected-file ask): download,
  extraction/decompression, lock, mount, copy landings, folder options, relinks/merges, `~`/lost
  cds, `config_tail`, `deleted_words`: **0 answers changed each**. `names_a_protected_file`: 35
  asks → silent. The whole `protected_file_touched`: 171 asks → silent (3 denies → silent, 1 deny
  → ask); the other 164 keep an ask from another reason (substitution 72, opaque 71, others 21). Of those 171,
  11 name a protected file literally; the rest are a variable word (77), a glob (27 + 7 after
  `cd ~/…`), `${PIPESTATUS[n]}` (21), `PATH=$HOME/…:$PATH` (16), another literal word (12).
- Tests that would see a stub (target returned non-neutral): `protected_file_touched` 898,
  `deleted_words` 326, `folder_options` 145, landings 140, `~`/lost cds 136, start variables 110,
  downloads 94, repository config 51, extraction 38, locks 36, writes_by_script 24, `config_tail`
  22, relinks/merges 17, mounts 7, `names_a_protected_file` 7, search paths 3.
- Latency in-process (no interpreter start), 7,286 commands: p50 59 ms, p90 186 ms, p99 464 ms,
  max 1.9 s.

## 5. Duplication

1. **Two lexers.** `_cobot_shell.scan` reads the text once (bash 5.2 model); `cobot-rules` then
   re-tokenises `outer` with `shlex` and its own quote passes (`bash_escapes`,
   `mark_literal_semicolons`, `array_assignments`, `closing_paren`, `shell_items`,
   `split_segments`: 110 lines). F-64 records them disagreeing; the replay found a command the
   scanner accepts that crashes the second lexer (`classify_literally` → `split_segments` →
   `shlex`: `ValueError: No closing quotation`; 1 in 7,286; the hook answers ask).
2. **Option walkers.** 28 functions in `cobot-rules` (≈450 lines: `split_options`,
   `strip_global_options`, `drop_group_options`, `getopt_hit`, `guarded_token`, `short_letters`,
   `long_prefix`/`long_named` with three prefix minimums 3/4/5, `landing_option_values`,
   `decompress_options`, `mount_operands`, `copy_positionals`, `grant_options`, …) and ≈300 lines
   in helpers (`_cobot_inline.read_options/read_long/read_cluster`, `_cobot_nested.read_option`,
   `_cobot_inspect.option_ok`, `_cobot_secrets.option_values/cluster_takes_next`,
   `_cobot_reverse.option_values`). Three near-identical "values of named options" helpers:
   `cobot-rules.option_value`, `_cobot_secrets.option_values`, `_cobot_reverse.option_values`.
3. **Three cd readers.** The walk (`DirectoryWalk`, `cd_target`: 202 lines), `cd_targets` (10),
   and `home_cd_targets`/`home_cd_reach`/`cd_operand`/`home_cd_step`/`lost_cd_reach` (82). The
   walk does not expand `~`, so `cd ~/x` is lost and the other two re-read it.
4. **Rows.** The learner's read list is the consultant's minus 25 scanner rows: 123 allow and 17
   never rows are identical under both scopes (140 rows, 12% of the file). Eight rows are covered
   by a broader row of the same decision (`shadow.txt`): `git push * --force-with-lease*` (by
   `--force*`), `glab issue delete*`, `glab mr delete*`, `npm adduser*`, `npm config delete*`,
   `git rebase* --exec*`, `git rebase* -x*`, `docker rmi*`. `$HOME`/`${HOME}` spellings are
   separate rows (10).

## 6. Reduction candidates, ranked

### A. Pure refactor: same answers

| # | What goes | Saved | Risk | Tests affected |
|---|---|---:|---|---|
| A1 | The 140 learner rows: one shared scope (e.g. `@reader`) that both agents reach through `SCOPE_ALIASES`, the consultant's 25 extras kept | 140 rows, +≈5 code | Low: `agent_matches`, the owner hint `lacks @{}` and `sync` output must read the alias | ~10 consultant/learner tests in `test_cobot_rules.py`, `test_builder_commits.py` |
| A2 | Shared option walker (one getopt table form: value shorts, value longs, flags, prefix rule, `--`), starting with the three `option_value(s)` | ≈250–350 of ≈750 | Medium-high: each walker has deliberate over-reads; do it per tool | the per-tool files (`test_gate_f56_f60`, `test_gate_f57`, `test_reverse_gate`, …) |
| A3 | The second lexer: `_cobot_shell.scan` emits the segments | ≈110 − ≈40 added | High: every command passes it. Same answers except where the lexers disagree today (F-64, the crash): those move to the scanner's reading | `test_cobot_shell`, `test_gate_differential`, most of `test_cobot_rules` |
| A4 | The 8 covered rows | 8 rows | Low; rows 11, 754, 755 carry their own note, the reason text changes | the rows' own tests |
| A5 | Relocation, not reduction: builder report check (329), session grants (395), repeated-ask offer (76) into their own modules | 0 total (−800 in `cobot-rules`) | Low-medium | grant and report tests, import paths |

### B. Drop a modelled form: answers change

| # | What goes | Saved | Answer change and ADR-0010 | Risk | Tests |
|---|---|---:|---|---|---|
| B1 | **Protected-file check on literal words only.** Drop the asks for a full-hole variable, a glob whose literal part names no protected folder (glob links, link budget, dotglob, `glob_names_asked_file`), a relative word after a cd the walk lost (`names_a_protected_file`, `config_tail`, `lost_cd_reach`); have `cd_target` expand `~` so `home_cd_*` go. Keep literal words, `$HOME`/`~`, literal variables (ADR-0010 2), and globs under a literal protected folder | ≈300 | Removes the protected-file ask on up to 160 of 3,000 real commands (5%); keeps the 11 literal ones. Acceptable: each dropped form is a variable, glob or expansion in a path word, the spellings ADR-0010's context names as evasions (point 4), and the current asks are false asks of plain forms (point 6). Plain forms that reach a `never` target with a literal path still ask or deny | Medium: security-relevant; the bypass-review findings that added these reopen as "outside the model" | ≈165 items fire (`names_a_protected_file` 7, `config_tail` 22, `~`/lost cds 136) plus the glob-link tests (not counted), rewritten as outside-the-model |
| B2 | **Loader start variables and search paths.** Names whose only effect is loading a file or library (`NODE_OPTIONS`, `PYTHONSTARTUP`, `PERL5OPT`, `RUBYOPT`, `BUN_OPTIONS`, `PYTHONHOME`, `PHP_INI_SCAN_DIR`, `LD_`/`DYLD_`, `GCONV_PATH`, OpenSSL, JVM, .NET, Lua, Erlang, GTK/Qt/GStreamer/Vulkan/Mesa/gdk-pixbuf, `SIGROKDECODE_DIR`, `PERF_*`, `QEMU_`/`WIRESHARK_`/`RZ_`) and the `SEARCH_PATHS` reading. Keep `BASH_ENV`, `ZDOTDIR`, `HOME`, `XDG_CONFIG_HOME`, `PS4`, `PROMPT_COMMAND`, `SHELLOPTS`, the `GIT_*` command variables, `CLAUDE_*`, `COBOT_*`, `ANTHROPIC_*` | ≈85 | Silent where it asks today. In 7,286 commands none of the dropped names led a verdict (only `COBOT_RULES_OWNER` 5 and `HOME` 1 did; hidden second asks not counted). Consistent with ADR-0010 3: `node x.js` is silent, so `NODE_OPTIONS=--require ./x.js node app.js` asking is the same unread program in another spelling. Reverses owner answers (gate-f57 Q5, gate-f63-f65 story 4 Q3), so it needs that decision | Low | 110 start-variable items fire, a part of them; search paths 3 |
| B3 | In-place decompression (151) and the lock check (95) | ≈240 | 0 real answers changed. Decompression only lands beside a compressed file already inside the protected folder, which the write that put it there asked for; a lock changes a mode, not content (Q3 already only asks). Both are plain forms of their tools, so this needs an owner decision under ADR-0010 2 | Low-medium | 38 + 36 items |
| B4 | Rare entry wrappers: toolbox, flatpak, chroot, Python launchers (hatch, pdm, poetry, conda), version managers (volta, asdf, fnm, nvm, n) | ≈145 | Silent today → ask (opaque). 56 of 32,029 commands mention them; none of the 3,000 reached their readers (corepack, 4 of 3,000, stays out of this list). ADR-0010 2 names entry commands as read, and point 6 makes the new asks defects: **not recommended** | Low | their tests in `test_gate_f57`/`f58` |
| B5 | Read lists the read-only agents never used: kubectl/helm/istioctl (120 rows), cloud reads (14), scanners, with `kubectl_get_unsafe`, pip/pnpm audit and docker build guards (≈150 code) | ≈150 + ≈150 rows | Reads by those agents would ask. 0 of 312 read-only-agent commands used them, but decision 35 (debug path) is 12 days old: **re-measure later** | Low | debug-path tests |
| B6 | Landing models of plain tools: extraction, downloads, copies, container mounts, relinks, find/fd bodies | ≈800 | 0 real answers changed, but `tar -xf a.tar -C ~/.claude`, `curl -o ~/.claude/settings.json`, `docker run -v ~/.claude:/c` are documented forms reaching a `never` target (ADR-0010 4b): **keep** | — | 94–145 items each |

Not candidates: runner expansion (`uv run` in 6.4% of commands, `mise run` 5.8%, `bash -c` 4.6%,
`npm|pnpm run` 0.7%), the variable reading of literal values, the scanner.

Suggested order: A1, A4, B1 (with its false-ask fixes below), B2, then A2 and A3 as their own
specs. A1+A4+B1+B2 ≈ 390 code lines and 148 rows; adding A2+A3 ≈ 700–800 lines.

## 7. Found on the way (defects under ADR-0010 6, independent of size)

- `cargo test 2>&1 | tail; exit ${PIPESTATUS[0]}` asks: "shell access to a protected file
  '${PIPESTATUS[0]}'" (43 of 3,000).
- `PATH=$HOME/.cargo/bin:$PATH cargo build` asks the same way (35 of 3,000);
  `X=$HOME/.cargo/bin cargo build` is silent.
- `cd ~/workspace/cobot; ls docs/*.md` asks; `cd /home/<user>/workspace/cobot; ls docs/*.md` and
  `cd ~/workspace/cobot && cargo test` are silent.
- The second-lexer crash above (one real command; the hook answers ask).
- Volume, not a defect: 584 of 3,000 (19%) are denied as script or shell writes, 504 of them a
  heredoc into a file. Documented; with `writes_by_script` stubbed, 317 of
  those become asks.

## 8. Not measured, or measured weakly

- Edit/Write, MCP and WebFetch rows, session grants, the agy adapter and the builder report check
  were not replayed (the transcripts give Bash commands only; agy transcripts were not read).
- The sample is 3,000 of 32,029 (extension 7,286). A third of it is gate development
  (bypass probes, `cobot-rules check` strings), which over-represents rare forms.
- Replays use today's code; the owner saw other answers when those commands ran.
- 1,058 commands ran in a cwd that no longer exists; they were judged in an empty folder.
- "Tests" per concern is a proxy from function hits; tests that run `cobot-rules` as a subprocess
  are not counted. Ablation test counts are an upper bound (a test where the target fired), not
  failures; no stubbed test run was done.
- Line savings for A2, A3, B1 are estimates from function sizes, not a prototype.
- Full suite under instrumentation: 4 failures (a timing test under load, and three tests in files
  the other session was editing); not caused by the measurement.
