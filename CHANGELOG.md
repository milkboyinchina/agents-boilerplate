# agents-boilerplate: Changelog & Agent Execution Log

All changes to this boilerplate collection MUST be logged here in **reverse-chronological order**.

> ⚠️ **Author Convention**: Always format `- **Agent / Author**:` as `<model id> (<app name>)` (e.g. `Gemini 3.8 Flash (Antigravity)`, `Muse Spark (OpenCode)`).
> 📍 **Horizon Standard**: Every entry MUST conclude with the MilkTechERP `#### 📍 Horizon & Next Actionable Tasks` section detailing 1. Immediate Next Step, 2. Unfinished Work, and 3. Open Defects.

## 📝 [2026-12-31] Agent Coms Protocol v1.3 Documentation Sync
- **Agent / Author**: DeepSeek V4.1 Flash Free (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Plan-ID**: `agent-coms-docs-sync-2026-12-31`
- **Scope / Components**:
  - `agent_coms_protocol/AGENT_COMS_PROTOCOL.md`: documented external-channel fields in the THREAD and message schemas; added the `external-auditor` output contract; added an external-AI workflow note in §6; fixed reply `from_agent` wording to `external/<service>/<model-reported>`; added `pack_manifest` to the reply example and THREAD record note; corrected the pack-secrets guardrail reference to `§10, guardrail 3`; tightened the external-channel verification checklist.
  - `agent_coms_protocol/README.md` + `SKILL.md`: documented the `--backup` → `--force` upgrade path (runtime data preserved, stale directives auto-replaced), full validator coverage (pack hash/manifest/secret scan), expanded external reply fields, and external-channel completion criteria.
  - Root docs: `README.md` (explicit `--force` upgrade step, boilerplate row/benefit/external-AI bullet expanded), `COMPARISON.md` (external-AI before/after block), `CONTRIBUTING.md` (external-channel contract invariants + `--version` check), `NEW_PROTOCOL_CHECKLIST.md` (benefit table row range 3–6 matching shipped READMEs), `proposals/agent-coms-protocol-proposal.md` (v1.3 delta, `external-auditor` role row, pack-only/verbatim guardrail 6).
- **Quality & Verification Results**:
  - Documentation-only change; CLI stays `1.1.0` and no Python/fixture files were modified.
  - `python3 -m py_compile agent_coms_protocol/init_coms.py` clean; `--validate agent_coms_protocol/examples/good` exit 0; all 13 `examples/bad/*` fixtures still fail with line-numbered errors.
  - Grep confirms reply `from_agent` uses `<model-reported>`, `pack_manifest` is documented in reply/THREAD contracts, and no stale `§10.3` or v1.2-only delta references remain in active docs.
  - Plan archived at `.agents/plans/archive/agent-coms-docs-sync-2026-12-31.md`; oldesk reference untouched; untracked stale RFC left untouched.

#### 📍 Horizon & Next Actionable Tasks
1. **Immediate Next Step**: Existing workspaces that synced an older runtime can follow the updated upgrade path (`--backup`, then `init_coms.py --force`) to pick up the v1.3 spec/templates and v1.1.0 directive block.
2. **Unfinished Work**: Remaining planned protocols in `TODO.md` (agent_builder, prompt_cache, memory, decision, release, onboarding) and optional migration of workspaces using pre-v1.3 coms formats.
3. **Open Defects**: None.

## 📝 [2026-12-31] Agent Coms Protocol v1.1.0 — External AI Channel (Protocol v1.3 Sync)
- **Agent / Author**: DeepSeek V4.1 Flash Free (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Plan-ID**: `agent-coms-v1.3-sync-2026-12-31`
- **Scope / Components**:
  - Synced `agent_coms_protocol/AGENT_COMS_PROTOCOL.md` to oldesk `.agents/coms/PROTOCOL.md` v1.3 (read-only reference, workspace specifics generalized): added standardized **External AI Channel §11** (pack-only audit/review packets in a thread-local immutable `pack/` with `00_INSTRUCTIONS.md`, `01_PROMPT.md`, numbered sources, `PACK_ALL.md`, `MANIFEST.sha256`; human relay; verbatim inbound reply stored as an immutable comms message in the same thread, not duplicated in the workspace evidence directory; findings pack-scoped/advisory); new controlled role `external-auditor`; external message/thread fields (`channel`, `external_service`, `access`, `pack_ref`, `pack_sha256`, `pack_manifest`, `model_reported`, `relayed_by`, `relay_timestamp`, `external_timestamp`, `conversation_ref`, `verbatim`); guardrail 10; Plans moved to §12, Verification Checklist to §13; legacy-message notes.
  - `agent_coms_protocol/templates/{THREAD.md,message.md}` updated with external-channel fields; `lock.md` / `subagent-brief.md` kept compatible (generalized).
  - `agent_coms_protocol/init_coms.py`: bumped 1.0.0 → 1.1.0; directive block adds rule 7 (external AI pack-only/verbatim); validator supports `external-auditor` (role + hyphenated filename regex with known roles/types), validates `channel`/`access`/`verbatim`, outbound external requests (`to_session: new`, declared `model`, `external_service`, `access: pack-only`, `pack_ref` exists + `pack_sha256` matches file, `pack_manifest` present), inbound external replies (`from_agent: external/...`, `relayed_by: human`, `verbatim: true`, `model_reported`, UTC relay/external timestamps), THREAD external fields, and scans thread-local `pack/` files for secrets; missing channel/access default to workspace for backward compatibility.
  - `agent_coms_protocol/examples/good/` extended with `active/20261231-002-external-audit/` (valid THREAD, pack files + MANIFEST.sha256, audit-req, verbatim audit-result); added 4 bad fixtures (`external-request-not-new`, `external-missing-pack-sha`, `external-reply-not-verbatim`, `external-pack-secret`; total 13).
  - Docs updated: `agent_coms_protocol/README.md` (external AI channel section, roles, benefit row, history v1.3), `SKILL.md` (trigger/rule 9, directive marker v1.1.0), root `README.md` (external AI bullet), `TODO.md` (v1.3 sync), `COMPARISON.md` (external AI paragraph), `proposals/agent-coms-protocol-proposal.md` (v1.3 status note), `AGENTS.md` directive block v1.1.0.
- **Quality & Verification Results**:
  - `python3 -m py_compile agent_coms_protocol/init_coms.py` clean; `--help`/`--version` report 1.1.0.
  - `--validate agent_coms_protocol/examples/good` exit 0; external thread folder and verbatim reply message validate individually; all 13 `examples/bad/*` fixtures exit 1 with line-numbered errors (4 new external fixtures verified).
  - Temp-workspace lifecycle (`/tmp/opencode/coms-v13-test`) passed: init twice (idempotent `[OK]`/`[SKIP]`) → `--check --json` all true (`code_version`/`installed_version` 1.1.0) → copy external example → `--validate .agents/coms` → `--backup` → `--uninstall` twice (second no-op) → `--restore` → validate/check pass; temp dir cleaned.
  - `AGENTS.md` directive block exactly matches generated v1.1.0 block; oldesk reference read-only untouched.

#### 📍 Horizon & Next Actionable Tasks
1. **Immediate Next Step**: In workspaces already running an older agent-coms runtime, re-run `python3 agent_coms_protocol/init_coms.py --force` to refresh the copied spec/templates to v1.3 (directive block auto-upgrades) and stamp v1.1.0.
2. **Unfinished Work**: Remaining planned protocols in `TODO.md` (agent_builder, prompt_cache, memory, decision, release, onboarding) and optional migration of workspaces using pre-v1.3 coms formats.
3. **Open Defects**: None.

## 📝 [2026-12-31] Code Map Protocol v1.0.0 — Durable Cartography + Progress Ledger (renamed from `architect_protocol/`)
- **Agent / Author**: DeepSeek V4.1 Flash Free (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Plan-ID**: `code-map-protocol-2026-12-31`
- **Scope / Components**:
  - Added `code_map_protocol/`: `README.md` (with mandatory `## 💡 Why use this?` table + quick start/layout/CLI/lifecycle/relations), `CODE_MAP_PROTOCOL.md` (v1.0.0: provenance header, 14 required map sections, anchoring/evidence rules, `PROGRESS.md` ledger, reverse-map + greenfield modes, freshness/maintenance, integration, guardrails, verification checklist), `SKILL.md`, `init_code_map.py` (zero-dep CLI: init, `--dry-run`, `--check [--json]`, `--validate`, `--force`, `--yes`, `--quiet`, `--backup`/`--restore`/`--uninstall [--skip-backup]`, directive injection, gitignore stamp), `templates/{CODEBASE_MAP.md,PROGRESS.md}`, `examples/good/` + 8 `examples/bad/*` fixtures (missing-metadata, missing-section, bad-date, bad-baseline, secret-key, invalid-ledger-state, malformed-ledger, missing-evidence).
  - Runtime `.agents/code-map/`: `PROTOCOL.md`, `templates/`, authored `CODEBASE_MAP.md` + `PROGRESS.md`, gitignored `versions.json`; directive block key `code-map` (`<!-- protocol-block:code-map v1.0.0 -->`). Map format generalized from the production `linuxapp/vnc-repeater/.agents/code-map/CODEBASE_MAP.md` reference model (14 sections, baseline-commit provenance, measured counts, snapshot/update rule) with no workspace-specific content.
  - Renamed proposal `proposals/architect-protocol-proposal.md` → `proposals/code-map-protocol-proposal.md` (marked IMPLEMENTED with actual files/runtime); updated cross-references in `proposals/decision-protocol-proposal.md` and `proposals/onboarding-protocol-proposal.md`.
  - Updated root docs: `README.md` (active protocols, quick start, upgrade/uninstall mention, boilerplates table + benefit bullet, token-cost row, `## 🧭 Code Map Protocol` section, roadmap now six remaining protocols), `AGENTS.md` (code-map directive block + authoring rules), `TODO.md` (code_map done/renamed), `NEW_PROTOCOL_CHECKLIST.md` (`.agents/code-map/` runtime), `CONTRIBUTING.md` (copy/verify/not-commit), `COMPARISON.md` (Code Map before/after), `.gitignore` (`.agents/code-map/versions.json`).
- **Quality & Verification Results**:
  - `python3 -m py_compile code_map_protocol/init_code_map.py` clean; `--help`/`--version`/`--dry-run` behave.
  - `--validate code_map_protocol/examples/good` exit 0; all 8 `examples/bad/*` fixtures exit 1 with line-numbered errors.
  - Read-only reference check: `--validate /home/milkboy/Documents/linuxapp/vnc-repeater/.agents/code-map` exits 0 (existing map validated as-is, ledger absent tolerated; workspace untouched).
  - Temp-workspace lifecycle (`/tmp/opencode/code-map-test`) passed: init → idempotent re-run (`[OK]`/`[SKIP]`) → `--check --json` all true → validate → `--backup` → `--uninstall` (second run no-op; runtime/directive/gitignore removed) → `--restore` (8 restored, validate + check pass).
  - Repo-wide stale-name grep clean for active docs (archive/CHANGELOG history excluded; untracked RFC left untouched).

#### 📍 Horizon & Next Actionable Tasks
1. **Immediate Next Step**: Adopt `code_map_protocol/` in workspaces (vnc-repeater's map is current on format but its baseline is ~38 commits behind — refresh when convenient), or start the next planned protocol in `TODO.md` (`agent_builder_protocol/`).
2. **Unfinished Work**: Remaining planned protocols in `TODO.md` (agent_builder, prompt_cache, memory, decision, release, onboarding) and optional pre-v1.2 coms migration in workspaces.
3. **Open Defects**: None.

## 📝 [2026-12-31] Agent Coms Protocol — Workspace Artifact Mapping + Closed-Thread Validator Fix
- **Agent / Author**: DeepSeek V4.1 Flash Free (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Plan-ID**: `archive-old-protocols-adopt-oldesk-2026-12-31` (follow-up)
- **Scope / Components**:
  - Generalized evidence/artifact references in `agent_coms_protocol/AGENT_COMS_PROTOCOL.md`, `README.md`, `SKILL.md`, `templates/message.md`, `templates/subagent-brief.md`, and the good example: the workspace's `AGENTS.md` defines the evidence directory (e.g. `.agents/report/` or `results/`) and optional handoff/map directories (e.g. `.agents/handoff/`, `.agents/code-map/`); coms points to them and never duplicates them. Same-role rollover messages may reference a handoff file in the workspace handoff directory in addition to the 4-bullet checkpoint.
  - `agent_coms_protocol/init_coms.py`: fixed frontmatter scalar parsing so the literal `none` (used by `next_actor: none` / `claimed_by: none` on closed threads) is no longer coerced to YAML null and rejected as `invalid next_actor 'None'`.
- **Quality & Verification Results**:
  - `py_compile` clean; good fixture passes; all 9 bad fixtures still fail with line-numbered errors.
  - Verified against another workspace (`linuxapp/vnc-repeater`): closed-thread `next_actor: none` now accepted; its `.agents/coms/` still reports 19 legacy-format violations (pre-v1.2 unnumbered thread/message IDs, missing `stream_mode`) — migration not performed, read-only check only.
  - Workspace artifact mapping documented for `.agents/plans/`, `.agents/coms/`, evidence dir, optional `.agents/handoff/` and `.agents/code-map/`.

#### 📍 Horizon & Next Actionable Tasks
1. **Immediate Next Step**: Decide whether to migrate `linuxapp/vnc-repeater` (AGENTS.md + `.agents/coms/PROTOCOL.md` + legacy thread IDs) to `agent_coms_protocol/` v1.2.
2. **Unfinished Work**: Remaining planned protocols in `TODO.md`; optional migration of workspaces using pre-v1.2 `.agents/coms/` formats.
3. **Open Defects**: None.

## 📝 [2026-12-31] Agent Coms Protocol v1.0.0 — Old Protocols Archived, Oldesk Protocol Adopted
- **Agent / Author**: DeepSeek V4.1 Flash Free (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Plan-ID**: `archive-old-protocols-adopt-oldesk-2026-12-31`
- **Scope / Components**:
  - Archived the four retired protocols under `archive/` (git-moved, history preserved): `handoff_protocol/`, `question_protocol/`, `tier_routing_protocol/`, `traffic_light_protocol/`. Removed local runtime state `.agent/protocol/` (D3-b).
  - Added `agent_coms_protocol/` — portable port of the oldesk `.agents/coms/PROTOCOL.md` v1.2 plus `.agents/plans/` plan conventions: `README.md` (with mandatory `## 💡 Why use this?`), `AGENT_COMS_PROTOCOL.md` (12 sections: layout, thread/message naming, roles/types/statuses, schemas, output contracts, 5-step workflow, fresh-session policy, subagent streams §8, fail-closed model declaration §8.5, fan-out/fan-in, guardrails, plans convention, verification checklist), `SKILL.md`, `init_coms.py` (zero-dep CLI: init, `--dry-run`, `--check [--json]`, `--validate`, `--backup`/`--restore`, `--uninstall` archive-first, `--force`, `--yes`, `--quiet`), `templates/` (THREAD, message, lock, subagent-brief), `examples/good` + 9 `examples/bad/*` validator fixtures.
  - Runtime layout matches oldesk: `.agents/coms/` (PROTOCOL.md, templates, active, locks, broadcasts, archive) and `.agents/plans/` (+ `archive/`). `init_coms.py` injects the `<!-- protocol-block:agent-coms v1.0.0 -->` directive block, stamps `.agents/coms/versions.json`, and ensures `.agents/coms/*` runtime gitignore lines.
  - Updated active docs: `README.md` (single active boilerplate + archived note + install/upgrade/uninstall flow), `AGENTS.md` (replaced four old protocol blocks with one Agent Coms block; authoring rules updated), `TODO.md` (agent_coms done; old protocols retired), `NEW_PROTOCOL_CHECKLIST.md` (`.agents/` runtime convention), `CONTRIBUTING.md` (new verify battery/lifecycle), `COMPARISON.md` (Agent Coms before/after; retired protocols note), `.gitignore`; `proposals/agent-coms-protocol-proposal.md` updated to reflect v1.2 implementation.
- **Quality & Verification Results**:
  - `python3 -m py_compile agent_coms_protocol/init_coms.py` clean.
  - `--validate agent_coms_protocol/examples/good` exit 0; all 9 `examples/bad/*` fixtures fail with line-numbered errors (bad-lock, bad-timestamp, cc-includes-baton, filename-id-mismatch, invalid-role, missing-valid-for, multi-without-model, secret-key, thread-id-mismatch).
  - Temp-workspace lifecycle (`/tmp/opencode/coms-test`) passed: init → idempotent re-run (`[OK]`/`[SKIP]`) → `--check --json` all true → validate → `--backup` → `--uninstall` (idempotent second run) → `--restore` (14 restored).
  - Stale-name grep clean for active docs (archive/ and CHANGELOG history excluded).

#### 📍 Horizon & Next Actionable Tasks
1. **Immediate Next Step**: Install `agent_coms_protocol` into any workspace that previously used the retired protocols and delete legacy `.agent/protocol/` runtime state there.
2. **Unfinished Work**: Remaining planned protocols in `TODO.md` (agent builder, architect, prompt cache, memory, decision, release, onboarding).
3. **Open Defects**: None.

## 📝 [2026-12-11] Proposal: Cross-Agent Thread & Handoff Protocol (`agent_coms_protocol/`)
- **Agent / Author**: DeepSeek V4.1 Flash Free (OpenCode)
- **Lifecycle Status**: `[PROPOSAL]` (design only; no source/folder changes in this step)
- **Plan-ID**: `n/a (proposal)`
- **Scope / Components**:
  - `proposals/agent-coms-protocol-proposal.md`: New single-file proposal for `agent_coms_protocol/` — harness-, project-, and workspace-agnostic inter-session transport (`<root>/PROTOCOL.md`, `templates/`, `active/`, `locks/`, `broadcasts/`, `archive/`). Specifies identity without a session registry (`<harness>/<model>/<session-id-or-alias>` self-declared at claim time), immutable UTC-timestamped message envelopes (`valid_for` staleness gate, `to_session: any|new`, `supersedes`, `lock_transfer`), single-baton `THREAD.md`, role output contracts, 5-step lifecycle, fresh-session policy (`to_session: new`) with same-role rollover rules, fan-out/fan-in via `parent_thread`, resource locks with TTL, and loop/escalation guardrails. Explicitly skips threads for trivial 1-turn tasks; no secrets, no inferred irreversible approvals.
  - Includes `## 💡 Why use this?` pain→gain table and a non-overlap matrix with `traffic_light_protocol/` (policy), `handoff_protocol/` (single-session resume), `question_protocol/`, and `tier_routing_protocol/`.
- **Quality & Verification Results**:
  - Proposal-level acceptance criteria stated (workspace-agnosticism review, implementable from spec + templates alone, `--validate` good/bad fixtures, idempotent bootstrap, no stale names).
  - No code executed; no existing protocol files modified.

#### 📍 Horizon & Next Actionable Tasks
1. **Immediate Next Step**: Review/approve the proposal, then build `agent_coms_protocol/` (README, full spec, SKILL, `init_coms.py`, templates, examples) per `NEW_PROTOCOL_CHECKLIST.md`.
2. **Unfinished Work**: Open decisions in §8 (protocol root name, claim TTL, `round` semantics, auto-archive helper).
3. **Open Defects**: None.

## 📝 [2026-10-24] Traffic-Light Protocol v2.2.0 — Validator Self-Gate, Amber Completion Guards, Template Version Fix
- **Agent / Author**: Beam Free (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Plan-ID**: `n/a (advisory + validator change)`
- **Scope / Components**:
  - `traffic_light_protocol/init_teams.py`: `__version__` 2.1.0 → 2.2.0. `validate_anchors()` now rejects glob chars in the anchor `File` column and relaxes the `[`-placeholder rule for `CHANGELOG.md`. New helpers: `check_task_status_consistency()` (Lifecycle COMPLETED/REAUDIT_PENDING ⇒ all task rows `[COMPLETED]`), `check_premature_completion()` (COMPLETED + non-PASS verdict), `check_unindexed_files()` (Section-2 files missing from Section-3 anchors — warning-first). Wired into `--validate-plan` (hard: anchors + task status; soft: premature + unindexed) and `--check` (new `task_status_ok`, `premature_completion_ok` failure keys). `generate_plan()` now stamps `Protocol Standard` to `__version__` dynamically.
  - `traffic_light_protocol/templates/plan_*.md` (5): bumped stale `v1.6.1` → `v2.2.0` (latent defect: fresh plans failed `plan_version_ok` since v2.0.0).
  - `traffic_light_protocol/TRAFFIC_LIGHT_PROTOCOL.md`: `plan-greenteam` pre-flight self-gate documented; `execute-amberteam` REAUDIT_PENDING/never-COMPLETED rule; doc template header brought in line with real templates.
  - Directives (`_DIRECTIVE_CORE`, `SKILL.md`, `AGENTS.md`): plan-greenteam self-gate + execute-amberteam completion rule + machine-guard sentence in rule 8.
  - `traffic_light_protocol/tests/test_init_teams.py`: 10 pytest cases covering the new guards.
- **Quality & Verification Results**:
  - `py_compile` clean; `--check` exit 0; 10/10 tests pass.
  - Warning-first rollout for unindexed-files check (promote to FAIL later).

#### 📍 Horizon & Next Actionable Tasks
1. **Immediate Next Step**: Monitor unindexed-files warnings on real plans; promote to FAIL once parser is tuned.
2. **Unfinished Work**: Squad Protocol Phase 1 (ALPHA); tier-routing integration untouched.
3. **Open Defects**: None.

## 📝 [2026-10-24] Traffic-Light Protocol v2.1.0 — Cost & Model-Tier Guidance + Squad Alpha Status
- **Agent / Author**: Beam Free (OpenCode)
- **Lifecycle Status**: `[COMPLETED]` (docs + directive sync; no code execution; advisory guidance only)
- **Plan-ID**: `n/a (docs-only advisory change)`
- **Scope / Components**:
  - `traffic_light_protocol/TRAFFIC_LIGHT_PROTOCOL.md`: Added `## 💰 Cost & Model Tier Guidance (advisory)` section (role-based planner/reviewer/executor cost guidance, pre-flight checklist, anti-pattern warning, 3 workflows).
  - `traffic_light_protocol/README.md`: Added short cost section after QC layers; updated token-verdict line.
  - `traffic_light_protocol/init_teams.py`: Bumped `__version__` 2.0.0 → 2.1.0; inserted advisory rule 9 into `_DIRECTIVE_CORE` (pre-flight + soft warning).
  - `traffic_light_protocol/SKILL.md`: Synced directive copy with rule 9.
  - `AGENTS.md`: Synced protocol-block marker → v2.1.0; inserted rule 9.
  - `proposals/squad-and-fireteam-protocol-proposal.md`: Added alpha status banner (active development and testing; Phase 1 not implemented; not production-ready); added `### Mechanism 14: Cost & Model-Tier Guidance (advisory, sector-scoped)`; aligned with Mechanism 13 (model assignment doctrine, tier_routing scoped to local LLMs).
- **Quality & Verification Results**:
  - `py_compile` clean on `init_teams.py`.
  - Directive copies (AGENTS.md, SKILL.md, init_teams.py) all carry rule 9.
  - Migration note: existing stashed/archived plans stamped `Protocol Standard: Traffic-Light Protocol v2.0.0` will emit a `--validate-plan` version-mismatch warning until re-stamped on resume; accept or re-stamp. Re-running `init_teams.py` replaces stale v2.0.0 directive blocks with v2.1.0 automatically.

#### 📍 Horizon & Next Actionable Tasks
1. **Immediate Next Step**: Re-run `python3 traffic_light_protocol/init_teams.py` in this repo to re-stamp the directive block to v2.1.0 and update `versions.json` (`traffic-light: 2.1.0`).
2. **Unfinished Work**: Squad Protocol Phase 1 (`squad_protocol/init_squad.py`) remains unimplemented; proposal is ALPHA.
3. **Open Defects**: None.

## 📝 [2026-10-21] Traffic-Light Protocol Rename & Squad Protocol Decoupling
- **Agent / Author**: Gemini 3.8 Flash (Antigravity)
- **Lifecycle Status**: `[COMPLETED]` (Amber executed `traffic-light-rename-squad-decoupling-20261021-1555`, all 5 tasks verified; passed `review-amberteam`)
- **Plan-ID**: `traffic-light-rename-squad-decoupling-20261021-1555`
- **Scope / Components**:
  - `traffic_light_protocol/`: Renamed core protocol folder from `green_amber_red_team_protocol/` to `traffic_light_protocol/` per user approval (Q25-a). Renamed protocol spec from `INITIALIZE_GREEN_AMBER_RED_TEAMS.md` to `TRAFFIC_LIGHT_PROTOCOL.md`.
  - `traffic_light_protocol/init_teams.py`: Updated `PROTOCOL_KEY = "traffic-light"` and `WORKSPACE_LEAF = "traffic_light_workspace"` with non-destructive fallback support for `green-amber-red` and legacy workspaces (`green_amber_red_workspace`). Extended `migrate_legacy_runtime()` to automatically move `.agent/protocol/green_amber_red_workspace` to `.agent/protocol/traffic_light_workspace`. Updated block regex `_block_pattern()` to seamlessly detect and upgrade both `traffic-light` and `green-amber-red` blocks. Fixed `status_check()` scoping regression for redteam path resolution.
  - `proposals/squad-and-fireteam-protocol-proposal.md`: Bumped to Rev 2.0.2. Fully decoupled `squad_protocol/` from `traffic_light_protocol/`. Established Squad Protocol as an independent Layer 2 sector lease, question routing, and commit serialization orchestrator (`sarge-commitd`) supporting pluggable sector execution engines (`direct-subagent`, `traffic_light_protocol`, or custom engine).
  - Cross-protocol references: Updated `handoff_protocol/handoff.py` to prioritize `traffic_light_workspace` with legacy fallback. Updated workspace references across `question_protocol/README.md` and `tier_routing_protocol/README.md`. Stamped `"traffic-light": "2.0.0"` in `.agent/protocol/versions.json`.
  - `AGENTS.md`, `README.md`, `NEW_PROTOCOL_CHECKLIST.md`: Updated authoring rules 1 and 2 to canonical `traffic_light_protocol/` and `traffic_light_workspace/`. Added Rule 8 with exact agent migration instructions for renaming and re-initializing. Updated directive block marker to `<!-- protocol-block:traffic-light v2.0.0 -->`.
- **Quality & Verification Results**:
  - `py_compile` clean across all modified Python scripts.
  - Live workspace migration executed: `.agent/protocol/green_amber_red_workspace` migrated to `.agent/protocol/traffic_light_workspace`.
  - `traffic_light_protocol/init_teams.py --check --json` passed with `check_failures: []`, `version_ok: true`, `code_version: "2.0.0"`, `installed_version: "2.0.0"`.
  - `python3 handoff_protocol/handoff.py status` passed cleanly with accurate plan detection.
  - `traffic_light_protocol/init_teams.py --validate-plan` passed on `.agent/protocol/traffic_light_workspace/plan.md`.

#### 📍 Horizon & Next Actionable Tasks
1. **Immediate Next Step**: Green Team QA review clearance (`review-amberteam` 4-line stub PASS) for plan `traffic-light-rename-squad-decoupling-20261021-1555`.
2. **Unfinished Work**: Phase 1 of Squad Protocol (authoring `squad_protocol/init_squad.py` and Layer 2 Squad sector leasing and commit daemon).
3. **Open Defects**: None.

## 📝 [2026-10-21] Traffic-Light Protocol v2.0.0 — Phase 0: Runtime Root Migration & Fireteam Engine Prep
- **Agent / Author**: Gemini 3.8 Flash (Antigravity)
- **Lifecycle Status**: `[COMPLETED]` (Amber executed `gar-v200-phase0-migration-20261021-1440`, all 5 tasks verified; awaiting `review-amberteam`)
- **Plan-ID**: `gar-v200-phase0-migration-20261021-1440`
- **Scope / Components**:
  - `green_amber_red_team_protocol/init_teams.py`, `handoff_protocol/handoff.py`, `question_protocol/init_questions.py`, `tier_routing_protocol/resolve_model.py`: Multi-protocol runtime root migration from `.protocol/` to `.agent/protocol/` (`RUNTIME_ROOT = ".agent/protocol"`). Added backward-compatible auto-migration (`migrate_legacy_runtime()`) that seamlessly transitions existing workspaces, ledgers, and question state. All 4 CLI versions bumped to `2.0.0`.
  - `green_amber_red_team_protocol/init_teams.py`: Fireteam engine mounting parameterization via `--workspace <path>` and `--prefix <callsign>` to support Layer 2 Squad sector mounting (`TA-Green`, `TA-Amber`, `TA-Red`) without code duplication. Wired auto-archive trigger (`archive_completed_plan()`) into `generate_plan()` with missing parent dir safety.
  - `AGENTS.md`, `NEW_PROTOCOL_CHECKLIST.md`, `CHANGELOG.md`, `README.md`: Codified `.agent/protocol/` path standard across all authoring rules; bumped protocol directive blocks to `v2.0.0`; codified the mandatory MilkTechERP `#### 📍 Horizon & Next Actionable Tasks` block rule for all changelog entries; updated install, upgrade, and uninstall docs.
  - Live workspace migration: `.protocol/` cleanly moved to `.agent/protocol/`, legacy `question_workspace/` consolidated into `.agent/protocol/question_workspace/`, `.gitignore` pruned to single `.agent/protocol/` line, and `versions.json` stamped at `2.0.0` across all protocols (`green-amber-red`, `handoff`, `question`, `tier-routing`).
- **Quality & Verification Results**:
  - `py_compile` clean across all 4 CLIs.
  - Auto-archive test fixture verified completed plan moves to `archive/plan_<ts>.md` before generating new plan.
  - Fireteam parameterization dry-run verified callsign prefixing and custom workspace resolution.
  - Live migration executed with zero data loss: all 4 protocols report `version_ok: True`, `gitignore_ok: True`, and `directives_ok: True`.
  - `init_teams.py --check --json` passed with `check_failures: []`.
  - `init_teams.py --validate-plan` passed on `.agent/protocol/green_amber_red_workspace/plan.md`.

#### 📍 Horizon & Next Actionable Tasks
1. **Immediate Next Step**: Green Team QA audit (`review-amberteam`) for plan `gar-v200-phase0-migration-20261021-1440`.
2. **Unfinished Work**: Phase 1 of Squad & Fireteam Protocol (drafting `squad_protocol/init_squad.py` and Layer 2 Squad orchestration).
3. **Open Defects**: None.

## 📝 [2026-10-14] Green/Amber/Red Protocol v1.6.1: Ledger, Gaps, Verify Column (Phase B)
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]` (Amber executed `green-v160-phaseb-20261014-2207`, all 5 tasks verified; awaiting `review-amberteam`)
- **Scope / Components**:
  - `green_amber_red_team_protocol/init_teams.py`: Bumped `__version__ = "1.6.0" → "1.6.1"`. B.1: archive guard defect half (refuses when this plan's `Plan-ID` has ledger rows outside `VERIFIED`/`CLOSED`; legacy rows without `Plan-ID` never block). B.2: `--check-ledger [PATH]` (forward FIXED/VERIFIED join on Plan-ID + Task N; reverse scoped to COMPLETED defect-citing tasks only) + `ledger_ok` / `ledger_stale_rows` in `--check` (failures aggregate). B.3: verification hook in `validate_anchors()` (defect-citing tasks need a test-file `Verify` cell matching `test_*.py` / `*_test.py` / `*_test.dart` / `*.spec.ts` / `*.test.ts` by basename, or `(manual-verify:)`); `Verify` column in all 5 plan templates (file + embedded). B.4: `templates/gap_register.md` + `ensure_register()` (never overwrite) + `--check-gaps [--brief --team]` (FAIL scan covers active + archived plans; brief prints at most 5 lines) + `gaps_ok` in `--check` (failures aggregate). B.5: rule-3 gaps clause folded into the existing review line in place (zero new lines); flag docs under `verify-green-amber-red-team`.
  - `templates/`, `SKILL.md`, `INITIALIZE_GREEN_AMBER_RED_TEAMS.md`, `README.md`: `Verify` columns, verdict-stub + gaps procedures, CLI flag rows (12-command table untouched).
- **Quality & Verification Results**:
  - `py_compile` clean; V1–V5 sandbox matrix green (archive block/pass, 4-way ledger fixtures, 3-way hook fixtures, gaps cover/brief/cap/never-overwrite, version parity + budget).
  - Caught live during verify: hook matched whole backticked spans only (Verify *commands* like `pytest tests/test_x.py` missed) and matched directory prefixes (`tests/` broke the `test_*` glob) — fixed via per-token + basename matching.

## 📝 [2026-10-14] Traffic-Light Protocol v1.6.0 — Phase 0 + Phase A (re-audit gate)
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Plan-ID**: `green-v160-phase0a-20261014-2003`
- **Scope / Components**:
  - `init_teams.py`: E0 archive trigger reads the Lifecycle header line only (G8/F1); new `check_reaudit()` Lifecycle∧Verdict predicate + `--check-reaudit` flag; `status_check()` gains `verdict`, `reaudit_ok`, `check_failures` keys with failures-only text output; `--check` is exit-coded (E7); archive refuses on `check_reaudit()` failure; `validate_plan_header()` parses `Verdict:` and accepts `🔁 REAUDIT_PENDING`; directive clauses folded into rules 1/3/8 with +0 net lines (T3).
  - `templates/plan_*.md` (×5) + embedded `PLAN_TEMPLATES`: `Verdict: —` header line; stamps bumped to v1.6.0.
  - `templates/defect_ledger.md`: `Plan-ID` column added (F2 join key); `ensure_ledger()` never overwrites existing ledgers.
  - `SKILL.md` / `INITIALIZE_GREEN_AMBER_RED_TEAMS.md`: 4-line verdict stub procedure; post-FAIL flips limited to `🔁 REAUDIT_PENDING`.
  - `README.md`: `--check-reaudit` row in CLI Reference; 12-command table untouched. `__version__` → `1.6.0`; `AGENTS.md` block re-injected; `.protocol/versions.json` re-stamped.
- **Quality & Verification Results**: V1–V8 per plan §3 (sandbox fixtures, bootstrap idempotency, version parity grep). See `review-amberteam` output.

## 📝 [2026-10-14] RFC v1.6.0 Protocol Hardening: Planner Re-Sign (rev 2)
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - `protocol-hardening-rfc-v1.6.md`: planner re-sign of consolidated rev 2 — new §16.4 tracker row (all columns ✅, APPROVE, no errata); banner + status + gate note updated to re-signed/awaiting-user-go. No body (§0–§13) changes; no source code touched.
  - Anchor re-verification against live `init_teams.py` (1493 lines, `__version__ = "1.5.2"`): all §5 anchors hit exactly — `_DIRECTIVE_CORE` L109, `DIRECTIVE_BLOCK` L140, `LEDGER_NAME` L325, `ensure_ledger()` L328, `archive_completed_plan()` L580 (L585 substring bug still present — G8/F1 confirmed live), `PLAN_TEMPLATES` L603, `validate_plan_header()` L909, `validate_anchors()` L925, `status_check()` L1218, `parse_args()` L1303, `main()` L1395. Zero `L1399`/`v1.5.1` stragglers in the body. `defect_ledger.md` header at L8 with no `Plan-ID` column (F2 confirmed live).
  - Rev-2 detail check (§16.1): gap open-row cap = 10 present and consistent (§4.3, §7, §11); E7 as its own enforcement item (§5, A.5, §9, §11); Phase A task list A.1–A.7 complete with anchors + Verify (§8). All three confirmed.
  - Tree state noted for STEP 2: uncommitted (HEAD `5a99c9d`, tag `v1.2.0` only) — Phase 0.1 commit/tag still pending; RFC file itself untracked.
- **Quality & Verification Results**: Review-only; read-only shell checks (`wc`, `git status`, `git tag`, `git log`). No source code changed, no plan drafted (STEP 2 awaits user "go").

---

## 📝 [2026-10-14] RFC v1.6.0 Protocol Hardening: Consensus Review (Antigravity)
- **Agent / Author**: Claude Opus 5.5 (Antigravity)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - `protocol-hardening-rfc-v1.6.md`: appended §15 consensus review — verified blockers F1 (archive substring-match bug at `archive_completed_plan()` L586), F2 (defect ledger lacks `Plan-ID` join key), F3 (v1.3–v1.5.2 uncommitted; HEAD tag `v1.2.0`); design amendments A1–A7 (incl. `🔁 REAUDIT_PENDING` lifecycle state replacing E1 changelog scan); token-saving amendments T1–T5 (script-mediated reads, single aggregate `--check`, directive-block budget, per-task `Verify` column, fixed verdict stub); revised Phase 0/A/B phasing. Sign-off: APPROVE-WITH-AMENDMENTS.
  - `protocol-hardening-rfc-v1.6.md`: added §16 — user decisions (A1 `REAUDIT_PENDING` accepted; F1–F3 as Phase 0 preconditions), role split (other agent plans + executes; Claude Opus 5.5 reviews only), planner handoff, `review-greenteam`/`review-amberteam` gate checklists, and §16.4 consensus sign-off tracker; top banner points to §14–§16.
  - `protocol-hardening-rfc-v1.6.md` **rev 2**: consolidated all §14–§17 amendments into the body (§0–§13) so the planner reads one consistent spec — header (status, v1.5.2→v1.6.0, author format, roles: Muse Spark plans/executes, Claude Opus 5.5 reviews, filename settled); TL;DR; gap catalog (+G8 archive substring bug); §4.3 script-mediated pre-flight + cap 10; §5 rewritten as E0–E7 (E0 archive fix, E1 `REAUDIT_PENDING` without changelog scan, `Plan-ID` ledger column, scoped `--check-ledger`/`ledger_stale_rows`, `Verify` column + manual-verify, checkable E6, E7 aggregate gate + verdict stub); §6 ≤3-line directive budget, flags under `verify-green-amber-red-team`; §8 phased task tables with `Verify` per task; §9 sanitized fixture; §10–§12 phased rollout, per-phase acceptance, resolved Q-A/B/C; §14–§17 marked history-only; §15 L586→L585 own-typo fix; §16 tracker requires Muse Spark re-sign of rev 2.
- **Quality & Verification Results**: Review-only; no source code changed. Anchors re-verified against live `init_teams.py`.

---

## 📝 [2026-10-11] Green/Amber/Red Protocol v1.5.2: Repo-Local Plan Hard Gate
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - `green_amber_red_team_protocol/init_teams.py`: Bumped `__version__ = "1.5.1" → "1.5.2"` (code + 5 embedded + 5 file template stamps). Rule 1 hard gate: repo-local only — NEVER `$HOME`, `~/.opencode/plan`, `/tmp`, or any path outside `<repo-root>/.protocol/`; CWD at execution time IS the repo root. Mirrored in `WORKSPACE_README`.
  - `SKILL.md`: same Rule 1 gate in Required Directives; completion criterion `v1.5.0` → `v1.5.2`.
  - `INITIALIZE_GREEN_AMBER_RED_TEAMS.md`: `plan-greenteam` gains repo-local-only gate.
  - `AGENTS.md`: stale `v1.5.1` block replaced via `init_teams.py` (now `v1.5.2` with hard gate).
- **Quality & Verification Results**:
  - `py_compile` clean; fresh sandbox `--init-plan` → `--validate-plan` OK; `--check` reports `version_ok/plan_version_ok/anchors_ok: True`.
- **Known limits (not this round)**: Reviewer-B/P1/T3 second-opinion rule still prose-only; `--validate-plan` exit code still ignores header warnings.

---

## 📝 [2026-09-23] Green/Amber/Red Protocol v1.5.1: Wire Plan-Edit Logging + Amber Carve-Out
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - `green_amber_red_team_protocol/init_teams.py`: Bumped `__version__ = "1.5.0" → "1.5.1"` (code + 5 embedded + 5 file template stamps).
  - Wired the v1.5.0 dead code: new `--log-edit "MODEL: action"` flag (logs to `plan_changelog.md` + re-snapshots the plan hash as the new baseline); `generate_plan` logs creation + snapshots; new `ensure_plan_changelog()` at init (green side, never overwrite); new hash-snapshot helpers (`snapshot_plan_hash()`, `plan_modified_since_snapshot()`); `--check` gains `plan_changelog_exists` + `plan_modified_since_snapshot` (null when no plan/baseline — legacy-safe).
  - Rule 8 Amber carve-out (was self-contradictory): structural changes via plan-greenteam/--edit/--log-edit/human; Amber execution updates (status cells, re-anchors + Notes, Lifecycle/Active Task flips) authorized in place. Mirrored in `_DIRECTIVE_CORE`, workspace README, `SKILL.md`, `INITIALIZE_GREEN_AMBER_RED_TEAMS.md`.
  - Detection is honest reporting, not enforcement: point-in-time CLI reports drift; halting stays an agent behavior.
  - `proposals/RFC-v1.5.0.md`: moved implemented RFC out of root (no content change).
  - Protocol README CLI table gains the `--log-edit` row.
- **Quality & Verification Results**:
  - `py_compile` clean; sandbox matrix (below) green; idempotent re-run clean.
- **Known limits (not this round)**: Reviewer-B/P1/T3 second-opinion rule still prose-only (no validator detection); `--validate-plan` exit code still ignores header warnings; protocol README still lacks full Rules 6–8 section; version stamp still a 10-spot manual sweep.

---

## 📝 [2026-09-23] Roadmap: Tackle Order Revised + Proposal Links
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - `TODO.md`: tackle order revised — `prompt_cache_protocol/` inserted at #5 (dependency-free, small scope, lands early so later build sessions burn fewer tokens); memory/decision/release shift down, onboarding stays last, Tier IDs fill floats at #10. All 7 planned protocols link their `proposals/` file for pre-build reading.
  - `README.md` roadmap: "Six" → "Seven" protocols + `prompt_cache_protocol/` bullet; fixed stale "structural change in progress (item 1)" line — item 1 is ✅ done.
- **Quality & Verification Results**:
  - Markdown-only change; re-read both files — order, links, and sections intact; no code touched.

---

## 📝 [2026-09-23] Green/Amber/Red Protocol v1.5.0: Plan Header, Mutation Authorization, and Second-Opinion Review
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - `green_amber_red_team_protocol/init_teams.py`: Bumped `__version__ = "1.4.0" → "1.5.0"`. Added Rules 6–8 to `_DIRECTIVE_CORE`: plan header/version auto-stamping, model attribution (`Planner`, `Reviewer A`, `Reviewer B` for P1/T3 plans), read-only plan-mode boundary, and plan mutation authorization with audit logging to `plan_changelog.md`.
  - `validate_anchors()` enhanced: distinguishes `(new symbol)` / `(new file)` markers from `REPLACE`/`DELETE`/`ADD FIELD`; `INSERT` anchors must carry new-symbol/file markers.
  - New `validate_plan_header()` checks `Protocol Standard` version and attribution fields; integrated into `--validate-plan` and `--check` with `plan_version_ok`, `plan_attribution_ok`, and `plan_header_warnings`.
  - New `log_plan_edit()` helper appends timestamped model-ID entries to `{workspace}/plan_changelog.md`.
  - All 5 plan templates (`generic`, `backend`, `frontend`, `mobile`, `devops`) updated with `Protocol Standard`, `Reviewer A`, and `(new symbol)` examples; embedded `PLAN_TEMPLATES` kept in sync.
  - `SKILL.md`, `INITIALIZE_GREEN_AMBER_RED_TEAMS.md`, and `AGENTS.md` updated to v1.5.0 rules.
- **Quality & Verification Results**:
  - `py_compile` clean.
  - All 5 templates pass `--validate-plan`.
  - `--check` on a fresh workspace reports `plan_version_ok`, `plan_attribution_ok`, and `anchors_ok` correctly.

---

## 📝 [2026-09-23] TODO.md: Drop Stale Consolidation Item
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - `TODO.md`: removed the stale unchecked "Planned structural changes → `.protocol/` runtime consolidation" item (with its now-empty section header). It duplicated the completed Tackle-order item 1 (Q58-a/Q59-a, logged 2026-09-11) and listed its open questions as still open.
- **Quality & Verification Results**:
  - Full file re-read: tackle order, planned protocols, backlog, and done sections intact; no other stale duplicates.

---

## 📝 [2026-09-23] Green/Amber/Red Protocol v1.4.0: Anchor Validation + Lifecycle
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - `green_amber_red_team_protocol/init_teams.py`: Bumped `__version__ = "1.3.0" → "1.4.0"`. Rule 5 expanded: change-type glossary (`INSERT` = new code/file, `REPLACE` = modify in place, `DELETE` = remove code, `ADD FIELD` = schema/state/prop addition), new-file convention (full new path, `(new file)`, `L1–Ln (new)`), verification tasks anchor test files, stale-anchor re-anchor rule, stash/resume/archive preserve anchors verbatim, `send-redteam` cites Plan-ID + anchor file list. Enum delimiter standardized to `|`; workspace README wording aligned ("no free-form file scanning").
  - Single-source templates: new `_load_plan_template()` prefers sibling `templates/plan_<name>.md` (reviewed source), falls back to embedded `PLAN_TEMPLATES` (synced to full anchor coverage for vendored copies without `templates/`). Fixes `--init-plan` emitting anchor-less plans.
  - Machine enforcement: new `validate_anchors()` (every task-table row needs a `**Task N:**` section; anchor rows need 5 columns, valid `Change` enum, parseable `Lx–Ly` range) + `--validate-plan <path>` CLI (exit 0/1) + `--check` gains `anchors_ok` / `anchors_violations`. `review-greenteam` anchor-gated.
  - Full task coverage: all 5 plan templates now anchor every task row including verification/tests (previously only Tasks 1–2).
  - Lifecycle linkage: `execute-amberteam` uses anchors as jump-points; `review-amberteam` re-checks re-anchored rows; `verify` audits `anchors_ok`; redteam brief gains Plan-ID + anchor file list; defect ledger `Linked task` cites anchor (`Task 2 (views.py::ViewSet L50–L90)`).
  - Docs: `INITIALIZE_GREEN_AMBER_RED_TEAMS.md`, `SKILL.md`, `README.md` (CLI table gains `--validate-plan`), brief/ledger templates.
- **Quality & Verification Results**:
  - `py_compile` clean; fresh sandbox install green (`version_ok`, `anchors_ok`, idempotent re-run).
  - All 5 templates pass `--validate-plan` (file + embedded-fallback paths); negatives fail correctly (missing Task section, bad Change enum, no task table).

---

## 📝 [2026-09-23] Green/Amber/Red Protocol v1.3.0: Mandatory Surgical Anchors in Plans
- **Agent / Author**: Gemini 3.8 Flash (Antigravity)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - `green_amber_red_team_protocol/init_teams.py`: Bumped `__version__ = "1.3.0"`. Added Rule 5 (Surgical Anchors mandate) to `_DIRECTIVE_CORE` and `WORKSPACE_README`.
  - Surgical Anchors mandate: Every task row in `plan.md` MUST specify exact jump-points: repo-relative file path, target symbol/function/class, approximate line range (±10 lines), and change type (`INSERT` · `REPLACE` · `DELETE` · `ADD FIELD`). Prevents token bloat, re-scanning large files, and execution drift by Amber Team executors.
  - Plan Templates updated: Added `### 📐 Surgical Anchors` sub-sections across `plan_generic.md`, `plan_mobile.md`, `plan_backend.md`, `plan_frontend.md`, and `plan_devops.md`.
  - Documentation & Skill: Updated `INITIALIZE_GREEN_AMBER_RED_TEAMS.md`, `SKILL.md`, and `README.md` to document the anchor mandate and verification checklist criteria.
- **Quality & Verification Results**:
  - Python AST syntax validation clean on `init_teams.py`.
  - All plan templates validated for markdown anchor tables.

---

## 📝 [2026-09-11] Upgrade Lifecycle: Versions + Backup/Restore + Uninstall (Q60-a/Q61-a)
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Independent versions: all four CLIs `1.1.0` → `1.2.0` (separate counters from here); init stamps `PROTOCOL_KEY=version` into merged `.protocol/versions.json`; `--check` reports `code_version` / `installed_version` / `version_ok` (staleness without file diffs).
  - `--backup` (+ handoff `backup` subcommand): root-level `protocol-backup-<key>-<ts>.tar.gz` with `manifest.json` (key, version, paths, directive files, gitignore state).
  - `--restore <bundle> [--force]` (+ handoff `restore`): merge by default, overwrite with `--force`; tar `filter="data"` with legacy fallback; re-ensures gitignore + directives + version stamp.
  - `--uninstall [--skip-backup]` (+ handoff `uninstall`; tier adds `--keep-cron`): archive-first — backup bundle, drop runtime dirs, extract directive blocks (files never deleted), drop versions key; shared `.protocol/` gitignore line pruned only when `.protocol/` ends up empty (empty `.gitignore` removed too). Re-run is a no-op. Tier uninstall also removes the cron scheduler when present.
  - Docs: CLI tables ×4, root Quick Start upgrade flow (version check → backup → refresh → re-run) + uninstall section.
  - Version-marked directive blocks (`<!-- protocol-block:<key> vX -->`): upgrades REPLACE same-key stale blocks (announced with old version) instead of accumulating; manual pastes recognized via unmarked core; uninstall removes any version; `--check` accepts all forms. One-time manual cleanup for pre-1.2.0 unmarked blocks (documented in migration note).
- **Quality & Verification Results**:
  - Sandbox matrix: fresh install stamps + `version_ok`; backup → uninstall → restore round-trips per CLI; shared-line prune timing (survives until last protocol leaves); `--skip-backup` destroys with loud warning; uninstall re-run no-op; question restore of empty workspace accurate (`state_exists: false`); marker drill (stale v0.0.1 → replaced, old gone, re-run SKIP).
  - Field test (`android_app_auto_tester`, live PLANNED plan): safety tarball, collection re-copy, 4 re-runs migrated everything (plan + defects byte-identical via md5), all checks green, root reduced to collection + `.protocol/`; 4 legacy blocks removed manually once, re-runs SKIP-clean; validation handoff archived; results logged to its `IMPLEMENTATION_LOG.md`.

---

## 📝 [2026-09-11] `.protocol/` Consolidation (Q58-a/Q59-a) — All Runtime Under One Hidden Dir
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - All runtime relocated: `green_amber_red_workspace/`, `handoff_workspace/`, `question_workspace/`, `tier_routing_workspace/`, and the redteam exchange (`redteam/` packets + `config.yml`) → `.protocol/`. Sources, templates, registry stay tracked in `*_protocol/` copies.
  - Single `.protocol/` gitignore line (Q59-a) replaces ~10 granular ones; each CLI prunes its stale lines automatically (`[PRUNE]` announced, exact/regex matches only).
  - Migration: init detects pre-consolidation dirs → whole-dir `mv` with `[MIGRATE]` announce (plans, ledgers, stash, handoffs, pins, heartbeat, packets intact); both-sides-present = WARN + manual merge. Exchange migrates packet contents + customized configs only (value-line comparison, comment-drift-proof); untouched template configs + `.gitkeep` skeleton stay. Migrated `side:` stamp preserved (side resolves post-migration).
  - `--check` gains `pre_consolidation_runtime_found` (+ WARN with `mv` hint); green `stash_exists`; `return_to:` default now `.protocol/redteam/outbox`.
  - Docs: all specs/SKILLs/READMEs/cron docs/brief+ledger templates swept; `AGENTS.md` authoring rules (`.protocol/` rule, 12-command table); `CONTRIBUTING.md` split + never-commit lists; `NEW_PROTOCOL_CHECKLIST.md` runtime rule; root README roadmap marked in-progress.
  - Migration commands: pull/re-copy collection, re-run the four inits (auto-migrate + prune), `--check` ×4 green. Test workspace (`android_app_auto_tester`) is the live field test.
- **Quality & Verification Results**:
  - `py_compile` ×4 clean; fresh sandbox install green (single-line `.gitignore`, full `.protocol/` tree, all `--check` keys incl. `stash_exists`); migration drill (legacy dirs + packet + customized red config + stale gitignore) → all content intact, side preserved, gitignore reduced to `.protocol/`; idempotent re-runs zero-migrate; stale-path grep clean (history + frozen legacy WARNs excluded).
  - Caught live during verify: dropped `STASH_DIR` constant (constants-edit collision), `ensure_redteam` stale `proto` ref (NameError), spurious exchange migration of untouched template configs, side-flip on migrated red configs (resolve-before-migrate) — all fixed + re-drilled.

---

## 📝 [2026-09-11] Green: Plan Stash/Resume + Plan-ID (12 Commands)
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - New commands `plan-stash-greenteam` (`stash-green`) + `plan-resume-greenteam` (`resume-green`): park unfinished `plan.md` to `stash/` (progress verbatim), restore by Plan ID (chain-safe — a different active plan stashes first). `stash/` = unfinished, `archive/` = completed; `ls stash/` is the unfinished count.
  - `plan-greenteam` fallback (Q62-a): unfinished active plan auto-stashes (announce ID + resume cmd); mid-flight guard (Q64-a): Amber-executing / Red-packet-open warns with both Plan IDs, confirm required.
  - Plan-ID (`<slug>-YYYYMMDD-HHMM`, Q63-a/Q64-a tracking): stamped in all 5 plan templates (`.md` + embedded `PLAN_TEMPLATES`), plan-template spec, packets (brief citation), defect ledger rows.
  - `init_teams.py`: creates `stash/`, `--check` gains `stash_exists`, directive block + workspace README lifecycle updated, `--init-plan` SKIP hint points at auto-stash.
  - Docs: `INITIALIZE_*` specs, `SKILL.md` (12 commands), protocol README table + tree + ledger line, root README count 10 → 12.
- **Quality & Verification Results**:
  - `py_compile` clean; temp-workspace `--yes` install green incl. `stash_exists: true`; idempotent re-run `[SKIP]` clean; both alias forms present in all canonical tables.

---

## 📝 [2026-09-10] Quick Start: Reinstall/Upgrade Flow Documented
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Root README Quick Start: reinstall/upgrade subsection (refresh collection + re-run inits; idempotency contract; changelog carries migrations).
  - `TODO.md` backlog: standing rule to keep the upgrade promise true (migrations in changelog, re-runnable inits).
- **Quality & Verification Results**:
  - Markdown renders; commands match existing CLI flags; no code touched.

---

## 📝 [2026-09-10] Roadmap: `.protocol/` Consolidation Tracked
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[PLANNED]` (tracking only — no paths moved)
- **Scope / Components**:
  - `TODO.md` structural section + root roadmap paragraph: `.protocol/` runtime consolidation (Q58/Q59 open). Six-protocol count corrected in roadmap header.
- **Quality & Verification Results**:
  - Markdown renders; links resolve; no code touched.

---

## 📝 [2026-09-10] Roadmap Grows: Memory, Decision, Release, Onboarding
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[PLANNED]` (tracking only — no protocol code)
- **Scope / Components**:
  - `TODO.md` + root roadmap gain `memory_protocol/`, `decision_protocol/`, `release_protocol/`, `onboarding_protocol/` (onboarding explicitly scheduled after architect).
- **Quality & Verification Results**:
  - Markdown renders; links resolve; no code touched.

---

## 📝 [2026-09-10] TODO.md + Future Roadmap (Architect, Agent-Builder)
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[PLANNED]` (tracking file only — no protocol code)
- **Scope / Components**:
  - New root `TODO.md`: planned `architect_protocol/` (durable app cartography + progress ledger) and `agent_builder_protocol/` (workspace scaffolding + config audit/upgrade), plus accepted backlog.
  - Root README `## 🗺️ Future roadmap` section pointing at it.
- **Quality & Verification Results**:
  - Markdown renders; links resolve; no code touched.

---

## 📝 [2026-09-10] Q52-a Field-Log Papercuts: Handoff Epilog + Add-Tool Pointers
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Handoff parser epilog (shown in every subcommand `--help`): global flags precede the subcommand — the exact `start --no-prompt --yes` trap from the field log, documented not behavior-changed.
  - Add-tool pointers: tier README Quick Start + root profiles row now anchor `TIER_ROUTING.md` §8.
- **Quality & Verification Results**:
  - `start --help` renders the epilog; `py_compile` green; other CLIs `--check`/`--validate` green; no behavioral diffs.

---

## 📝 [2026-09-10] Q51-a Field-Log Fixes: Eager Workspaces, --yes, Handoff Inject, Cron Self-Heal
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Eager workspace dirs at install: `question_workspace/`, `tier_routing_workspace/` (dirs only — state/heartbeat stay first-use; a `full` install now yields all four runtimes deterministically).
  - `--yes` flag ×4 (non-interactive Q1-a for AGENTS.md creation); piped stdin without it keeps INFO-skip (never hangs).
  - Handoff gains `inject_directives()` for existing files (multi-protocol installs no longer drop the handoff block).
  - Cron self-heal: `--install-cron` replaces marker-present/dead-path entries with a warning; `--check` validates the command path (`cron_present` now means marker + live path).
  - Fixed live bugs found in verify: question eager-mkdir referenced bare `dry_run`; heartbeat crashed on stale `proto` reference; `pin`/`unpin` rejected `--quiet`.
  - Profiles table wording corrected (standard excludes tier; bare `--validate` passes with stale warnings, loud failure is at resolve/`--fail-on-stale`).
- **Quality & Verification Results**:
  - `py_compile` ×4; piped `--yes` end-to-end ×4 (AGENTS.md created, checks green); pty Q1-a/Q1-b paths; handoff inject into existing file; stale cron replaced then uninstalled cleanly; idempotent re-runs; fixtures green.
  - Isolated subagent run (5/5 PASS): fresh full-profile `--yes` install (AGENTS.md all 4 blocks, all runtimes, idempotent re-runs, no duplicates); piped-no-`--yes` skips without hanging; dual-presence flag on all four `--check`s; cron stale→replace→uninstall→restore cycle byte-clean; fixtures + stale gates green. Follow-ups from its report: added `directives_ok` to green/handoff `--check` (parity with question/tier); cron quirk judged test-artifact-only (real stale shape always contains `resolve_model.py heartbeat`, which the filter covers) — no code change.

---

## 📝 [2026-09-10] Q46-a: Ask-to-Create AGENTS.md in All Four Inits
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - All four inits ask `Q1. Create AGENTS.md with the protocol block? (a/yes b/no)` when no directive file exists (default yes, Q49-a); non-TTY/CI never blocks (INFO + skip); handoff gains its first directive block + detect helper; `--check` gains `directives_hint` everywhere.
  - SKILL files note the Q1-a creation step.
- **Quality & Verification Results**:
  - `py_compile` ×4; pty Q1-a creates + `--check` green; piped stdin skips without hanging; dry-run reports intent; existing-file behavior unchanged (SKIP/append); handoff Q1-a end-to-end (AGENTS.md + workspace + handoff file).

---

## 📝 [2026-09-10] Q47-a Enforcement: Reference-Flow READMEs + Dual-Presence Detection
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Root cause of the ses_f7657fa5bffeF474C3aBXlopar duplication: per-protocol READMEs said "copy this folder" while root said "reference the collection" — agents obeyed the file they were reading. All four protocol Quick Starts now point at the root reference flow (standalone copy kept as fallback).
  - Q47-a detection built (was docs-only): all four CLIs warn on dual presence (stderr, JSON-safe) with reference-vs-vendor choice before any write; `--check` reports `dual_presence` (None when clean).
- **Quality & Verification Results**:
  - `py_compile` ×4; dual fixture: warn fires on write paths, flag set on all four `--check`s, JSON stdout pure; negative control (no copy → None, zero stderr); fresh reference-path green install (plan + ledger + skeleton).

---

## 📝 [2026-09-10] Quick Start: Place Collection In Workspace + CLI Gitignore Backup
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Quick Start step 2 rewritten: place the whole `agents-boilerplate/` in the workspace + `.gitignore` it (create file if missing); steps 3–4 use collection paths; per-protocol copy kept as standalone fallback.
  - All four `ensure_gitignore` fns also append `agents-boilerplate/` idempotently, guarded on the dir existing (manual step + automatic ensure reinforce each other).
- **Quality & Verification Results**:
  - `py_compile` ×4; positive case (collection present → line added) and negative case (absent → no line) both green; idempotent re-runs `[OK]`/`[SKIP]`; `--check` green on all CLIs.

---

## 📝 [2026-09-10] Install Profiles (minimal/standard/full) Kill the Five Questions
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Root README Quick Start: profile table + one-paste prompts + recorded defaults (seed-no, red-skip, cron-skip, placeholders-OK, handoff-CLI-only).
  - All four `--help` texts cross-point to the profiles (one line each, no behavior change).
- **Quality & Verification Results**:
  - `py_compile` ×4; `--help` pointers present ×4; `--check`/`--validate` green; each profile maps 1:1 onto existing commands (no new flags).

---

## 📝 [2026-09-10] Root README Humor Pass + Token Cost Tables + COMPARISON.md
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Root README light-touch humor (playful headers/intros, dry procedures; commands/numbers untouched) + `### Token cost: with vs without` 5-row table (alphabetical) + methodology/YMMV note + `COMPARISON.md` link.
  - New `COMPARISON.md`: before/after transcripts per protocol (alphabetical), all files plain markdown.
  - Protocol verdict lines: question full sub-table; green/handoff/tier one-liners linking root table + COMPARISON.
  - Governance: alphabetical-listing rule added to authoring rules (green 10-command table exempt, own sort key).
- **Quality & Verification Results**:
  - Root/protocol figure consistency checked; links resolve (`COMPARISON.md`, `../README.md`, `../COMPARISON.md`); no code touched.

---

## ❓ [2026-09-10] Question Protocol: Token Efficiency (Delta + Inline + Importance)
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Q42-a: delta asks (new full-text once, carried opens collapse + `SHOW Qn`), inline options default, terse resolve echo, ≤60-char titles.
  - Q43-a: `!` importance flags — `!` persists through skip + compaction, plain auto-parks (answerable, zero re-list), upgrade/resurrect/drop paths, plain-default.
  - Validator grammar accepts optional `!` (QREF + REPLY_TOKEN); SKILL resolve step strips it before mapping; template + good fixture rewritten in new form.
- **Quality & Verification Results**:
  - `py_compile` green; good fixture passes (delta + `!` + multi-select), bad fixture still fails with same 5 violations; `--check` directives + gitignore green.

---

## 📁 [2026-09-10] Q40-b: Source/`*_workspace/` Split for Handoff, Question, Tier
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Uniform rule, no exceptions: `handoff_protocol/` → runtime `handoff_workspace/`; `question_protocol/state.json` → `question_workspace/state.json`; tier heartbeat/state → `tier_routing_workspace/` (`routing_updates/` stays committed in source).
  - Each CLI: version bump, legacy-dir/file detection with `mv` hints (stderr-safe JSON), template/config loads repointed at source, gitignore lines swapped, `--check` gains workspace + legacy keys.
  - Fixes found live: handoff legacy check false-positived on the source copy (now requires handoff artifacts); `pin`/`unpin` rejected `--quiet`; heartbeat crashed on a stale `proto` reference.
  - Docs swept (layouts, paths, checklists); governance already exception-free; `CHANGELOG.md` history frozen.
  - Migration prompts (ERP/sandbox): handoff rescue artifacts → `handoff_workspace/` + refresh copy; question/tier `mkdir` + `mv` + gitignore swap (all in CLI warnings).
- **Quality & Verification Results**:
  - `py_compile` ×4; old-runtime-path grep zero outside history (only intentional migration-hint strings remain).
  - Handoff: fresh start→resume→done→status on `handoff_workspace/`, second start idempotent, template loads from source copy.
  - Question: init + migrated `next_id` preserved, gitignore + directives OK, good fixture validates.
  - Tier: resolve/pin/heartbeat/refresh/stale-fixture all green on new paths; `--install` writes new gitignore lines.
  - Green init smoke unaffected (only docs changed this round for green).

---

## 🚦 [2026-09-09] Green Runtime Rename (unmistakable source/runtime split)
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Runtime `green_amber_red_teams/` → `green_amber_red_workspace/` (`WORKSPACE_DIR`; source folder untouched). One-letter source/runtime similarity retired as a defect class.
  - `init_teams.py`: legacy-dir detection in `--check` (`legacy_workspace_found` + `mv` hint, one-version grace).
  - Swept all runtime refs (docs, handoff plan-detect, battery, `.gitignore:24`); source refs intact.
  - Governance: authoring rules + checklist now require unmistakably distinct runtime names.
  - Migration prompt (ERP/sandbox): `mv green_amber_red_teams green_amber_red_workspace`, re-run init, drop the stale gitignore line by hand.
- **Quality & Verification Results**:
  - Caught live during verify: sweep had overwritten `LEGACY_WORKSPACE_DIR` (self-match) + legacy WARN polluted `--json` stdout — both fixed (exclusion note in code, WARN → stderr).
  - Green temp lifecycle on new path (plan + ledger + skeleton + packet gitignore, idempotent); legacy demo warns + JSON stays clean; red temp lifecycle skeleton-only.
  - `py_compile` ×4, other three CLIs sanity-green, old-runtime-name grep zero outside history.

---

## 🚦 [2026-09-09] Green Protocol: Defect Ledger with Who/When Lifecycle
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - New `templates/defect_ledger.md` + live green-side `green_amber_red_teams/defects.md` (runtime, gitignored; init-created, never overwritten).
  - Single-writer-per-field: red findings via reports only, green transcribes + owns fix fields; lifecycle `OPEN→ACKED→IN_FIX→FIXED→VERIFIED→CLOSED` all stamped; IDs `BUG-YYYYMMDD-NNN`; reopening creates a new row.
  - Wired into `review-redteam` (transcribe/reconcile), `recheck-redteam` (snapshot diff), verify checklist, `--check` (`ledger_exists`), SKILL criteria, ERP adapter mapping table.
- **Quality & Verification Results**:
  - Authorship grep: every `defects.md` mention enforces green-side/red-never-writes; `py_compile` green.
  - Green temp lifecycle: ledger created from template; appended row survived re-run (never-overwrite guard); `--check` `ledger_exists: true`.
  - Red temp lifecycle (`--side red` fresh): no workspace, no ledger, skeleton true.

---

## 🚦 [2026-09-09] Green Protocol: 10-Command Rename + Red Packet System
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Folder `green_amber_red_teams_protocol/` → `green_amber_red_team_protocol/` (singular `team`); runtime `green_amber_red_teams/` frozen.
  - 10 commands + aliases: `plan-greenteam`/`plan-green`, `review-greenteam`/`review-green` (agent-agnostic plan QA), `execute-amberteam`/`exec-amber` (confirm gate preserved), `review-amberteam`/`review-amber`, `send-redteam`/`send-red`, `verify-green-amber-red-team`, `review-redteam`/`review-red`, `test-redteam`/`test-red`, `finish-redteam`/`finish-red`, `recheck-redteam`/`recheck-red`. `check-plan` removed (read plan directly; drift via verify).
  - Packet exchange: `redteam/` layout both sides, `packet_green|red_YYYYMMDD_HHMM`, cross-ack handshake, append-only-same-cycle, air-gap carry paths, plan-version citation, `config.yml` (`side:`, reachability, kill switch, `return_to:`).
  - `init_teams.py` v1.1.0: `--side green|red`, redteam skeleton + stamped config, packet-contents gitignore (init-emitted in targets), side-aware `--check`, wrong-side refusal doctrine in specs.
  - Mission brief + defect-report templates (version-stamped); sequential dual-red + risk-tiered isolation documented; QC-layers rule (Layer 3 on user-facing/risky/privacy-sensitive).
  - Mirrors: README (command table, lifecycle, redteam section, QC layers), INITIALIZE, SKILL, root README, question refs, AGENTS.md command-naming rule, checklist + CONTRIBUTING hygiene notes.
  - ERP migration prompt: copy renamed folder over, re-run init both sides (`--side red` in sandbox), delete old folder, re-point custom triggers (`read-fix`/`amber-code` unaffected — brief maps them).
- **Quality & Verification Results**:
  - `py_compile` ×4 green CLIs + others green; old-name grep zero outside history (both alias forms present everywhere).
  - Green temp lifecycle: `--init-plan` → plan created; `--check` reports side green, skeleton + packet gitignore OK; re-run idempotent (`[SKIP]`/`[OK]`).
  - Red temp lifecycle: `--side red` fresh → no plan workspace, skeleton + `side: red` config + packet gitignore; side switch green→red updates config only.
  - `--check` JSON carries `side`, `packet_gitignore_ok`, `redteam_skeleton_ok` on both sides.

---

## 🚦 [2026-09-09] Green Protocol: Red Team Handoff Ownership + Verdict Flow
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Clarified: Green Team runs `send-redteam` (audit-gate handoff) and `check-redteam` (reads defect report, records verdict); Red Team works in an isolated session with no shortcut.
  - Verdict handling: PASS stays `✅ COMPLETED`; FAIL reopens tasks, flips to `⏳ IN_PROGRESS`, Amber fixes, `green-review` re-audits, gate re-runs.
  - `green-plan` overwrite guard for non-completed plans (warn + confirm).
  - Mirrored across INITIALIZE doc, README (personas + lifecycle), SKILL.md, `init_teams.py` directive block + workspace template. Deployed workspaces pick it up on re-run (`--force`/fresh inject).
- **Quality & Verification Results**:
  - Role-label grep consistent (Green on both shortcuts, every mention); `py_compile` + temp `--init-plan` smoke green.

---

## 📝 [2026-09-09] CONTRIBUTING.md Forking Guide
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - New `CONTRIBUTING.md`: fork-and-adapt path (safe vs structural changes, source/runtime split lesson), copy-paste verification battery, upstream-sync workflow, conventions pointers, what-not-to-commit list.
- **Quality & Verification Results**:
  - Every battery command executed from the repo root: compile ×4, `--check`, both validators green; stale-name sweep clean (sole hit is the guide quoting its own command).

---

## 📝 [2026-09-09] Root README: Own-Section Quick Start + Workflow One-Liners
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - New `## ⚡ Quick Start` own section: download-or-clone → copy protocol(s) → ask agent with example prompts → verify with `--check`.
  - One-line workflow summaries under the boilerplate table (planned/confirmed/audited; pause-resume; one-line answers; right-model-per-task).
  - Trimmed the four duplicated per-boilerplate Usage blocks to Quick Start pointers (documented once, can't drift).
- **Quality & Verification Results**:
  - No `Usage in any repo` leftovers; section order intro → Quick Start → table → summaries verified.

---

## 📝 [2026-09-09] Tier README Refresh + Green Agnosticism Lead
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Rewrote tier README `Why use this?` for a general audience (vanilla-agent framing: right-model-per-task, zero selection load, rename-proofing, failover) — removed personal `/hard-fix-sonnet` reference.
  - Scrubbed `/hard-fix-sonnet` from spec §5 + slash template (reworded to model-specific commands); verified zero hits outside history.
  - Tier README: new Enable/disable subsection (file vs env, precedence, exit 3, heartbeat-skip).
  - Green README: tool-agnosticism as the lead benefit + cross-tool handoff table row.
- **Quality & Verification Results**:
  - Repo-wide scrub grep clean; `--validate` + question `--validate` green.

---

## 🎚️ [2026-09-09] Tier Routing: Enable/Disable Kill Switches
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - `routing.yaml`: top-level `enabled:` + per-tool `tools.<name>.enabled:` (default true); env `TIER_ROUTING_ENABLED` / `TIER_ROUTING_<TOOL>_ENABLED` for temporary toggles (e.g. hand-picking free models in opencode).
  - Precedence file workspace → file per-tool → env workspace → env per-tool, winning source logged. Disabled scope: resolver exits `3` (select manually), `pin` refuses, heartbeat records `disabled: true` and skips, refresh leaves it alone, `--check` reports state.
  - `TIER_ROUTING.md` §13, README/SKILL exit-3 handling. Injected `AGENTS.md` block intentionally frozen.
  - Fixed: `heartbeat`/`refresh` subcommands rejected `--quiet` (argparse), which also broke the generated cron command — both accept it now.
- **Quality & Verification Results**:
  - Matrix in temp workspace: baseline 0, file-off 3, env-off 3, env-beats-file 0, pin-refusal 3, pin/unpin OK, heartbeat skip recorded, refresh proposal excluded disabled tool, re-enable instant.
  - `py_compile` + shipped `--validate`/`--check` green.

---

## 📏 [2026-09-09] README Benefit Pass + Workspace Governance
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Added standard `## 💡 Why use this?` (benefit + Without/With table) to all four boilerplate READMEs.
  - Fixed stale refs: `handoff_template.md` in handoff README/SKILL, snake fixture names in question README/SKILL, `TEMPLATE_NAME` constant in `handoff.py` (was silently falling back to default template), root README ordinals, tier README cron layout (+ plist).
  - `AGENTS.md`: installed tier-routing directives via `--install`; appended Boilerplate Authoring Rules (naming, benefit section, runtime gitignore, changelog).
  - New `NEW_PROTOCOL_CHECKLIST.md` meta authoring checklist (naming, required files, benefit shape, hygiene, docs, verification).
  - `.gitignore`: added tier runtime lines (init-managed); green line unchanged (runtime name frozen).
- **Quality & Verification Results**:
  - Repo-wide grep: zero stale filenames outside `CHANGELOG.md` history.
  - `--check` green on all four CLIs; temp lifecycles re-run post-change.

---

## 📁 [2026-09-09] `_protocol` Naming Convention (green + tier renames)
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - `green_amber_red_teams/` → `green_amber_red_teams_protocol/` (source only; runtime `green_amber_red_teams/` frozen per Q12-b — `.gitignore` line unchanged).
  - `model_routing_protocol/` → `tier_routing_protocol/` (includes cron marker → `tier-routing-heartbeat`, plist → `com.tierrouting.heartbeat`).
  - Classified sweep: source-context refs renamed, runtime `plan.md`/workspace refs kept. `CHANGELOG.md` history untouched.
  - Migration prompt for deployed workspaces: copy renamed folders over, re-run inits (idempotent), delete old folders, commit. Green collision note: copy source to a temp path if runtime `green_amber_red_teams/` exists, run init from there, delete temp copy.
- **Quality & Verification Results**:
  - `git mv` renames staged as renames; post-sweep grep confirms remaining `green_amber_red_teams` hits are all runtime-context.

---

## 🎚️ [2026-09-09] Tier Routing Protocol Portable Boilerplate v1.0.0
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Created portable `model_routing_protocol/` boilerplate: tiers (T1/T2/T3) resolve to per-tool IDs at runtime; raw IDs only in `routing.yaml` `aliases:`.
  - Planner stamps Tier per `plan.md` task-row; Amber resolves pre-execution with layer attribution.
  - Precedence: tier default → `--force-tier` → `MODEL_ROUTE_OVERRIDE` → per-task pin (`/pin-model`, auto-release on `[COMPLETED]`, `/unpin` early). No session pin.
  - Failover chains with loud warnings; `--lenient`/`--strict` for unknown tools.
  - Freshness: weekly dumb cron → `heartbeat.json` (sole output, gitignored); drift → `routing_updates/pending-*.md` + Q9-a approval; >10d heartbeat = unknown.
  - `discover.models_file` file-path-only hints (Q13-a) + no-models-file agent ask-branch; per-tool `add-tool` workflow (opencode/antigravity/codex/devin seeded).
  - OS-aware `--install-cron` (Linux cron / macOS launchd / Windows schtasks) with exact-manual fallback docs in `cron/`; init-managed gitignore (manual opt-out); `--check` covers registry/pins/gitignore/cron/directives.
- **Affected Files**: `model_routing_protocol/` (spec, `routing.yaml`, `resolve_model.py`, `SKILL.md`, `README.md`, `templates/`, `examples/`, `cron/`), `README.md`.
- **Quality & Verification Results**:
  - `py_compile resolve_model.py` → passed (after fixing subset-parser `{}`→`[]` list-block + inline `[]` bugs found by `--validate`).
  - `--validate` shipped registry → valid, 6 aliases / 4 tools + stale warnings; `--fail-on-stale` → exit 1; `--registry stale_registry.yaml` → exit 1 as designed.
  - Temp lifecycle: `--install` idempotent (`[UPDATE]`→`[SKIP]`), resolve with layer attribution, `pin`/`unpin`, `--force-tier`, `MODEL_ROUTE_OVERRIDE`, alias+tier failover chains with warnings.
  - `heartbeat` exit 0 → 2 on drift; `refresh --cron` wrote proposal only; missing-models-file Q13 branches surface per tool.

---

## 📁 [2026-09-09] Snake_case Rename + init_questions Gitignore Fix
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Renamed source folders via `git mv` (history preserved): `green-amber-red-teams/` → `green_amber_red_teams/`, `handoff-protocol/` → `handoff_protocol/`, `question-protocol/` → `question_protocol/`; kebab file names → snake (`handoff_template.md`, `question_block.md`, `answer_block.md`, `good_example.md`, `bad_example.md`).
  - Swept 100+ kebab references across `*.md`/`*.py` (14 files). `CHANGELOG.md` history intentionally untouched — entries below this one reference pre-rename paths.
  - Runtime dirs frozen (Q12-b): no migration shim in CLIs. `init_questions.py` gained `ensure_gitignore` (`question_protocol/state.json`) + `gitignore_ok` in `--check`.
  - Migration prompt for deployed workspaces (ERP, QA sandbox): copy the three renamed folders over, re-run the three inits (idempotent — blocks match, not duplicated), delete old kebab folders, commit. If a target already has runtime `green_amber_red_teams/`, copy the boilerplate to a temp path, run init from there, then delete the temp copy (avoids source/runtime name collision).
- **Quality & Verification Results**:
  - Post-sweep grep: zero kebab references outside `CHANGELOG.md`.
  - `py_compile` ×3 CLIs → passed; `--validate` good/bad fixtures → pass/fail as before.

---

## ❓ [2026-09-09] Applied Question Protocol to agents-boilerplate Workspace
- **Agent / Author**: Muse Spark (OpenCode)
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Created `AGENTS.md` and ran `question-protocol/init_questions.py` bootstrap (directives installed).
  - Initialized `question-protocol/state.json` (`next_id: 1`, `epoch: 1`, 0 open).
  - Gitignored `question-protocol/state.json` (runtime counter state).
- **Quality & Verification Results**:
  - `--check` → `directives_ok: true`, `state_exists: true`, `next_id: 1`, `rebaseline_threshold: 99`.
  - `--validate good-example.md` → passed.
---

## ❓ [2026-09-09] Question Protocol Portable Boilerplate v1.0.0
- **Agent / Author**: Muse Spark (OpenCode)
- **Started**: `2026-09-09T16:00:00+07:00`
- **Finished**: `2026-09-09T16:30:00+07:00`
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Created portable `question-protocol/` boilerplate for concise multi-question turns.
  - Conversation-scoped monotonic `Q1, Q2...` (never reuse mid-conversation); `Q1-a/b/c` case-insensitive options including binary yes/no.
  - Free-form overrides `Q1:` / `Q1.` / `Q1=` aliases, multi-select (`,`/`+`), `skip Qn` with carryover.
  - Compaction-safe counter via `question-protocol/state.json` + transcript-max recovery + handoff integration.
  - Re-baseline at >99 closed: agent proposes `Archive Q1-Q99 and re-baseline to Q1?` (approval only, archived refs `E1-Qn`).
  - Built zero-dependency `init_questions.py` with `--dry-run`, `--force`, `--check`, `--json`, `--quiet`, `--validate`.
  - Provided `README.md`, full spec (`QUESTION_PROTOCOL.md`), skill (`SKILL.md`), templates + good/bad examples.
- **Affected Files**:
  - `README.md`
  - `CHANGELOG.md`
  - `question-protocol/init_questions.py`
  - `question-protocol/README.md`
  - `question-protocol/QUESTION_PROTOCOL.md`
  - `question-protocol/SKILL.md`
  - `question-protocol/templates/question-block.md`
  - `question-protocol/templates/answer-block.md`
  - `question-protocol/examples/good-example.md`
  - `question-protocol/examples/bad-example.md`
- **Quality & Verification Results**:
  - `python3 -m py_compile question-protocol/init_questions.py` → passed.
  - `python3 question-protocol/init_questions.py --help` → help displayed correctly.
  - `--validate good-example.md` → passed (covers Q1-a, `Q2:` free-form, `Q3: skip`, late answer, `Q4-A` uppercase, `Q4-a+c` multi-select).
  - `--validate bad-example.md` → correctly failed with 5 violations (bare Yes/No, bare `a)` labels, non-monotonic Q1-after-Q3).
  - `--check --json` / `--dry-run` → correct status output, no writes.
  - Temp-repo injection test → first run `[UPDATE]`, second run `[SKIP]` (idempotent), `--check` reports `directives_ok: true`.

---

## 🔵 [2026-09-09] Handoff Protocol Portable Boilerplate v1.0.0
- **Agent / Author**: Antigravity AI Engineering Team
- **Started**: `2026-09-09T15:07:27+07:00`
- **Finished**: `2026-09-09T15:12:18+07:00`
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Created project-local `handoff-protocol/` boilerplate for session continuity.
  - Implemented manual triggers only: `/handoff-start` and `/handoff-resume`.
  - Built single CLI `handoff.py` with `start`, `resume`, `done`, `status` subcommands.
  - Provided 9-field handoff template (Session Metadata, Active Task, Files Changed, Recent Changes, Verification, Rollback, Blockers, Next Steps, Additional Notes).
  - Auto-detect `git status` and `green_amber_red_teams/plan.md` when present.
  - Gitignore `handoff-protocol/` and archive completed handoffs.
- **Affected Files**:
  - `README.md`
  - `CHANGELOG.md`
  - `handoff-protocol/handoff.py`
  - `handoff-protocol/README.md`
  - `handoff-protocol/HANDOFF_PROTOCOL.md`
  - `handoff-protocol/SKILL.md`
  - `handoff-protocol/templates/handoff-template.md`
- **Quality & Verification Results**:
  - `python3 -m py_compile handoff-protocol/handoff.py` → passed.
  - `python3 handoff-protocol/handoff.py --help` → subcommands displayed correctly.
  - Full lifecycle test in temp repo → `start`, `status --json`, `resume`, `done`, `status --json` all behaved correctly.
  - `.gitignore` auto-appended with `handoff-protocol/`.
  - Active handoff archived to `handoff-protocol/archive/` by `done`.
  - `--force` correctly archived existing active handoff before creating a new one.
  - `green_amber_red_teams/plan.md` auto-detection test → correctly extracted lifecycle status and active task.

---

## 🔴 [2026-09-09] Propagate Boilerplates to ERP Workspace & QA Sandbox
- **Agent / Author**: Antigravity AI Engineering Team
- **Started**: `2026-09-09T15:57:54+07:00`
- **Finished**: `2026-09-09T16:03:39+07:00`
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Propagated `green-amber-red-teams/` and `handoff-protocol/` boilerplates to MilkTechERP workspace.
  - Removed obsolete ERP `.agents/rules/11_temporary_agent_plan_protocol.md` and `.agents/skills/initialize-teams/`.
  - Updated QA sandbox terminology to Green/Amber/Red teams.
  - Removed global OpenCode handoff config in favor of project-local protocol.
- **Affected Files**:
  - `../ERP/AGENTS.md`
  - `../ERP/.gitignore`
  - `../ERP/green_amber_red_teams/`
  - `../ERP/handoff-protocol/`
  - `../ERP/.agents/rules/11_temporary_agent_plan_protocol.md`
  - `../ERP/.agents/skills/initialize-teams/SKILL.md`
  - `~/Documents/erp_opencode_qa_sandbox/AGENTS.md`
  - `~/Documents/erp_opencode_qa_sandbox/.agents/rules/02_fix_verification_protocol.md`
  - `~/Documents/erp_opencode_qa_sandbox/skills/fix-verification/SKILL.md`
- **Quality & Verification Results**:
  - OpenCode global handoff files removed; only `local-git-guard.md` remains in `~/.config/opencode/rules/`.
  - ERP workspace handoff protocol initialized and `.gitignore` updated.
  - Sandbox active directive files verified free of Blue Team terminology.

---

## 🟠 [2026-09-09] Green-Amber-Red Teams Portable Boilerplate v1.0.0
- **Agent / Author**: Antigravity AI Engineering Team
- **Started**: `2026-09-09T14:29:46+07:00`
- **Finished**: `2026-09-09T14:35:54+07:00`
- **Lifecycle Status**: `[COMPLETED]`
- **Scope / Components**:
  - Initialized independent `agents-boilerplate` repository at `/home/milkboy/Documents/agents-boilerplate/`.
  - Created portable `green-amber-red-teams/` boilerplate.
  - Implemented zero-dependency Python 3 bootstrap CLI (`init_teams.py`) with `--dry-run`, `--force`, `--check`, `--json`, `--init-plan`, and `--template` support.
  - Added plan templates for `generic`, `backend`, `frontend`, `mobile`, and `devops`.
  - Provided `README.md`, full protocol guide (`INITIALIZE_GREEN_AMBER_RED_TEAMS.md`), and agent skill definition (`SKILL.md`).
  - Kept MilkTechERP workspace files untouched.
- **Affected Files**:
  - `README.md`
  - `.gitignore`
  - `CHANGELOG.md`
  - `green-amber-red-teams/init_teams.py`
  - `green-amber-red-teams/README.md`
  - `green-amber-red-teams/INITIALIZE_GREEN_AMBER_RED_TEAMS.md`
  - `green-amber-red-teams/SKILL.md`
  - `green-amber-red-teams/templates/*.md`
- **Quality & Verification Results**:
  - `python3 -m py_compile green-amber-red-teams/init_teams.py` → passed.
  - `python3 green-amber-red-teams/init_teams.py --help` → help displayed correctly.
  - `python3 green-amber-red-teams/init_teams.py --dry-run --init-plan "Test feature" --template backend` → all dry-run steps reported correctly.

---

*End of log.*
