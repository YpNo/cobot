# Spec — the nested-`claude` table follows the CI pin, 2.1.352 (F-84)

size: small · profile: library · owner: YpNo · date: 2026-12-20 · revision 2 (challenger folded)

## Goal

CI pins Claude Code 2.1.352 since `09c87f2`; the gate's table of `claude` options and
subcommands (`bin/_cobot_nested.py`) was last compared at 2.1.331. Bring it to 2.1.352, and
leave a command that repeats the comparison at the next pin.

## Facts (read 2026-12-20, branch `chore/skill-hygiene`)

| # | fact | source |
|---|---|---|
| 1 | The 2.1.331 binary holds its option declarations as source text (219 distinct long options; the ten the table lacks are exactly the ten spec gate-f63-f65 left unread). The 2.1.352 binary holds no source text, only a pool of strings without separators: a declaration with a value (`--name <x>`) is still readable, a bare one is not | `npm pack @anthropic-ai/claude-code-linux-x64@2.1.331` unpacked and read as bytes, never run; `/usr/bin/claude` 2.1.352 |
| 2 | The help of 2.1.352 can be walked: 58 commands to depth 3, 250 option lines. Against the table: one top-level subcommand is missing (`accept-program`), one top-level option (`--allow-account-switch`, no value), one `gateway` option (`--check <checks...>`). No short letter differs. Every shape that differs is a per-subcommand shape that 2.1.331 already declared (`--add-dir`, `--mcp-config`, `--json`, `--remote`, `--debug`) | `claude … --help` on 2.1.352 |
| 3 | `claude accept-program [path]`: "Let Claude Code run a moved or newly installed program, such as git or bwrap. With no path, list what changed." Claude Code sets aside a copy of `git`, `gh` or `bwrap` that a command may have put there (in the project, or moved), and its own messages say "In your own terminal, run claude accept-program with the full path". The word is absent from the 2.1.331 binary | `claude accept-program --help`; the binary's strings |
| 4 | Today `claude accept-program /x` is silent: the word is not in `SUBCOMMANDS`, so it reads as a prompt | `cobot-rules check` |
| 5 | `--allow-account-switch`: "When resuming, let your current sign-in continue a session that was started with another account or an API key (only works with --print)". Today it asks as unknown, with the reason "an option the gate does not know may switch its hooks off" | `claude --help`; `cobot-rules check` |
| 6 | The gate reads options for a session only: the top level and `agents`. After any other subcommand it reads the verb, not the options (`claude plugin eval . --frobnicate` is silent), so `gateway --check` needs no row | `nested_reason` |
| 7 | No option can be shown removed. A byte search of 2.1.352 misses a name the pool joins to the next string (`--brief` and `--include-hook-events` looked absent and are in its help). `--id-token`, `--issuer` and `--xaa` leave no trace, which proves nothing | `claude --help`; byte search |
| 8 | `--max-cost <dollars>` takes a value in both binaries, so the canary row of spec gate-f63-f65 holds | both binaries |
| 9 | Names in the 2.1.352 string pool and not in 2.1.331 that look like options, whose command and shape cannot be read: `--dangerously-skip-sandbox`, `--disable-sandbox`, `--switch-account`, `--send-to-project`, `--forget-environment`, `--no-usage`, `--fence-worktrees`, `--only-plugins <plugin>`, `--instruction-dirs <json>`, `--lead-shell-folder <path>`, `--launch-model-request <request>` and others. Each asks as unknown | byte search; `cobot-rules check` |

## Story

1. **`claude accept-program <anything>` asks**, with the reason that it lets Claude Code run a
   program it set aside, which Claude Code leaves to the person's own terminal. The word joins
   `SUBCOMMANDS`, and the ask fires when any word follows it, an option included, after the
   help check: the subcommand's only option is `-h`, and on an install older than the
   subcommand such a word starts a session. `claude accept-program` alone (it lists) and
   `claude accept-program --help` stay silent. `claude -- accept-program /x` and
   `claude -p accept-program /x` ask too, as the other subcommands do in those places.
   ADR-0010 point 4(a): a plain, documented form gets the wrong answer today.
2. **`--allow-account-switch` asks with its own reason**: it continues another account's
   session under the current sign-in. It joins the table with no value. The decision does not
   change (ask); only the reason becomes true. Claude Code's own error text says "To continue
   on the current sign-in, add --allow-account-switch", so a model following that message
   writes the plain form, and the consent is the person's.
3. **`scripts/claude-options.py`** runs `claude --help` and `claude agents --help`, the two
   commands whose options the gate reads, and nothing else. It prints what the table lacks: a
   subcommand, an option, a shape, a short letter. It exits 1 on a difference that is not one
   of three accepted `agents` shapes (`--add-dir` and `--mcp-config` take one value there,
   `--json` none; the table's wider shape errs toward asking). The CI `quality` job runs it
   after the plugin validation, on the pinned binary, so the PR that moves the pin fails until
   the table follows. `docs/development.md` says so.
4. **Docs.** `docs/configuration.md` says where the table comes from since 2.1.352 and names
   `accept-program`; the module docstring and the CHANGELOG follow.
5. **Unchanged.** Nothing leaves the table (fact 7). The names of fact 9 stay out and keep
   asking. `gateway --check` gets no row.

Silent as today: `claude -p "run accept-program later"`, `claude -p x --brief`,
`claude -p x --max-cost 1`, `claude doctor`, `claude gateway --check config`.

## Trust boundaries

- `accept-program` is Claude Code's own guard against a program a command planted. An agent
  that answers it for the person removes the guard, so the person answers.

## Not in scope

- Reading the hidden options of 2.1.352 (fact 1): there is no reliable source. They ask.
- A `deny` for `accept-program`: every other `claude` subcommand that changes Claude Code asks.
- Options of subcommands the gate does not read (fact 6).

## Challenger verdict (2026-12-20): SOUND WITH CHANGES, all folded

No plain form loses an ask under story 1; fact 2 reproduced; no visible top-level option
changed shape; `ask` rather than deny is right (no mode answers a hook's ask, and `install`
only asks); `SUBCOMMANDS` has no other consumer.

| # | severity | objection | folded as |
|---|---|---|---|
| 1 | MAJOR | the script walked 58 commands, six of which the gate asks on, for a table that covers two | it runs `claude --help` and `claude agents --help` only |
| 2 | MAJOR | "not in CI: it needs the pinned binary" was false, the `quality` job installs it; the by-hand step was already skipped once (F-84) | a CI step after the validation |
| 3 | MINOR | fact 7 was wrong for three of six names: absence read from bytes | fact 7 rewritten; nothing leaves the table |
| 4 | MINOR | "asks when a path follows" dropped today's ask on `claude accept-program --dangerously-skip-permissions` and four like it | asks when any word follows |
| 5 | MINOR | the story named no docs | story 4 |
| 6 | aside | `claude update --help` asks while `docs/configuration.md` says a self-changing subcommand's help is silent; older than this spec | F-85 |

Not verified by the challenger or here: how commander on 2.1.352 treats an option after
`accept-program` (only `--help` commands were run).
