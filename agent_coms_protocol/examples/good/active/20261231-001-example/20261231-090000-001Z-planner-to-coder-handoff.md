---
id: 20261231-090000-001Z-planner-to-coder-handoff
thread: 20261231-001-example
timestamp: 2026-12-31T09:00:00Z
from_role: planner
from_agent: harness/model-name/session-001
to_role: coder
cc_roles: [tester]
to_session: any
type: handoff
status: action-required
in_reply_to: null
supersedes: null
lock_transfer: null
stream_mode: single
stream_id: null
model: provider/model
valid_for:
  repo: agents-boilerplate
  branch: main
  commit: abc1234
  plan_version: "v1.0"
---

## Summary
Start task T1 of the example plan.

## Context & Evidence (Pointers Only)
- Plan / task: `.agents/plans/example-feature-2026-12-31.md#T1`
- Commit / files: `agents-boilerplate @ abc1234` — `src/example.py`
- Results / logs: `.agents/report/raw/example/`

## Findings / Action Requested
- [ ] Implement the example change
- [ ] Add unit tests

## Constraints / Watchouts
Stay within `src/` and `tests/`; report back with structured results.
