---
thread_id: YYYYMMDD-NNN-short-slug
parent_thread: null             # optional: parent thread_id for fan-out child threads
stream_mode: single             # single (default) | multi (see PROTOCOL §8)
stream_id: null                 # optional lane id for multi-stream fan-out (e.g. S1)
model: null                     # REQUIRED for subagent streams: exact provider/model; no default/inherit; missing/wrong = do not start, escalate human
status: open                    # open | blocked | waiting-human | closed | superseded
next_actor: coder               # single role holding the baton, or none
claimed_by: none                # <harness>/<model>/<session-id> or none
claimed_at: null               # ISO-8601 UTC (default TTL: 60m)
heartbeat_at: null              # ISO-8601 UTC; refresh <=30m / task boundaries on long runs
plan_ref: .agents/plans/<plan-file>.md#<TASK-ID>
repo_ref: <repo> @ <branch> (<short-sha>)
write_scope: []                 # files/dirs/worktrees this thread may modify; [] = read-only
resource_locks: []              # required locks, e.g. locks/gpu.lock.md
round: 0                        # increment per handoff; escalate to human if > 3
channel: workspace              # workspace | external-web (§11)
external_service: null          # e.g. chatgpt.com when channel: external-web
pack_ref: null                  # e.g. pack/PACK_ALL.md
pack_sha256: null
pack_manifest: null             # e.g. pack/MANIFEST.sha256
updated_at: YYYY-MM-DDTHH:MM:SSZ
---

## Objective
Concise statement of the goal for this thread and what counts as done.

## Acceptance Criteria
- [ ] Criterion 1
- [ ] Criterion 2
