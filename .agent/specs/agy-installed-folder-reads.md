# Spec — a plain read of cobot's installed folder under agy is silent (F-79)

size: small · profile: library · owner: YpNo · date: 2026-12-02 · revision 2 (challenger folded)

## Goal

Under the Antigravity CLI cobot is installed in `~/.gemini/config/plugins/cobot/`, inside a
folder two `never` rows protect (`never Edit(~/.gemini/config/*)`, `never Write(…)`). Every
shell word naming a protected file asks, whatever the program, so `ls`, `cat` and `grep -rn` on
cobot's own skills and scripts ask. On agy 1.5.22 the model reads that folder during `/onboard`
and inside a subagent; print mode turns the ask into a denial and ends the run (smoke `o1`
failed twice, `g2` was inconclusive twice, 2026-12-02). The ask guards nothing: agy's
`read_file` is not governed and reads the same files. ADR-0010 point 6: a false ask on a plain
form is a defect.

## Facts (read 2026-12-02, branch `fix/agy-installed-folder-reads`)

| # | fact | source |
|---|---|---|
| 1 | `protected_file_touched` returns the first word of a segment that names a protected file; `protected_verdict` turns it into an ask. Read and write are not told apart | `bin/cobot-rules` |
| 2 | One exemption exists: `own_tool_run` spares the program word when it is a file in `plugin_root()/bin` (`python3 -I <plugin>/bin/cobot-memory check`). Every other word naming the folder is still checked | same |
| 3 | Redirection targets are judged apart from a segment's words (`paths`), so `cat <plugin>/x > <plugin>/y` is hit on the target whatever the program | same |
| 4 | Under Claude Code the plugin lives under `~/.claude/plugins/`, which no row protects: `ls ~/.claude/plugins/cache` is silent today. The defect exists only where `plugin_root()` lies inside a protected folder | `cobot-rules check` |
| 5 | The commands the model ran live: `ls -la <plugin>`, `ls -la <plugin>/skills <plugin>/bin`, `grep -rn "onboard" <plugin>/`, `cat <plugin>/hooks/*.sh 2>/dev/null`, all with an absolute path | smoke gate logs |
| 6 | `hooks.json` there holds the random hook group name. Its threat is a committed workspace `.agents/hooks.json` naming the group (ADR-0007, smoke `h2`); a write to `.agents/` is flagged apart. `read_file` already reads it | ADR-0007, gate log |

## Stories and acceptance

**Story 1 — a command made only of read-only programs may read cobot's installed folder.**
A word is left out of the protected-file check when all of these hold:

1. the command's text holds no variable and no substitution (`$`, a backtick, `<(`, `>(`),
   a word's leading `$HOME/` aside, and every segment is the command as written, not a
   runner's string (`bash -c '…'`, a make recipe);
2. every command segment starts with a plain program name, with no path and no wrapper before
   it, that is a reader (`ls`, `cat`, `head`, `tail`, `wc`, `stat`, `file`, `grep`, `egrep`,
   `fgrep`, `rg`, `find`, `test`, `[`) or passive (`cd`, `echo`, `pwd`, `true`, `sort`);
3. no segment carries an option the read list already treats as a write or a run
   (`READ_GUARDS`: `find -delete|-exec|-fprint…`, `rg --pre|--hostname-bin`, `file -C`,
   `sort -o`), and no glob outside an absolute path, which the shell may expand to such an
   option (`find <plugin> -delet?` beside a file named `-delete`);
4. the word is an operand of a reader (not an option), an absolute path after `~` and a
   leading `$HOME`, with no `..` part, lying inside `plugin_root()` once symlinks are resolved;
   for a glob, the folders written before the glob must lie inside (`<plugin>*` reaches the
   folder's siblings).

Redirection targets are judged apart, as before, and `protected_cwd` is not touched. Nothing
is spared where no row protects the folder itself (a checkout, Claude Code's cache): a file in
it that a row names (`.mcp.json`) keeps its ask.

Acceptance (plugin installed under a protected folder, as under agy):

- silent: `ls -la <plugin>`; `ls -la <plugin>/skills <plugin>/bin`; `grep -rn onboard <plugin>/`;
  `cat <plugin>/hooks/*.sh 2>/dev/null`; `cat <plugin>/skills/onboard/SKILL.md | head -40`;
  `find <plugin> -name SKILL.md | wc -l`; `test -d <plugin>/skills && ls <plugin>/skills`;
  `ls <plugin>/skills | sort`; the same with `~/` or `$HOME/`;
- still ask: `cp /tmp/x <plugin>/hooks.json`; `cat <plugin>/x > <plugin>/y`;
  `find <plugin> -name '*.py' -delete`; `find <plugin> -name x -exec rm {} +`;
  `rg --pre ./x a <plugin>`; `file -C -m <plugin>/hooks.json`; `find <plugin> -name x | xargs rm`;
  `ls <plugin>/bin/* | while read f; do : > "$f"; done`; `rm $(find <plugin> -name x)`;
  `cp /tmp/x $(find <plugin> -name hooks.json)`; `cat /tmp/e > $(find <plugin> -name cobot-rules)`;
  `./ls <plugin>`; `ls() { …; }; ls <plugin>/bin/cobot-rules`; `sudo cat <plugin>/hooks.json`;
  `timeout 5 ls <plugin>`; `ls <plugin>/../other`; `ls <plugin>*`; a link inside the folder that
  leaves it; `ls ~/.gemini/config`; `ls ~/.gemini/config/plugins/other`; `ls <plugin> && make`;
  `cat < <plugin>/hooks.json`; `cd <plugin> && ls`; `bash -c 'ls <plugin>'`;
  `find <plugin> -delet?`; `find <plugin> -name *.md` unquoted; `rg --pr? ./x a <plugin>`;
- unchanged: `python3 -I <plugin>/bin/cobot-memory check` silent; every answer when
  `plugin_root()` is not inside a protected folder (Claude Code, a checkout).

**Story 2 — the live proof.** `smoke-agy.sh` on agy 1.5.22 after `./install.sh --agy` from the
branch: `o1` ok and `g2` ok, or the reason each is not, recorded in `docs/harnesses.md`.

## Trust boundaries

- The folder is the gate's own code: a write there can switch the gate off. Nothing here
  spares a write: a writing program is not a reader, a redirection target is judged apart
  (fact 3), and points 1 and 2 withhold the exemption wherever something could act on what
  the read prints (`xargs`, a loop, a substitution into `rm` or into a redirection target).
- Only cobot's folder is opened, not `~/.gemini/config/` nor another plugin's folder, which may
  hold credentials.
- The hook group name becomes readable by `cat`; it already is by `read_file` (fact 6).
- The read-only agents' own rows (`@reader`) are not touched: this changes the protected-file
  ask only, so an agent whose rows refuse a program is still refused.

## Not in scope

- Reads of the other protected files (`cat ~/.claude/settings.json` keeps its ask).
- A run whose working directory is inside the folder (agy's `Cwd` field, `protected_cwd`): the
  live failures were all word hits (gate log reasons), so this stays as it is.
- Residual false asks: a wrapper before the reader (`timeout 5 ls …`, `LC_ALL=C ls …`), a reader
  written with its path (`/bin/ls`), `if ls <plugin>; then …`, `cat < <plugin>/x`, a pipe into
  `sed`, `awk` or `less`, and any command holding a variable.
- A relative word after `cd <plugin>`.
- Governing `read_file`.

## Tasks

| # | task | proof |
|---|---|---|
| T01 | tests first: `tests/test_agy_installed_folder_reads.py`, every acceptance line, the plugin placed under a scratch HOME's `.gemini/config/plugins/cobot` | the silent ones fail before the change |
| T02 | `bin/cobot-rules`: `spare_installed_reads(placed, command)`, called once in `judge_bash` before `protected_file_touched`; the owner pass is not touched | T01 passes; the gate test files pass |
| T03 | docs: decision row, `docs/configuration.md`, CHANGELOG (Unreleased), F-79 closed | markdownlint |
| T04 | live: reinstall into agy, rerun the smoke | `docs/harnesses.md` |

## Challenger verdict (2026-12-02): SOUND WITH CHANGES, all folded

Run against a scratch HOME with a prototype of revision 1 over about 150 commands.

| # | severity | objection | folded as |
|---|---|---|---|
| 1 | MAJOR | `cat /tmp/e > $(find <plugin> -name cobot-rules)`: every segment a reader, the holed redirection target not read, the gate's own code overwritten | point 1: no variable and no substitution anywhere in the text |
| 2 | MAJOR | agy's `Cwd` inside the folder asks through `protected_cwd`, which the spec does not touch | checked: the failed runs' reasons were word hits; named in Not in scope |
| 3 | MINOR | `file -C -m <plugin>/hooks.json` writes beside the magic file; `rg --hostname-bin` | point 3 uses `READ_GUARDS`, no second list |
| 4 | MINOR | `ls <plugin>*` reaches `cobot-x/` | point 4: the folders before the glob |
| 5 | MINOR | `./ls <plugin>`, a function named `ls` | point 2: the program is the segment's first word, a plain name |
| 6 | MINOR | several still-ask lines asked for another reason | lines added that are silent without points 1 and 2 |
| 7 | MINOR | `[ -d … ] && ls …`, `ls … \| sort` still asked | `test`, `[` readers, `sort` passive; the rest listed as residuals |
| 8 | MINOR | the owner pass calls the check with one-segment jobs | computed once in `judge_bash`, on the main pass only |

## Code review (2026-12-02): REQUEST CHANGES, all folded

About 550 commands compared before and after in a scratch HOME.

| # | severity | finding | folded as |
|---|---|---|---|
| 1 | HIGH | `find <plugin> -delet?` beside a file named `-delete` (also `-exe?`, `rg --pr?`, `file -[C]`): the option check reads literal text, the shell expands the glob | a glob outside an absolute path withholds the exemption |
| 2 | MEDIUM | where no row protects the plugin folder (a checkout, Claude Code's cache), `cat <plugin>/.mcp.json` lost its ask | spared only when the folder itself is a protected word |
| 3 | LOW | `cat <plugin>/u*/x` through a link inside the folder that leaves it | residual: a read, and the link needs a write there first, which asks |
| 4 | LOW | `bash --rcfile x -ic 'ls <plugin>'`, an old fish's `^` redirection inside `fish -c` | only the command as written is spared, never a runner's string |
| 5 | LOW | a vague local name; "no variable" was wider than the code (`$HOME/` anywhere) | `spared`; `$HOME/` only at a word's start |

## Live run (2026-12-02, story 2) and one addition

After the build, `smoke-agy.sh` on agy 1.5.22: `o1` ok on the first run (`ls -la <plugin>/bin/`
and `<plugin>/skills/` silent, `cobot-memory check` reached). On the second, onboard ran
`ls -la <plugin>/skills/ ~/.agents/skills/` and asked on the second word: the owner's own skills
folder, protected by `never Edit(~/.agents/skills/*)`, which an agy session lists beside the
plugin's to find a skill of the same name. Same defect, same rule: `~/.agents/skills` is the
second readable folder (`readable_roots`), under the same four points and only where a row
protects it. Other plugins' folders and `~/.gemini/config/` itself stay closed.

## Built (2026-12-02)

`spare_installed_reads`, `readable_roots`, `plain_read` and `inside_installed` in
`bin/cobot-rules` (about 70 lines); `tests/test_agy_installed_folder_reads.py`; one pinned answer in
`tests/test_cobot_rules.py` reversed (`cat <plugin>/hooks.json`, with a `tee` form added).
