# Reverse — <device or file>

status: open | closed · date: <YYYY-MM-DD> · owner: <who>

## Question

<what must interoperate, and why>

## Target

- file or device: <name, model, firmware version>
- origin: <the owner's device | vendor download <url> | other: <what>>
- sha256: <hash> · size: <bytes>

## Sandbox

<kind: podman | VM> · image: <name>@sha256:<digest> or VM <name> · network: none | internal
<name> · shares: <target read-only, out/ read-write> · passthrough: none | <device, declared>

Or: none — no run or capture step in this study.

## Folders

- captures: `<capture folder>` · backups: `<backup folder>` (both 0700, outside the tree)

## Findings

| # | finding | grade | evidence |
|---|---|---|---|
| 1 | <one sentence> | <observed · shipped artifact> | `<command>` → exit <n> |

```text
<excerpt: at most 20 lines and 2000 characters, every credential replaced by <redacted>>
```

Grades: `skills/debug/references/evidence.md`.

## Declarations

| # | target | input | expected | failure signal | stop condition | outcome |
|---|---|---|---|---|---|---|
| D1 | <exact target> | <what is fed in> | <if it holds> | <if it does not> | <limit> | confirmed / refuted / side-effect / contradicted |

## Device actions

| # | step | backup (path, sha256) | read-back | outcome |
|---|---|---|---|---|
| A1 | `<command>` (asked) | `<backup path>`, <sha256> | `<command>` → <what it showed> | <confirmed / side-effect / contradicted> |

Irreversible steps printed for the owner: <command and declaration, or none>.

## Unknowns

| # | unknown | matters because | access needed | status |
|---|---|---|---|---|
| U1 | <question> | <what it blocks> | <capture, read, answer, device step> | open / closed by `<command>` / dropped: <why> |

## Follow-ups

- <finding, knowledge gap, an expert to learn, or none>
