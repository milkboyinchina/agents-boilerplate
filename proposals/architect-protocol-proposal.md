# Proposal: `architect_protocol/` — Durable Codebase Cartography (TODO #4)

> **Scope.** New boilerplate `architect_protocol/` in `agents-boilerplate/`. Green plans capture single missions; nothing durable maps the app or tracks per-area progress across missions. Planning only — no source changes in this step.

## Problem

Agents re-discover the same codebase every mission: no durable record of modules, dependency edges, entry points, or tech stack; no per-area progress ledger surviving across plans. Onboarding, memory, decision, and onboarding protocols all need a map that does not exist yet.

## What this proposes

- **App/module map**: areas, dependency edges, entry points, tech-stack record — the blueprint agents look up instead of re-scanning.
- **Progress ledger**: per-area states (`mapped → planned → implemented → verified`), updated as Green plans land.
- **Two coverages**: greenfield mapping (new apps) + reverse-map (existing apps).
- **Open design point**: blueprint format — mapped workspace dir vs single file (decide at build time; dir scales, file diffs cleanly).

## Files (per NEW_PROTOCOL_CHECKLIST.md)

`architect_protocol/{README.md, ARCHITECT.md, SKILL.md, map_codebase.py, templates/{blueprint.md, progress_ledger.md}, examples/{greenfield/, reverse_map/}}` + root README row + CHANGELOG entry + AGENTS.md directive block.

## Verification

`py_compile`; map fixture produces expected blueprint + ledger rows; ledger transitions validate; idempotent re-run; repo-wide stale-name grep.

## Deferred

- Auto-map refresh triggers (post-change re-mapping hooks).
- Map-aware plan pre-fill for `plan-greenteam`.
