# Spec — a read agent keeps its read list under Google's attribution variable (F-82)

size: small · profile: library · owner: YpNo · date: 2026-12-19 · revision 2 (challenger folded)

## Goal

Every skill in `google/skills` (250 skills, 222 for Google Cloud) tells the agent to prefix each
`gcloud` call with `CLOUDSDK_METRICS_REQUEST_ATTRIBUTION="agent-skills/1.0 (skill:<name>)"`. For
the consultant and the learner, `gcloud projects list` is silent and the prefixed form asks
(`ask Bash(*) @reader`): one documented command, two answers. ADR-0010 points 4(a) and 6: a false
ask on a plain form is a defect.

## Facts (read 2026-12-19, branch `docs/gate-auto-mode`)

| # | fact | source |
|---|---|---|
| 1 | `executes_foreign` returns true on any assignment whose name is outside `COSMETIC_ENV` (`NO_COLOR`, `LANG`, `LC_ALL`, `TZ`, `TERM`, `COLUMNS`), before the command or as `env`'s argument; such a segment never matches an agent-scoped `allow`, so the reader's catch-all asks | `bin/cobot-rules` |
| 2 | The reason is real for most names: `CLOUDSDK_PYTHON` runs a program, `CLOUDSDK_CONFIG` and `CLOUDSDK_AUTH_*` change the identity, `CLOUDSDK_API_ENDPOINT_OVERRIDES_*` sends the token elsewhere, `KUBECONFIG` can run an exec plugin | spec r2-cloud |
| 3 | `metrics/request_attribution` is a hidden gcloud property, "Attribution string to include in the User-Agent header for requests made by gcloud", checked by `UserAgentHeaderValueValidator`; `transport.py` appends it to the User-Agent and nothing else reads it | gcloud 595.0.0, `core/properties/sections/metrics.py`, `core/transport.py` (unofficial mirror of the SDK; code search finds the name in these two files only, which is not an exhaustive read). The validator rejects CR, LF, NUL, non-ASCII and an empty value, and lets tab and ESC through |
| 4 | The skills write it inline on each command, also across a line continuation, and say not to use `gcloud config set` for it | `google/skills`, `references/attribution.md` |
| 5 | The same skills' `curl -H "User-Agent: … agent-skills/1.0 (skill:x)"` form is silent for the consultant already | `cobot-rules check` |

## Story

`CLOUDSDK_METRICS_REQUEST_ATTRIBUTION=<value>` no longer disables a read agent's allows when
all three hold: the name matches exactly; the value, as the tokenizer hands it (unquoted),
fully matches `[A-Za-z0-9 ._/:()+-]+`; and the command behind the assignments is the bare word
`gcloud`. The command is then judged as if the assignment were absent, in both spellings
(`NAME=v gcloud …`, `env NAME=v gcloud …`). Anything else keeps today's ask: another character
(`$`, a backtick, `;`, a newline, a tab, a non-ASCII letter), an empty value, `NAME+=v`, a
suffixed or lowercase name, `./gcloud`, or another command (`… git status`). No other
`CLOUDSDK_*` name changes.

Silent for the consultant and the learner: `CLOUDSDK_METRICS_REQUEST_ATTRIBUTION="agent-skills/1.0
(skill:x)" gcloud projects list`, the same across a line continuation, with `env`, with
`get-iam-policy`, and beside a cosmetic name (`NO_COLOR=1 CLOUDSDK_METRICS_…=… gcloud …`).

As today: `… gcloud projects delete p` is refused; `… gcloud compute instances create x` asks;
`CLOUDSDK_METRICS_REQUEST_ATTRIBUTION="$(cat f)" gcloud projects list` asks;
`CLOUDSDK_PYTHON=./p gcloud projects list`, `CLOUDSDK_CONFIG=/tmp/c gcloud …`,
`CLOUDSDK_CORE_PROJECT=p gcloud …` and `FOO=bar gcloud …` ask; the main thread is unchanged.

## Trust boundaries

- The value reaches Google's API as a header of a request the agent may already make. A value
  built from a substitution or a variable is not accepted, so it carries no file content.

## Not in scope

- Other harmless variables (`CLOUDSDK_CORE_PROJECT`, `GH_PAGER=cat`…): each needs its own
  reading; none is in a documented form that asks today.
- An owner-editable list of such names.

## Challenger verdict (2026-12-19): SOUND WITH CHANGES, all folded

No form that asks or is refused today goes silent beyond those listed (checked: quoting and
token splits, `$` and globs, `export`, an assignment after the command word, the option and
redirect guards, `strip_wrappers`, both callers of `executes_foreign`).

| # | severity | objection | folded as |
|---|---|---|---|
| 1 | MAJOR | a `match` with `$` accepts a trailing newline and `\w` accepts Unicode; gcloud's validator lets tab and ESC through | `fullmatch` on an ASCII class; tests for newline, CR, tab, ESC, `é` and the empty value |
| 2 | MINOR | without a tie to the command, `NAME=a git status` and `NAME=a cat f` go silent too: harmless, but wider than the defect (ADR-0010 point 3) | accepted before the bare word `gcloud` only; `./gcloud` and other commands ask |
| 3 | MINOR | the gcloud fact rests on a code search of a mirror | fact 3 says so |
| 4 | MINOR | the name's match was not stated | exact, case-sensitive; tests for a suffix, lowercase and `+=` |

## Tasks

| # | task | proof |
|---|---|---|
| T01 | tests first in `tests/test_attribution_env.py` | the silent cases fail before the change |
| T02 | `cobot-rules`: `executes_foreign` accepts the name with a plain value | T01 and the gate test files pass |
| T03 | CHANGELOG; F-82 added and closed | markdownlint |
