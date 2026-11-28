# Captures, backups and replay

## Two folders, both outside the repository

| what | where | kept |
|---|---|---|
| captures, extractions, run outputs | `${XDG_CACHE_HOME:-~/.cache}/cobot/reverse/<repo>/<slug>/` | disposable: the record holds what matters |
| flash backups (read back before a device write) | `${XDG_DATA_HOME:-~/.local/share}/cobot/reverse/<repo>/<slug>/backups/` | kept: the only way to restore the device |

- Create each with `umask 077` and `mkdir -p -m 700`; files stay 0600. A sandbox run's `out/`
  is prepared with `podman unshare chown`, and stays inside the capture folder.
- Both hold secrets: a full flash dump has the Wi-Fi credentials, device keys and NVS (the
  owner accepted this for backups, spec cobot-reverse Q5); a capture has what the wire carried.
  Probes read them where they are; nothing is copied into the repository.
- The record names each file by path, size and sha256, never its content beyond redacted
  excerpts.
- `cobot-memory reverse check` fails on a capture or dump the repository tracks, and on either
  folder when group or others can read it. Run it before every `git add`.

## Recording hygiene (R-6)

- Record against a disposable instance or a device the owner named, never a neighbour's.
- Ask before any write the recording needs (a login, a config change): the gate asks too.
- Secrets the target needs come from the environment, never from the command line or the
  record.

## Replay (R-5)

- Replay only a confirmed write: one whose effect a later read confirmed. An unconfirmed write
  is a hypothesis, not a step to repeat.
- Each replay is declared (target, input, expected, failure signal, stop condition) and its
  outcome recorded as `confirmed`, `side-effect` (something else changed too) or
  `contradicted` (the expected change did not happen).
- Stop on `side-effect` or `contradicted`. Re-record at most twice; then the step goes to the
  unknowns ledger with what was seen.
- Home Assistant entities and services (what a replay drives there, and how to read the
  effect back) are `expert-homeassistant`'s; this file holds the discipline only.

## What stays residual

A probe's transcript holds what it decoded, and Claude Code's Read and Grep tools are not
gated, on captures and backups alike. A pattern list is not a scanner. `git add .` is not
gated: `reverse check` is a step, not an enforcement point. Parser bugs in the inspect tools
are reduced by current versions, not removed. A binwalk 2 on PATH, or personal Wireshark or
sigrok plugins, are the owner's machine: check for them before trusting a reading.
