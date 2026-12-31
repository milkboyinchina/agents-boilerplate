---
id: 20261231-090000-001Z-planner-to-coder-handoff
thread: 20261231-001-example
timestamp: 2026-12-31T09:00:00Z
from_role: planner
from_agent: harness/model-name/session-001
to_role: coder
cc_roles: []
to_session: any
type: handoff
status: action-required
in_reply_to: null
supersedes: null
lock_transfer: null
stream_mode: multi
stream_id: S1
model: null
valid_for:
  repo: agents-boilerplate
  branch: main
  commit: abc1234
  plan_version: "v1.0"
---

## Summary
Multi-stream lane without a declared model must fail closed.
