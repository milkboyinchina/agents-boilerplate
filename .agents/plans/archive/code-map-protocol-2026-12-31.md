# Plan: Add `code_map_protocol/` (renamed from planned `architect_protocol/`)

- **Status:** COMPLETED
- **Scope:** `agents-boilerplate` repo — rename the planned protocol to `code_map_protocol/`, add the full boilerplate per `NEW_PROTOCOL_CHECKLIST.md`, update root docs/proposals/references, validate, commit locally (no push).
- **Effort:** Medium (spec + zero-dep CLI + templates + fixtures + docs).
- **Risk:** Low-medium — additive protocol, one tracked proposal rename; no existing runtime data touched.
- **Current status:** All phases complete; verified and committed locally (no push).
- **Next task:** None — archived.
- **Progress:** 18/18 tasks done.
- **Reference model:** `/home/milkboy/Documents/linuxapp/vnc-repeater/.agents/code-map/CODEBASE_MAP.md` (read-only).

## Changelog

| Date | Version | Change | By |
|---|---|---|---|
| 2026-12-31 | v0.1 | Initial plan created after user approved `code_map_protocol` rename and build. | DeepSeek V4.1 Flash Free (OpenCode) |
| 2026-12-31 | v1.0 | Completed P1–P3: protocol files, fixtures, CLI, docs/proposals, verification, local commit; archived plan. | DeepSeek V4.1 Flash Free (OpenCode) |

## Task list

### Phase 1 — Protocol source (`code_map_protocol/`)

- [x] **P1-T1** Create `code_map_protocol/CODE_MAP_PROTOCOL.md` (14-section map format + `PROGRESS.md` ledger + greenfield/reverse-map + integration + guardrails).
- [x] **P1-T2** Create `code_map_protocol/README.md` with mandatory `## 💡 Why use this?` table, quick start, layout, CLI reference, lifecycle, relations.
- [x] **P1-T3** Create `code_map_protocol/SKILL.md`.
- [x] **P1-T4** Create `code_map_protocol/templates/{CODEBASE_MAP.md,PROGRESS.md}`.
- [x] **P1-T5** Create `code_map_protocol/init_code_map.py` — zero-dep CLI: init, `--dry-run`, `--check [--json]`, `--validate`, `--force`, `--yes`, `--quiet`, `--backup`/`--restore`/`--uninstall [--skip-backup]`, directive injection, gitignore, versions stamp.
- [x] **P1-T6** Create `examples/good/` (valid map + ledger) and `examples/bad/*` fixtures (missing metadata, missing section, bad date, bad baseline, secret, invalid ledger state, malformed ledger).

*Exit criteria:* all files exist; fixture validation behaves; SDK/CLI compiles.

### Phase 2 — Root docs, proposals, naming rename

- [x] **P2-T1** Rename `proposals/architect-protocol-proposal.md` → `proposals/code-map-protocol-proposal.md`; mark IMPLEMENTED with actual files/runtime; update refs in `decision-protocol-proposal.md`, `onboarding-protocol-proposal.md`.
- [x] **P2-T2** Update root `README.md`: active protocols, table row + `## 🗺️ Code Map Protocol` section, quick start/upgrade/uninstall mentions, token-cost row, roadmap count/list (remove `architect_protocol`).
- [x] **P2-T3** Update `TODO.md`: mark code_map_protocol done/rename, remove planned item, keep remaining protocols accurate.
- [x] **P2-T4** Update `AGENTS.md`: code-map directive block + authoring rules mention new runtime gitignore/source folder.
- [x] **P2-T5** Update `NEW_PROTOCOL_CHECKLIST.md` example runtime list (`.agents/code-map/`), `.gitignore` runtime lines, `COMPARISON.md` if useful (code-map before/after), `CONTRIBUTING.md` verify battery/mention if needed.
- [x] **P2-T6** Add `CHANGELOG.md` entry with author format + Horizon block.

*Exit criteria:* no active doc references `architect_protocol`; README sections/tables alphabetical; checklist satisfied.

### Phase 3 — Verification and commit

- [x] **P3-T1** `python3 -m py_compile code_map_protocol/init_code_map.py`; `--help`, `--version`, `--dry-run`.
- [x] **P3-T2** `--validate examples/good` exit 0; each `examples/bad/*` fails with line-numbered error.
- [x] **P3-T3** Temp-workspace lifecycle: init (idempotent) → `--check --json` → `--validate .agents/code-map` → `--backup` → `--uninstall` (idempotent) → `--restore`; directives/Gitignore verified; cleanup temp dir.
- [x] **P3-T4** Check `--validate /home/milkboy/Documents/linuxapp/vnc-repeater/.agents/code-map` (read-only; reference map should pass if format compatible; ledger absent tolerated).
- [x] **P3-T5** Repo grep stale names (`architect_protocol`, placeholders, secrets); validate gitignore lists; commit local (no push; leave stale RFC untracked); archive plan with final changelog entry.

*Exit criteria:* all checks pass, plan archived, commit made locally.

## Objective / findings

`agents-boilerplate` has active `agent_coms_protocol/` and plans for seven more protocols. `architect_protocol/` was the planned "durable codebase cartography" slot, but the user's real workspace (`linuxapp/vnc-repeater`) uses `.agents/code-map/CODEBASE_MAP.md` with a 14-section map (project/constraints, measured size, folder map, file-by-file map, dependency graph, data flow, lock ownership, memory bounds, build/platform matrix, test map, deployment/ops map, where-to-change, health snapshot, maintenance rule) and calls it the map protocol. User approved building it under the name **`code_map_protocol/`**; runtime stays `.agents/code-map/` so existing maps/links remain valid.

Evidence:
- `linuxapp/vnc-repeater/.agents/code-map/CODEBASE_MAP.md` (495 lines, single file, baseline commit header, 14 sections, section 14 update rule).
- `proposals/architect-protocol-proposal.md` (planned `app/module map + progress ledger mapped→planned→implemented→verified`, greenfield + reverse-map, CLI/templates/examples).
- `NEW_PROTOCOL_CHECKLIST.md` requirements.

## Task division / execution streams

- **stream_mode:** `single` (default).
- **Lane S1 — planner/main session (direct execution, no subagent):** executes all phases P1–P3 sequentially; owns final integration and commit.
  - **Model:** n/a — no subagent stream is launched; direct session only. If a subagent stream is ever added, it MUST declare its exact `provider/model` in this plan before launch (fail closed; missing/invalid = do not start, escalate to `human`).
  - **Write scope:** `code_map_protocol/`, `README.md`, `AGENTS.md`, `TODO.md`, `CHANGELOG.md`, `COMPARISON.md`, `CONTRIBUTING.md`, `NEW_PROTOCOL_CHECKLIST.md`, `.gitignore`, `proposals/code-map-protocol-proposal.md`, `proposals/architect-protocol-proposal.md` (rename), `proposals/decision-protocol-proposal.md`, `proposals/onboarding-protocol-proposal.md`, `.agents/plans/`.
  - **Locks:** none required.
  - **Evidence:** commands/outputs in plan/CHANGELOG; temp tests under `/tmp/opencode/code-map-test`.
  - **Gates:** `py_compile` clean; good fixture passes; all bad fixtures fail with line numbers; idempotent init; lifecycle test passes; repo grep clean; commit excludes untracked stale RFC.
  - **Report:** planner/main retains its own structured verification summary in `CHANGELOG.md`.

## Design

- **Runtime:** `.agents/code-map/` — `PROTOCOL.md` (installed spec), `templates/{CODEBASE_MAP.md,PROGRESS.md}`, `CODEBASE_MAP.md` (canonical map), `PROGRESS.md` (area ledger), `versions.json` (installed version stamp, gitignored).
- **Map format:** plain Markdown, metadata header (`Generated`, `Repository`, `Baseline commit`, `Toolchain used for measurements`, verification) + 14 required sections from the reference model; flexible heading aliases so the existing vnc-repeater map validates; anchors (`path:line`) and measured-only numbers.
- **Ledger format:** Markdown table `Area | State | Evidence | Notes`, states fixed to `mapped → planned → implemented → verified`.
- **CLI:** `code_map_protocol/init_code_map.py` mirroring `init_coms.py` lifecycle/flags; validator parses map and ledger without YAML dependency; directive block key `code-map`, marker `<!-- protocol-block:code-map v1.0.0 -->`.
- **Gitignore:** `.agents/code-map/versions.json` (only runtime stamp; map/ledger stay usable/committable).
- **Docs:** rename proposal and refs; README row/section alphabetical (`agent_coms_protocol` then `code_map_protocol`); roadmap count 7 → 6; TODO moves item to Done; CHANGELOG entry; AGENTS directive block.

## Decisions

- **D1 (locked, user approved):** Rename planned `architect_protocol/` to **`code_map_protocol/`**.
- **D2 (locked):** Runtime path stays **`.agents/code-map/`** with `CODEBASE_MAP.md` (matches vnc-repeater; no migration).
- **D3 (locked):** Add separate **`PROGRESS.md`** ledger in `.agents/code-map/` for per-area states; map remains current-state snapshot.
- **D4 (locked):** CLI name **`init_code_map.py`** (consistent with `init_coms.py`).
- **D5 (locked):** Map validator accepts the reference model's 14-section headings via semantic section patterns; canonical template uses generalized equivalent headings.
- **D6 (locked):** No workspace-specific content (no μVNC/VNC/Go-only copy); only structure/method generalized from the reference map.

## Verification

- Static: `python3 -m py_compile code_map_protocol/init_code_map.py`; `--help`; `--version`; `--dry-run` in temp dir.
- Fixtures: `--validate code_map_protocol/examples/good` → 0; every `code_map_protocol/examples/bad/*` → 1 with `path:line`.
- Reference compatibility: `--validate /home/milkboy/Documents/linuxapp/vnc-repeater/.agents/code-map` (map-only dir) → 0 (read-only; no files changed there).
- Lifecycle (temp `/tmp/opencode/code-map-test`): init twice (idempotent), `--check --json`, validate runtime, `--backup`, `--uninstall` twice, `--restore`; verify `.gitignore` lines, AGENTS block, removed/restored files.
- Repo grep: no active references to `architect_protocol`/`architect-protocol-proposal.md`; no placeholders/secrets in committed examples; README table/sections alphabetical.
- Git: local commit only; `proposals/RFC-v1.5.2-contract-enumeration-and-amber-review-gate.md` remains untracked.

## Execution record (2026-12-31)

- Created `code_map_protocol/{README.md,CODE_MAP_PROTOCOL.md,SKILL.md,init_code_map.py,templates/{CODEBASE_MAP.md,PROGRESS.md}}`, `examples/good/{CODEBASE_MAP.md,PROGRESS.md}`, and 8 `examples/bad/*` fixtures.
- Renamed proposal (`proposals/code-map-protocol-proposal.md`), updated decision/onboarding proposals, README, TODO, AGENTS.md, NEW_PROTOCOL_CHECKLIST.md, CONTRIBUTING.md, COMPARISON.md, `.gitignore`, CHANGELOG.
- `py_compile` clean; good fixture exit 0; all 8 bad fixtures exit 1 with line numbers; `--help`/`--version`/`--dry-run` verified.
- Read-only reference `linuxapp/vnc-repeater/.agents/code-map` validated exit 0.
- Temp lifecycle `/tmp/opencode/code-map-test`: init → idempotent re-run → `--check --json` all true → validate → `--backup` → `--uninstall` (second run no-op) → `--restore` (8 restored) → validate/check pass; temp dir cleaned.
- Local commit only; `proposals/RFC-v1.5.2-contract-enumeration-and-amber-review-gate.md` left untracked.

## Rollback

Revert the commit (or series) for this change; `git mv` proposal rename is preserved in history. No existing workspace data or oldesk/vnc-repeater files are touched.

## Out of scope

- Modifying anything in `/home/milkboy/Documents/linuxapp/vnc-repeater/` or `/home/milkboy/Documents/hardware/oldesk/` (read-only references).
- Auto-scanning/generating a full map from source (CLI is bootstrap + validator; map content authored by agents).
- Migrating other planned protocols (`agent_builder`, `prompt_cache`, `memory`, `decision`, `release`, `onboarding`); only rename cross-references from `architect` to `code_map`.
- Committing / touching `proposals/RFC-v1.5.2-contract-enumeration-and-amber-review-gate.md`.
