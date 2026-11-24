# Reverse engineering — tools, versions and safe flags

Format: `- [verified YYYY-MM-DD · src: <url>] claim`. A `reported` line was not read at its
source: confirm it from the installed `--help` before a command rests on it. Install routes
are printed for the owner, never run (decision 29); no tool here is a cobot dependency.

## Versions (upstream releases)

- [verified 2026-11-20 · src: https://github.com/rizinorg/rizin/releases] Rizin 0.9.1 (2026-06-29) is the latest release; it ships `rz-bin` and `rz-hash`. Chosen over radare2 (6.2.6, 2026-11-05): one tool per concern.
- [verified 2026-11-20 · src: https://github.com/NationalSecurityAgency/ghidra/releases] Ghidra 12.2 (2026-10-22) is the latest release; headless analysis (`analyzeHeadless`) runs Java and scripts and writes a project, so it runs in the sandbox.
- [verified 2026-11-20 · src: https://github.com/ReFirmLabs/binwalk/releases] Binwalk 3.1.0 (2024-10-31) is the latest release of the Rust rewrite; the last commit is 2026-08-11, so it is maintained. Binwalk 2 (Python) has the same command name, other flags and Python plugins: check `binwalk --version` before trusting a flag.
- [verified 2026-11-20 · src: https://github.com/onekey-sec/unblob/releases] unblob 26.6.4 (2026-06-04) is the latest release.
- [verified 2026-11-20 · src: https://gitlab.com/wireshark/wireshark/-/tags] Wireshark and TShark 4.6.10 (2026-11-18) is the current stable; 4.4.20 is the old stable. Dissectors parse hostile input: keep it current.
- [verified 2026-11-20 · src: https://github.com/sigrokproject/sigrok-cli] sigrok-cli 0.7.2 is the last tag and the mirror's last commit is 2024-08-26: it fails the maintenance criterion, and nothing else decodes `.sr` sessions with sigrok's decoders. Use it on recordings only, and say so in a record that rests on it.
- [verified 2026-11-20 · src: https://github.com/frida/frida/releases] Frida 17.27.4 (2026-11-20); run layer, sandbox only.
- [verified 2026-11-20 · src: https://github.com/mitmproxy/mitmproxy/releases] mitmproxy 12.3.1 (2026-10-25); intercept layer.
- [verified 2026-11-20 · src: https://github.com/espressif/esptool/releases] esptool 5.6.0 (2026-10-15).

## Inspect: what is safe, what is not

- [verified 2026-11-24 · src: https://raw.githubusercontent.com/rizinorg/rizin/dev/binrz/man/rz-bin.1] `rz-bin` reads with `-I` (info), `-z` (strings in data sections), `-zz` (raw strings), `-S` (sections), `-s` (symbols), `-i` (imports), `-e` (entry points), `-H` (header fields), `-l` (libraries), `-j` (JSON). It writes with `-o` (output file or folder), `-O` (write and extract operations), `-x` (extract contained binaries) and `-C` (create a binary); `-k` runs an sdb query; `-dd` and `-PP` reach the network (debuginfod, PDB download); `-F` forces a plugin. `RZ_NOPLUGINS` skips shared plugins.
- [verified 2026-11-24 · src: https://raw.githubusercontent.com/rizinorg/rizin/dev/binrz/man/rz-hash.1] `rz-hash -a <algo>[,<algo>]` hashes a file; `-c <value>` compares (exit 0 on a match); `-E`/`-D` encrypt or decrypt and are not inspection.
- [verified 2026-11-24 · src: https://www.wireshark.org/docs/man-pages/tshark.html] `tshark -r <file>` reads a recording; `-Y` filters, `-T fields -e <field>` selects fields, `-V` prints details, `-c` caps the packet count, `-n` turns name resolution off. `-w` writes packets, `--export-objects` writes files, `-X lua_script:` runs Lua, `-o` sets a preference and `-C` picks a profile. Without `-r`, tshark captures live on the first non-loopback interface.
- [verified 2026-11-24 · src: https://sigrok.org/wiki/Sigrok-cli] `sigrok-cli -i <file>` (`-I <format>`) decodes a recording with `-P <decoders>` and `-A <annotations>`. `-d <driver>`, `--scan`, `-c` with `--set`, `--continuous`, `--samples` and `--time` touch hardware; `-o <file>` writes.
- [reported 2026-11-24 · src: https://github.com/ReFirmLabs/binwalk (README; the Usage wiki did not render)] A bare `binwalk <file>` identifies embedded data and extracts nothing; extraction and carving are options (`-e`, `-M`, `--carve`) to be confirmed from `binwalk --help` on the installed 3.x.
- [verified 2026-11-24 · src: https://unblob.org/guide/] unblob always extracts: into `<file>_extract` next to the input, or the folder `-e/--extract-dir` names; `-f` removes existing outputs first. It belongs to the run layer.

## Device steps (esptool)

- [verified 2026-11-24 · src: https://docs.espressif.com/projects/esptool/en/latest/esp32/esptool/basic-commands.html] esptool 5 documents dashed commands (`write-flash`, `read-flash`, `erase-flash`, `read-mac`, `flash-id`). A full backup: `esptool -p <port> read-flash 0 ALL <backup folder>/flash.bin` (ALL detects the size). Whether the underscore spellings still run is not stated there: the gate treats both as the same command.
- [verified 2026-11-24 · src: https://docs.espressif.com/projects/esptool/en/latest/espefuse/index.html] eFuse burning only goes from 0 to 1 and is never cleared; `burn-efuse`, `burn-block-data`, `burn-bit`, `burn-key`, `burn-key-digest`, `burn-custom-mac`, `read-protect-efuse`, `write-protect-efuse` and `set-flash-voltage` burn. Each asks the operator to type BURN unless `--do-not-confirm` is given. `summary` and `dump` read.
- [verified 2026-11-24 · src: https://docs.espressif.com/projects/esptool/en/latest/esp32/esptool/advanced-commands.html] `erase-flash` is refused on a chip with Secure Boot or Flash Encryption unless `--force` is given; `write-mem` and `load-ram` change RAM, `dump-mem` writes a file.

## Sandbox

Target code, an emulator, an extractor or Ghidra headless runs in a rootless podman container
the record names, from an image pinned by digest, never from a moving tag:

```text
podman run --rm --pull=never --network none --read-only --cap-drop=all \
  --security-opt no-new-privileges --userns=nomap --pids-limit 256 --memory 1g \
  --memory-swap 1g --timeout 300 --ulimit core=0 \
  -v <target>:/in:ro,Z -v <run folder>/out:/out:rw,Z <image>@sha256:<digest> \
  qemu-<arch> -L /sysroot /in/<binary>
```

- [verified 2026-11-21 · src: https://docs.podman.io/en/latest/markdown/podman-run.1.html] `--userns` defaults to `host`: rootless, the container's root is the owner's UID, so an escape reaches the home folder; `nomap` (rootless only) leaves the owner's UID unmapped.
- [verified 2026-11-21 · src: https://docs.podman.io/en/latest/markdown/podman-run.1.html] `--memory` and `--cpus` are not supported on cgroups v1 rootless systems; `--timeout` has conmon kill the container after N seconds (the declaration's stop condition); `--pull=never` fails when the image is not local.
- Prepare `out/` with `podman unshare chown` so the unmapped container user can write it.
- Call qemu-user explicitly inside the container; never register binfmt handlers on the host:
  that makes every foreign binary on the host run transparently.
- Never `--privileged`, a host namespace, `--cap-add`, a disabled security option,
  `--userns=host|keep-id`, a mount of `/`, the home folder or a socket, `--device` (a device
  step, declared like any other), or `docker run` (rootful Docker is root on the host).
- Runtime traffic goes to a sibling container (a fake broker, mitmproxy) on a
  `podman network create --internal` network, never pasta or the host network. Whether
  `--internal` blocks egress under rootless netavark is not verified yet: check with one
  declared probe before relying on it.
