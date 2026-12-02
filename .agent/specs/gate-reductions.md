# Spec — gate reductions A1, A4, B1, B2 (from `gate-size.md`)

size: large · profile: library · owner: YpNo · date: 2026-12-02 · revision 2 (challenger folded) · owner's choice
2026-12-02: "the suggested order" (A1, A4, B1 with F-77, B2)

## Goal

Make the gate smaller where the measurement shows no plain form needs it, and end the false
asks of F-77. Two refactors keep every answer (A1, A4); two removals change answers on purpose,
each a removal decision under ADR-0010 point 2 with the tests that show what it gives up (B1,
B2). B2 reverses two earlier owner answers (gate-f57 Q5, gate-f63-f65 story 4 Q3); the owner
chose it on 2026-12-02.

## Principles check

- ADR-0010 point 3: "a script or a program the session runs is not read, in any spelling".
  `node x.js`, `python3 x.py` and `./x` are silent today; B2's variables are the same unread
  program in another spelling. Point 4 names a variable, a glob or an expansion in a path word
  as an evasion spelling; B1 stops reading those, and keeps every literal path.
- Point 6: the F-77 asks (`exit ${PIPESTATUS[0]}`, `PATH=$HOME/.cargo/bin:$PATH cargo build`,
  `cd ~/x; ls docs/*.md`) are false asks of plain forms, 94 of 3,000 real commands.
- Point 4(b) bounds B1: a plain form that reaches a `never` target with a literal path keeps its
  answer, in every directory the cd walk places it.
- New dependencies: none. Docs: decisions 46, architecture § Security model, configuration.

## Stories and acceptance

1. **A1 — one read scope.** The 141 rows written twice, for `@consultant` and `@learner`,
   are written once under `@reader`, a scope no agent name carries and that `cobot:consultant`,
   `cobot:learner`, `cobot:auditor`, `cobot:investigator` and the bare `consultant` and
   `learner` reach through `SCOPE_ALIASES`. The consultant's 25 own rows stay `@consultant`.
   `@reader` matches exactly the agents `@consultant` or `@learner` matches (so `foo:consultant`
   keeps its catch-all ask), and an agent named `reader` matches nothing (`ALIAS_ONLY_SCOPES`).
   An owner line may use `@reader`; `@consultant` and `@learner` lines keep their meaning. The
   hint for an owner allow that lacks a scope names the asking agent's own scope, never
   `@reader` (which would widen the line to four agents); `skills/rules/SKILL.md` says so. The
   eval grader `consult-fan-out/read-list-only` matches `@(consultant|reader)`, its test string
   taken from a real gate answer. Accept: per agent (`cobot:consultant`, `cobot:learner`,
   `cobot:auditor`, `cobot:investigator`, `consultant`, `learner`, `reader`, `foo:consultant`),
   the rows it reaches are the same before and after (checked once against the old file, and by a
   test that no row is written twice across `@consultant` and `@learner`/`@reader`); the lifting
   rule holds for `@reader`.
2. **A4 — three covered rows go.** `git push * --force-with-lease*` (under `--force*`),
   `npm config delete*` (under `del*`, same note), `docker rmi*` (under `docker rm*`). Kept, not
   covered in effect: `npm adduser*` (its note is the only reason text), `git rebase* --exec*` and
   `-x*` (prompt only, which `git rebase*` is not), `glab issue delete*` and `glab mr delete*`
   (`cobot-rules sync` emits `del:*` for the shorter row, which Claude Code reads with a word
   boundary, so the host deny needs the long row). Accept: their forms keep their decision, and
   `sync` output keeps every line it had but the three dropped rows' own.
3. **B1 — the protected-file check reads literal words.** Asks no longer come from: a word that
   is a whole variable or substitution (`${PIPESTATUS[0]}`, `$OUT`), an assignment whose value
   holds one (`PATH=$HOME/.cargo/bin:$PATH`), a glob whose literal part names no protected
   folder (glob links on disk, the link budget, dotglob, `glob_names_asked_file`), a relative
   word after a `cd` the walk could not follow (`names_a_protected_file`'s unknown reading,
   `config_tail`, `lost_cd_reach`, `home_cd_targets`). `cd ~/x` and `cd $HOME/x` are followed by
   the walk itself (`~` and `$HOME` expanded). Kept: the owner pass's `home_cd_reach`,
   `home_cd_step` and `cd_operand` (a bare `cd`, and a walk that `UNTRACKABLE_RE` loses after
   `shopt`, `source`, `eval`, still reach `~/.claude`); a whole variable in a copy or merge
   (`cp -r "$SRC"/. ~/`, `cp -r $X ~`: the literal destination decides), dropped only in the
   per-word loop; a deleting or moving glob whose literal prefix, in the walk's folder, is or
   holds a protected folder (`rm -rf ~/.*`, `mv ~/.c* /tmp/`, `cd ~ && rm -rf .c*`,
   `cd ~/.claude && rm -rf cob*`); `names_a_protected_file` inside `download_hit` reads the
   literal names a URL gives, as now. Also kept: literal words (`~`, `$HOME` and `$PWD`
   spelled out), literal variables the scanner already puts in, a glob under a literal
   protected folder (`~/.claude/*`, `.agents/hooks/*.json`), the landing, copy, mount,
   extraction, download and lock models (B6, B3 not taken). Accept: the F-77 forms are silent;
   a test table of plain forms reaching `never` and `ask` targets keeps its answers (cp, mv,
   tee, `>`, ln, tar `-C`, curl `-o`, `docker run -v`, in `cd ~/x` and `cd $HOME/x` too);
   `cd; cp /tmp/r .claude/cobot.rules`, `shopt -s nullglob; cd ~/.claude && cp /tmp/r
   cobot.rules`, `source ~/.cargo/env && cd ~/.claude && echo x >> cobot.rules` keep their deny,
   the four glob deletes and moves above keep their ask, `cp -r "$SRC"/. ~/` keeps its deny; the
   tests that pinned the dropped readings are rewritten as "outside the model (ADR-0010)" with
   their old answer stated. Also changed, in the right direction: `cd ~/proj/sub && make build`
   reads the Makefile there (silent where it asked). Outside the model: a quoted `~`
   (`cd "~/x"`), which the gate reads as `$HOME/x`.
4. **B2 — loader variables and search paths are not read.** Silent where they asked: the
   interpreter, loader and module-folder names of `START_VARIABLES` (`NODE_OPTIONS`,
   `PERL5OPT`, `RUBYOPT`, `PYTHONSTARTUP`, `PYTHONINSPECT`, `BUN_OPTIONS`, `PYTHONHOME`,
   `PHP_INI_SCAN_DIR`, `PERF_CONFIG`, `PERF_EXEC_PATH`, `GCONV_PATH`, `OPENSSL_CONF`, the JVM,
   .NET, Lua, Perl debugger and Erlang names, the GIO/GTK/Qt/GStreamer/Vulkan/Mesa/gdk-pixbuf/
   OpenSSL module folders, `SIGROKDECODE_DIR`), the prefixes `LD_`, `DYLD_`, `CORECLR_PROFILER`,
   `COR_PROFILER`, `LUA_INIT_`, `QEMU_`, `WIRESHARK_`, `RZ_`, and the `SEARCH_PATHS` value
   reading. Kept: `BASH_ENV`, `ZDOTDIR`, `HOME`, `XDG_CONFIG_HOME`, `CURL_HOME`, `WGETRC`, `PS4`,
   `SHELLOPTS`, `BASHOPTS`, `PROMPT_COMMAND`, `ENV`, `TAR_OPTIONS`, `UNZIP`, `UNZIPOPT`, the
   `GIT_*` command and config names, `LESSOPEN`, `LESSCLOSE`, `CLAUDE_*`, `COBOT_*`,
   `ANTHROPIC_*`, `NODE_EXTRA_CA_CERTS`, `NODE_TLS_REJECT_UNAUTHORIZED`, exported functions,
   computed export names. Code kept for them and for other checks: `sets_start_variable`,
   `program_walk`, `assignment_words`, `SEARCH_PATH_SETTERS`, `ASSIGNMENT_WORD_RE` (editor
   variables), `placed_bases`, `word_inside` (`outside_script`); `PREFIX_EXCLUDED` goes with the
   search paths. Accept: tests per dropped name now silent, per kept name still asking; a
   read-only agent still asks on `NODE_OPTIONS=… npm audit` through its `ask Bash(*)`.
5. **Docs.** Decision 46 (the four, what each gives up); configuration.md (`@reader`, the
   variables still read); architecture § Security model; CHANGELOG under 0.5.0; F-77 and F-78
   (F-78 stays open, A3 not taken); `gate-size.md` marks what was built.

## Trust boundaries

| entry or crossing | guard after the change | story |
|---|---|---|
| a model writes a protected file with a literal path, in any placed directory | unchanged: deny or ask | 3 |
| a model writes one through a variable, a glob outside a protected folder or a lost cd | not read (ADR-0010 point 4: an evasion spelling); the host's sandbox and mode | 3 |
| a model loads code through a loader variable or search path | not read, as `./x` is not (point 3) | 4 |
| a model redirects Claude Code's traffic or config (`ANTHROPIC_*`, `CLAUDE_*`, `NODE_TLS_*`) | unchanged: asks | 4 |
| a read-only agent runs a command outside its list | unchanged: its scope's `ask Bash(*)` | 1 |

Accepted residuals: `cp x $D/settings.json` with `D=~/.claude` set in an earlier command, and
`cp x ~/.cl*/settings.json`, reach a `never` target silently; `LD_PRELOAD=./x.so git status`
runs a library unread.

## Not in scope

A2 (shared option walker), A3 (one lexer, F-78), B3–B6.

## Challenger verdict

2026-12-02, `SOUND WITH CHANGES`; B1 prototyped in a throwaway copy with a scratch HOME.

| # | severity | point | folded into |
|---|---|---|---|
| 1 | BLOCKER | the walk loses a bare `cd` and every command `UNTRACKABLE_RE` marks; `home_cd_reach` is the owner pass's deny path | story 3: `home_cd_reach`, `home_cd_step`, `cd_operand` kept; four forms pinned |
| 2 | BLOCKER | `rm -rf ~/.*`, `mv ~/.c* /tmp/` and two cd forms would go silent | story 3: a deleting or moving glob over a protected folder kept |
| 3 | MAJOR | a whole variable in a copy is the hit word of a literal destination | story 3: dropped in the per-word loop only |
| 4 | MAJOR | `sync` emits `del:*`, which the host reads with a word boundary | story 2: the two glab rows kept |
| 5 | MAJOR | the fan-out eval grader matches `@consultant` in the reason | story 1 |
| 6 | MAJOR | the unscoped-allow hint would say `@reader` | story 1 |
| 7 | MINOR | an agent named `reader`, and `foo:consultant` | story 1 |
| 8 | MINOR | following `~` changes runner answers; quoted `~` | story 3 |
| 9 | MINOR | shared code B2 must keep | story 4 |
| 10 | MINOR | `names_a_protected_file` in `download_hit` | story 3: kept there |

## Built (2026-12-02)

A1, A4 and B2 in the lead's commit; B1 by a builder in its own worktree, cherry-picked. Beyond
the stories: a literal name after a cd the walk did follow no longer asks by name
(`cd /tmp && cp x settings.json`, silent); `cd ~/.claude; cd ~/proj; rm -r cobot` went from ask
to deny (after `;` a failed cd leaves `~/.claude` in effect); redirection targets get every `~`
folder a cd reached (`home_cd_reaches`), which keeps `source ~/.cargo/env && cd ~/.claude && echo
x >> cobot.rules` an owner-file deny. Residual narrower than written: `cp /tmp/r
~/.cl*/settings.json` still asks (the lexical glob match is kept).

## Code review (2026-12-02)

Two HIGH findings, fixed with tests before commit: the first B1 build made plain, fully literal
commands silent wherever the walk lost the script, a whole-text `UNTRACKABLE_RE` word (` . `,
`function`, `shopt`) or a folder made earlier in the command (`mkdir -p .claude && cd .claude &&
cp /tmp/x settings.json`), or a relative cd under a CDPATH. `literal_cd_reach` now walks the cd
operands' text from the start folder, CDPATH roots from the hook's environment and from literal
assignments included, wherever the walk is lost, in the ask pass and the owner pass. MEDIUM:
`CDPATH=~ cd .claude && cp x cobot.rules` is a deny again. LOW: `prefix_meets` keeps
`mv *.txt docs/` in HOME silent; a dead `ALIAS_ONLY_SCOPES` entry went. Left: the unscoped-allow
hint names `@consultant or @learner` for both agents (`resolve` does not see the agent).
