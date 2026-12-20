# Development

For contributors, agents and architects working on cobot itself. The verified commands, with the
date each last ran, are in [`.agent/CONTEXT.md`](../.agent/CONTEXT.md). Architectural context,
the host-agnostic evolution plan and owner decisions live in
[docs/01-decisions.md](01-decisions.md), [docs/adr/0009-host-agnostic-core-and-agy-modes.md](adr/0009-host-agnostic-core-and-agy-modes.md)
and [`.agent/specs/agy-agnostic.md`](../.agent/specs/agy-agnostic.md).

## Prerequisites

- Claude Code 2.1.285 or newer (`claude --version`): `claude plugin validate` is one of the
  checks. The Antigravity CLI 1.5.11 or newer (`agy --version`) only to validate or smoke the agy
  side.
- Python 3.12 or newer on `PATH` as `python3`; the plugin's scripts use the standard library only.
- POSIX `sh` and `git`. For development: `uv` (runs pinned `ruff`, `pytest`, `shellcheck`) and
  `npx` (markdownlint).

## Checks

```bash
uv run --no-project --python 3.13 --with pytest==9.2.0 --with pytest-cov==7.1.0 pytest --cov=plugins/cobot/bin --cov-fail-under=85
```

The gate asks about that command: `--with` fetches packages named on the command line, as
`uvx` does. To stop the prompt, add this line to your owner rules (`~/.config/cobot/cobot.rules`
or `~/.claude/cobot.rules`). It answers the part that fetches the packages; the command after
it is still judged:

```text
allow Bash(uv run --no-project --python 3.13 --with pytest==9.2.0 --with pytest-cov==7.1.0 pytest*)
```

```bash
uvx ruff@0.17.6 check . && uvx ruff@0.17.6 format --check .
```

```bash
uvx --from shellcheck-py shellcheck install.sh plugins/cobot/hooks/*.sh scripts/*.sh scripts/spikes/*.sh
```

```bash
npx --yes markdownlint-cli2@0.24.2 "**/*.md"
```

```bash
claude plugin validate plugins/cobot --strict && claude plugin validate . --strict && python3 scripts/check-plugin.py
```

Canonical host-neutral agent definitions live in `plugins/cobot/agent-defs/*.md`: edit those
sources (never `claude-agents/` or `agents/` directly), then run `python3 scripts/sync-agents.py`
to render both Claude Code (`plugins/cobot/claude-agents/`) and Antigravity (`plugins/cobot/agents/`)
with account-safe Gemini tiers (`inherit`/`flash`, `pro` opt-in) and the `read_file` tool family.

`scripts/package-plugin.py --host agy|claude --out <dir>` stages pure host-specific bundles
from that single canonical tree (removing foreign manifests, `evals*`, and non-host agent folders,
and randomizing the `agy` hook group name). The check (`sync-agents.py --check`) and strict `agy`
validation on a staged install in a throwaway HOME (zero warnings, `rules: 0`, without touching
`~/.gemini`):

```bash
python3 scripts/sync-agents.py --check
```

```bash
tmp_home=$(mktemp -d) && HOME="$tmp_home" ./install.sh --agy && HOME="$tmp_home" agy plugin validate --strict "$tmp_home/.gemini/config/plugins/cobot" && rm -rf "$tmp_home"
```

Validating the raw mono-tree `plugins/cobot` directly with `agy plugin validate` still emits the
expected warning that `hooks/hooks.json` is never loaded; staged bundles and release artifacts
(`cobot-agy.zip`) strip it cleanly.

## Evals

Evals run as Claude sessions under the logged-in account (workload identity federation in CI),
so every run costs money. `tests/test_eval_graders.py` checks the suite for free first: every grader pattern
compiles, no case has more than one judge, every fixture runs clean.

```bash
mkdir -p ~/.cache/cobot-evals && cd plugins/cobot && TMPDIR="$HOME/.cache/cobot-evals" PATH="$PWD/bin:$PATH" claude plugin eval . --trust-plugin --scaffold --allow-tools Bash Write Edit "WebFetch(domain:github.com)" "WebFetch(domain:api.github.com)"
```

Eval sessions do not get the plugin's `bin/` on PATH the way an installed plugin does, hence
the prefix. Each run lives under `TMPDIR`, and the eval sandbox denies Bash writes under `/tmp`,
`/var/tmp`, `/dev/shm` and `/run/shm`, so with the default `TMPDIR` Bash cannot write its own
workspace ([anthropics/claude-code#104631](https://github.com/anthropics/claude-code/issues/104631));
any folder outside those works.

A case's `allowed_tools` grants only read-only tools; `Bash`, `Write`, `Edit` and `WebFetch` come
from `--allow-tools`, and that grant applies to every case in the run, so `allowed_tools` cannot
withhold them. Eval Bash reaches only the domains granted as `"WebFetch(domain:…)"`, and `Bash`
needs the sandbox backend (`bubblewrap` and `socat` on
Linux; on Ubuntu also the AppArmor user-namespace restriction lifted, as the eval job does).
`--scaffold` runs each case's `fixture.sh` to seed the workspace; the default two-arm run scores
the plugin against a no-plugin baseline, `--ablation none` runs one arm, `--runs 1` and
`--case <glob>` keep a check cheap. A grader that cannot pass for a reason outside cobot waits in
`plugins/cobot/evals-blocked/` (its README says what blocks it).

Live spikes need a signed-in CLI and run in the owner's terminal. Rerun them when a host upgrade
may change hook behaviour: `sh scripts/spikes/spike-coexistence.sh` and
`sh scripts/spikes/spike-r1.sh` for Claude Code, `./install.sh --agy && sh
scripts/spikes/smoke-agy.sh` for agy. Their results go into [harnesses.md](harnesses.md).

## CI/CD

`ci.yml` runs on every pull request and every push to `main`: ruff, shellcheck, the plugin contract check,
plugin and marketplace validation, the `claude` option comparison, pytest with the 85 % coverage gate, markdownlint and zizmor,
with one aggregator check (`ci-ok`). The eval job runs only on manual dispatch with the `evals`
input. Moving the Claude Code pin (three `npm install` lines) fails the comparison when the
new version documents an option or a subcommand the gate's table lacks;
`python3 scripts/claude-options.py` prints each one, and the fix goes in
`plugins/cobot/bin/_cobot_nested.py` with a spec, since a new subcommand may need an ask.

```bash
gh workflow run ci.yml --repo YpNo/cobot --ref main -f evals=true
```

The full suite takes about 40 minutes and $9 of its $10 ceiling. `-f cases=<glob>` runs only
the matching cases: one glob, `*` wildcards only (`-f cases='*-onboard'`; braces match nothing
and a second `--case` replaces the first). Two artifacts come back,
pass or fail: `eval-result` (the JSON result and the HTML report) and `eval-traces` (each run's
`trace.jsonl`; `tracePath` in the result says which run it is), kept 14 days.

`release.yml` runs on a `vX.Y.Z` tag: it checks that both `plugin.json` files (Claude Code and
Antigravity), `marketplace.json` and the changelog agree, builds pure `cobot-claude.zip` and
`cobot-agy.zip` archives through `scripts/package-plugin.py`, and attaches them to the GitHub
release created from the changelog section. An archive cannot carry a per-install name, so
`cobot-agy.zip` keeps the hook group `cobot` (`--fixed-group`): it is there to be read, and
`./install.sh --agy` from a checkout stays the install route. Every action is
pinned to a commit SHA and tokens are read-only except the release job.

`knowledge-refresh.yml` runs weekly (and on dispatch): it picks the two stalest knowledge skills
without an open `learn/<skill>` branch, runs the learner read-only under a dollar budget, applies
the delta with `learn --promote --in-place`, runs the plugin checks and opens one pull request per
skill for the owner to review. Its settings live in the `knowledge-refresh` environment; with only
`GITHUB_TOKEN` the PR gets no CI run (the checks ran in the job), a fine-grained PAT in
`KNOWLEDGE_REFRESH_TOKEN` restores it.

The repository settings those workflows rely on are code: `scripts/github-settings.sh --check`
prints wanted against current and `--apply` sets what differs (delete branch on merge, no squash,
SHA-pinned actions required, read-only default token, Dependabot alerts and security PRs, the
`evals` and `knowledge-refresh` environments deployable from `main` only, and the `main` ruleset
with `ci-ok` as the one required check where the plan allows rulesets). Credentials are never
handled by the script.

No Anthropic API key is stored. The eval job and the learner source
`scripts/anthropic-federation.sh` (workload identity federation). Anthropic accepts a GitHub
token's `jti` once, and Claude Code reads `ANTHROPIC_IDENTITY_TOKEN_FILE` for every exchange
(keying its on-disk token cache by that token), so the script serves the file as a named pipe
that mints a fresh GitHub OIDC token for each read; a file refreshed on a timer failed
`jti_reused` once sessions started faster than the timer. Each environment has its own Claude Console rule,
whose subject is GitHub's immutable form with numeric IDs
(`repo:<owner>@<id>/<repo>@<id>:environment:<name>`, exact) plus the claim
`ref = refs/heads/main`; its four identifiers are environment variables, not secrets. The
settings script prints both rule subjects and the `gh variable set` commands. A rule written
from the repository's name, or one that also requires `event_name = push`, answers 401
`match_subject_prefix`; the Console's authentication history names the failed check. `.github/dependabot.yml` groups the weekly action
updates into one PR.

## Releasing

Bump `plugins/cobot/.claude-plugin/plugin.json`, `plugins/cobot/.antigravity-plugin/plugin.json`
and `.claude-plugin/marketplace.json`, cut the
changelog's Unreleased section to `## [X.Y.Z] - <date>`, merge, then the owner pushes the tag
`vX.Y.Z`; `release.yml` publishes. `claude plugin update` only picks up a version change.

## Banner

`docs/assets/banner.jpg` and `social.jpg` come from `banner-source.jpg` through
`scripts/make-banner.py` (its docstring has the command); the wordmark is set in Inter 4.1
(SIL OFL 1.1), downloaded, not committed. Upload `social.jpg` under the repository's
Settings → Social preview.

## Contributing

Branches `feat/`, `fix/`, `docs/`, `chore/`, `security/`; Conventional Commits without
attribution trailers; one spec is one branch and one pull request, one task one commit; tests
with every behaviour change; the design and the ADRs are the source of truth for scope.

Keep the main checkout on `main` and do branch work in a worktree under `.claude/worktrees/`
(ignored by git and by markdownlint), removed once its pull request merges:

```bash
git worktree add -b docs/my-change .claude/worktrees/my-change origin/main
```

A directory marketplace (`install.sh --project` with the default `--source path`) serves the
main checkout: every install or `--refresh` copies whatever is checked out there, so a branch
left checked out would reach every repository cobot is installed in.
