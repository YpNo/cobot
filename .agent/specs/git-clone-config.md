# Spec — a command-running key set through git clone's own -c (F-72, git half)

size: small · profile: library · owner: YpNo · date: 2026-12-06 · revision 2 (challenger folded)

## Goal

`git -c core.sshCommand=x clone u d` asks: `git_command_line_exec` reads git's global `-c` and
asks on a key whose value git runs (spec gate-f63-f65, story 6). The same key set through
clone's own option is silent: `git clone -c core.sshCommand=x u d`, `git clone --config
core.sshCommand="ssh -i ~/.ssh/k" u d` (the documented way to clone with a given key). Same
class, two answers: ADR-0010 point 4(a). The owner decided (2026-12-06) to fix this half and
close the rest of F-72 (`git clone -u`, `git fetch --upload-pack`, `rsync -e`, `RSYNC_RSH`) as
outside the model.

## Facts (read 2026-12-06, branch `fix/agy-installed-folder-reads`)

| # | fact | source |
|---|---|---|
| 1 | `git_command_line_exec` walks the options before the verb; for `-c` and `--config-env` it asks when `git_exec_key(key)` holds, leaving out pager keys and an editor key with a safe value | `bin/cobot-rules` |
| 2 | `git clone -c|--config <key>=<value>` sets the key in the new repository "immediately after the repository is initialized, but before the remote history is fetched", so `core.sshCommand` and `core.fsmonitor` run during the clone | git-clone(1) |
| 3 | git's option parser takes `-c k=v`, `-ck=v`, `--config k=v`, `--config=k=v` | parse-options |
| 4 | `gh repo clone <repo> [<dir>] [-- <gitflags>]` passes the words after `--` to `git clone` | `gh repo clone --help` |

## Story

`git clone`'s own `-c`/`--config` options, in the four spellings of fact 3, and the same options
after `--` in `gh repo clone`, ask when `git_exec_key` holds for the key. The clone writes the key
into the new repository for good, as `git config` would, so there is no pager or editor
exemption (a pager stored there runs on the owner's next `git log`). `--template` asks too: the
folder's hooks are copied in and `post-checkout` runs during the clone, the class of
`init.templatedir` and `git init`. The walk stops at `--` and skips the value of clone's options
that take one (`-b`, `-o`, `-u`, `--reference`, `--depth`, `-j`, `--filter`, `--server-option`,
`--separate-git-dir`, …). The note is `git config`'s: "sets a git key whose value git runs later,
in the cloned repository". An owner allow that matches the command lifts it.

Asks: `git clone -c core.sshCommand=x u d`, `git clone --config core.sshCommand="ssh -i
~/.ssh/k" u d`, `git clone --config=core.fsmonitor=x u d`, `git clone -ccore.sshCommand=x u d`,
`git clone u d -c core.sshCommand=x`, `git -C /tmp clone -c core.sshCommand=x u d`, `gh repo
clone a/b -- -c core.fsmonitor=x`, `git clone -c core.pager=less u d`, `git clone -c
core.editor=vim u d`, `git clone --template=/tmp/t u d`. Expected too, as `git config` asks on
them: `credential.helper=store`, `core.hooksPath=…`, `url.*.insteadOf`.

Silent, as today: `git clone u d`, `git clone -c user.name=x u d`, `git clone --depth 1 u d`,
`git clone -c core.autocrlf=input u d`, `git clone -c http.sslVerify=false u d`, `gh repo clone
a/b -- --depth 1`, `git clone -b -c u d` (`-c` is the branch name), `git clone u -- -c`.

## Not in scope (closed as outside the model, owner 2026-12-06)

`git clone -u x`, `git fetch --upload-pack=x`, `git ls-remote --upload-pack=x`, `rsync -e x`,
`RSYNC_RSH=x rsync`: their documented uses are harmless and their verbs are rightly silent; a
command carried through them is a spelling chosen to evade.

## Challenger verdict (2026-12-06): SOUND WITH CHANGES, all folded

| # | severity | objection | folded as |
|---|---|---|---|
| 1 | MAJOR | revision 1 kept the pager and editor exemptions, but clone's `-c` writes the key for good, as `git config` does, which asks on both | no exemption; pager and editor forms ask |
| 2 | MINOR | `git clone --template=/tmp/t` silent, the class of `init.templatedir` | asks |
| 3 | MINOR | the note would read "opaque command '…'" | `git config`'s wording |
| 4 | MINOR | the walk must stop at `--` and skip option values | stated; `-b -c`, `-o -c`, `u -- -c` silent by test |

## Tasks

| # | task | proof |
|---|---|---|
| T01 | tests first in `tests/test_git_clone_config.py` | the asks fail before the change |
| T02 | `cobot-rules`: `clone_config_reason`, an ask with its note in `judge_bash`'s segment loop | T01 and the gate test files pass |
| T03 | CHANGELOG; F-72 closed | markdownlint |
