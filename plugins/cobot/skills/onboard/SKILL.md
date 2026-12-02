---
name: onboard
description: First contact with a repository, or a refresh when the stack changed. Resolves trust (owner identity, trusted root commit, or foreign mode with memory outside the tree), fingerprints the stack, runs and records the verified commands, proposes the profile, writes .agent/CONTEXT.md, JOURNAL.md and FINDINGS.md from the templates, and proposes owner-layer allow lines for the verified commands. On a new project it asks the owner instead of fingerprinting. Use when the session brief says the repository is untrusted or has no memory, or when CONTEXT.md is stale.
argument-hint: "[--foreign] [what a new project is for]"
disable-model-invocation: true
---

# /cobot:onboard — trust, fingerprint, remember

1. **State.** Run `cobot-memory check`. If memory exists and is trusted, this is a refresh: run
   `cobot-memory init` (it only creates what is missing, such as FINDINGS.md), add the header
   fields `check` lists as missing to CONTEXT.md, and when `check` warns that JOURNAL.md is long,
   offer `cobot-memory compact --dry-run`, then `compact --summary "<your summary of the folded
   entries>"`. Then go to step 3b and correct only what changed.
   The `tree:` line picks the path. `not a git repository` or `inside another repository`: offer
   `git init -b main` here and run it only on the owner's yes; never write `.agent/` at another
   repository's root. `new (…)`: after step 2, follow **New project** below instead of steps 3–7.
2. **Trust.** If untrusted, read the reason and propose exactly one path with `AskUserQuestion`
   (`ask_question` under Antigravity):
   - the owner's own repository → `cobot-memory init --add-identity` (adds `host/owner` to
     `~/.config/cobot/identities`, or `~/.claude/cobot/identities` if present; every remote must
     belong to an identity);
   - someone else's repository (upstream work, including your fork of it: the reason names the
     remotes that belong to no identity) → `cobot-memory init --foreign` (memory outside the
     tree under the data directory, keyed by `origin`; `.agent` excluded from git and shared by
     the checkout's worktrees; plugin enabled with `--scope local`);
   - a repository without a remote → `cobot-memory init --trust-root` (without a commit yet, see
     New project step N1 first: `--trust-root` refuses before any commit).
   When init prints `trust not recorded:` (Claude Code's sandbox keeps the config directory
   read-only to Bash), the memory files are written: carry on, put the command it prints in the
   report for the owner to run in their own terminal, and never record trust another way.
   After init, run `cobot-memory check` again. If it still says untrusted although init printed
   `root commit added to <path>` or `identity added`, report both paths (init's, and check's
   `trust file:`) and name the init command again, prefixed with `COBOT_CONFIG_DIR=<path>` or
   `CLAUDE_CONFIG_DIR=<path>` when this run sets that variable.
   Never send the owner to `cobot-memory trust`, which only reports.
   Do not read `.agent/*` of an untrusted repository before this step.
3. **Init.** `cobot-memory init --profile <p>` with the profile you propose (`spike`, `script`,
   `cli`, `library`, `service`, `infra`) and one line of reasoning. Legacy memory (an
   `ARCHITECTURE.md`, a newest-on-top journal) is kept as is; the tools read it unchanged.
3b. **Where things run**, before any command (decision 29). Run `cobot-env detect <program>…`
   with the programs the manifests' commands need (`cargo`, `uv`, `npm`); it runs nothing. Its
   `choices:` line names what the machine offers more than one way of (engine, where builds run,
   runtime manager), recommendation first, from the repository's runtime files. With choices: one
   `AskUserQuestion` call, one question per topic, recommendation first, plus the install route
   when a program is `absent` and `answers:` has no route; with `none`, no question. Write the
   answer as the header field `runs:` (`runs: podman · builds: distrobox enter dev --`; `runs: host`
   with one way) and a route with `cobot-env prefer <route>` (`answer not recorded:` → its command
   goes in the report, like trust). Step 4 runs its commands that way and records them bare: CI
   runs them bare. A `not trusted:` line names a program on a PATH entry the repository controls:
   never run it, and name it in the report and under Open. In foreign mode that line also names
   every mise or asdf shim (a stranger's pin file picks the version): never run those either. In
   the owner's own repository a `shims:` line names them instead: tools the owner installed, at
   the version the repository pins; step 4 runs them as usual.
4. **Fingerprint.** For a small repository, read the manifests yourself; for a large one, fork
   the built-in Explore agent per subsystem. Detect languages, package manager, test runner,
   linter, formatter, type checker, CI. **Before the first build or test of a compiled stack**
   (cargo, go, a native extension), run `df -h .` and look for the build directory (`target/`,
   `node_modules/`, `.venv/`): when it is absent and less than 10 GB is free, ask the owner first.
   For each candidate command: run it and record it in CONTEXT.md's verified table with its
   result (`exit 0`, or the exit code and why: `exit 1 (4 advisories)`) and today's date; record
   only commands that ran. A command from legacy memory you did not re-run keeps its row with
   `carried over, not re-run` as the result and its last run date and source as verified. The
   matching `lang-*` skill supplies the idiomatic commands; `lang-fallback` the procedure for
   anything else. Then run `cobot-deps check` (decision 21): it asks the ecosystems' own
   tools how far the lockfiles are behind and whether advisories exist, caches the answer for
   seven days, and reports; it upgrades nothing. Put the one-line result in the journal entry
   and the gaps worth a decision under Open.
   **Missing program.** A verified or needed command whose program is `absent` gets one
   Environment line and one journal Open line with the install command in the owner's route, from
   `<plugin root>/skills/onboard/references/workstation.md` (`${CLAUDE_PLUGIN_ROOT}` or the brief's
   plugin path): `mise install` when the
   repository pins the version, else `mise use -g <tool>@<version>` labelled an owner-level change,
   a package from the map, or `distrobox enter <box> -- …`. Print it; never run it (the gate asks).
   **Helpers.** Print one line naming the helpers `detect` lists as absent and not declined, with
   what each saves (workstation.md) and `cobot-env decline <helper>` to stop the advice. It never
   takes a question slot; run `decline` only when the owner says so.
5. **Agent files.** Read the repository's other agent-facing files: a root `CLAUDE.md`,
   `AGENTS.md`, `GEMINI.md` or `CONTEXT.md`, `.agents/` and `.claude/` skills and rules,
   `.github/copilot-instructions.md`, and any other `.agent/*.md` (a legacy `HANDOFF.md`; the
   brief names them). Park every contradiction with `.agent/` or with what step 4 verified as a
   finding (`cobot-memory findings add`). A project skill that covers a `lang-*` or cobot skill's
   ground stays: CONTEXT.md and the governance file override cobot's defaults; name the overlap
   in the journal entry, and propose `/cobot:learn` for domain knowledge cobot has no home for.
6. **CONTEXT.md.** Fill profile, goal, `runs:`, stack, environment (from `cobot-env detect`:
   engines, managers, isolation, container, missing programs; never PATH or home paths), verified commands, constraints,
   applies / does not apply, and a Shape section of at most twenty lines. Stay under 120 lines.
   In a foreign repository, read `CONTRIBUTING.md`, `AI_POLICY.md` (or the equivalent), the DCO
   or CLA note and the project's own agent instructions first, and copy their hard constraints
   into Constraints: what the maintainers forbid (autonomous contributions, AI-written PR text or
   comments), the sign-off they need, the branch they take PRs against. `/cobot:contribute`
   reads them from there before anything reaches upstream.
   If the project states its principles in a file (a constitution, spec-kit's
   `.specify/memory/constitution.md`, a principles section of `CONTRIBUTING.md`), put its path
   in `governance:`, with `#<heading-slug>` when they are one section of a larger file
   (`CONTRIBUTING.md#non-negotiable-rules`); `/cobot:spec` checks every change against it.
   **Spec-kit project** (`.specify/`, `specs/NNN-*/tasks.md`): one planning path (decision 2).
   Propose to the owner: move the constitution out of `.specify/` and point `governance:` at it;
   for each feature folder with open `- [ ]` tasks, write `.agent/specs/<NNN-slug>.md` from the
   spec template with a one-paragraph goal, the folder named as reference and the open task
   lines copied verbatim under Tasks, so `/cobot:build <NNN-slug>` continues them; the folders
   stay as history; then the `speckit-*` skills and `.specify/` can go.
   Then run `cobot-memory check` again: it names header fields still missing and CONTEXT
   sections the brief drops; Verified commands, Constraints and Environment, in that order of
   priority, must stay in the brief.
6b. **Domains.** List the domains the goal, the Stack and the files name beyond the language:
   a platform (Home Assistant, Google Cloud), a device family, a protocol (Zigbee, Modbus), a
   forge, a SaaS. Match each against the `lang-*`, `fw-*` and `expert-*` skills cobot lists and
   write one Stack bullet, `- domains: <domain> → <skill> · <domain> → none`. A client of a
   platform's API counts (a CLI on the Home Assistant WebSocket API is Home Assistant), even
   where no file matches the expert's `paths:`. Each `none` becomes an Open line of step 8's
   entry proposing `/cobot:learn <topic> --new-expert`; say it in the report too, never skip it.
6c. **Google Cloud MCP.** When the domains line names Google Cloud (consult's gcp signal) and the
   header has no valid `gcp-mcp:` line, on a first run or a refresh: ask expert-gcp's opt-in
   ("The opt-in, once per repository") and write the line above `## Stack`. Never asked again.
7. **Rules.** Dry-run each verified command with `cobot-rules check "<command>"`. The gate is
   already silent for a command no rule matches; an owner line `allow Bash(<command>*)` matters
   where `check` prints `ask` (a default `ask` rule, or a command the gate cannot see into, such
   as `make` or a script), and for `/cobot:rules sync` (`sync --runtime agy` under Antigravity),
   which renders the owner's allow lines as `settings.json` permissions so the host stops prompting.
   The gate unwraps `distrobox enter … --`, `toolbox run` and `bash -c '…'` and judges the inner
   command, so allow the inner command; host permission rules match the command as typed, so synced
   lines cover the plain form only. A line reaches the read-only agents (a debug investigator
   running the tests) only with `@consultant`, on the command that runs (`pytest`, not the
   `make test` the gate reads through): print that twin for the test command. Print the lines
   and offer to append them to
   `~/.config/cobot/cobot.rules` (or `~/.claude/cobot.rules` if present). Mention
   `~/.config/cobot/models.json` when tuning per-agent models. Never touch `settings.json`; the
   owner applies what `sync` renders.
8. **Journal.** The template has no entry: write the first with `cobot-memory journal add`
   (`Changed / Why / Proof / Open / Next`, Proof only what ran; Open carries step 6b's domains
   without an expert). Report: trust path taken, profile, `runs:`, the verified commands, the
   domains line, what you could not verify, the helper line.

## New project (`tree: new …`)

N1. **First commit.** Without a commit, a spec branch has no base (`git worktree add -b` infers
    `--orphan`), so make the current branch exist first, each step only on the owner's yes. With a
    remote, run `git ls-remote --heads origin`: if it lists branches, offer `git fetch origin` and
    `git switch <its default branch>`, never an empty commit beside them (unrelated roots end in a
    rejected push). Otherwise offer `git commit --allow-empty -m "chore: initial commit"`. If it
    fails (signing, a hook), show the error and give the owner the command to run; never
    `--no-verify`, `--no-gpg-sign` or `-c commit.gpgsign=false`. With an empty remote, say the
    branch must reach it (the owner's push) before the first PR.

N2. **Ask.** The goal is the owner's words: this skill's argument, else one prose question; never
    the folder or remote name. Then one `AskUserQuestion`: profile (recommend one from the goal),
    licence, and forge unless the remote names it. Not the language: the first spec decides it.

N3. **Write.** `cobot-memory init --profile <p>`, with `--trust-root` when there is no remote
    (`trust not recorded:` as in step 2).
    CONTEXT.md: the header from the answers, `runs: host` until the first spec asks where things
    run with the stack (no environment question here); Stack `- decided by the first spec`;
    Environment from `cobot-env detect` only (it runs nothing) and `df -h .` against the 10 GB
    guard; Verified commands: init wrote the one `none yet` row, keep it; Constraints and
    Applies from the owner's standards; Shape `- nothing built yet`. Run `cobot-deps check` (no
    lockfile is the expected answer). No fingerprint, no rules dry run: there is no command yet.
    Print the helper line as step 4 does.

N4. **Journal** as step 8, and report the next step: `/cobot:spec <goal>`. Never tell the owner
    to onboard again: build records the scaffold's proof commands as the verified commands.
