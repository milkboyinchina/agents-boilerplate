---
resource: gpu-runtime            # e.g., gpu-runtime | models-ini | branch-feature-x
owner_role: executor
owner_agent: <harness>/<model>/<session-id>
thread: YYYYMMDD-NNN-short-slug
stream_id: null                 # optional stream lane id (multi-stream)
acquired_at: YYYY-MM-DDTHH:MM:SSZ
ttl_minutes: 60
expires_at: YYYY-MM-DDTHH:MM:SSZ
service_state_before: <what was running before the lease: service, port, mode; or "idle">
---

## Reason
Why exclusive access is required (e.g., running a GPU build/benchmark while the
shared server is stopped).

## Release Checklist
- [ ] Restore the runtime that was running before the lease and confirm it answers
- [ ] Confirm the resource is back in its recorded prior state
- [ ] Capture final resource/memory/status evidence if applicable
- [ ] Delete this lock file
