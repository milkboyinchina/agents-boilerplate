# Proposal: `release_protocol/` — Release Gates (TODO #7)

> **Scope.** New boilerplate `release_protocol/` in `agents-boilerplate/`. The collection builds and verifies but never *ships* — there is no definition of releasable. Planning only — no source changes in this step.

## Problem

Version bumps, changelog entries, migration notes, and rollout/rollback plans happen ad hoc or not at all. Nothing gates shipping on Green verification, so releases can leave the workspace unverified.

## What this proposes

- **Release gates**: version bump + changelog entry + migration notes + rollout/rollback checklist, all required before ship.
- **Green-verdict-required-to-ship**: `review-amberteam` clean (and Red PASS where the risk tier demands it) is a hard gate, not a suggestion.
- **Checklist CLI shape**: gate checks each verifiable by command (`--check`-style), so the gate is machine-readable, not vibes.
- **Honest boundary**: defines releasable; the actual registry/pipeline push stays outside (deferred CI wiring).

## Files (per NEW_PROTOCOL_CHECKLIST.md)

`release_protocol/{README.md, RELEASE.md, SKILL.md, gate_release.py, templates/{release_checklist.md, migration_notes.md}, examples/{pass.md, fail.md}}` + root README row + CHANGELOG entry + AGENTS.md directive block.

## Verification

`py_compile`; pass/fail fixtures (fail fixture blocks with named gate); idempotent re-run; repo-wide stale-name grep.

## Deferred

- CI wiring (pipeline-native gate execution).
- Registry publishing (package publish steps per ecosystem).
