# Packet and logic recordings

Decode is not acquire (R-9). A probe decodes recordings that already exist; recording is the
intercept layer, which the lead runs at the prompt and declares first.

## Reading a recording

- Packets: `tshark -r <file>` with `-Y <filter>` and `-T fields -e <field>` for the fields that
  matter, `-c <n>` to cap the count, `-n` to keep name resolution (and its DNS traffic) off.
  Never `-w`, `--export-objects`, `-X`, `-o` or `-C` in a probe: they write, run Lua or change
  what the dissectors do.
- Logic: `sigrok-cli -i <file>` with `-P <decoder>` and `-A <annotations>`; never `-d`,
  `--scan`, `-c`/`--set` or `-o` in a probe: they touch hardware or write.
- Bound the memory a decoder may take on a large or hostile file: run it under
  `ulimit -v <kB>` in a subshell, and say in the record that a larger file was cut.
- Pin and record the versions that decoded it (`tshark --version`, `sigrok-cli --version`):
  a dissector or decoder change can change the reading.

## What a decode proves

- A decoded field is `observed` with the authority of the recording: `controlled replay` when
  the lead declared and made the capture, `historical reference` for an older one.
- A protocol identified by port or by a heuristic dissector is `inferred` until a field that
  only that protocol has decodes cleanly.
- The first N packets, or the part of a trace that was read, bound every negative: "no CONNECT
  in the first 500 packets" is not "never connects" (`../../debug/references/evidence.md`).

## Credentials in recordings

Recordings carry what the wire carried: MQTT CONNECT passwords, HTTP Basic and cookies, Wi-Fi
handshakes, API tokens. A record quotes at most 20 lines and 2000 characters per excerpt, with
each value replaced by `<redacted>`; `cobot-memory reverse check` refuses one that slipped
through, a short value included.
