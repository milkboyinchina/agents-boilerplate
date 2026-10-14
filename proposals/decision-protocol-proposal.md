# Proposal: `decision_protocol/` — Architecture Decision Records (TODO #6)

> **Scope.** New boilerplate `decision_protocol/` in `agents-boilerplate/`. Green plans capture *what*; the *why* (rejected alternatives, rationale) evaporates. Planning only — no source changes in this step.

## Problem

Six months later nobody knows why a pattern was chosen or which alternatives died. Plans record tasks, defect rows record bugs — neither records rationale. Re-litigation and accidental reversals follow.

## What this proposes

- **Numbered ADRs**: `ADR-NNNN` with status lifecycle (`proposed → accepted → superseded`), context/options/decision/consequences shape + templates.
- **Map pairing**: decisions annotate the `architect_protocol/` map (decision → affected areas), so rationale is one hop from the blueprint.
- **Plan linkage**: Green cites ADR IDs in plan Notes where a task executes a past decision; superseding an ADR starts a new record, never rewrites the old one.

## Files (per NEW_PROTOCOL_CHECKLIST.md)

`decision_protocol/{README.md, DECISIONS.md, SKILL.md, decide.py, templates/{adr.md}, examples/{accepted.md, superseded.md}}` + root README row + CHANGELOG entry + AGENTS.md directive block.

## Verification

`py_compile`; fixtures (lifecycle transitions validate; supersede links old→new); idempotent re-run; repo-wide stale-name grep.

## Deferred

- ADR linting (consequence-less or alternative-less records).
- Decision expiry review (scheduled re-validation of old ADRs).
