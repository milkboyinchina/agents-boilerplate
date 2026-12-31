---
id: 20261231-090000-001Z-planner-to-external-auditor-audit-req
thread: 20261231-002-external-audit
timestamp: 2026-12-31T09:00:00Z
from_role: planner
from_agent: harness/model-name/session-001
to_role: external-auditor
cc_roles: [human]
to_session: new
type: audit-req
status: action-required
in_reply_to: null
supersedes: null
lock_transfer: null
stream_mode: single
stream_id: null
model: chat.example/model-x
valid_for:
  repo: agents-boilerplate
  branch: main
  commit: abc1234
  plan_version: "v1.0"
channel: external-web
external_service: chat.example
access: pack-only
pack_ref: pack/PACK_ALL.md
pack_sha256: a7e9f6332ec87814a7d9020f587f4128d096ac4ea5c9cccc1ba932af7035097c
pack_manifest: pack/MANIFEST.sha256
model_reported: null
relayed_by: null
relay_timestamp: null
external_timestamp: null
conversation_ref: null
verbatim: false
---

## Summary
Request a pack-only independent audit of the example excerpt.

## Context & Evidence (Pointers Only)
- Plan / task: `.agents/plans/example-audit-2026-12-31.md#A1`
- Pack: `pack/PACK_ALL.md` (sha256 `a7e9f6332ec87814a7d9020f587f4128d096ac4ea5c9cccc1ba932af7035097c`)

## Findings / Action Requested
- [ ] Audit the excerpt against the numbered questions
- [ ] Return verdict, numbered findings, and UTC timestamp

## Constraints / Watchouts
Human relays the pack; the reply is stored verbatim in this thread.
