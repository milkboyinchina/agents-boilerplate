# Plan: Sync `agent_coms_protocol/` to oldesk protocol v1.3 (External AI Channel)

- **Status:** COMPLETED
- **Scope:** `agents-boilerplate` repo — port oldesk `.agents/coms/PROTOCOL.md` v1.3 (read-only) into `agent_coms_protocol/`: spec, templates, validator, examples, docs, CHANGELOG; verify and commit locally (no push).
- **Effort:** Medium (spec + validator rules + templates + fixtures + docs).
- **Risk:** Low-medium — additive protocol feature (external AI channel), validator tightened for new channel fields; workspace-specific oldesk content generalized; oldesk untouched.
- **Current status:** All phases complete; verified and ready for local commit (no push).
- **Next task:** None — archived.
- **Progress:** 9/9 tasks done.
- **Reference source:** `/home/milkboy/Documents/hardware/oldesk/.agents/coms/PROTOCOL.md` v1.3 + `templates/{THREAD.md,message.md}` (read-only).

## Changelog

| Date | Version | Change | By |
|---|---|---|---|
| 2026-12-31 | v0.1 | Initial plan created after user asked to check oldesk comms protocol update and sync ours. | DeepSeek V4.1 Flash Free (OpenCode) |
| 2026-12-31 | v1.0 | Completed P1–P3: spec/templates/validator/examples/docs synced, verification passed, archived plan. | DeepSeek V4.1 Flash Free (OpenCode) |

## Task list

### Phase 1 — Protocol source (`agent_coms_protocol/`)

- [x] **P1-T1** Update `AGENT_COMS_PROTOCOL.md` to protocol v1.3: header, thread-local `pack/` layout, legacy-message notes, `external-auditor` role, external schema fields, guardrail 10, new §11 External AI Channel (generalized), Plans §12, Verification Checklist §13.
- [x] **P1-T2** Update `templates/THREAD.md` and `templates/message.md` with external channel fields; keep lock/subagent-brief templates compatible.
- [x] **P1-T3** Update `init_coms.py` to v1.1.0: `external-auditor` role + hyphenated filename regex, channel/access/verbatim validation, external request/reply invariants, pack_ref existence + sha256 check + manifest check, thread external fields, thread-local pack secret scan, directive block rule 7.
- [x] **P1-T4** Update `examples/good/` with `active/20261231-002-external-audit/` (THREAD, pack files + MANIFEST.sha256, audit-req, verbatim audit-result); add 4 `examples/bad/` fixtures (external-request-not-new, external-missing-pack-sha, external-reply-not-verbatim, external-pack-secret).
- [x] **P1-T5** Update `agent_coms_protocol/README.md` and `SKILL.md` (external AI channel section, roles, benefits row, history v1.3, directive marker v1.1.0).

### Phase 2 — Root docs and log

- [x] **P2-T1** Update root `README.md` (external AI bullet), `TODO.md` (v1.3 sync note), `proposals/agent-coms-protocol-proposal.md` (v1.3 status note), `COMPARISON.md` (external AI paragraph), `AGENTS.md` directive block to v1.1.0.
- [x] **P2-T2** Add reverse-chronological `CHANGELOG.md` entry with author format and Horizon block.

### Phase 3 — Verification and commit

- [x] **P3-T1** `py_compile`; `--help`/`--version`; `--validate examples/good` exit 0; all 13 `examples/bad/*` fail with line numbers; individual external thread and message validate.
- [x] **P3-T2** Temp-workspace lifecycle (`/tmp/opencode/coms-v13-test`): init twice idempotent → `--check --json` all true → copy external example → validate runtime → `--backup` → `--uninstall` twice → `--restore` → validate/check pass; cleanup temp dir.
- [x] **P3-T3** Confirm AGENTS directive block exact match to generated v1.1.0 block; verify no workspace-specific content in new files; leave oldesk read-only untouched; commit locally (no push; stale RFC untracked); archive plan.

*Exit criteria:* all checks pass, docs consistent, plan archived, local commit made.

## Objective / findings

Oldesk updated its `.agents/coms/PROTOCOL.md` to **v1.3 (2026-12-31)** (confirmed by its CHANGELOG), adding a standardized external AI channel: thread-local `pack/` packets for web AI with no workspace access, the controlled role `external-auditor`, human relay, external message/thread fields, guardrail 10, and a verbatim inbound reply stored as an immutable comms message (not duplicated in the evidence directory). Our `agent_coms_protocol/` was still at the portable v1.2 port and had no support for these fields/roles, and `init_coms.py`'s filename regex rejected hyphenated roles such as `external-auditor`.

## Task division / execution streams

- **stream_mode:** `single` (default).
- **Lane S1 — planner/main session (direct execution, no subagent):** executes P1–P3 sequentially; owns final integration and commit.
  - **Model:** n/a — no subagent stream is launched; direct session only. If a subagent stream is ever added, it MUST declare its exact `provider/model` in this plan before launch (fail closed; missing/invalid = do not start, escalate to `human`).
  - **Write scope:** `agent_coms_protocol/`, `AGENTS.md`, `README.md`, `TODO.md`, `COMPARISON.md`, `proposals/agent-coms-protocol-proposal.md`, `CHANGELOG.md`, `.agents/plans/`.
  - **Locks:** none required.
  - **Evidence:** command outputs in this plan / `CHANGELOG.md`; temp tests under `/tmp/opencode/coms-v13-test`.
  - **Gates:** `py_compile` clean; good fixture + external fixtures pass; all 13 bad fixtures fail with line numbers; idempotent init; lifecycle passes; AGENTS block exact match; no oldesk writes.
  - **Report:** planner/main retains structured verification summary in `CHANGELOG.md`.

## Design

- Sync spec to v1.3 portable edition: generalize oldesk workspace specifics (`results/` → workspace evidence directory, host/hardware/model examples → generic placeholders), keep section numbering (External AI Channel §11, Plans §12, Verification §13).
- Add thread-local `pack/` packet inside active thread folders: `00_INSTRUCTIONS.md`, `01_PROMPT.md`, numbered sources, `PACK_ALL.md`, `MANIFEST.sha256`.
- Message/THREAD external fields: `channel` (`workspace|external-web`), `external_service`, `access` (`workspace|pack-only`), `pack_ref`, `pack_sha256`, `pack_manifest`, `model_reported`, `relayed_by`, `relay_timestamp`, `external_timestamp`, `conversation_ref`, `verbatim`.
- Validator defaults missing `channel`/`access` to `workspace` (backward compatible) and enforces external rules when `channel: external-web`: `access: pack-only`, declared model on outbound request, `to_session: new` for `external-auditor` request, hash-verified local `pack_ref`, required `pack_manifest` on request, external-files secret scan, and on replies `from_agent: external/<service>/<model>`, `relayed_by: human`, `verbatim: true`, `model_reported`, UTC relay/external timestamps.
- Bump CLI `__version__` 1.0.0 → 1.1.0 (directive marker `agent-coms v1.1.0`, adds external AI rule 7).

## Decisions

- **D1 (locked):** Protocol spec version becomes **1.3** (portable edition based on oldesk v1.3); CLI/package version becomes **1.1.0**.
- **D2 (locked):** New controlled role **`external-auditor`**; external AI channel is **§11**, Plans moves to **§12**, Verification Checklist to **§13**.
- **D3 (locked):** Validator enforces pack-only invariants + pack hash/secret checks; existing workspace threads/messages without new fields remain valid (default workspace).
- **D4 (locked):** Keep oldesk/workspace-specific details out of boilerplate; oldesk reference is read-only and untouched.

## Verification

- Static/tool: `python3 -m py_compile agent_coms_protocol/init_coms.py`; `--help`; `--version`.
- Fixtures: `--validate agent_coms_protocol/examples/good` → 0; every `agent_coms_protocol/examples/bad/*` → 1 with `path:line`; assert 13/13 bad fixtures fail; validate external thread folder and verbatim reply message individually.
- Lifecycle (temp `/tmp/opencode/coms-v13-test`): init twice (idempotent) → `--check --json` all true (`1.1.0`) → copy external example into `.agents/coms/active/` → `--validate .agents/coms` → `--backup` → `--uninstall` twice → `--restore` → validate/check pass; cleanup.
- Repo: `AGENTS.md` directive block exact match to generated v1.1.0; grep no stale version refs in active docs; no secrets/workspace-specific content in new files.
- Git: local commit only; `proposals/RFC-v1.5.2-contract-enumeration-and-amber-review-gate.md` left untracked; oldesk and vnc-repeater untouched.

## Execution record (2026-12-31)

- Updated `agent_coms_protocol/AGENT_COMS_PROTOCOL.md` to v1.3 portable spec with §11 External AI Channel, `external-auditor`, external fields, guardrail 10, renumbered §12/§13, legacy notes.
- Updated `templates/{THREAD.md,message.md}`, `README.md`, `SKILL.md`; bumped `init_coms.py` to `1.1.0` with external validation + pack secret scanning; updated directive block in `AGENTS.md`.
- Extended `examples/good` with external audit pack/request/reply; added 4 bad fixtures (`external-request-not-new`, `external-missing-pack-sha`, `external-reply-not-verbatim`, `external-pack-secret`); total 13 bad fixtures all failing with line-numbered errors.
- Updated root docs (`README.md`, `TODO.md`, `COMPARISON.md`, `proposals/agent-coms-protocol-proposal.md`) and added `CHANGELOG.md` entry.
- Verified: `py_compile` clean; `--version` 1.1.0; good fixture + external thread/message pass; 13/13 bad fail; temp lifecycle init/check/validate/backup/uninstall/restore passed; AGENTS block exact match; oldesk read-only reference untouched; temp dir cleaned.

## Rollback

Revert the local commit for this change; no workspace runtime data or oldesk/vnc-repeater files are touched. Adopting workspaces can restore prior runtime via their `--backup` bundle if they ran the new init.

## Out of scope

- Modifying anything in `/home/milkboy/Documents/hardware/oldesk/` or `/home/milkboy/Documents/linuxapp/vnc-repeater/` (read-only references).
- Expanding our fixed message-type/status enums to oldesk's ad-hoc values (oldesk workspace-specific history).
- Auto-migrating existing workspace runtime threads/packs or implementing pack generation tooling.
- Remaining planned protocols in `TODO.md` and the untracked stale RFC.
