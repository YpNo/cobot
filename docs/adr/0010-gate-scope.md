# ADR-0010 — The gate's scope is frozen: plain commands, not evasions

Status: proposed · Date: 2026-11-29 · Amends: ADR-0001 decision 6 (its cost line becomes a
boundary) · Relates to: decision 40, `docs/architecture.md` § Security model

## Context

ADR-0001 put the gate's limit in one sentence: it "stops honest and careless attempts, not
determined obfuscation". The work since did not keep to it. On 2026-11-29 the gate is 11.2k of
the 16.7k lines in `plugins/cobot/bin/` (`cobot-rules` alone is 8,676), 11.3k of 21.7k test
lines, 12 of 35 specs, and about 140 commits scoped `gate` or `rules` against 19 for
`feat(skills)`. Much of that growth came from bypass reviews: each found a spelling the scanner
did not read (a variable in a path word, a loader variable, a case-folded path, one more way to
enter a container) and each was closed with more scanner.

The same gate lets `./deploy.sh` and `python3 scripts/seed.py` through unread, whatever they
hold. A model that means to get past the gate writes a file and runs it, so reading commands
more closely never closes the determined case. It only costs the honest one: 25 of 68 everyday
ops commands ask under the default rules in a project with a `package.json` and a `Makefile`, a
judged call takes about 265 ms, and a glob scan slower than 0.25 s asks on a busy machine.

## Decision

1. **The adversary is named.** The gate guards against a model that follows a request, a
   mistaken plan or injected text into a command written the way its tool's documentation
   writes it. It does not guard against a model composing a command to pass the gate. That case
   belongs to the host's sandbox and permission mode, the owner's `permissions.deny` block and
   the credentials the session holds.
2. **What the gate reads stays as it is.** Lists, pipelines and subshells; wrappers and entry
   commands; a shell's `-c` string; `make` and `mise` targets; substitution bodies; a literal
   variable put in. This ADR removes nothing: a removal is its own decision, with the tests that
   show what it gives up.
3. **What it does not read, it does not grow to read.** No new shell construct, expansion form,
   encoding, interpreter or file format is modelled. A script or a program the session runs is
   not read, in any spelling. Which answer each unread class gets is the next decision (rule
   classes and host modes), not this one.
4. **A finding changes the gate in two cases only.** (a) A plain form gets the wrong answer: a
   command taken from a transcript, a dogfood session or a tool's documented usage is silent
   where its class asks, or asks where its class is silent. (b) A plain form reaches a `never`
   target. A finding that needs a spelling chosen to evade (quoting, expansion, letter case, an
   indirect loader, a file that carries the command) is recorded in `FINDINGS.md` as
   `outside the model (ADR-0010)` and closed without code.
5. **Wrap stops searching for evasions.** The security review of a gate change checks the
   changed rows against their plain forms and against the `never` list. A bypass review runs on
   the owner's request, and its findings pass through point 4.
6. **A false ask is a defect.** A plain command that asks without a reason under point 1 is a
   finding of the same rank as one that is wrongly silent.

## Alternatives considered

| Option | Why not |
|---|---|
| Keep closing every bypass found | No end: the script file stays open, and each closure adds asks, latency and code to review. |
| Shrink the scanner now | Not evidenced yet: which constructs can go without a plain form changing its answer has to be measured first. |
| A size budget enforced in CI | A number to game; point 4 decides by kind, which is what a reviewer can check. |
| A real sandbox inside cobot | The hosts ship theirs; cobot would duplicate it and still not own the credentials. |

## Consequences

- The residual is stated instead of chased. The README's Security section says the gate is a
  guard against mistakes, not a sandbox, so nobody reads it as one.
- Some bypass reports will be closed unfixed. Residuals accepted earlier one by one (F-59) fall
  under the same rule.
- The scanner can now be simplified safely, because its edge is written down: a later change may
  remove a construct when the plain-form tests stay green.
- This ADR lowers no ask count by itself. It makes the next decision possible: sorting the rows
  into classes and leaving local, reversible steps to the host's mode.
