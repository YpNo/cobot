# Configuration

For agents and architects. Everything cobot reads, where it lives, and what changes when you set
it. Nothing here touches `~/.claude/CLAUDE.md`, `~/.claude/agents`, `~/.claude/skills` or
`~/.claude/settings.json` (ADR-0003), and under Antigravity nothing in `~/.gemini` except through
`agy plugin install` (ADR-0007).

## Install

| Command | Effect |
|---|---|
| `./install.sh --project [DIR]` | registers the marketplace (this checkout by default, or GitHub with `--source github`) and installs the plugin at project scope in `DIR`. A marketplace already registered is kept; one registered from a folder that holds no marketplace any more (a checkout renamed or moved) is registered again from this checkout, which keeps every install, and `--refresh` does that before it uninstalls; one registered from another folder is named, because the plugin installs from there |
| `./install.sh --local [DIR]` | the same at local scope, for a repository you do not own: never committed |
| `./install.sh --refresh [DIR]` | uninstalls and reinstalls at the scope found there: the plugin cache only refreshes on a version change, so after editing a checkout this is how a dogfood repository picks it up |
| `./install.sh --dev` | prints a session-only alias using `claude --plugin-dir`; writes nothing |
| `./install.sh --check` | reports Claude Code, the marketplace and the folder it is registered from (and says so when that folder holds no marketplace any more), installed scopes, the legacy scaffold, name overlaps and, when `agy` is on PATH, agy's version and whether cobot is installed there |
| `./install.sh --uninstall [SCOPE]` | reverses an install (`project`, `local` or `user`) |
| `./install.sh --user` | user scope, reserved for the switch ([03-switch-plan.md](03-switch-plan.md)) |
| `./install.sh --agy` | Antigravity: uses `scripts/package-plugin.py --host agy` to stage a pure agy bundle (no Claude-only manifests/agents/hooks, `policy/default.rules` outside `rules/`) with randomized hook group `cobot-<16 random hex>` and the owner's `models.json` and `COBOT_AGENT_MODELS` overrides written into the agents, then `agy plugin validate --strict` and `agy plugin install` at user scope. Same command refreshes, and works beside `--project`, `--local`, `--user` or `--refresh` |

## Files and environment

| Setting | Type | Default | Effect |
|---|---|---|---|
| `~/.config/cobot/cobot.rules` (or `~/.claude/cobot.rules`) | rule file | absent | owner layer: `allow` lines silence a default `ask`; `never` and `ask` tighten |
| `.agent/cobot.rules` | rule file | absent | project layer: `never` and `ask` only |
| `~/.config/cobot/identities` | `host/owner` per line | absent | repositories whose every remote belongs to one of these owners are trusted (`~/.claude/cobot/` if already present) |
| `~/.config/cobot/trusted` | `<root commit> <name>` per line | absent | repositories trusted by root commit (no remote, or a fork with foreign remotes) |
| `~/.config/cobot/grants/<session>.json` (or `~/.claude/cobot/grants/<session>.json`) | JSON, written by cobot's gate and hooks only | absent | the session's grants (`kind`, `target`, `granted`, `expires`), pending requests, and the commands run under a grant (at most 200, 200 characters each); Edit, Write and shell writes to it are denied; removed at SessionEnd, files older than a week pruned (Claude Code only) |
| `~/.config/cobot/machine.md` | Markdown, one `## <host>` or `## <host>/<container>` section | absent | the owner's answers only: `route:` (install route) and `declined:` (helpers not to advise), written by `cobot-env prefer` and `decline`; lines you add are kept; nothing detected is stored |
| `~/.local/share/cobot/agy-agents/<root>.json` (under `$XDG_DATA_HOME` when set) | JSON, written by cobot's `agy` `PostToolUse` hook | absent | maps each `invoke_subagent` child `conversationId` to `{"type": TypeName, "parent": parent_cid}` under `rootConversationId`, so the gate applies the agent-scoped rows to that child and checks a builder's `send_message` report. Session state, like `asks/` beside it: not sealed, and pruned after a week. A child the map lacks is judged by the plain rules |
| `~/.config/cobot/models.json`, `.agent/models.json` | JSON `{"agy": {...}, "claude": {...}}` | absent | per-agent model overrides (`.agent/models.json` only in trusted repos < owner `models.json` < `--models` < `COBOT_AGENT_MODELS`). Antigravity: applied when the bundle is installed (`./install.sh --agy`, `scripts/package-plugin.py`), never from `.agent/models.json`; the session brief names an override the installed agents lack. Claude Code: the agent files keep their model and the brief asks the lead to pass each override as `model` on the Agent call, which is requested, not enforced, and cannot carry `inherit`. Claude Code names: `sonnet`, `opus`, `haiku`, `fable` or `inherit`; a full model id is refused, because an Agent call takes an alias only. When `~/.claude/cobot` or `~/.claude/cobot.rules` exists, that folder is the owner folder and `~/.config/cobot` is not read: the session brief says so when both exist |
| `COBOT_AGENT_MODELS` | `agent=tier,...` or global `tier` | unset | model override, e.g. `consultant=pro,builder=pro` or `pro`: read by `./install.sh --agy` under Antigravity, and at session start under Claude Code (`challenger=fable`) |
| `.agent/CONTEXT.md` `runs:` | header field | `host` | where commands run locally (`podman · builds: distrobox enter dev --`), asked by onboard step 3b or a new project's first spec; verified commands stay bare and CI runs them bare |
| `.agent/CONTEXT.md` `gcp-mcp:` | header field, `yes` or `no`, a `# comment` may follow; not in the template | absent (asked) | whether Google Cloud live reads go through the owner's `gcp-*` MCP servers (`yes`) or `gcloud` and `kubectl` (`no`); asked once by the first Google Cloud work (onboard step 6c, `/cobot:consult gcp`, spec or wrap picking the gcp consultant, `/cobot:debug` on a Google Cloud target), never again; any other value, a second line or a line below the header counts as unset and `cobot-memory check` warns (decision 37) |
| `.agent/CONTEXT.md` `lab-projects:` | header field, Google Cloud project IDs separated by a comma and a space, a `# comment` may follow; not in the template | absent (asked) | the projects you said are not production: `/cobot:debug` asks about them once per repository instead of every session, and writes the line itself. It grants nothing: every remedy command still gets its approval. A kube context counts only when named `gke_<a listed project>_…`; `cobot-memory check` warns when the line does not count. Edit it to change it |
| `COBOT_CONFIG_DIR`, `XDG_CONFIG_HOME`, `CLAUDE_CONFIG_DIR` | path | `~/.config/cobot` (fallback `~/.claude/cobot` if present) | where owner config files above live (`COBOT_CONFIG_DIR` > `CLAUDE_CONFIG_DIR/cobot` > existing `~/.claude/cobot` > `$XDG_CONFIG_HOME/cobot`); Claude's sandbox keeps it read-only to Bash (`trust not recorded:` / `answer not recorded:` exit 1) |
| `XDG_DATA_HOME` | path | `~/.local/share` | foreign-mode memory under `cobot/repos/<host>/<owner>/<repo>`; the gate's per-session ask counts under `cobot/asks/` (rule texts and counts, a week kept); the report check's per-session state under `cobot/reports/` (refused builder and investigator ids, and an id with the sha256 of each report let through, never the report text; a week kept); flash backups of a reverse study under `cobot/reverse/<repo>/<slug>/backups/` (0700, kept: the only restore point, and a dump holds the device's keys) |
| `XDG_CACHE_HOME` | path | `~/.cache` | captures, extractions and sandbox outputs of a reverse study under `cobot/reverse/<repo>/<slug>/` (0700, disposable); probes may meet Claude Code's own read prompt there, and adding it to `additionalDirectories` in your settings is your choice, never cobot's (decision 38) |
| `.agent/reverse/<date>-<slug>.md` | Markdown from `skills/reverse/template.md`, `status: open \| closed` | absent | one record per `/cobot:reverse` study, committed like a spec: redacted excerpts, paths and sha256 sums, never a capture or a dump; `cobot-memory reverse check` and `check` exit 1 on a secret-shaped line (the debug patterns plus HTTP Basic, cookies, Wi-Fi passphrases and key-named values of any length; `<redacted>` is clean), an excerpt over 20 lines or 2000 characters, a tracked capture (`*.pcap*`, `*.cap`, `*.har`, `*.sr`, `*.sal`, `*.vcd`, `*.flows`), a tracked `*.bin` or `*.img` a record names, or a capture or backup folder others can read; a repository with no reverse record or folder is not judged (decision 38) |
| `.agent/debug/<date>-<slug>.md` | Markdown from `skills/debug/template.md`, `status: open \| resolved \| unresolved` | absent | one record per `/cobot:debug` investigation, committed like a spec (outside the tree in foreign mode); the gate refuses an Edit or Write there whose text is secret-shaped (`SECRET_RE` plus `ya29.` tokens, JWTs, `Bearer` headers, URL credentials, kubeconfig `client-*-data`, `"private_key":`), naming the kind, and `cobot-memory debug check` and `check` exit 1 on one or on an excerpt over 20 lines or 2000 characters; `<redacted>` is clean; the brief's findings line ends `; debug: <n> open` (decision 35) |
| `.agent/labs/<slug>.md` | Markdown | absent | a lab's log under a session grant: each command with its exit code and inverse, then the teardown (decision 34) |
| `.agent/noticed.md` | Markdown, one dated line per item | absent | builders' `Noticed:` items the report hook (or the orchestrator under `agy`) parked; `/cobot:wrap` files or drops each, and `cobot-memory noticed list` and `noticed clear` read and empty it |
| `DOCKER_HOST`, `DOCKER_CONTEXT`, `DOCKER_CONFIG`, `MISE_DATA_DIR`, `ASDF_DATA_DIR`, `CONTAINER_ID` | read only | unset | what `cobot-env detect` reads besides PATH: the engine behind docker, the mise and asdf shims folders (a hit there is a shim, not trusted in foreign mode; decision 29), the distrobox it runs in |
| `COBOT_RULES_OWNER`, `COBOT_RULES_PROJECT_DIR` | paths | unset | override the owner file and the project directory (tests, spikes) |
| `COBOT_GATE_LOG` | path | unset | append one JSON line per judged call: tool, decision, first 120 chars |
| `COBOT_SOURCE` | path | unset | the cobot checkout `learn --promote` writes to, when `--source` is not given and no directory marketplace is known |
| `COBOT_GATE_DEADLINE` | seconds, 1 to 8 | `8` | agy gate shim: the deadline before it answers deny (the hook's timeout in the root `hooks.json` is 10) |
| `~/.gemini/config/mcp_config.json`, `~/.gemini/config/plugins/*/mcp_config.json` or `mcp.json` | read only | absent | agy MCP server names, so an eager `mcp_<server>_<tool>` call splits at a known server |

## Rules

One rule per line: `decision Tool(pattern) [@agent]`, or `decision mcp__<server>__<tool>` for an
MCP tool. Examples: `ask Bash(git push*)`, `never Edit(~/.claude/settings*.json)`,
`allow Bash(cargo test*)`, `allow mcp__claude-in-chrome__*`, `ask mcp__supabase__get_publishable_keys`.
A trailing `# comment` on a default or owner row joins the reason the gate gives, as in
`ask Bash(agy *) # may replace or bypass the cobot gate`; a project-layer comment is dropped and a
project row is shown by its place only (`ask Bash rule at .agent/cobot.rules:4`), and a warning
about one names its line only (`project:4: unreadable rule ignored`), so repository text never
speaks in a permission prompt or on the hook's stderr. `/cobot:rules explain`, `show` and `sync`
print the project rules on your own terminal, by design.

When several parts of one command ask, the reason gives the first ask in full, then names the
others: `…; also asks: ask Bash(git push*), ask Bash(git commit*)`. It names up to three in all,
then `+N more`. Another ask is named by its row (a project row by its place) and its runner, or
by the first 40 characters of the gate's note. The reason stays within the prompt's 200
characters, and a `git push` stamp keeps its room. A deny shows only the deny.

From the third time `ask Bash(git commit*)` asks in one Claude Code session, the reason ends
once with the line that would stop it:
`· to stop asking: allow Bash(git commit*) in ~/.claude/cobot.rules`. cobot never writes the line;
you add it to your owner layer if you want. Only this row is ever offered, never an outward,
install, credential, agent-scoped or owner-written row, and not `git rebase`: its allow would
let every builder rebase with no prompt. The gate counts
asks per session in `~/.local/share/cobot/asks/` (rule texts and counts, no command text; files
older than a week are removed). It is never offered under agy: its payload names no agent, so
an owner `allow` there reaches every subagent.

`allow Bash(git commit*)` silences the lead's commits and no cobot agent's. Eight default rows
refuse `git commit` by agent name, `never Bash(git commit*) @<agent>`: the six builders, and
`@reader`, which covers the consultant, the learner, the auditor and the investigator. A `never` wins
over any allow, so a builder still reports its change and the lead commits it. An agent cobot
does not ship (`general-purpose`, one of your own) follows the plain row, and so your allow line.
Under Antigravity, `PostToolUse` on `invoke_subagent` maps each child `conversationId` to its
`TypeName` under `rootConversationId`, so these rows apply to mapped cobot subagents there too.
A child the map lacks still follows the plain rules: `self`, a `run_workflow` worker, a child
started through the `Subagents` array form, or one whose entry is gone. This is unit-tested and
has not run live under agy yet (`docs/harnesses.md`).

A builder cannot edit the spec it is judged by. Twelve default rows refuse the edit tools under
`.agent/specs/` by agent name, `never Edit(.agent/specs/*) @<builder>` and the same for `Write`,
for the six builders; `MultiEdit` and `NotebookEdit` follow them. The lead ticks the tasks, and
a builder reports what the spec gets wrong under `Open:`. Three limits:

- The pattern matches at any depth, so a builder is also refused on a fixture kept under a
  folder named `.agent/specs/` (`tests/fixtures/.agent/specs/x.md`). A `never` has no allow
  line: have the lead write those files.
- It is not a complete lock. A script that writes the file is refused for everyone, but a
  builder that copies or moves another file over the spec (`cp`, `mv`) is not stopped; the lead
  sees it in `git status`. Deleting the spec or restoring it from git is not stopped either.
- Applies under Claude Code and to mapped `invoke_subagent` builders under Antigravity.

`.agent/CONTEXT.md` is the lead's too, by prompt and not by a gate row. The lead writes it in
onboard, spec, build and wrap. Every builder's prompt says never to edit `.agent/`, and the two
language skills that say to record a command there (`lang-fallback`, `lang-terraform`) say the
lead records it from the builder's report.

The other verbs that make a commit ask for everyone, the lead included: `git revert`,
`git cherry-pick` and `git am`. The commit allow line does not cover them. `git merge` and
`git pull` stay silent. `git rebase --exec <command>` (and `-x`) runs the command it is given
after each commit, so it asks whatever allow line you hold, `allow Bash(git rebase*)` included;
the gate does not read that command.

A `never` Edit or Write row for a whole folder (`~/.gemini/config/*`) makes shell access to a
path inside it ask too. With a command substitution in the path, it asks only where the path
names the folder's last part with its `/`: `cp x "$(echo ~)/.gemini/config/hooks.json"` asks,
`cat "$(pwd)/README.md"` does not; a substitution that hides the whole folder is read like a
variable.

Two folders are spared for reads: cobot's own installed folder under Antigravity
(`~/.gemini/config/plugins/cobot`) and your own skills folder (`~/.agents/skills`). A command
made only of read-only programs (`ls`, `cat`, `head`, `tail`, `wc`, `stat`, `file`, `grep`,
`rg`, `find`, `test`, with `cd`, `echo`, `pwd`, `true` and `sort` beside them), holding no
variable and no substitution, reads them silently
(decision 47). A write there, a pipe into `xargs` or a loop, a wrapper before the reader
(`timeout 5 ls …`, `bash -c '…'`), an unquoted glob outside a path (`find … -name *.md`) and
the folders above it keep the ask.

The protected-file check reads a path the way the shell and the disk will
(.agent/specs/gate-residuals.md):

- without case for `never` and `ask` rows (a case-insensitive volume opens `.Claude/settings.json`
  as `.claude/settings.json`), and with the program word in lower case too (`GIT push --force`
  is denied); `allow` rows and arguments keep their case;
- `$HOME/` and `${HOME}/` as `~/`;
- in the folder a `cd` or `pushd` in the same command reaches, redirect targets included; after
  a `cd` the gate cannot follow, a word naming a protected file by its last part
  (`settings.json`, `hooks.json`) asks;
- through a symlink a bare glob reaches (`cat al*`), by listing the folder before the glob's
  first hole, at most 4 096 entries and 0.25 s per command;
- deleting a protected folder's parent below HOME (`rm -r ~/.gemini`, behind any wrapper or
  through a glob) asks, like moving it; a `cd` target, a move, a link or a deletion written as a
  glob is judged by the names the glob expands to;
- `~+` as the folder the command runs in; `~-` and `~1` (OLDPWD, the directory stack) ask;
- a deletion that takes a protected folder with it asks: `find` with `-delete`, `-exec`,
  `-execdir`, `-ok` or `-okdir` (its start paths), `gio trash|remove`, and deleting HOME or `/`;
- a folder an option names as the place a command writes (`tar -C`, `unzip -d`, `patch -d`,
  `git -C`, `--work-tree`, `--git-dir`) is checked the same way, and the command's relative words
  resolve in it (.agent/specs/gate-f33-f34.md);
- a command whose working folder is inside a `never` folder row asks once, naming the folder.

Known asks this costs: a protected file's name after any `cd` (`cd docs && tee settings.json`);
`git -C ~ …`, `git -C .. …` from a project directly in HOME, and `tar -C ~ …` (HOME holds
`~/.gemini`); `find ~ -exec … {} +` of any command; a `find -exec` or `fd -x`/`-X` body meets the
rows its command meets (`find … -exec rm -rf {} +` asks like `rm -rf`, `fd -Hx` included);
`busybox <applet>` is judged as the applet; runners whose command the gate does not read ask
like `xargs` (GNU `parallel` and its family, `watch`, `entr`, `watchexec`, `hyperfine`, `setsid`,
`taskset`, `chrt`, `unbuffer`, `strace`, `pkexec`, `run0`, `systemd-run`, `unshare`, `firejail`,
`script`, `tmux`, `screen`, `pueue`, `tsp`, `nq`, and spec gate-f63-f65's editors, debuggers and
launchers), reads such as `watch git status` included;
a glob over a folder of more than 4 096 entries; every command run inside a protected folder.

Where a file lands (spec gate-f56-f60):

- An option value is read in every form: `cp -t`/`--target-directory` (joined, `=`, a long
  prefix such as `--t=`), `curl -o`/`--output-dir`, `wget -O`/`-P`, `7z -o`, `cpio -D`, and a
  path joined to any short option (`sort -o~/x`).
- Each source of a copy is judged where it lands: `<target>/<basename>`, or the full path for
  `cp --parents` and `rsync -R`. This covers `cp`, `mv`, `ln`, `install`, `rsync`, `scp`,
  `docker`/`podman`/`kubectl cp`, `rclone`, `gio` and `git mv`. So `cp e/.claude.json ~/` asks.
- A download lands at `<folder>/<url name>`, in the working directory when it names no folder.
  Names the gate cannot know (`curl -J`, URL globbing, `wget -i`, `-r`) ask in a folder that holds
  the config dir. `curl -K`, `wget --config` and a `wget -e` that moves output ask.
- An extraction with no folder option lands in the working directory, and asks there when that
  is or holds the config dir. So does a session started in HOME (owner's choice). `tar -P`,
  `cpio -i` without `--no-absolute-filenames`, `unzip -:`, `7z -spf`, and `TAR_OPTIONS` or `UNZIP`
  set in the command ask.
- A config dir moved outside HOME keeps its folder protection. Moving a folder that holds the
  config dir is refused like removing it (`mv /home x`).
- The other writers are read the same way (F-61): `aria2c -d`/`-o`, `gh release|run download
  -D`/`-O` (server-chosen names ask in a folder that holds the config dir; `aria2c -i` and
  `--conf-path` ask), `sftp`, `pax -rw` and `ditto` copies, `jar x`, `ar x`, `unar`, `bsdunzip`,
  `bsdcpio`, `dpkg-deb -x` extractions, and decompression in place: `gunzip
  ~/.claude/cobot.rules.gz` lands at `~/.claude/cobot.rules` and is refused. `pax -r` asks
  everywhere, as `cpio -i` does.
- Taking the config dir away is refused like removing it (F-62): `tar --remove-files`, `zip -m`,
  `7z -sdel`, a recursive `gzip`/`zstd`, `rclone purge|delete`, a `mount` or FUSE mount over it,
  and a second name for a folder holding it (`ln -s ~ /tmp/h`, `cp -rs ~ x`, `mount --bind ~
  /mnt/h`). `chmod`, `chown`, `chgrp`, `setfacl` and `chattr` on it or a folder holding it ask,
  since the mode is not read (so `chmod 700 ~` asks). `bwrap` asks, as `unshare` and `firejail`
  do: the gate does not read the command it runs.
- A config dir reached through a symlink (`CLAUDE_CONFIG_DIR` set to a link, or `~/.claude`
  linked into a dotfiles folder) is protected at its real path too, and re-pointing a link above
  it (`ln -sfn x ~` with HOME a link) is refused. With that dotfiles layout, `git -C ~/dotfiles …`
  and copies into `~/dotfiles` are refused, as `git -C ~` is.
- A `cd` before the word gets the written-out path's decision: `cd ~/.claude && rm -r cobot`
  and `cd ~/.claude && tar -xf e.tar` are refused, as `rm -r ~/.claude/cobot` and `tar -C
  ~/.claude -xf e.tar` are, in both runtimes. The gate follows the latest `~` cd (a relative
  cd moves it; `cd -`, a variable, `popd` or a known folder ends it). Since the split words show
  neither quoting nor the shell's structure, `cd ~/.claude || rm -r cobot` and a quoted
  `cd "~/.claude" && …` are refused too, and `cd ~/.claude/cobot` alone is refused, as
  `ls ~/.claude/cobot` is.
- The walk follows `cd ~/x`, `cd $HOME/x` and a bare `cd` itself, so `cd ~/.claude && cp x
  cobot.rules` is refused and `cd ~/proj && make build` reads the Makefile there. After a `cd`
  the gate cannot follow (`cd "$X"`, `cd -`, `popd`), a relative word is not read by name any
  more (spec gate-reductions, B1); the folders a `~` cd reached still hold for cobot's owner
  files, a redirection included.

Not covered since 0.5.0 (spec gate-reductions, B1, ADR-0010 point 4): a word that is a whole
variable or substitution (`exit ${PIPESTATUS[0]}`, `cp x "${A[0]}"`), an assignment value
holding one (`PATH=$HOME/.cargo/bin:$PATH`), a glob whose literal part names no protected folder
(links listed on disk, `dotglob`), a quoted `~` (`cd "~/x"`, read as `$HOME/x`). A glob under a
literal protected folder (`~/.claude/*`) and a deleting or moving glob over one (`rm -rf ~/.*`)
still ask. Also not covered: a link reached after a second hole segment (`*/d*/key.txt`), an
inherited variable or run-time data standing for a whole protected path (F-59), a `CDPATH` set
only in your shell profile, a link created between the check and the run, archive members (the
gate never opens an archive), a client's own command language (`sftp -b`, `lftp -c`), sandboxes
other than `bwrap` (`firejail`, `proot`, `systemd-run`), `rar`, aria2c's hooks and RPC, `dpkg
--root`, a symlinked `~/.gemini` under agy, `busybox find`, and after a `cd` the gate cannot
follow, a word with no part named as the config dir (`mv . /tmp/x`, `mv shell-snapshots /tmp`).

A script that writes files is denied, whatever the host suggests: a Python script read from stdin
or `-c` whose code opens a file for writing, calls `write_text`, `write_bytes`, `shutil.copy`,
`shutil.move`, `os.replace` or `os.rename`; a Node, tsx, ts-node or Bun inline script that calls
an `fs` writer (`writeFile*`, `appendFile*`, `copyFile*`, `cp*`, `rename*`, `createWriteStream`)
on `fs`, `fsp`, `promises` or a `require("fs")` result; and `perl -i`. Edit and Write show you
the diff and meet the path rules; a script is opaque to both. A script that only reads keeps its
ask, and so does a write the pattern does not name (a destructured `writeFileSync`).

Code the gate cannot read asks (.agent/specs/gate-f57.md), in both runtimes:

- **Inline code in any option form.** Each interpreter family (`python`, `python3.N`, `pypy`;
  `node`, `tsx`; `perl`; `ruby`; `php`; `ts-node`; `bun`; `deno`) has its options in a table, so
  `node -p x`, `python3 -Sc x`, `perl -ne x`, `php -r x`, `deno eval x` and `bun -p x` ask, while
  `python3 s.py -c x` (the script's own argument) does not. After an option the table lacks, any
  later code option of the family asks. `perl -M` with an expression (`-M'lib qx(x)'`) asks;
  `-Mlib=lib` does not. `perl -c` asks: a syntax check runs `BEGIN` blocks.
- **Code on stdin.** A bare interpreter (`echo x | python3`), `-i`, `-` and a `/dev/` or `/proc/`
  operand ask; `--version` and the like do not.
- **A script outside the project.** `python3 /tmp/s.py`, `node ~/x.js`, `node -r /tmp/x.js s.js`
  and `awk -f /tmp/x.awk` ask, as `bash /tmp/s.sh` does: a file there never passed through Edit
  or Write. The project is the hook's working directory. A script in it stays silent, and so do
  cobot's own installed tools. Friction: a script under HOME outside the project asks.
- **`python -m`.** `timeit`, `code`, `pdb`, `cProfile`, `profile`, `trace`, `asyncio`,
  `_pyrepl`, `idlelib`, `IPython` and `runpy` ask; `python -m pip` is judged as `pip`; other
  modules stay silent.
- **Launchers.** `poetry run`, `pdm run`, `hatch run`, `conda run`, `mamba run` and `corepack
  <pm>` are judged by the command they run; `pipx run`, `pixi run`, `rye run`, `node --run`,
  `deno x` and `bun <script>` ask.
- **awk and sed.** `system()`, a command pipe, `getline` from a command, `@load` and gawk `-l`,
  and sed's `e` command and `e` flag ask; `print > "f"` and sed `w f` are write targets, so
  cobot's owner files are refused, and a computed target asks. `sed --sandbox` is silent.
- **The environment.** An exported name the command computes (`export $N=…`,
  `export NODE_{OPTIONS,X}=…`) asks, as it may be any start variable. The interpreter variables
  (`NODE_OPTIONS`, `PERL5OPT`, `RUBYOPT`, `PYTHONSTARTUP`, `PYTHONHOME`, …) are not read since
  0.5.0: they load a program the session runs, which the gate never reads (ADR-0010 point 3).

Not covered: a script copied, linked or fetched into the project earlier (`curl -o d.py u &&
python3 d.py`); a module planted inside the project (`ruby -r json` with a planted `json.rb`);
other interpreters (`lua`, `Rscript`, `osascript`, `julia`); an interpreter copied under
another name. Editors and debuggers are covered below (spec gate-f63-f65); loader variables
and search paths are not read (spec gate-reductions).

Claude Code started from Bash (.agent/specs/gate-f58.md), in both runtimes:

- **Cobot's plugin stays.** `claude plugin disable cobot`, `disable --all`, `uninstall cobot`,
  `remove cobot` and removing cobot's marketplace are refused, as agy's twins are. The install
  alias `i`, `update`, `init`, `eval --trust-plugin`, `prune`, `configure --values-stdin`, any
  `disable`, a marketplace removed or refreshed, and `tag --push` ask.
- **A nested session the gate may not govern asks.** Claude Code's options are read from the
  binary's own table (2.1.311 and 2.1.331, hidden options included). Since 2.1.352 the binary no
  longer shows that table, so the gate follows what `claude --help` and `claude agents --help`
  document, compared on the CI pin by `scripts/claude-options.py`; an option it does not know
  asks:
  - the options that switch the hooks off ask, wherever they sit: `--bare`, `--safe-mode`,
    `--restricted`, and `--setting-sources` without both `user` and `project`;
  - so do settings, a permission answerer or code from outside the session
    (`--managed-settings`, `--project-config-root`, `--permission-prompt-tool`, `--sdk-url`,
    `--channels`, `--plugin-url`);
  - so does a session past your prompts: `--dangerously-skip-permissions`,
    `--permission-mode bypassPermissions|auto|dontAsk`, `--agents` with such a mode, and
    `--add-dir` on HOME, its parents, the config dir or a `.claude` folder;
  - so does a session elsewhere (`--cloud`, `--remote-control`, `--teleport`, `--desktop`,
    `ultrareview`), and any option the table lacks.

  `claude -p x`, `--allowedTools`, `--model`, `--max-turns` and `--permission-mode plan` stay
  silent: the gate governs that session too. The `agents` subcommand is read the same way.
- **The variables.** Setting `CLAUDE_CONFIG_DIR`, `CLAUDE_ENV_FILE` or any `CLAUDE_CODE_*` name in
  the command asks (`CLAUDE_CODE_SIMPLE=1` is `--bare`). Friction: `CLAUDE_CODE_USE_VERTEX=1
  claude` asks, and so does a command that only names a start variable as text.
- **Launchers.** `volta run`, `asdf exec`, `fnm exec`, `nodenv exec`, `nvm exec|run` and `n exec`
  are judged by the command they run; `pnpx`, `dx`, `uv tool run` and `npm explore` ask. A path
  ending in `@anthropic-ai/claude-code/cli.js` is read as `claude`.
- **Claude Code changing itself.** `claude install`, `update`, `upgrade`, `purge`, `import`,
  `auto-mode reset` and `setup-token` ask, and so do `claude auth login`, `auth logout`, and `rm`
  with `--discard-unpushed` or `--force-remove-worktree`. Help stays silent: `-h` or `--help` as the
  first word after the subcommand (`claude update --help`), and anywhere after `auth`, `rm` and
  `auto-mode`.
- **Where Claude Code's traffic goes.** Setting an API endpoint asks:
  - `ANTHROPIC_BASE_URL`, and the Bedrock, Bedrock Mantle, Vertex, Foundry, AWS and Google Cloud
    `_BASE_URL` variants;
  - `ANTHROPIC_UNIX_SOCKET`, `ANTHROPIC_CONFIG_DIR`, `ANTHROPIC_PROFILE`,
    `ANTHROPIC_FOUNDRY_RESOURCE` and `ANTHROPIC_VERTEX_PROJECT_ID`;
  - the TLS trust a proxy needs to read the traffic: `NODE_EXTRA_CA_CERTS` and
    `NODE_TLS_REJECT_UNAUTHORIZED`.

  `HTTPS_PROXY` alone stays silent: it is set daily, and the proxy sees only TLS it cannot read.

Not covered, accepted by the owner: a copy or link of the binary or of `cli.js` under another
name (the gate reads names, not files); a start variable already in the gate's own environment.
Also not covered: `AWS_ENDPOINT_URL*` (set daily for local AWS work).

Editors, debuggers and newlines (.agent/specs/gate-f63-f65.md), in
both runtimes:

- **Newlines are read as bash reads them.** A quoted newline stays in its word, and an escaped
  backslash before a newline ends the line: `echo a\\<newline>rm -rf /` is refused, as
  `rm -rf /` is. In double quotes, `\$` and `` \` `` are `$` and `` ` ``, so a `bash -c` string
  reaches its reader as bash passes it. A Makefile recipe line ending in `\\` ends there.
- **Editors, debuggers, profilers and launchers ask on every run.** These run commands from
  their options, their stdin, a project file they read (`.exrc`, `.gdbinit`, `.dir-locals.el`)
  or a program they are given:
  - the vi family, emacs, `ed`, `nano`, `micro`, `hx`, `kak`, and Debian's `editor`,
    `sensible-editor` and `vipe`;
  - `gdb`, `lldb`, `dlv`, `jdb`, `r2` and `rizin`, and `frida`;
  - `valgrind`, `ltrace`, `perf`, `rr`, `bpftrace`, and glibc's `sotruss`, `xtrace` and
    `memusage`;
  - `fakeroot`, `eatmydata`, `nsenter`, `setpriv`, `prlimit`, `xvfb-run`, `ssh-agent`,
    `torsocks`, `proxychains`, `faketime`, `numactl`, `ifne`, `trickle`, `cpulimit`, `cgexec`,
    `systemd-inhibit`, `runuser`, `sg` and `capsh`;
  - the dynamic loader run by path.

  Versioned names count (`vim.basic`, `lldb-18`, `perf_6.12`). `--version` or `--help` alone
  stays silent, and so do `perf list` and `perf report` without `--objdump`. A launcher's inner
  deny becomes an ask (`valgrind rm -rf /`), as with `strace`. Friction: a project script named
  `./editor` asks.
- **Loader variables and search paths are not read** (spec gate-reductions, B2; owner's answer
  2026-12-02). `LD_PRELOAD`, `DYLD_*`, the JVM, .NET, Lua, Erlang and module-folder names,
  `PERF_CONFIG`, `PYTHONPATH`, `LD_LIBRARY_PATH`, `NODE_PATH` and the other search paths load a
  library or a module into a program the session runs, and `./x` or `python3 x.py` already run
  unread. Still read: `BASH_ENV`, `ZDOTDIR`, `HOME`, `XDG_CONFIG_HOME`, `CURL_HOME`, `WGETRC`,
  `PS4`, `SHELLOPTS`, `BASHOPTS`, `PROMPT_COMMAND`, `TAR_OPTIONS`, `UNZIP`, the `GIT_*` command
  and config names, `LESSOPEN`, `CLAUDE_*`, `COBOT_*` and `ANTHROPIC_*`.
- **Command variables and `git -c` ask.**
  - `git -c` or `--config-env` with a key whose value git runs (`core.fsmonitor`,
    `core.sshCommand`, `core.hooksPath`) asks, as `git config` does. So does
    `--exec-path=<dir>`.
  - So do `GIT_SSH_COMMAND`, `GIT_SSH`, `GIT_PROXY_COMMAND`, `GIT_EXEC_PATH`, `GIT_ASKPASS`,
    `SSH_ASKPASS`, `GIT_EXTERNAL_DIFF`, `GIT_TEMPLATE_DIR`, the `GIT_CONFIG_*` variables,
    `LESSOPEN` and `LESSCLOSE`.
  - `EDITOR`, `VISUAL`, `GIT_EDITOR` and `GIT_SEQUENCE_EDITOR` ask unless set to nothing, `true`,
    `:` or `cat`.
  - Pagers are left out (`GIT_PAGER`, `PAGER`, `core.pager`), because no pager runs without a
    terminal.
- **Claude Code 2.1.331.** `--managed-settings-in-initialize`, `--initialize-fields` and
  `--routine` ask wherever they sit, value slots included. `--trusted-folder`, the gateway
  options, `--web` and `--discard` ask with their own reasons. `--max-cost` stays silent.
- **Claude Code 2.1.352.** `claude accept-program` followed by any word asks: it lets Claude
  Code run a copy of `git`, `gh` or `bwrap` that it set aside because a command may have put it
  there, and Claude Code says to run it in your own terminal. Alone, it lists and stays silent.
  `--allow-account-switch` asks with its own reason: it continues another account's session
  under the current sign-in.
- **Within the hook's time limit.** A command over 32768 characters is refused without being
  read. Under Claude Code, the hook refuses once 7 s pass since its process began, below its
  10 s timeout, past which Claude Code runs the call with no decision. Both say to split the
  command; a deny, not an ask, so padding never turns a `never` row into a prompt. Under agy,
  `gate-agy.sh` denies at `COBOT_GATE_DEADLINE`.

Not covered: an inherited loader variable or `GLOBIGNORE` (the F-59 class); build-tool variables
(`GOFLAGS`, `RUSTC_WRAPPER`, `MAVEN_OPTS`), since a build runs repository code already;
another repository's config (`git -C /tmp/x status`); a whole-folder read or copy reaching
`.mcp.json` (`grep -r x .`, `cp -r x/. .`); a git verb's own options (`git clone -c`,
`--upload-pack`) and `rsync -e`, F-72; a pager variable under agy, whose `run_command` gives the
command a terminal (agy 1.5.22, with `PAGER=cat` and `GIT_PAGER=cat` set), F-71.

Anchor a Bash pattern on the command word (`cobot-memory learn *--promote*`, not
`*cobot-memory learn*`): text a command substitution produces can be anything, so a pattern
that starts with `*` could match any command holding one, and every such command then asks.

Braces and globs (.agent/specs/gate-expansion.md): the gate expands braces as bash does, so a rule
matches the words bash runs (`cargo {publish,}` is `cargo publish`); more than 256 built words
ask. A glob (`*`, `?`, `[…]`) is a hole for file names: in the command word or a CLI's verb it
asks, elsewhere it asks only when a `never` or `ask` row could match. Under an agent scope a glob
counts for the read list only when anchored by literal text (`./*.py`, `src/*`,
`--include=*.py`); a bare `*.py` could expand to an option and asks. Known asks this costs: any
glob after an interpreter (`python3 -m pytest tests/*`, `node --test test/*.js`), and for
`python`/`python3` also the anchored promote rows; `terragrunt` with any glob; a glob read by a
shell or a runner resolved by name (`bash scripts/*.sh`, `npm test -- src/*`, `make test
FILES=src/*`), by `npm exec`, `toolbox`, `distrobox` or `nix-shell --run`, or by a runner's own
options (`uv run --with * …`); `ls ~/.claude/*` (the protected files); `kubectl get pods x*`
under an agent scope; a glob after a builtin that evaluates names or arithmetic (`let`,
`unset`, `read`, `declare`, `export`, `local`, `mapfile`, `printf -v`, `test -v`: a file named
`a[$(…)]` would run), and `cat **` anywhere (`globstar` may be on); `[[ $x == @(a|b) ]]` and
`if !(grep -q x f)` (extended-glob syntax); a word mixing braces and brackets; `echo {1..300}`.

Options before the verb (.agent/specs/gate-findings.md): `never` and `ask` rows also match
each place the verb could start past the options before it, so `npm --registry x publish` and
`cargo +nightly -vv publish` match `never Bash(npm publish*)` and `never Bash(cargo publish*)`;
an `allow` matches only the canonical form. The gate knows the value options of `git`, `cargo`,
`npm`, `pnpm`, `uv`, `kubectl`, `helm` and a few more; after an option it does not know, the
next word is read both as the verb and as that option's value. Known cost: an unknown option
whose value is a ruled verb reads as that verb (`npm --zz publish test` is denied, and an owner
`allow` cannot lift a `never`). A runner behind such an option (`uv -q run …`, `pnpm -r build`,
`npm --prefix web test`) asks, a prompt on common monorepo commands that the form without the
option avoids. `npm` verbs are read as npm reads them (an alias or a unique prefix: `npm publ`
is `npm publish`), `pnpm recursive <verb>` as `pnpm <verb>`, and `git -c alias.…` asks (the
verb is an alias the line defines). The forge CLIs' built-in aliases are read as their commands
(`gh pr new` is `gh pr create`, `gh secret remove` is `gh secret delete`, `glab mr new`, `tea r
c`). Options before a `gh` or `glab` group or verb are read as cobra reads them, every way a
value option could take the next word (`gh release --title x create v1` is `gh release create`;
`-R`/`--repo` are known to take one). A top-level `gh` word gh does not know is a user alias or
an extension, so it asks, and so do `gh alias set` and `gh alias import`. An escaped or quoted
`;` (`find … -exec x \;`) is a word, not a separator.

`git config` is read into one canonical form, `git config <scope> <read|write> [exec] <key>
<value>`, where a file scope keeps its path (`--file <path>`). It reads either syntax
(`git config --global user.name x`, `git config set --global user.name x`) in any option order,
with options abbreviated as git allows (`--glob`) and short options clustered (`-zf <file>`).
Reads stay silent, and so do local writes of a plain key (`git config user.email x`,
`git config alias.st status`). A write asks when it outlives the repository's own config:

- **Scope:** a `--global`, `--system` or `--file` write, including one moved there by a
  `GIT_CONFIG`, `GIT_CONFIG_GLOBAL`, `GIT_CONFIG_SYSTEM`, `GIT_DIR` or `GIT_COMMON_DIR` prefix,
  or by `git --git-dir=…`.
- **Keys that run code (`exec`):** a key whose value git runs or follows later (`core.hooksPath`,
  `core.fsmonitor`, `core.sshCommand`, any `*.cmd`, `*.command`, `*.program`, `*.helper`,
  `*.driver`, `*.textconv`, `*.path`, `*.editor` or `*.pager`, `filter.*`, `url.*.insteadOf`,
  `remote.*.url`, `protocol.allow`, `init.templateDir`, and more).
- **Aliases:** any alias except one read-only verb alone (`status`, `log`, `diff`, `show`,
  `blame`, `shortlog`, `describe`). An alias of `config --global` writes what the rows ask for,
  and one of `push --force` runs what they deny.
- **Edits and renames:** `--edit` and `--rename-section`.
- **Unreadable words:** a key or alias value the gate cannot read (`$k`), or an option it does
  not know.

`export`, `declare`, `typeset` or `local` of those variables asks too, and so do `set -a` and
`set -o allexport`, which export every later assignment. `git submodule foreach` asks: it runs a
shell command in each submodule. To allow a form, name the canonical one:
`allow Bash(git config --global write user.email *)`, or
`allow Bash(git config --file .gitmodules write submodule.*)`.

Outward and account commands ask: changes to the forge account (`gh auth login`, `setup-git`,
`switch`), repository settings (`gh repo create|edit|archive`, secrets, variables, labels), CI
(`gh workflow run`, `gh run rerun|cancel`), issues and PRs (`edit`, `close`, `transfer`),
releases and gists, keys, and the machine's tool configuration (`rustup update|default`, its
`toolchain`, `target`, `component`, `override` and `self` verbs, `gcloud config set|unset`,
npm, pnpm, yarn and pip registry and account config, `docker logout`). Reads such as
`rustup toolchain list` or `gh secret list` stay silent.

Forge deletions are refused in every layer, for `gh`, `glab`, `gt` and `tea` alike: releases,
secrets, variables, labels, caches, runs, gists, keys, issues, merge requests, pipelines and
deploy keys, with or without `-R`. `cobot-rules sync` renders them in `permissions.deny`.

Commands that print a credential into the transcript ask, or are refused where the line says
so. The claim covers these named printers, not every way a secret can be printed:

- `gh auth token`, and `gh auth status` or `glab auth status` showing the token (`-t`,
  `--show-token`, in a cluster too);
- `glab config get token`;
- `gcloud auth print-access-token` and `print-identity-token` (also under `application-default`),
  `gcloud config config-helper` and `gcloud secrets versions access` (refused);
- `git credential fill`, `git credential-<helper> get` and `docker-credential-* get`;
- `ot-ctl dataset active` or `pending` (plain or `-x`), `ot-ctl dataset tlvs`, `ot-ctl networkkey`
  and `ot-ctl pskc`, which print or set a Thread network's keys (`dataset active -ns` redacts them
  and stays silent), and `esphome` with `--show-secrets` on any subcommand (`python3 -m esphome` too);
- `kubectl config view --raw` or `--flatten`, `kubectl get secret` with an output that prints its
  data (`yaml`, `kyaml`, `json`, `jsonpath`, `go-template`, `custom-columns`, in any case, or
  `--template`), and `kubectl get --raw` of a secrets path (refused);
- `npm token list`.

An owner `allow` line lifts one asked form (`allow Bash(gh auth token*)`); a refused one stays
refused. A gcloud command is read
without its release track and the flags between its words (`gcloud beta secrets --project p
versions access`), so these rows and the read lists see its command words.

Text the agent writes into a file through the shell is refused, wherever the file is, with the
reason to use Edit or Write instead: their diff is what you review.

- **Refused:** a here-document, a here-string, or an `echo`, `printf`, `jq -n` or
  `awk 'BEGIN{…}'` stage whose text reaches a file through pass-through stages only (`cat`, `tee`,
  `dd`, `sponge`, `tr`, `sed`, `base64`, `xxd`, `head`, `tail`, `sort`, `uniq`, `cut`, `envsubst`),
  by a `>`, `>>` or `&>` redirection, `tee`, `dd of=`, `sponge`, `sort -o`, or `cp`/`install`
  from standard input. Also refused: `patch`, `git apply`, `ed` and `ex` fed such text, and the
  in-place editors `sed -i`, `awk -i inplace`, `ruby -i` and `yq -i`.
- **Asks** (an owner `allow` on the writing command lifts it): a write the gate cannot trace for
  certain, in a command that holds such text. That covers a stage that is not a pass-through
  before the write (`ssh h <<EOF > out`), a write owned by a group, subshell or loop
  (`{ echo a; } > f`), an `exec` redirection, a function defined in the command, and a group or
  `bash -c` body the text feeds.
- **Silent:** command output to a file (`cargo metadata > m.json`, `make | tee log`, and an
  `echo` or here-string of expansions alone, such as `echo "$(git rev-parse HEAD)" > f`), and
  text to `/dev/null`, `/dev/tty`, or `/dev/stdout`, `/dev/stderr`, `/dev/fd/1` and `/dev/fd/2`
  while they still reach the terminal. Redirections are read in order, so `2>f >&2` writes `f`.
  Any other device path, `/dev/tcp/…` included, is a file. An expansion of text the command
  wrote (`x=a; echo "$x" > f`, `echo "$(printf a)" > f`) is literal text.
- **Not claimed:** sed's `w` command, `split` and `csplit`, and sources the gate does not name.

A `never` row that only an unknown option before a `gh` or `glab` verb reaches asks instead of
denying: in `gh issue --label delete list` the word `delete` may be the label's value, and in
`gh release --title x create v1` the word `create` may be the verb. No `allow` lifts that ask.
Known options and attached values (`-R o/r`, `--notes=x`, `-tx`) are read for certain, so
`gh release -R o/r delete v1` is still refused. `gh pr merge --delete-branch` asks like any
merge; the branch deletion is not refused.

`${…}` and `$"…"`: a variable is a hole read by how the command sets it (spec gate-f55):

- **Put in:** one literal assignment at the top of the list, before its use. `X=publish; cargo $X`
  is denied. A `for` list is put in word by word.
- **Alternatives:** `${x:-word}`, `${x:+word}` and `${x:=word}` are the value or the word, each
  judged, so `cargo ${x:-publish}` is denied.
- **Full hole, a path word that is never spared:**
  - other operators (`${x#pat}`, `${x@Q}`), `${!x}`, `${a[0]}` and `$_`;
  - a positional after `set`, `shift` or a function;
  - a second or nested assignment;
  - every variable of a runner body or a `sh -c` string.
- **Spared as a whole word, like `$(…)` (F-59):** an inherited name, or run-time data (`read`,
  `mapfile`, a loop over `$(…)`). Glued to path text it is a hole, so `cp x ~/.claude/$X` asks.
- **Text:** `${#x}`, `$?`, `$$`, `$#`, and `$HOME` and `$PWD`, which the gate puts in itself. A
  command that assigns HOME or PWD adds that reading.

A locale string `$"…"` is a hole whose known value is its untranslated text, so `cargo
$"publish"` is denied.

The files a later Bash call sources are sealed, the start files ask, and so do the variables
that point a program at a file:

- `~/.claude/shell-snapshots/*` and `~/.claude/session-env/*` (with the moved config dir's
  twins) are refused to scripts and the file tools.
- The shell start files ask: bash, zsh (with `ZDOTDIR`'s twins), fish, nushell,
  `environment.d`, `~/.pam_environment`, `~/.inputrc` and `~/.ssh/rc`. So do `~/.curlrc` and
  `~/.wgetrc`.
- Setting `BASH_ENV`, `ZDOTDIR`, `HOME`, `XDG_CONFIG_HOME`, `CURL_HOME`, `WGETRC`, `PS4`,
  `SHELLOPTS`, `BASHOPTS`, `PROMPT_COMMAND` or an exported function asks, and so does `ENV`
  with a shell.

Precedence: `never` in any layer wins; a prompt-only ask (`terraform`, `tofu` and `terragrunt`
`apply` and `destroy`, `git rebase --exec`) asks whatever else matches; an `allow` from the owner
layer (or an agent-scoped one from the default layer) silences the gate; `ask` prompts; otherwise
the host's own permissions decide. One exception keeps the read-only agents read-only: an
agent-scoped ask (`ask Bash(*) @reader`) is lifted only by an allow that names an agent. Your
`allow Bash(git push*)` silences the lead and the builders, and the consultant, the learner, the
auditor and the investigator still ask; the reason then says
`an owner allow matches but lacks @consultant or @learner`. Write `allow Bash(pytest*) @consultant`
to open a command to the consultant, the auditor and the investigator (`@learner` for the
learner, `@reader` for all four at once). Name the command that runs: where the gate
reads a runner (`make test` with a Makefile, `npm test`, `uv run pytest`), the line must match
what the runner runs, not the runner. A command of theirs that holds a substitution, a
redirection or a variable assignment before it asks whatever the line says. For MCP tools, an owner or project `ask` also outranks a read and the
host's UI tools, which are otherwise silent. Under Claude Code the gate emits `allow` only for a
command a session grant covers (below); under agy it answers `allow` meaning no opinion, `ask`
(session-cacheable via *Always Allow*, prefix-keyed and inherited by subagents) only for
repository-local task runners (`make`, `just`, `task`, `npm|pnpm|yarn|bun run`, `mise run`,
`cargo xtask`, `uv run`), `force_ask` for `git commit|rebase|init`, external-code runners (`npx`,
`uvx`, `bunx`, `pnpm|yarn dlx`, `bun x`), package additions, `docker|podman run`, a runner
behind a variable that runs other code (`GIT_EDITOR=…`, `BASH_ENV=…`) or under an `ask` of
yours, and all other asks, `deny` for hard `never` rules, and never `auto_approve`.

### Session grants

For a lab or a demo, you can let the main thread run one kind of write on one named target for
the rest of a Claude Code session, without a prompt for each. Kinds: `gcloud` and
`gcloud-delete` (target: a project id), `kubectl`, `kubectl-delete`, `helm` and
`helm-uninstall` (target: a context name).

- One write simply asks. Before several writes on one target, the model runs
  `cobot-rules grant <kind> --target <t>` without a question first: the gate asks you about
  that command, your approval is the grant, and a rejection leaves each command asking (Claude
  Code then stops the turn: say how to go on). A rule cannot lift that ask, and
  a subagent or an agy session is denied. The grant is recorded only where Claude Code sets
  `CLAUDE_CODE_SESSION_ATTENDED=1` (the interactive CLI and the desktop app), so a headless
  session never holds one.
- A covered command is a plain one (no pipe, `&&`, substitution or assignment) in the groups,
  verbs and options `expert-gcp` and `expert-kubernetes` list, naming its target flag once. Its
  reason reads `cobot grant: <kind> on <target> (cobot-rules grant --revoke)`. Anything else
  asks as before; a `never` row stays denied.
- Your settings still win: a `permissions.ask` or `deny` line in `settings.json` that matches
  the command keeps asking or denying under a grant.
- `cobot-rules grant --list` shows the session's grants and the commands run under them;
  `--revoke [<kind> --target <t>]` ends one or all. A grant expires after 12 hours, and the
  file is removed when the session ends.
- Terraform is never granted: each `apply` and `destroy` asks, and no `allow` line silences it.

`/cobot:rules check "<command>"` dry-runs the gate, `explain` names every matching rule, and
`sync [--runtime claude|agy]` renders the hard wall (`permissions.deny`, agy `ask` dev commands,
and owner `allow` lines) for you to apply to `settings.json` yourself.

## MCP servers you register

cobot ships no MCP server and no credentials; you register a server at user scope and the gate
judges its tools.

- **Google Stitch** for `expert-ui` (decision 27):
  `claude mcp add stitch --transport http https://stitch.googleapis.com/mcp --header "X-Goog-Api-Key: …" -s user`.
  Generate and edit tools ask, list and get tools are silent.
- **Google Cloud remote MCP servers** (`https://<service>.googleapis.com/mcp`) for
  `expert-gcp`, an opt-in per repository (decision 37). The first Google Cloud work asks once
  whether to use them and writes `gcp-mcp: yes` or `gcp-mcp: no` into CONTEXT.md's header; edit
  the line to change it. On yes, the agent prints the setup and you run it: the APIs, the
  `roles/mcp.toolUser` binding, a read-only guard (the IAM deny policy with an organisation or
  folder, else a second identity on viewer roles), a Desktop OAuth client, then one line per
  server, registered once for every folder:
  `claude mcp add --transport http --client-id … --client-secret --callback-port 8765 -H "x-goog-user-project: <project>" -s user gcp-logging https://logging.googleapis.com/mcp`,
  and `/mcp` → Authenticate from the CLI. Under a `gcp-*` name, read tools are silent,
  write tools with a known verb (`create_`, `delete_`, `apply_`, …) are refused (`never`) and any
  other tool asks; under any other name, every tool that is not a read asks. The Google Cloud
  CLI server (`run_gcloud_command`, `run_bq_command`) is refused under any name, a claude.ai
  connector is not supported, and no session grant reaches an MCP tool. `claude mcp add`,
  `remove`, `reset-project-choices`, `claude --mcp-config` and `--settings`, an Edit or Write of
  `~/.claude.json` or `.mcp.json`, and a shell word naming either file (`cp`, `tee`, a
  redirection, `curl -o`) ask; a glob that only could name them does not.
  `cobot-memory check` warns on a `gcp-mcp:` value other than yes or no, a second line or one
  below the header, and on a repository `.mcp.json` declaring `gcp-*` or the Cloud CLI URL.
  The full setup, including the SSH tunnel for a remote host, is in
  `plugins/cobot/skills/expert-gcp/references/mcp.md`.

## Home Assistant

`hass-cli` reads its server and token from the environment: set `HASS_SERVER` and `HASS_TOKEN`
in your shell profile, or from a secret manager, before the session (decision 36). The gate then
judges it like this:

- refused: `--token`, `--supervisor-token` or `--password` on the command line, and any command
  that sets `HASS_TOKEN`, `HASSIO_TOKEN`, `HASS_SUPERVISOR_TOKEN`, `HASS_PASSWORD` or their
  `HOMEASSISTANT_` fallbacks (an assignment, `export`, `read`, `printf -v`, `for`), whatever the
  value: set them in your own shell before the session;
- asked: every write verb (`service call`, `state edit|delete|toggle|turn_on|turn_off`,
  `event fire`, `raw post|ws`, entity, device, area and integration writes), the whole `ha`
  Supervisor group, `discover`, `map`, `-s`/`--server` and `-x`/`--insecure` (in any short
  cluster too), `--debug`, `HASS_SERVER` set in a command, and a command that expands or prints
  a token variable (`echo $HASS_TOKEN`, `printenv HASS_TOKEN`);
- silent: the other reads, in the main thread only. No read-only agent has `hass-cli`.

A long-lived token acts with its user's full rights: a non-admin user's token is enough to read.
The consultant, learner, auditor and investigator are refused a command that would print
`secrets.yaml`, a `.storage/` file, or ESPHome's build tree or dashboard key (`.esphome/build/`,
`.esphome/esphome.json`): naming it (a glob after a secret folder too), a `<` redirect, a
recursive `grep`, `rg` (`--hidden` for a hidden folder), `semgrep` or verbose unredacted
`gitleaks` over a tree holding one (exclude it: `--exclude=secrets.yaml --exclude-dir=.storage
--exclude-dir=build --exclude=esphome.json`, `-g '!secrets.yaml' -g '!.storage'
-g '!**/.esphome/build' -g '!**/.esphome/esphome.json'`), a history printer (`git log -p`,
`git show`, `git diff`, `git grep`) in a repository that tracks or tracked one unless a pathspec
excludes it (`-- . ':!*secrets.yaml' ':!*.storage/*' ':!*.esphome/*'`), or a `curl` `file:` URL; they are refused any expansion of a token variable. The Read tool is not gated, so the
consult's procedure carries the rule there.

## Reverse engineering

`/cobot:reverse` works in four layers (decision 38, R-10). The gate holds each one:

- **Inspect**, silent for `cobot:investigator` only (`@investigator` rows): `strings`, `xxd`,
  `hexdump`, `od`, `readelf`, `objdump`, `nm`, `rz-bin`, `rz-hash`, `binwalk`, `tshark` and
  `sigrok-cli`, each under an allowlist of options (`_cobot_inspect.py`). An option outside it
  asks: an abbreviation, a cluster with an unknown letter, a `@file`, `xxd -r` or a second `xxd`
  operand, an `rz-bin` URI (`http://`, `gdb://`), `binwalk -e|-M|-c|-d`, `tshark` without `-r`
  or with `-X`, `-o`, `-C`, `-w`, `-N` or `-z`, `sigrok-cli` without `-i` or with `-d`,
  `--scan`, `-o` or `--config`. `rizin` (a command language) always asks. The consultant and the
  auditor keep asking for all of them, and these readers are refused Home Assistant's
  `secrets.yaml` and `.storage/` as `cat` is.
- **Run**, asked: `qemu-*`, `frida*`, `analyzeHeadless`, `unblob`, `binwalk`, every podman
  spelling that starts or enters a container (`podman run|create|start|exec`, the `container`
  forms, `kube play`, `machine ssh`, `network create`, after any global option), `buildah run`,
  `virsh`, `virt-install` and `vagrant`; `podman restart|attach`, `podman pod start|restart`,
  `podman compose`, `podman-compose`, `docker container run|create`, `nerdctl`, `systemd-nspawn`, `proot`, `runc` and `crun`; `gdb`, `gdbserver` and `frida` were
  already opaque. A program, a script an interpreter runs (a shell, Python, Perl, Node, Lua,
  Ruby, PHP), a `find -exec` over one, or a `chmod` that sets an execute bit (`-R` on the folder
  too) under a capture or backup folder, or inside an extraction (`squashfs-root/`,
  `squashfs-root-0/`, `*.extracted/`, `extractions/`, `*_extract/`), asks, and no allow answers
  it; a relative program after a `cd` or `pushd` into one counts. A sandbox run's ask names what
  weakens it: `--privileged`, `--cap-add`, a host namespace, `--userns=host|keep-id`,
  `label=disable`, `seccomp`, `apparmor` or `systempaths=unconfined`, a mount of `/`, the home
  folder or a socket. `QEMU_*`, `WIRESHARK_*`, `RZ_*` and `SIGROKDECODE_DIR` set in a command
  ask.
- **Intercept**, asked: `tshark` (a recording too, on the main thread), `dumpcap`, `tcpdump`,
  `mitmproxy`, `mitmdump`, `mitmweb`, `nmap` and `sigrok-cli`.
- **Device**, asked on every form, with no allow and no grant kind (decision 34 unchanged):
  `esptool` (`esptool.py`, `python* -m esptool`, `-mesptool`, `pipx run`, `uvx`, `uv tool run`,
  `pio pkg exec`), `adb` but `devices` and `version`, `fastboot`, `flashrom`, `dfu-util`,
  `avrdude`, `openocd`, `st-flash`, `pyocd`, `probe-rs`, `stm32flash`, `minipro`,
  `mosquitto_pub`, `mosquitto_sub`, `mosquitto_rr`, `espota`, `pio -t upload|program`,
  `pio device monitor`, `idf.py` flash, monitor and erase targets, `arduino-cli upload`,
  `esphome upload|run|logs|rename|update-all|clean-mqtt|discover` (`python3 -m esphome` too),
  `aioesphomeapi-logs`; any program, a
  redirection included, that names a serial port, a block device or a USB or HID node
  (`/dev/tty*`, `/dev/sd*`, `/dev/mmcblk*`, `/dev/bus/usb`; `ls`, `stat` and `udevadm` only name
  it); bash's `/dev/tcp` and `nc`, `telnet`, `socat`, `tftp` and `coap-client` to a private or
  `.local` host (decimal, hex and IPv6 spellings too); `curl`, `wget` and httpie sending a body, a
  file or a writing method to one; `scp` and `rsync` to or from one (`user@host:path`,
  `host:path`, `host::module`, `rsync://`, or a `-J`/`ProxyJump` jump host, in any position),
  while a local copy or a copy to a public host stays as it is; and `--device`, `keep-groups` or
  a `/dev` mount on a sandbox run.
- **Irreversible**, refused in every scope: `espefuse` but `summary` and `dump`, `espsecure`,
  `esptool write_mem`, `fastboot oem lock|relock` and `flashing lock`, `idf.py efuse-*` writes,
  behind any launcher (the strictest tool a `uvx --from esptool espefuse …` line names wins). The
  lead prints them with their declaration for your own terminal.

`WebFetch` is governed by `WebFetch(<url glob>)` rows only; the default asks for
`cobot:investigator` (`ask WebFetch(*) @investigator`), and so does the investigator's `curl`
or `wget` in any form, so a probe holding decoded plaintext cannot send it out unasked. The
consultant's and the auditor's `curl -s` stay silent, and your main thread's fetches stay
ungoverned. A probe report's `Grade:` or `Acted:` header ends its `Checks:` in any markdown
form (bold, a heading, a list, any case). A write under `.agent/reverse/` whose text holds a
credential is refused at write time with the reverse patterns (key-named values at any length,
after a prefix such as `mqtt_` or inside JSON quotes, HTTP Basic, cookies, Wi-Fi passphrases);
`<redacted>` passes.

## Cloud read lists

The security sweep's `cobot:auditor` and the debug path's `cobot:investigator` read with the
consultant's list: every `@consultant` and `@reader` row applies to them, and to no other agent
name (an agent of your own called `auditor` or `investigator` keeps no scope). The investigator
alone also gets the `@investigator` inspect rows (*Reverse engineering*). A session grant never
reaches them, and neither does an owner `allow` without an agent scope (*Precedence*, above).

For the read-only agents (consultant, learner, auditor, investigator), `gcloud … list|describe`,
`kubectl get|describe|logs|diff`, `helm template|lint`, `kustomize build`, `kubeconform` and
`istioctl analyze|proxy-status` are silent like `gh api repos/*`. A command that could run
repository content (an environment assignment, `git -c`, `--kubeconfig`, `--post-renderer`,
`--enable-exec`) asks instead, and `kubectl get secret` is denied for them (decision 28,
ADR-0006). These ask too (decision 35):

- an output that prints field values: `kubectl get` with `-o` or `--output` other than `wide` or
  `name` (`-oyaml`, `-o=json`, `-Ao jsonpath=…`), `--template` or `--raw`;
- a read that never ends: `kubectl logs -f|--follow`, `kubectl get|events -w|--watch|--watch-only`,
  in a short cluster too (`-pf`, `-Aw`);
- another cluster or identity than the kubeconfig's context: on `kubectl` and `istioctl`,
  `--server` (`-s`), `--token`, `--as`, `--as-group`, `--as-uid`, `--username`, `--password`,
  `--certificate-authority`, `--client-certificate`, `--client-key`, `--tls-server-name`,
  `--insecure-skip-tls-verify`; on `gcloud`, `--configuration`, `--impersonate-service-account`,
  `--account`, `--access-token-file`. `--context` stays silent: it names a context of your own
  kubeconfig.

`kubectl diff --show-secrets` is denied in every scope, the main thread included.

## What the read lists never cover

For the read-only agents, a read-list command loses its read list, and asks, when it
could write a file or run a program (decision 28, `.agent/specs/gate-findings.md`):

- a command word that only starts like a read row: `cat*` covers `cat` and `cat …`, never
  `catatonit`; `git diff*` never `git difftool`;
- an option the gate's guard table names: `find -delete -exec -execdir -ok -okdir -fprint
  -fprint0 -fprintf -fls`, `rg --pre --hostname-bin`, `fd -x -X`, `sort -o --compress-program`, a second
  `uniq` operand, `tree -o -R`, `file -C`, `yq -i -s`, `git log|show|diff --output`, `git branch`
  with a write option or a branch name outside `--list`, `zizmor --fix`, `trivy -o
  --module-dir`, `gitleaks -r --log-opts`, `pip-audit --fix -o`, `cargo-audit audit fix --db`, `cargo-deny check -g`, `npm
  audit fix`, `pnpm audit --fix`, `semgrep --autofix -o --*-output`, `docker build -o --push`,
  `docker compose config -o`, `cosign verify --output-file`, `actionlint -shellcheck -pyflakes`,
  `go list -toolexec -exec -mod -modfile`, `go env -w -u`, `terraform|tofu providers lock|mirror`,
  `kubectl kustomize -o`, `kustomize build -o`, `helm template --output-dir
  --dependency-update`, `kubeconform -cache`. Long options match any abbreviation, short ones
  any cluster (`sort -uo`), which can over-read a letter inside a value and ask;
- `git --config-env`, `cargo --config`, `-Z` or `-C`, `cargo +<toolchain>`, `rustup`, `docker
  --config`, `npm --userconfig --globalconfig --cache --prefix`, `pnpm --env-file
  --npmrc-auth-file --store-dir --state-dir -C --dir`, `uv --config-file --directory --project`
  (configuration or a directory that can change what runs), besides an environment assignment, `git -c` and the kubeconfig and plugin flags;
- a `curl` option outside its read set: `-s -S -L -f -I -i -v -k -g -4 -6 --compressed
  --http1.1 --http2 --fail-with-body`, and with a value `-H` (not `@file`), `-A`, `-e`, `-m`,
  `--connect-timeout`, `--retry*`, `-r`, `-X GET|HEAD`, `--url`, `-w` (not `@file`, no
  `%output{`);
- a redirection into a file anywhere in the command or in a runner body it expands, except
  `/dev/null`, `/dev/stdout`, `/dev/stderr`, `/dev/fd/1`, `/dev/fd/2` and descriptor
  duplications (`2>&1`).

`cargo audit` and `cargo deny check` are not on the read lists: a repository's
`.cargo/config.toml` alias shadows them. Use `cargo-audit audit` and `cargo-deny check`. Read
lists still take an inherited variable as a word (`find $X`): an agent cannot carry a variable
across Bash calls while the shell snapshots are sealed, and an assignment in the command asks.

### Repository configuration and trust

Some read-list commands run a program the repository's files choose
(`.agent/specs/gate-repo-config.md`). They are silent for the agents only in a **trusted**
repository:

| commands | the files that decide |
|---|---|
| `cargo --version`, `rustc --version`, `cargo tree`, `cargo metadata`, `cargo-audit audit`, `cargo-deny check` | `rust-toolchain`, `rust-toolchain.toml`, `.cargo/config`, `.cargo/config.toml` in the working directory and every parent |
| `npm audit`, `pnpm audit --ignore-pnpmfile` | `.npmrc` (and for pnpm `pnpm-workspace.yaml`, `package.json`) in the working directory and every parent |
| `trivy fs`, `trivy config`, `trivy image` | `trivy.yaml` in the working directory |
| `docker build --check` | the `Dockerfile` (or `dockerfile`) it reads; one context, an existing directory inside the working directory, and only options the gate reads |

Trusted, for the gate: every remote's owner is in `~/.claude/cobot/identities` (a root commit
listed in `~/.claude/cobot/trusted` counts only with no remote and a single root commit); the
repository is not in foreign mode; no such file sits above the repository's top level (your
`$CARGO_HOME` and `~/.npmrc` are left out); and each deciding file present in the tree matches
its blob at origin's default branch (`refs/remotes/origin/HEAD`, else `origin/main` or
`origin/master`; `HEAD` with no remote). A checked-out pull request, or your own branch, that
changes one of these files asks until it is merged. A toolchain or cargo file that names a
program by path (`rustc-wrapper = "scripts/w.sh"`, a toolchain `path`) asks even when it
matches, since the program it names is not compared. Remotes are read from the checkout itself,
so a stranger's submodule inside your repository is not trusted. A runner's expanded command (`make t` whose
recipe runs `cargo tree`) never counts. The main thread is not affected.

Resolving asks in every repository, trusted or not: `pip-audit -r …` or a project path
(resolving builds source-only dependencies) unless both `--no-deps` and `--disable-pip`; `uv
audit` without `--frozen`; `terraform|tofu providers schema`; `docker build --builder`, a
`BUILDKIT_SYNTAX` build argument, or a Dockerfile or context on stdin; `trivy -c|--config`;
`pnpm audit` without `--ignore-pnpmfile` (pnpm runs `.pnpmfile.cjs`, or any file
`pnpm-workspace.yaml` names); `npm|pnpm audit --registry`, `--userconfig`, `--config.*`;
`pip-audit` in a working directory holding `pip`, `pip.py` or another `pip.*` (it runs `python
-m pip`, which imports from there). The gate's own git calls never fetch, prompt or follow
replace refs.
A repository delivered with its own `.git/config` can still run a program on a git read (finding
F-26).
