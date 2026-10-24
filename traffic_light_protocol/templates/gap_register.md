# Protocol-Gap & Team-Retro Register — live file: `.protocol/green_amber_red_workspace/gaps.md` (runtime, gitignored)

> Blameless and pattern-focused: rows describe *what process failed and how to
> prevent it*, never "agent X is bad". One row per pattern, deduplicated.
> Green Team curates this register (transcribes at review time; any agent may
> propose a row). Red never writes it (same isolation rule as `defects.md`).
> Agents read open rows via `init_teams.py --check-gaps --brief --team <t>`
> (at most 5 one-line patterns) — never open this file in full for routine
> pre-flight. Hard cap: 10 `OPEN`/`TRIAGED` rows; `CLOSED` rows collapse to a
> one-line index (`GAP-ID — pattern — rule`).

| ID | Sev | Class | Team | Pattern | Plan-ID / Packet | Status | Rule / RFC link | Recorded by / at | Resolved by / at |
|:---|:---:|:---|:---:|:---|:---|:---:|:---|:---|:---|
| `GAP-20260713-001` | Med | _Example: PROCESS — fix shipped without a covering test_ | amber | _Example pattern: describe the repeatable failure, not the actor_ | `slug-20260713-0900` | `OPEN` | E4 | green / 2026-07-13 | — |

## Lifecycle

`OPEN` → `TRIAGED` → `MITIGATED` (a guard/rule now exists — link it) →
`CLOSED` (the guard has prevented recurrence). Reopening a `CLOSED` gap
creates a NEW row referencing the old ID (history is append-only).

## Classes

`PROCESS` (how the team worked) · `PROTOCOL_GAP` (the protocol allowed it) ·
`QUALITY` (the bar slipped) · `TOOLING` (the tooling misled) · `COMMS`
(the handoff dropped it). `Team`: `green` | `amber` | `red` | `human` | `all`
(rows tagged `all` match every `--team` brief filter).
