# TODO — planned boilerplates

Tracked future work for this collection. Newest first. Checked items move to `CHANGELOG.md` on completion.

## Tackle order (locked sequence — check off top-down)

- [x] 1. `.protocol/` consolidation (archived protocols; superseded by `.agents/` layout on 2026-12-31)
- [x] 2. Upgrade lifecycle (independent per-protocol versions + init stamp/report, README upgrade docs, `--backup`/`--restore` bundle format, `--uninstall` reusing it)
- [x] 3. `agent_coms_protocol/` — inter-agent coordination + planning, ported from the oldesk-proven `.agents/coms/` protocol (v1.2 on 2026-12-31; synced to v1.3 external AI channel); old protocols archived to `archive/`
- [ ] 4. `agent_builder_protocol/` (base for all workspaces, built on frozen paths/blocks)
- [x] 5. `code_map_protocol/` — renamed from planned `architect_protocol/`; durable codebase cartography + per-area progress ledger, `.agents/code-map/` runtime seeded by the vnc-repeater 14-section map reference model (2026-12-31)
- [ ] 6. `prompt_cache_protocol/` (dependency-free, small scope; lands early so every later build session burns fewer tokens — pays for itself)
- [ ] 7. `memory_protocol/`
- [ ] 8. `decision_protocol/`
- [ ] 9. `release_protocol/`
- [ ] 10. `onboarding_protocol/` (after code_map — generated from its map)

## Planned protocols (proposals in `proposals/` — read before building)

- [ ] **`agent_builder_protocol/`** — agent scaffolding installer. Empty workspace: detect project type, generate `AGENTS.md` + rules + skills matched to the stack. Existing workspace: audit current agent config, propose upgrades (never overwrite without backup + confirm). Distinct from per-protocol inits (which only inject their own block) — this one owns whole-file composition. (Proposal: `proposals/agent-builder-protocol-proposal.md`.)
- [ ] **`prompt_cache_protocol/`** — prefix-stability for LLM prompt caching (provider-agnostic). Stability-ordering rules (stable-first/volatile-last, append-only, deterministic serialization), per-provider breakpoint table, zero-dep `audit_cache.py` (`--check`/`--validate`), opt-in cache-friendly plan template. Maximizes cacheable prefix bytes; cannot set API breakpoints (harness owns the call). Existing protocols untouched — migration guide only. (Proposal: `proposals/prompt-cache-protocol-proposal.md`.)
- [ ] **`memory_protocol/`** — long-term agent memory across sessions. Handoff preserves one interrupted session; compaction still wipes everything learned across missions. Append-only memory store (decisions, preferences, lessons) + recall rules. Compounds every other protocol. (Proposal: `proposals/memory-protocol-proposal.md`.)
- [ ] **`decision_protocol/`** — architecture decision records (ADRs). Numbered records with status (`proposed → accepted → superseded`) + templates. Plans capture *what*; this captures *why*. Pairs with `code_map_protocol` (decisions annotate the map). (Proposal: `proposals/decision-protocol-proposal.md`.)
- [ ] **`release_protocol/`** — release gates. Version bump, changelog entry, migration notes, rollout/rollback checklist, verdict-required-to-ship. The collection builds and verifies but never *ships* — this defines releasable. (Proposal: `proposals/release-protocol-proposal.md`.)
- [ ] **`onboarding_protocol/`** — guided codebase tour for new agents/contributors, generated from the code map. Cheapest to build *after* `code_map_protocol` lands; weak standalone — schedule accordingly. (Proposal: `proposals/onboarding-protocol-proposal.md`.)

## Backlog (accepted, unscheduled)

- [ ] Re-copy + idempotent re-run in `android_app_auto_tester` to pick up post-`3f4e3c8` fixes.
- [ ] Reinstall/upgrade flow is documented (root README Quick Start: pull/re-copy + re-run inits, idempotent by contract, changelog carries migrations). Keep it true: every future path rename must ship its migration commands in the changelog entry, and every init must stay re-runnable without data loss.

## Done (see CHANGELOG.md for details)

- [x] `agent_coms_protocol/` v1.1.0 — synced to oldesk protocol v1.3: external AI channel (§11), `external-auditor`, thread-local `pack/`, verbatim validation/fields (2026-12-31)
- [x] `code_map_protocol/` v1.0.0 — renamed from planned `architect_protocol/`; 14-section `CODEBASE_MAP.md` + `PROGRESS.md` ledger under `.agents/code-map/` (2026-12-31)
- [x] `agent_coms_protocol/` v1.0.0 — Agent Coms + plans (`.agents/coms/` + `.agents/plans/`), ported from oldesk v1.2 (2026-12-31)
- [x] Old protocols archived under `archive/`: `handoff_protocol/`, `question_protocol/`, `tier_routing_protocol/`, `traffic_light_protocol/` (2026-12-31)
- [x] `green_amber_red_team_protocol/`, `handoff_protocol/`, `question_protocol/`, `tier_routing_protocol/` (historical builds)
- [x] Naming convention, runtime splits, packet system, defect ledger, install profiles, Q46-a, Q51-a fixes
