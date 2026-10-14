# Proposal: `memory_protocol/` — Long-Term Agent Memory (TODO #5)

> **Scope.** New boilerplate `memory_protocol/` in `agents-boilerplate/`. Handoff preserves one interrupted session; compaction still wipes everything learned across missions. Planning only — no source changes in this step.

## Problem

Decisions, preferences, and lessons evaporate at compaction. Every mission re-learns what prior missions knew (naming choices, stack quirks, user preferences, dead ends). Handoff covers single-session continuity, not cross-mission memory.

## What this proposes

- **Append-only memory store**: timestamped, attributed entries (decision / preference / lesson) — never rewritten, superseded by newer entries.
- **Recall rules**: Green consults memory at `plan-greenteam`; Amber at `execute-amberteam`; explicit recall line in each command's flow.
- **Compounding**: every other protocol reads memory; memory entries cite Plan-IDs/packets so recall is traceable.
- **Honest boundary**: memory advises, never overrides explicit user instruction; disputed memories get flagged, not silently applied.

## Files (per NEW_PROTOCOL_CHECKLIST.md)

`memory_protocol/{README.md, MEMORY.md, SKILL.md, remember.py, templates/{memory_entry.md}, examples/{good_recall.md, bad_recall.md}}` + root README row + CHANGELOG entry + AGENTS.md directive block.

## Verification

`py_compile`; fixtures (recall surfaces the right entries; conflicting entries flag rather than apply); idempotent re-run; repo-wide stale-name grep.

## Deferred

- Memory pruning/merging policy (when the store outgrows usefulness).
- Cross-workspace memory sharing + privacy scoping.
