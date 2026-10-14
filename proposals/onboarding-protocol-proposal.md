# Proposal: `onboarding_protocol/` — Guided Codebase Tours (TODO #8, after architect)

> **Scope.** New boilerplate `onboarding_protocol/` in `agents-boilerplate/`, explicitly scheduled *after* `architect_protocol/` — its tours generate from the architect map, and it is weak standalone. Planning only — no source changes in this step.

## Problem

New agents (and contributors) face cold-start orientation: full re-scans, repeated questions, slow first missions. The architect map will hold everything a tour needs, but nothing turns the map into a guided path.

## What this proposes

- **Map-generated tours**: ordered walkthroughs (areas → entry points → edges → progress states) rendered from the `architect_protocol/` blueprint, not hand-written.
- **Role-scoped paths**: planner tour (map + ledger + ADRs) vs executor tour (entry points + anchors + tests) vs auditor tour (packets + ledger + gates).
- **Freshness rule**: tours regenerate when the map changes; a stale tour fails its own header check instead of misleading.
- **Honest boundary**: requires an existing architect map — without one, the protocol refuses with a pointer to `architect_protocol/` (no hollow tours).

## Files (per NEW_PROTOCOL_CHECKLIST.md)

`onboarding_protocol/{README.md, ONBOARDING.md, SKILL.md, tour_codebase.py, templates/{tour.md}, examples/{planner_tour.md, stale_tour.md}}` + root README row + CHANGELOG entry + AGENTS.md directive block.

## Verification

`py_compile`; fixtures (tour renders from a sample map; stale-map tour fails loudly); idempotent re-run; repo-wide stale-name grep.

## Deferred

- Interactive tour triggers (just-in-time orientation mid-mission).
- Quiz-style tour verification (confirm-the-tour-landed checks).
