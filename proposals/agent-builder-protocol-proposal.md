# Proposal: `agent_builder_protocol/` — Agent Scaffolding Installer (TODO #3)

> **Scope.** New boilerplate `agent_builder_protocol/` in `agents-boilerplate/`, first in the TODO tackle order (base for all workspaces, built on frozen paths/blocks). Planning only — no source changes in this step.

## Problem

Empty workspaces need a whole `AGENTS.md` + rules + skills composed for their stack, but per-protocol inits only inject their own marked block. Existing workspaces needing an agent-config upgrade face blind overwrites: no audit, no backup, no confirm. Nobody owns whole-file composition.

## What this proposes

- **Greenfield path**: detect project type (backend/frontend/mobile/devops, reusing the green `detect_project_type()` idea), generate stack-matched `AGENTS.md` + rules + skills from templates.
- **Brownfield path**: audit current agent config, propose upgrades as a diff — never overwrite without backup + explicit confirm.
- **Ownership line**: this protocol owns whole-file composition; per-protocol inits keep owning only their own block injection. Built on frozen paths/blocks (TODO #1–2), so scaffolding never fights the four inits.
- **Honest boundary**: recommendations only — the user (or a per-protocol init) lands the writes; builder never force-applies.

## Files (per NEW_PROTOCOL_CHECKLIST.md)

`agent_builder_protocol/{README.md, AGENT_BUILDER.md, SKILL.md, build_agents.py, templates/{agents_base.md, rules_<stack>.md}, examples/{greenfield/, brownfield/}}` + root README row + CHANGELOG entry + AGENTS.md directive block.

## Verification

`py_compile`; greenfield fixture generates expected files; brownfield fixture proposes diff without writing; idempotent re-run; repo-wide stale-name grep.

## Deferred

- IDE-specific adapters (Cursor/Copilot/Antigravity rule formats beyond the four detected files).
- Stack autodetectors beyond the five project flavors.
