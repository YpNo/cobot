# Evidence — how a conclusion says what it rests on

Shared by `/cobot:debug`, `/cobot:reverse` and the experts that study devices. A conclusion is
only as strong as its weakest piece of evidence, and the record says which piece that is.
Adapted from the evidence model of `morluto/rea` (owner-ideas-03 §1, R-1 to R-4, R-7, R-8),
read 2026-11-09; its code and its server are not used.

## Grade every claim on two axes

**Confidence**: how the claim was reached.

| confidence | means |
|---|---|
| observed | a command's output shows it, with the command and its exit code |
| derived | follows from observed facts by a step anyone can check (a decode, an offset sum, a hash) |
| inferred | a reading of the facts that another reading could replace; say which |

**Authority**: where the evidence comes from.

| authority | means |
|---|---|
| shipped artifact | the firmware, binary, image or package the device or the system actually runs |
| controlled replay | a run or capture the lead declared (below) and observed on a target it named |
| historical reference | a log, a past capture, a commit, an issue: true then, maybe not now |
| external service | a vendor page, an API answer, a forum post: what someone else says |
| analyst inference | the lead's or a probe's own reasoning, with nothing outside to check it |

Write the grade as `observed · shipped artifact`. Add **isolation** (where it ran: host, the
named container, the device) and **limitations** (what the evidence cannot show) whenever they
change how far the claim reaches.

## Keep observations, inferences and unknowns apart

- A record has three lists, never mixed: what was observed, what is inferred from it, and what
  is still unknown.
- Static analysis never claims to have seen execution. "The binary calls `connect` to port
  8883" is observed in the disassembly; "the device talks to the broker on 8883" is inferred
  until a capture shows it.
- A verdict of `confirmed` needs at least one `observed` piece behind it. A conclusion that
  rests on `analyst inference` alone is `inconclusive`, whatever it sounds like.

## The unknowns ledger

Each unknown is one row: the question, why it matters, and the access still needed to settle
it (a capture, a read of a partition, the owner's answer, a device step). An unknown closes only
on `observed` evidence, with the command that closed it. It never closes because the question
stopped mattering: then it is dropped, and the record says so.

| # | unknown | matters because | access needed | status |
|---|---|---|---|---|
| U1 | <question> | <what it blocks> | <capture, read, answer, device step> | open / closed by `<command>` / dropped: <why> |

## Declare before you run

Before any run, capture or device step, write five lines and only then act:

- **target**: the exact file, container, port or device, as named;
- **input**: what is fed in (arguments, a payload, a stimulus);
- **expected**: what you will see if the hypothesis holds;
- **failure signal**: what you will see if it does not, or if something went wrong;
- **stop condition**: when to stop: a time limit, a count, the first side effect.

A prediction no observation could refute is not one: say so and do not run. In the debug path,
the investigator's `Prediction:` line is the declaration for a read.

## Say who acted

Each observation says whether it was **passive** (reading a file, a log, a recording that
already existed) or **acted** (the agent ran something, sent a packet, pressed a button, wrote to
a device) and what that action was. An acted observation may have changed what it observed.

## Bounded negatives

Not finding something is evidence only as far as the search went.

- "Not found" names its bounds: "no `mqtt` string in the 3 of 5 partitions read", never "no MQTT".
- The last page of a log, the first N packets, the partitions you could open: none is proof
  of absence. "No partition table found" is `unknown`, not "there is none".
- A refuted hypothesis says what was searched, so the next round does not repeat it.
