# Proposal: `code_map_protocol/` — Durable Codebase Cartography (IMPLEMENTED 2026-12-31)

> **Status:** IMPLEMENTED 2026-12-31 as `code_map_protocol/` (renamed from the planned `architect_protocol/` before build). Runtime path: `.agents/code-map/`.
>
> **Scope.** New boilerplate `code_map_protocol/` in `agents-boilerplate/`. Green plans capture single missions; nothing durable maps the app or tracks per-area progress across missions.

## Problem

Agents re-discover the same codebase every mission: no durable record of modules, dependency edges, entry points, or tech stack; no per-area progress ledger surviving across plans. Decision, memory, and onboarding protocols all need a map that does not exist yet.

## What was built

- **Map (`CODEBASE_MAP.md`)**: provenance metadata (`Generated`, `Repository`, `Baseline commit`, `Toolchain used for measurements`, `Verification at time of writing`) + 14 required sections: what the project is, size at a glance, top-level folder map, file-by-file map, dependency graph, runtime data flow, concurrency & lock ownership, resource & memory bounds, build & platform matrix, test map, deployment & operations map, where to change what, code health snapshot, keeping this document current.
- **Progress ledger (`PROGRESS.md`)**: table `Area | State | Evidence | Notes`; states fixed to `mapped → planned → implemented → verified`; planner/main session owns promotions; evidence mandatory.
- **Two coverages**: greenfield mapping (new apps) + reverse-map (existing apps).
- **Anchors + measured numbers**: `path:line` anchors; counts only from recorded commands; no secrets.
- **Reference model**: generalized from the production `.agents/code-map/CODEBASE_MAP.md` in `linuxapp/vnc-repeater` (14 sections, baseline-commit provenance, snapshot/update rule) without workspace-specific content. The existing reference map validates as-is.

## Files (per NEW_PROTOCOL_CHECKLIST.md)

`code_map_protocol/{README.md, CODE_MAP_PROTOCOL.md, SKILL.md, init_code_map.py, templates/{CODEBASE_MAP.md, PROGRESS.md}, examples/{good/, bad/}}` + root README row/section + TODO/CHANGELOG entry + AGENTS.md directive block + `.gitignore` runtime line.

## Verification

`py_compile` clean; `--help`/`--version`/`--dry-run`; good fixture passes (`examples/good`); 8 bad fixtures fail with line-numbered errors (missing-metadata, missing-section, bad-date, bad-baseline, secret-key, invalid-ledger-state, malformed-ledger, missing-evidence); temp-workspace lifecycle passes (init, idempotent re-run, `--check --json`, `--validate`, `--backup`, `--uninstall`, `--restore`); reference `linuxapp/vnc-repeater/.agents/code-map` validates read-only; repo-wide stale-name grep clean.

## Deferred

- Auto-map refresh triggers (post-change re-mapping hooks).
- Map-aware plan pre-fill for `plan-greenteam`.
- Migrating all symbols in existing workspaces from the old `architect_protocol` name (only the proposal/planning name changed; no runtime existed before).
