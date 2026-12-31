# Plan: Documentation Sync for `agent_coms_protocol/` v1.3 (External AI Channel)

- **Status:** COMPLETED
- **Scope:** Markdown documentation only — align the protocol spec, README, SKILL, root docs, comparison, contributing guide, checklist, and proposal with the already-shipped v1.3 external AI channel; no CLI or fixture behavior changes; local commit only (no push).
- **Effort:** Low (documentation consistency pass).
- **Risk:** Low — docs only; existing v1.3 code/validator untouched.
- **Current status:** Complete; docs edited, verified, plan archived.
- **Next task:** None — archived.
- **Progress:** 5/5 tasks done.

## Changelog

| Date | Version | Change | By |
|---|---|---|---|
| 2026-12-31 | v0.1 | Created after user requested documentation updates following v1.3 sync. | DeepSeek V4.1 Flash Free (OpenCode) |
| 2026-12-31 | v1.0 | Completed docs pass: spec/README/SKILL/root docs/proposal synced, CHANGELOG logged, plan archived. | DeepSeek V4.1 Flash Free (OpenCode) |

## Task list

### Phase 1 — Documentation

- [x] **P1-T1** Align `agent_coms_protocol/AGENT_COMS_PROTOCOL.md`: document external fields on THREAD/message schemas, add `external-auditor` output contract, add external-thread workflow note, fix reply `from_agent` model wording, add `pack_manifest` to reply example/THREAD record, fix guardrail reference (§10 guardrail 3), tighten verification checklist.
- [x] **P1-T2** Update `agent_coms_protocol/README.md` and `SKILL.md`: upgrade path (`--backup` → `--force`), full validator capabilities, expanded external-channel fields and completion criteria.
- [x] **P1-T3** Update root docs: `README.md` (upgrade `--force`, boilerplate row, external AI bullets), `COMPARISON.md` (external AI before/after example), `CONTRIBUTING.md` (external contract invariants + version check), `NEW_PROTOCOL_CHECKLIST.md` (benefit table rows), `proposals/agent-coms-protocol-proposal.md` (v1.3 delta, role, guardrail 6).
- [x] **P1-T4** Add reverse-chronological `CHANGELOG.md` entry with author format and Horizon block.
- [x] **P1-T5** Run verification and commit locally (no push); leave untracked stale RFC untouched.

*Exit criteria:* docs internally consistent, validator fixtures still pass/fail as before, local commit made.

## Objective / findings

The v1.3 protocol/CLI sync shipped the external AI channel, but documentation lagged in several places:

- Protocol schema sections omitted the new thread/message external fields and had no `external-auditor` output contract.
- §11.2 described reply `from_agent` with `<declared-model>` while §11.5, templates, examples, and the validator use the reported model.
- Reply frontmatter in §11.5 omitted `pack_manifest`; THREAD record note omitted `pack_manifest`.
- Root upgrade instructions did not make clear that `--force` is required to refresh copied spec/templates while existing runtime data is preserved.
- Proposal delta and guardrails still described v1.2 only; comparison and contributing docs had minimal external-channel coverage.

## Task division / execution streams

- **stream_mode:** `single` (default).
- **Lane S1 — planner/main session (direct execution, no subagent):** executes P1–P5 sequentially; owns final checks and commit.
  - **Model:** n/a — no subagent stream is launched; direct session only. If a subagent stream is ever added, it MUST declare its exact `provider/model` in this plan before launch (fail closed; missing/invalid = do not start, escalate to `human`).
  - **Write scope:** `agent_coms_protocol/AGENT_COMS_PROTOCOL.md`, `agent_coms_protocol/README.md`, `agent_coms_protocol/SKILL.md`, `README.md`, `COMPARISON.md`, `CONTRIBUTING.md`, `NEW_PROTOCOL_CHECKLIST.md`, `CHANGELOG.md`, `proposals/agent-coms-protocol-proposal.md`, `.agents/plans/`.
  - **Locks:** none required.
  - **Evidence:** diff + verification command outputs in `CHANGELOG.md`.
  - **Gates:** validator good fixture exit 0; all bad fixtures fail; no stale doc references; AGENTS directive block unchanged; no code files modified.
  - **Report:** summary in `CHANGELOG.md`.

## Design

- Clarify external-channel schemas and contracts in the spec without changing version/behavior.
- Document the upgrade flow accurately (`--backup`, then `--force`; runtime data preserved; stale directive auto-replaced).
- Expand user-facing docs (root/skill/comparison/proposal) with concrete fields and a before/after external audit example.

## Decisions

- **D1:** Documentation-only change; no CLI version bump (stays 1.1.0) and no fixture/validator behavior changes.
- **D2:** Keep historical protocol port references (v1.2 lineage) in CHANGELOG/proposal; add v1.3 delta rather than rewriting history.

## Verification

- `python3 -m py_compile agent_coms_protocol/init_coms.py`; `--validate agent_coms_protocol/examples/good` exit 0; all 13 `examples/bad/*` still fail.
- Grep confirms no stale schema wording (`external/<service>/<declared-model>` reply, `§10.3`, v1.2-only delta), `pack_manifest` present in reply/THREAD docs.
- `git diff --stat` shows Markdown/plan files only; `AGENTS.md` unchanged; oldesk reference untouched.
- Local commit only; untracked stale RFC left untouched.

## Rollback

Revert the documentation commit; no runtime data or code behavior changed.

## Out of scope

- Validator/CLI code changes (already shipped in `acf142b`).
- Modifying anything in `/home/milkboy/Documents/hardware/oldesk/` or `/home/milkboy/Documents/linuxapp/vnc-repeater/`.
- Migrating existing workspace runtimes or rewriting historical changelog entries.
