---
id: YYYYMMDD-HHMMSS-NNNZ-<from_role>-to-<to_role>-<type>
thread: YYYYMMDD-NNN-short-slug
timestamp: YYYY-MM-DDTHH:MM:SSZ
from_role: planner              # planner | coder | executor | tester | reviewer | auditor | researcher | external-auditor | human
from_agent: <harness>/<model>/<session-id>
to_role: coder                  # single baton-holder
cc_roles: []                    # FYI-only roles (do not act)
to_session: any                 # "any" (default) | "new" (fresh session required) | pinned session ID
type: handoff                   # handoff | request | response | review-req | review-result | audit-req | audit-result | test-report | blocker | escalation | claim | close
status: action-required         # action-required | fyi | approved | changes-requested | blocked | resolved
in_reply_to: null               # prior message id or null
supersedes: null                # replaced message id or null
lock_transfer: null             # optional: locks/<resource>.lock.md (only for mid-run rollover)
stream_mode: single             # single (default) | multi (see PROTOCOL §8)
stream_id: null                 # optional multi-stream lane id (e.g. S1)
model: null                     # REQUIRED on task briefs/subagent streams: exact provider/model; no default/inherit; missing/wrong = do not start, escalate human
valid_for:
  repo: <repo-or-workspace>
  branch: <branch-or-na>
  commit: <short-sha-or-na>
  plan_version: "<version-or-na>"
# External-AI channel (§11) — omit or leave null for workspace agents:
channel: workspace             # workspace | external-web
external_service: null         # e.g. chatgpt.com
access: workspace              # workspace | pack-only
pack_ref: null                 # e.g. pack/PACK_ALL.md
pack_sha256: null
pack_manifest: null            # e.g. pack/MANIFEST.sha256
model_reported: null           # reply only: model line from external AI (or "unknown")
relayed_by: null               # reply only: human
relay_timestamp: null          # reply only: UTC
external_timestamp: null       # reply only: UTC stated in reply
conversation_ref: null         # optional chat URL/ID
verbatim: false                # true on external reply messages (body verbatim)
---

## Summary
3–5 lines describing the change, finding, or request.

## Context & Evidence (Pointers Only)
- Plan / task: `.agents/plans/...`
- Commit / files: `<repo> @ <sha>` — `path/to/file`
- Results / logs: `<workspace evidence dir>/...` (e.g. `.agents/report/` or `results/`)

## Findings / Action Requested
<!-- For reviewer/auditor: use numbered IDs (F-01, F-02) tagged BLOCKING or NON-BLOCKING with file:line -->
<!-- For tester/executor: include exact command, exit code, result path, and PASS/FAIL/INCONCLUSIVE -->
- [ ] Item 1
- [ ] Item 2

## Constraints / Watchouts
Any invariants, locks, rollback notes, or scope boundaries.

<!-- For same-role / fresh-session rollovers (`to_session: new`), also include:
- Completed vs. remaining
- Live state (uncommitted diffs, services/PIDs, temp paths)
- Already tried / dead ends
- Exact resume step -->

<!-- For planner -> subagent task briefs, include: plan path/version, task IDs,
stream_mode/stream_id, exact model (provider/model; no default/inherit), in/out
scope, write_scope/worktree/branch, required locks, ground-truth inputs,
acceptance/stop-on-fail gates, evidence paths, and report format (see
templates/subagent-brief.md and PROTOCOL §8.4/§8.5). Missing or harness-invalid
model = do not start; escalate to human. -->
