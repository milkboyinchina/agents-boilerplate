# TODO — planned boilerplates

Tracked future work for this collection. Newest first. Checked items move to `CHANGELOG.md` on completion.

## Tackle order (locked sequence — check off top-down; Q67-a, reordered 2026-09-23: `prompt_cache` inserted at #5 as the early cost-cutting win)

- [x] 1. `.protocol/` consolidation (Q58-a + Q59-a locked — all runtime incl. redteam exchange under `.protocol/`, single gitignore line; test workspace is the migration field test)
- [x] 2. Upgrade lifecycle (independent per-protocol versions + init stamp/report, README upgrade docs, `--backup`/`--restore` bundle format, `--uninstall` reusing it — Q60-a/Q61-a)
- [ ] 3. `agent_builder_protocol/` (base for all workspaces, built on frozen paths/blocks)
- [ ] 4. `architect_protocol/` (base for memory/decision/onboarding — the map everything else annotates)
- [ ] 5. `prompt_cache_protocol/` (dependency-free, small scope; lands early so every later build session burns fewer tokens — pays for itself)
- [ ] 6. `memory_protocol/`
- [ ] 7. `decision_protocol/`
- [ ] 8. `release_protocol/`
- [ ] 9. `onboarding_protocol/` (after architect — generated from its map)
- [ ] 10. Tier IDs fill (whenever vendor catalog decided — floats, independent of sequence)

## Planned protocols (proposals in `proposals/` — read before building)

- [ ] **`architect_protocol/`** — durable codebase cartography (not task planning). Map new or existing apps so agents can look up blueprints and progress: app/module map, dependency edges, entry points, tech-stack record, per-area progress ledger (`mapped → planned → implemented → verified`). Full boilerplate shape (spec + CLI + templates + skill). Open design points: blueprint format (mapped workspace dir vs single file), greenfield + reverse-map coverage. (See `NEW_PROTOCOL_CHECKLIST.md` when starting. Proposal: `proposals/architect-protocol-proposal.md`.)
- [ ] **`agent_builder_protocol/`** — agent scaffolding installer. Empty workspace: detect project type, generate `AGENTS.md` + rules + skills matched to the stack. Existing workspace: audit current agent config, propose upgrades (never overwrite without backup + confirm). Distinct from per-protocol inits (which only inject their own block) — this one owns whole-file composition. (Proposal: `proposals/agent-builder-protocol-proposal.md`.)
- [ ] **`prompt_cache_protocol/`** — prefix-stability for LLM prompt caching (provider-agnostic). Stability-ordering rules (stable-first/volatile-last, append-only, deterministic serialization), per-provider breakpoint table, zero-dep `audit_cache.py` (`--check`/`--validate`), opt-in cache-friendly plan template. Maximizes cacheable prefix bytes; cannot set API breakpoints (harness owns the call). Existing protocols untouched — migration guide only. (Proposal: `proposals/prompt-cache-protocol-proposal.md`.)
- [ ] **`memory_protocol/`** — long-term agent memory across sessions. Handoff preserves one interrupted session; compaction still wipes everything learned across missions. Append-only memory store (decisions, preferences, lessons) + recall rules. Compounds every other protocol. (Proposal: `proposals/memory-protocol-proposal.md`.)
- [ ] **`decision_protocol/`** — architecture decision records (ADRs). Numbered records with status (`proposed → accepted → superseded`) + templates. Green plans capture *what*; this captures *why*. Pairs with `architect_protocol` (decisions annotate the map). (Proposal: `proposals/decision-protocol-proposal.md`.)
- [ ] **`release_protocol/`** — release gates. Version bump, changelog entry, migration notes, rollout/rollback checklist, green-verdict-required-to-ship. The collection builds and verifies but never *ships* — this defines releasable. (Proposal: `proposals/release-protocol-proposal.md`.)
- [ ] **`onboarding_protocol/`** — guided codebase tour for new agents/contributors, generated from the architect map. Cheapest to build *after* architect lands; weak standalone — schedule accordingly. (Proposal: `proposals/onboarding-protocol-proposal.md`.)

## Backlog (accepted, unscheduled)

- [ ] Re-copy + idempotent re-run in `android_app_auto_tester` to pick up post-`3f4e3c8` fixes.
- [ ] Fill real tier model IDs via the add-tool workflow (blocked on vendor catalog choices, not code).
- [ ] Reinstall/upgrade flow is now documented (root README Quick Start: pull/re-copy + re-run inits, idempotent by contract, changelog carries migrations). Keep it true: every future path rename must ship its migration commands in the changelog entry, and every init must stay re-runnable without data loss.

## Done (see CHANGELOG.md for details)

- [x] `green_amber_red_team_protocol/`, `handoff_protocol/`, `question_protocol/`, `tier_routing_protocol/`
- [x] Naming convention, runtime splits, packet system, defect ledger, install profiles, Q46-a, Q51-a fixes
