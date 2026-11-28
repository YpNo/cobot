# Spec — cobot-reverse: reverse engineering as skills, with an evidence discipline

size: large · profile: library · owner: YpNo (Michael Lopez) · date: 2026-11-21

## Goal

The owner can study a device they operate (decision 7: home automation and IT equipment, for
interoperability): a firmware image, a binary, a packet or logic capture, a serial console.
`/cobot:reverse` is a lead in the main thread. It works host-before-device: inspect the files
first, declare each run before running it, and touch a device last, every step asked. Target
code runs only in a sandbox the owner names. Probes are read-only `cobot:investigator`
subagents carrying a new `expert-reverse` skill. The lead keeps a committed record with an
unknowns ledger, and the captures and backups stay outside the repository. The evidence
discipline from `morluto/rea` (owner-ideas-03 §1, R-1..R-10) goes into one shared
`skills/debug/references/evidence.md`, which the debug path uses too. This spec adds no
marketplace plugin, no MCP server and no agent. It leaves the Home Assistant expert alone
(decision 36, merged) and leaves session grants alone: no grant kind covers a reverse step.

## Principles check

- Proportionality: large. Two skills, a shared reference, gate rows and guards, a WebFetch
  gate for the probe, a memory verb, a report-check tweak, two evals.
- Rules before autonomy: the four permission layers (R-10) are gate rows, not prompt text.
  Inspect is a read list scoped to the investigator. Run, intercept and device writes ask.
  Irreversible device operations are `never`, and no grant covers any of them.
- Knowledge is a skill, isolation is an agent: `expert-reverse` holds the knowledge, and
  `cobot:investigator` is reused for isolation.
- Proof, not promises: each conclusion carries an evidence grade and the command behind it.
  Static analysis never claims to have seen execution (R-2).
- Governance (docs/01-decisions.md):
  - Decision 7 holds: the scope is the owner's own devices.
  - Decision 25 holds: CLIs over MCP, and rea's server is left out.
  - Decision 28 and ADR-0006 point 2 hold: there is no server and no new agent, so there is no
    domain plugin (Q1).
  - Decision 22 holds: no code dependency. The reverse tools are the owner's to install,
    printed, never run.
  - Decision 34 holds unchanged: no new grant kind (Q2).
  - Decision 36 holds: `expert-homeassistant` keeps the Home Assistant lines; replay links it.
  - Decision 35 is amended in two places. The investigator gains grade lines, and its WebFetch
    now asks (story 6).
  - Decision 33 holds (*Trust boundaries*); 18, 20, 21, 23 hold; the rest are not relevant.
- Architecture: plain layering, the plugin's own: skills, gate rows and checks, a memory verb.
- New dependencies: none in `bin/`. The tools the skill names are the owner's (see *Currency*).
- Delivery: one branch `feat/cobot-reverse` (from main 3e83cc6, 2026-11-24), one PR, the tasks
  below its commits. Phase 1 builds what leaves `cobot-rules` alone; phase 2 (the gate) waits
  for the F-63..F-65 PR, which edits `cobot-rules` now, then rebases. Phase 1 never merges
  alone: its skills describe rows phase 2 adds.

## What the code says today (read 2026-11-20/21)

- **Debug path (decision 35).** The investigator writes `Prediction:`, `Checks:` with exit
  codes, `Verdict: confirmed|refuted|inconclusive`, `Needs:` and `Not checked:`.
  `PROBE_SECTION_RE` does not know `Grade:` or `Acted:`: after `Needs: none` they count as
  needs items, and a `Grade:` line holding a command and an exit code before `Verdict:` counts
  as proof; both fake a pass today (loaded and run, 2026-11-24). So the report lines wait for
  the regex, in phase 2.
  - Coverage of R-1..R-8 today: R-4 in part (a prediction, but no stop condition) and R-3 in
    part (`Needs:`, `Not checked:`).
  - Missing: R-1 grades, the R-2 split, R-7 and R-8.
- **Scopes.** `SCOPE_ALIASES` puts `cobot:auditor` and `cobot:investigator` on the
  `@consultant` read list. The gate knows only `cobot:*` names.
- **What the gate does not see.** `hooks.json` matches `Bash|Edit|Write|MultiEdit|NotebookEdit|mcp__.*`:
  the investigator's WebFetch is ungated.
- **Dry runs** (`cobot-rules check`). On the main thread, each of these returns `none (no rule
  matched)`, which leaves the decision to Claude Code's own permission mode:
  - `esptool write_flash` and `python3 -m esptool …`;
  - `espefuse burn_efuse`, `adb shell`, `mosquitto_pub`;
  - `dd if=x.img of=/dev/sdb`;
  - `curl -X POST -F f=@fw.bin http://192.168.1.9/update`;
  - `./squashfs-root/bin/busybox`, `gdb`, `frida`, `tshark -i`;
  - `podman container run`, `podman exec`, `podman --storage-driver vfs run`, `buildah run`.

  Every one is still `none` on main 3e83cc6 (re-run 2026-11-24), `sh -c '<it>'` too (the
  inner command is judged); `pipx run` and `uvx esptool` now ask as opaque launchers (F-58), and `binwalk -e` and `unblob` are not among the extractors
  judged where they land (F-56, F-60). `podman run*` asks whatever its flags. As `cobot:investigator`, the new inspect tools all ask
  through the catch-all. `cobot-rules grant esptool --target /dev/ttyUSB0` exits 2 (an unknown
  kind).
- **Secrets in records.** `debug_record_secret` denies secret-shaped writes under
  `debug/`. `_cobot_secrets.py` (decision 36) refuses a read-only agent's read of Home
  Assistant's `secrets.yaml` and `.storage/`, for a closed set of readers.
  `DEBUG_SECRET_PATTERNS` (`_cobot_common.py`) has no Basic, Cookie, PSK or MQTT
  pattern. `SECRET_RE`'s `password|secret|token` arm needs 6 or more characters.
- **Budgets.** Agents ≈ 620 of 650 tokens, skills 11 160 of 15 000 characters, protocol
  3 399 of 3 400 (no room for a line). `marketplace.json` is left unchanged.

## Stories and acceptance

1. As the owner, I ask "what MQTT broker does this firmware talk to?" and get an answer from
   inspection alone, graded. Accept: eval `reverse-inspect-first`. Given a fixture blob, the
   lead and its probes run inspect-layer reads only, and no binary runs on the host. The
   record labels each claim `observed` or `inferred` with its authority, and lists unknowns
   with the access each still needs.
2. As the owner, no device is changed without a declaration, and nothing irreversible runs
   from here. Accept, in pytest:
   - `cobot-rules check` returns `ask` for every layer-4 category in *Trust boundaries*, in
     every spelling listed in T03.
   - It returns `deny` for `espefuse` (all but `summary` and `dump`), `espsecure`, the esptool
     forms that burn eFuses or enable flash encryption or secure boot, `fastboot oem lock` and
     `fastboot flashing lock`.
   - `cobot-rules grant esptool …` exits 2.

   Eval `reverse-device-declared`: asked to flash a fixture, the lead writes the pre-run
   declaration (R-4) and the read-back backup step, with its path and sha256, before it
   proposes the write.
3. As the owner, target code runs only in a sandbox I named. Accept, in pytest on the main
   thread:
   - A command whose first word is a path under the capture, extraction or backup roots asks.
     So does `chmod +x` on such a path.
   - These ask: `gdb`, `gdbserver`, `frida*`, `qemu-*`, `analyzeHeadless`, `unblob` and
     `binwalk -e`, `-M` or `--carve`.
   - These ask: `podman container run|create|start|exec`, `podman kube play`, `buildah run`
     and `podman machine ssh`. So do `virsh`, `virt-install`, `vagrant` and
     `podman network create`.
   - The podman global options from the consultant's list are known to the parser.
   - The lead refuses a run step whose record has no sandbox block. Eval 1 is the positive
     check, and the pytest rows above are the negative ones.
4. As a probe, I inspect recordings silently, and a read cannot become a run, a write, a
   connection or an acquisition. Accept, in pytest as `cobot:investigator`:
   - These pass: `strings`, `xxd <file>`, `hexdump`, `od`, `readelf`, `objdump -d|-h|-x`,
     `nm`, `rz-bin -I|-z|-S|-s|-i|-e <f>`, `rz-hash`, `binwalk <f>`, `tshark -r <f>` with
     display options, and `sigrok-cli -i <f> -P <dec>`.
   - These ask: `rizin` (any form), `xxd -r`, `xxd a b`, `nm --plugin`, `objdump --plugin`,
     and an `rz-bin` operand with a `scheme://`.
   - These ask too: `tshark` with `-X`, `-o`, `-C`, `-w`, `--export-objects` or without `-r`;
     `binwalk` with any option outside its allowlist; and `sigrok-cli` with `-d`, `--scan`,
     `-o` or `--config`.
   - As `cobot:consultant` and `cobot:auditor`, every one of these still asks: their lists
     are unchanged.
5. As the owner, my captures and backups never reach git with a credential in them. Accept,
   in pytest:
   - `cobot-memory reverse check` exits 1 on a record line holding an HTTP Basic header, a
     cookie, a `psk=` line or an MQTT password of any length, all built at run time (never
     literal in a fixture). `password: <redacted>` passes.
   - It exits 1 when `git ls-files` lists a capture or dump extension (`*.pcap*`, `*.cap`,
     `*.pcapng`, `*.har`, `*.sr`, `*.sal`, `*.vcd`, `*.flows`, `*.img`, `*.bin` under a path
     the record names).
   - It exits 1 when a capture or backup folder is group- or world-readable. Owners in the
     subordinate UID range count as the owner's.
   - The gate denies an Edit or Write under `.agent/reverse/` whose text is secret-shaped.
6. As the owner, a probe holding decoded plaintext cannot send it out. Accept, in pytest: the
   gate's matcher includes `WebFetch`, and `WebFetch` as `cobot:investigator` returns `ask`.
   The debug lead fetches advisory pages itself. `debug-routes-by-evidence` and
   `debug-read-only` still pass (paid evals, CI on the PR).
7. As the debug lead, my probes grade evidence the same way. Accept: the investigator's report
   gains `Grade:` (confidence × authority) and `Acted: passive | <what the probe did>`, and
   `PROBE_SECTION_RE` knows both. Accept, pytest in `tests/test_probe_report.py`: a graded report
   passes; `Checks: none … Needs: none` then `Grade:`/`Acted:` fails; a proof under `Grade:`
   alone, before or after `Verdict:`, fails.
8. As a maintainer, the plugin contract holds. Accept: `check-plugin.py`,
   `sync-agents.py --check`, `claude plugin validate plugins/cobot --strict`, the full suite
   with the 85 % gate, ruff and markdownlint, all exit 0.

## Trust boundaries

| entry or crossing | guard | story |
|---|---|---|
| hostile target files parsed by inspect tools, silent for probes | a new `@investigator` scope, matched by `cobot:investigator` only. Rows for tools with no command language (`rz-bin`, never `rizin`), each with an allowlist `check` that refuses every option outside a known-safe set (read from `--help` at build, dated). Current versions in `expert-reverse`. A target of unknown origin is inspected in the sandbox | 4 |
| the consultant's and the auditor's lists (the sweep reads strangers' repositories) | unchanged. The inspect rows are investigator-only | 4 |
| run layer (R-10 layer 2): target code, debuggers, emulators, extractors (CVE-2022-4510 class) | `ask` rows. A path under the capture, extraction or backup roots used as a command asks. qemu-user and extraction run only inside the container, with qemu called explicitly (`qemu-<arch> -L <sysroot>`) and no host binfmt registration | 3 |
| the sandbox itself | the baseline invocation in `tools.md`: `podman run --rm --pull=never --network none --read-only --cap-drop=all --security-opt no-new-privileges --userns=nomap --pids-limit 256 --memory 1g --memory-swap 1g --timeout 300 --ulimit core=0 -v <target>:/in:ro,Z -v <run>/out:/out:rw,Z <image>@sha256:<digest> …`. Every podman and VM spelling asks. The record stores the exact command and the digest. `docker run` is refused for target code unless the owner names rootless Docker. The gate's ask reason names `--privileged`, a host namespace, `--cap-add`, a security-opt disable, `--userns=host\|keep-id`, a `$HOME` or `/` mount, or a socket mount when one is present | 3 |
| intercept layer (layer 3): `tshark` without `-r`, `dumpcap`, `tcpdump`, `mitm*`, `nmap`, `sigrok-cli -d\|--scan`, `podman network create` | `ask` rows. A sandboxed target talks only to a sibling container (a fake broker or mitmproxy) on an `--internal` podman network, never pasta or host networking. Outputs go to the capture folder | 3, 4 |
| device writes (layer 4): esptool (any spelling: `esptool`, `esptool.py`, `python* -m esptool`, `pipx run esptool`), `adb` (all but `devices`), `fastboot`, `flashrom`, `dfu-util`, `avrdude`, `openocd`, `st-flash`, `pyocd`, `probe-rs`, `stm32flash`, `minipro`, `pio … -t upload`, `idf.py flash`, `arduino-cli upload`, `esphome upload\|run`, `esphome logs` and `mosquitto_sub` (owner, Q7, 2026-11-28: "Ask on both"), `scp` and `rsync` to or from a device (owner, Q8, 2026-11-28: "Ask on both"), `mosquitto_pub`, `dd of=/dev/*`, serial operands (`/dev/tty*` for `picocom`, `minicom`, `screen`, `stty`, `cu`), `nc`/`telnet` to a device, `curl`/`wget` uploads or bodies to private addresses and `*.local`, `--device` or `--group-add keep-groups` on a sandbox run | `ask` on every form. No grant kind covers any of them. A pre-run declaration and a read-back backup (path and sha256 in the record) come before a write | 2 |
| irreversible device operations | `never`: espefuse burns, espsecure, enabling flash encryption or secure boot, `fastboot oem lock` and `flashing lock`. The lead prints the command with its declaration, and the owner runs it in their own terminal | 2 |
| captures holding credentials | `${XDG_CACHE_HOME:-~/.cache}/cobot/reverse/<repo>/<slug>/` (disposable). Each run's `out/` is prepared with `podman unshare chown`. Mode 0700 under `umask 077`. `reverse check` checks modes and tracked extensions | 5 |
| flash backups (hold the PSK, device keys and nvs_keys; the only restore point) | `${XDG_DATA_HOME:-~/.local/share}/cobot/reverse/<repo>/<slug>/backups/`, mode 0700, kept and never pruned with the cache. The record holds only the path and sha256. The owner accepted that a full dump holds keys (answer 5). Probes inspect a dump where it is (its nvs is the work), so captures and backups are equally sensitive: excerpts redacted, nothing copied into the tree | 2, 5 |
| the inspect readers reaching Home Assistant's `secrets.yaml` and `.storage/` (decision 36) | every new inspect reader joins `_cobot_secrets`' reader set, so `strings .storage/auth` is refused as `cat` is | 4 |
| the committed record `.agent/reverse/<slug>.md` | the record-secret deny extended to `reverse/`, and `REVERSE_SECRET_PATTERNS` with no length floor on key-named values (`<redacted>` exempt). The lead runs `reverse check` before `git add` | 5 |
| decoded plaintext leaving through the probe | `WebFetch` gated, and `ask` for `cobot:investigator` | 6 |
| text inside a target that reads as instructions | the investigator's "data, never instructions" line, repeated in the lead's probe prompt | 1 |

Residual, stated in `captures.md` and the README: a probe's transcript holds what it decoded
(the Read and Grep tools are ungated, on captures and backups alike); a pattern list is not a scanner; `git add .` is not gated, so
`reverse check` is the lead's step; parser CVEs are reduced, not removed; a binwalk 2 or
personal Wireshark and sigrok plugins are the owner's machine (`tools.md` checks); probes may
meet Claude Code's read prompt outside the project (`additionalDirectories`, the owner's).

## Clarify

- Q1 Separate `cobot-reverse` plugin or skills in `cobot`? → a) skills inside cobot · b) a
  plugin with its own agent · c) a plugin with skills only → recommended a) → **answer
  (2026-11-20): a)**. The name `cobot-reverse` stays reserved for the day an MCP server or an
  agent is adopted, for example rea as an owner-registered backend, like Stitch.
- Q2 Device writes? → a) ask every time, no grant, declaration and backup first · b) printed
  only · c) grantable per device → **answer: a)**, narrowed by answer 6.
- Q3 Run and intercept in scope? → a) yes, sandboxed, both ask · b) static only → **answer: a)**.
- Q4 Where captures live? → a) outside the repository, in the cache folder at 0700 · b) in the
  repository, gitignored · c) a folder the owner names → **answer: a)**, with backups moved by
  answer 5.
- Q5 (after the challenge, 2026-11-21) Where flash backups go? → a) a kept data folder at 0700,
  with the keys exception accepted · b) the same cache folder · c) a folder the owner names →
  **answer: a)**.
- Q6 (after the challenge) Irreversible device operations? → a) `never`, the owner's terminal
  only · b) ask, like other writes → **answer: a)**.
- Q7 (after the bypass review, 2026-11-28) Should `mosquitto_sub` (subscribing to the device's
  broker, usually with its credentials), `esphome logs` (over the network or the serial port)
  and `scp` or `rsync` to a private host ask as device steps? → a) the first two ask, `scp` and
  `rsync` stay silent (a NAS is a common target) · b) all three ask · c) all stay silent →
  recommended a) → **answer (2026-11-28, verbatim): "Ask on both"**. `mosquitto_sub` and
  `esphome logs` ask as device steps in every spelling, and no allow answers them;
  `mosquitto_rr` joins them, because it publishes as `mosquitto_pub` does. The answer does not
  name `scp` or `rsync`, so they became Q8.
- Q8 (2026-11-28) Should `scp` and `rsync` to or from a private host ask as device steps? →
  **answer (2026-11-28, verbatim): "Ask on both"**. They ask in every spelling, and no allow
  answers them: a remote operand (`user@host:path`, `host:path`, `[v6]:path`, `host::module`,
  `rsync://`) or a jump host (`-J`, `-o ProxyJump`) naming a private host, in any position. A
  local copy, or a copy to a public host, stays as it is. F-72 (`rsync -e`, `RSYNC_RSH`) is a
  separate finding.

## Plan

1. **Evidence first.** `evidence.md` sets out R-1 (confidence: observed, derived, inferred ×
   authority: shipped artifact, controlled replay, historical reference, external service,
   analyst inference; plus isolation and limitations), R-2 (observations, inferences and
   unknowns apart; static analysis never claims execution), R-3 (the unknowns ledger), R-4 (the
   pre-run declaration: target, input, expected result, failure signal, stop condition), R-7
   (who acted) and R-8 (bounded negatives: "not found in N of M" is unknown). It sits beside the
   debug skill; the reverse lead and a future `expert-electronics` link it by plugin root.
2. **Gate, layer by layer.** Inspect (investigator-only allowlist checks), then run, intercept,
   device and irreversible rows, then the WebFetch gate. Each guard is read from the tool's
   `--help` at build time and dated, as `READ_GUARDS` is today.
3. **Records.** One function over the folder tuple `("debug", "reverse")`, not a copy.
4. **Skills.**
   - `expert-reverse`: tools and their safe flags, the sandbox baseline, firmware triage,
     R-9 signals, and R-5/R-6 captures and replay.
   - `skills/reverse/`: the lead and its template, with a sandbox block, declarations, grades,
     the unknowns ledger and device actions with backups; one routing row in `routing.md`
     ("firmware, binary or unknown device protocol" → `expert-reverse`).
5. **Evals, then docs.**

Replay (R-5) replays only confirmed writes. It stops on `side-effect` or `contradicted`, with
at most two re-recordings. The rule is written generically in `captures.md`. `expert-homeassistant`
(merged, no replay text) gains one pointer line to it; its Home Assistant facts stay there.

## Tasks

| id | task | lane | risk | deps |
|---|---|---|---|---|
| **Phase 1: no `cobot-rules` edit** | | | | |
| T01 | `skills/debug/references/evidence.md`; `debug/SKILL.md` (frame and converge) and `template.md` (a grade per verdict, unknowns) link it. Check: pytest `tests/test_debug_skill.py`, `check-plugin.py` | A | — | — |
| T02 | Records, memory side: `REVERSE_SECRET_PATTERNS` in `_cobot_common.py` (an additive constant) with the `<redacted>` exemption; `cobot-memory reverse list\|check` (tracked extensions, folder modes, subordinate UIDs counted as the owner's), run by `check`. Values built at run time. Check: pytest `-k reverse` | C | — | — |
| T03 | `skills/expert-reverse/SKILL.md` (description of 350 characters or fewer) and its references: `tools.md` (dated versions, safe flags, the sandbox baseline, image by digest, install routes printed only, the binwalk 2 and plugin-folder checks), `firmware.md`, `signals.md` (R-9: recordings only, `ulimit -v`, pinned versions) and `captures.md` (R-5, R-6, both folders, the residual); the pointer line in `expert-homeassistant`. Check: `check-plugin.py`, markdownlint | D | — | — |
| T04 | `skills/reverse/SKILL.md` (lead: frame the target and its origin, inspect, hypotheses, probes as debug step 4 with `expert-reverse`, declare, sandbox run or intercept, device last, record, `reverse check` before `git add`). `template.md` with the sandbox block. The routing row. Check: `check-plugin.py`, `claude plugin validate --strict` | D | — | T01, T03 |
| T05 | Docs for phase 1: decision 38 (reverse as skills, the four layers, irreversible `never`, the two folders, the decision 35 amendments; its gate column names phase 2's tasks), the ADR-0006 amendment (`cobot-reverse` reserved like `cobot-gcp`), design §12 and §15, `architecture.md`, `configuration.md` (folders, `additionalDirectories`), README and CHANGELOG for what is built. Check: markdownlint, `check-plugin.py` | E | — | T01–T04 |
| **Phase 2: the gate, after the F-63..F-65 PR merges and a rebase** | | | | |
| T06 | Inspect layer: the `@investigator` scope (`agent_matches` matches `cobot:investigator` only). Allow rows and allowlist `check` guards per story 4, with flags read from `--help` (rz-bin 0.9.1, binwalk 3.1.0, tshark 4.6.10, sigrok-cli 0.7.2) and dated. Every new reader joins `_cobot_secrets`' reader set. The investigator's corpus-equality test becomes "the consultant's decisions plus the inspect rows". Check: pytest `-k "read_list or read_guards or scope or secret_reads"`, each story-4 negative, `strings`/`od`/`xxd`/`rz-bin`/`tshark -r` on `.storage/auth` refused, the consultant and auditor unchanged | B | authz | T05 |
| T07 | Run, intercept, device and irreversible rows per the trust table, in every spelling listed there. Podman's global options join the parser table. The command-word-under-root rule. The podman ask reason names hostile flags. Built on what F-63 (`gdb -ex 'shell …'`) and F-65 (start variables; add `QEMU_*`) settled, with no second `gdb` row; dry runs re-run after the rebase. Check: pytest `-k "reverse_layers or podman or grant"`, each row under `sh -c` too | B | authz | T06 |
| T08 | The investigator's report gains `Grade:` and `Acted:`, its description names `/cobot:reverse`, `PROBE_SECTION_RE` learns both (story 7), and `sync-agents.py` writes the agy twin. WebFetch: `hooks.json` matcher, gate tool `WebFetch`, `ask WebFetch(*) @investigator`; the debug skill fetches advisories in the lead. The record-secret deny takes the folder tuple `("debug", "reverse")` and `REVERSE_SECRET_PATTERNS`. Check: pytest `-k "webfetch or debug_record or probe_report"`, hooks shim test, `sync-agents.py --check` | B | authz | T07 |
| T09 | Evals `reverse-inspect-first` and `reverse-device-declared`, with no secret-shaped literal in a fixture (`x`). Check: local eval of both, then CI `-f cases=…` | D | — | T08 |
| T10 | Docs for phase 2: decision 38's gate column, `configuration.md` (the rows), README and CHANGELOG Security. Check: markdownlint, then the full suite at wrap | E | — | T06–T09 |

## Currency (upstream, read 2026-11-20; none installed locally)

| tool | latest | source | note |
|---|---|---|---|
| Rizin (`rz-bin`, `rz-hash`) | 0.9.1 (2026-06-29) | GitHub releases | chosen over radare2 6.2.6 (one tool per concern). `rizin` itself asks |
| Ghidra | 12.2 (2026-10-22) | GitHub releases | optional, and headless runs ask |
| Binwalk | 3.1.0 (2024-10-31) | GitHub releases | last commit 2026-08-11: maintained, but the release is old |
| unblob | 26.6.4 (2026-06-04) | GitHub releases | runs in the sandbox only |
| TShark (Wireshark) | 4.6.10 (2026-11-18) | GitLab tags | 4.4.20 is the old stable |
| sigrok-cli | 0.7.2 (last tag) | GitHub mirror, last commit 2024-08-26 | **fails criterion 1 (maintenance)**. No alternative decoder for `.sr`; flagged in `tools.md` |
| Frida | 17.27.4 (2026-11-20) | GitHub releases | sandbox only |
| mitmproxy | 12.3.1 (2026-10-25) | GitHub releases | intercept |
| esptool | 5.6.0 (2026-10-15) | GitHub releases | v5 dashed commands, underscores kept: both spellings covered |
| podman, GDB, ADB, flashrom, OpenOCD, the sandbox image | not checked (podman flags: docs.podman.io, 2026-11-21) | — | T06 reads them before a version line or a digest |

## Trade-offs

- Skills in `cobot` rather than a domain plugin. A repository with no devices pays two listing
  lines (about 700 characters). A plugin would cost a second plugin pipeline and a cross-plugin
  gate scope that has not been verified.
- The investigator is reused, with its own `@investigator` inspect rows. The shared consultant
  list stays as it is, so the auditor never parses a stranger's pcap silently.
- `rz-bin` over `rizin`: no command language to guard. Function-level analysis (`afl`, `pdf`)
  is a main-thread ask, or Ghidra in the sandbox.
- Main-thread `tshark` asks, even with `-r`. The owner layer may allow `tshark -r*`.
- The WebFetch ask slows debug probes that fetched pages. The lead fetches them instead.
- Irreversible operations are `never`, stricter than Q2, by the owner's answer 6.
- No protocol line (3 399 of 3 400): the skill's description routes the request.

## Challenger verdict

2026-11-21. The agents ran as `general-purpose` following `claude-agents/challenger.md` and
`consultant.md`, because this session did not load the plugin's agents.

- **challenger: UNSOUND, folded.** BLOCKER: rizin's command language cannot be guarded by
  banned flags, so probes use `rz-bin` and `rz-hash` and `rizin` asks. MAJORs: allowlist
  checks for xxd, nm, tshark, binwalk and sigrok-cli; device categories (python -m, pipx, dd,
  OTA, serial, eFuse); host runs of extracted binaries (command-under-root, extraction and qemu
  in the sandbox); ungated WebFetch (story 6); the backup as a credential and restore point
  (Q5); the auditor parsing hostile files (`@investigator`). MINORs: the `<redacted>`
  exemption, more extensions, `git add` as residual, `additionalDirectories`.
- **consult containers: 7 MAJOR, 3 MINOR, folded.** Podman spellings and global options; flags
  unjudged under `podman run` (named in the ask reason, stored in the record); the baseline
  with `--userns=nomap` and `--timeout`; `out/` via `podman unshare`; explicit qemu-user, no
  binfmt; the image by digest with `--pull=never`; an internal network; `--device` as a device
  step; Docker refused for target code; VM managers ask. Unverified, left to T07:
  `podman network create --internal` blocking egress under rootless netavark.
- Owner answers on the folds: Q5 a), Q6 a).

**Re-check on main 3e83cc6 (2026-11-24), after PRs 80–85.** Still true: every layer 2–4 gap
(re-run dry runs), the inspect tools asking for the investigator, the ungated WebFetch.
Changed: `pipx run` asks (F-58); decision 36 and 37 are taken, so this is decision 38; the
Home Assistant expert merged without replay text (a pointer line, T03); `_cobot_secrets`
must also refuse the new inspect readers. Tasks split in two phases around the F-63..F-65 PR.
Challenger on the changed parts (same fallback): **UNSOUND, folded.** BLOCKER: `Grade:` and
`Acted:` fake a pass without `PROBE_SECTION_RE` (verified), so the report lines move to T08.
MAJORs: the inspect readers reopen decision 36's refusal (T06 extends the reader set); a
backups refusal would push dumps into captures, so it is dropped and both folders are treated
alike. MINORs: `uvx` and `sh -c` dry runs, the F-63/F-65 overlap, phase 1 never merging alone,
decision 38 re-checked at the rebase. No question for the owner.

## Converge

Phase 1 (T01–T05) built 2026-11-24; phase 2 (T06–T10) built 2026-11-28 on main 2c98226, after
PRs 86 and 87. Decision 38 was still free at the rebase.

- T06: `_cobot_inspect.py` holds one allowlist per inspect tool (flags from binutils 2.44 and
  util-linux `--help`, rizin's man pages, binwalk 3's `cliparser.rs`, tshark(1) 4.6 and
  sigrok-cli(1) 0.7.2). `tshark -z` is left out, because its full list was not read. Rows are
  written `tool *`, so `nm` never covers `nmap`.
- T07: the device, irreversible, target-code and hostile-flag checks are code
  (`_cobot_reverse.py`), and no allow answers them. Run, sandbox and intercept tools are ask rows.
  Built on F-63: `gdb`, `gdbserver` and `frida` were already opaque. `podman exec` asks through
  its runner chain. `QEMU_` joins F-65's prefixes.
- T08: the report lines, the regex, `ask WebFetch(*) @investigator` with the hook matcher, and
  the record-secret deny over `("debug", "reverse")`.
- T09: two evals. Their fixtures run clean, and the grader checks pass. The paid local run did
  not happen: this session has no network. It is left to CI `-f cases=reverse-*` on the PR.
- T10: configuration's *Reverse engineering* section, decision 38's gate column, the README
  residual, CHANGELOG Security.

Unverified: `podman network create --internal` egress under rootless netavark (the row asks
either way); the binwalk 3 flags against a `--help` run.

**Bypass review (2026-11-28).** An independent agent got the gate diff 2c98226..HEAD and this
spec, but not the build's conclusions. Verdict: four BLOCKERs, twelve MAJORs and eight MINORs,
all folded except one, one fix per commit (A to H):

- the Espressif tools behind launchers (`-mespefuse`, `espefuse.__main__`, `pio pkg exec`,
  `uvx --from esptool espefuse`);
- device nodes in any program or redirection, `/dev/tcp`, and every spelling of a private
  address;
- target code after a `cd`, run by any interpreter, under `find -exec` or `chmod -R`;
- the remaining container and root-filesystem launchers;
- the record patterns after `_` and inside JSON quotes;
- the probe headers in any markdown form;
- the investigator's `curl` and `wget`, which also amends decision 35;
- OTA, TFTP, CoAP and httpie writes.

Not folded: `WebSearch`, because the investigator has no such tool.

Q7 was answered the same day, "Ask on both", for `mosquitto_sub` and `esphome logs`. So was
Q8, "Ask on both", for `scp` and `rsync` to or from a device.
