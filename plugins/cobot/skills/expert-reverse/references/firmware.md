# Firmware and binary triage

Method, not facts about a tool: the flags each step relies on are in `tools.md`, with their
sources. Every step below is the inspect layer unless it says otherwise.

## First pass on an image

1. **Identity.** `file <image>`, `sha256sum <image>`, the size. Record the origin (the owner's
   device dump, a vendor download and its URL, a stranger's upload) and the checksum.
2. **Layout.** `binwalk <image>` (a scan, no extraction) for embedded headers, filesystems and
   compressed blocks, each with its offset. An offset list is observed; "this is the kernel" is
   inferred until its header is read.
3. **Strings.** `strings -n 8 <image>` piped to `grep` for hostnames, URLs, ports, MQTT topics,
   certificate subjects and version banners. A string proves the bytes are present, not that the
   code uses them.
4. **Entropy and gaps.** High-entropy regions with no header are encrypted or compressed:
   say which is inferred, and what would settle it.

## Extraction (run layer)

`unblob` and `binwalk -e` write many files from hostile input; both have had path-traversal
bugs. They run only in the sandbox, with the image mounted read-only and `out/` as the only
writable folder, under the capture root. Nothing extracted is ever executed on the host, and a
path under the capture or extraction roots is never a command on the host.

## An ELF from the image

- `rz-bin -I` (architecture, endianness, stripped or not), `-l` (libraries), `-i` (imports),
  `-s` (symbols), `-z` (strings in data sections), `-S` (sections).
- Imports are the cheapest map of behaviour: `connect`, `SSL_*`, `mosquitto_*`, `esp_*`,
  `curl_*` name what the code can do. "Can" is observed; "does, when" is not.
- Function-level reading (disassembly, decompilation) is the lead's at the prompt, or Ghidra
  headless in the sandbox. A probe stays on `rz-bin` and `objdump -d` of a named section.

## Device dumps

A flash dump read back from a device holds its Wi-Fi credentials, device keys and NVS: treat
it as a secret. It stays in the backup folder (`captures.md`); probes read it there, and the
record carries only its path, size and sha256, and redacted excerpts.

## What a first pass ends with

- An inventory of what was observed, with offsets and commands.
- Inferences, each with what would confirm it (a capture, a run, a read of a partition).
- The unknowns ledger, each row with the access still needed.
- No conclusion about behaviour at run time from static evidence alone.
