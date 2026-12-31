---
resource: gpu-runtime
owner_role: executor
owner_agent: harness/model-name/session-001
thread: 20261231-001-example
stream_id: null
acquired_at: 2026-12-31T09:00:00Z
ttl_minutes: 60
expires_at: 2026-12-31T10:00:00Z
service_state_before: idle
---

## Reason
Run an exclusive build/benchmark that requires the shared GPU runtime.

## Release Checklist
- [ ] Restore the runtime to its prior idle state
- [ ] Capture final resource evidence
- [ ] Delete this lock file
